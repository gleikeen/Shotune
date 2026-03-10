import json
from abc import ABC, abstractmethod
from textwrap import dedent

import httpx

from app.core.config import Settings
from app.models.scoring import ProviderScoreResult, ScoreFrameRequest, SuggestedParams
from app.models.template import TemplateConfig


class ProviderError(RuntimeError):
    """Raised when an upstream provider fails."""


class ProviderTimeoutError(ProviderError):
    """Raised when an upstream provider times out."""


class VisionProvider(ABC):
    @abstractmethod
    async def score(
        self,
        payload: ScoreFrameRequest,
        template: TemplateConfig,
    ) -> ProviderScoreResult:
        raise NotImplementedError


class MockVisionProvider(VisionProvider):
    async def score(
        self,
        payload: ScoreFrameRequest,
        template: TemplateConfig,
    ) -> ProviderScoreResult:
        score = 0.7
        reasons: list[str] = []

        if payload.pose_summary and payload.pose_summary.center_offset_x is not None:
            offset = abs(payload.pose_summary.center_offset_x)
            score -= min(offset, 0.2) * 0.5
            if offset < 0.08:
                reasons.append("subject_centered")
            else:
                reasons.append("subject_off_center")

        if payload.pose_summary and payload.pose_summary.body_scale is not None:
            body_scale = payload.pose_summary.body_scale
            if 0.45 <= body_scale <= 0.75:
                score += 0.12
                reasons.append("body_scale_balanced")
            else:
                reasons.append("body_scale_needs_adjustment")

        suggested_params = SuggestedParams()
        if payload.camera_params.exposure_compensation is None or payload.camera_params.exposure_compensation < 1:
            suggested_params.exposure_compensation = 1
            reasons.append("lighting_slightly_low")

        if payload.pose_summary and payload.pose_summary.head_pitch is not None and payload.pose_summary.head_pitch < -5:
            guidance = "抬头一点"
            reasons.append("head_too_low")
        else:
            guidance = template.guidance_text

        return ProviderScoreResult(
            score=max(0.0, min(0.99, round(score, 2))),
            reason_tags=reasons[:4],
            suggested_params=suggested_params.sanitized(),
            guidance_text=guidance,
        )


class RemoteVisionProvider(VisionProvider):
    def __init__(self, settings: Settings) -> None:
        self._base_url = settings.model_base_url.rstrip("/") if settings.model_base_url else None
        self._api_key = settings.model_api_key
        self._model_name = settings.model_name
        self._timeout = settings.request_timeout_ms / 1000

        if not self._base_url or not self._api_key or not self._model_name:
            raise ValueError("Remote provider requires base URL, API key, and model name.")

    async def score(
        self,
        payload: ScoreFrameRequest,
        template: TemplateConfig,
    ) -> ProviderScoreResult:
        request_payload = self._build_request_payload(payload, template)
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                response = await client.post(
                    f"{self._base_url}/chat/completions",
                    json=request_payload,
                    headers=headers,
                )
                response.raise_for_status()
        except httpx.TimeoutException as exc:
            raise ProviderTimeoutError("Upstream model request timed out.") from exc
        except httpx.HTTPError as exc:
            raise ProviderError(f"Upstream model request failed: {exc}") from exc

        try:
            raw_content = response.json()["choices"][0]["message"]["content"]
            parsed = json.loads(self._extract_content(raw_content))
        except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
            raise ProviderError("Upstream model response was not valid JSON.") from exc

        suggested = SuggestedParams.model_validate(parsed.get("suggestedParams", {})).sanitized()
        return ProviderScoreResult(
            score=float(parsed.get("score", 0.0)),
            reason_tags=list(parsed.get("reasonTags", [])),
            suggested_params=suggested,
            guidance_text=parsed.get("guidanceText"),
        )

    def _extract_content(self, raw_content: str | list[dict]) -> str:
        if isinstance(raw_content, str):
            return raw_content
        text_parts = []
        for item in raw_content:
            if item.get("type") == "text":
                text_parts.append(item.get("text", ""))
        return "\n".join(text_parts)

    def _build_request_payload(
        self,
        payload: ScoreFrameRequest,
        template: TemplateConfig,
    ) -> dict:
        prompt = dedent(
            f"""
            You are an aesthetic scoring engine for a camera app.
            Evaluate the image for template "{template.template_id}".
            Return JSON only with keys:
            score (0-1 float), reasonTags (string array), suggestedParams (object),
            guidanceText (string or null).

            Template guidance:
            - name: {template.name}
            - description: {template.description}
            - subjectCount: {template.subject_count}
            - threshold: {template.score_threshold}
            - frameStyle: {template.frame_style}
            - guidanceText: {template.guidance_text}

            Camera params:
            {payload.camera_params.model_dump(by_alias=True, exclude_none=True)}

            Pose summary:
            {payload.pose_summary.model_dump(by_alias=True, exclude_none=True) if payload.pose_summary else {}}

            Recent scores:
            {payload.history_context.recent_scores}
            """
        ).strip()

        return {
            "model": self._model_name,
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
            "messages": [
                {
                    "role": "system",
                    "content": "You score camera frames and must answer with strict JSON only.",
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{payload.frame_image_base64}",
                            },
                        },
                    ],
                },
            ],
        }


def build_provider(settings: Settings) -> VisionProvider:
    mode = settings.scoring_mode.lower()
    if mode == "mock":
        return MockVisionProvider()
    if mode == "remote":
        return RemoteVisionProvider(settings)
    if settings.remote_ready:
        return RemoteVisionProvider(settings)
    return MockVisionProvider()
