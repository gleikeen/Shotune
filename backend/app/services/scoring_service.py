from datetime import UTC, datetime
from time import perf_counter

from app.models.scoring import ScoreFrameRequest, ScoreFrameResponse, SuggestedParams
from app.services.log_service import LogService
from app.services.provider import ProviderError, ProviderTimeoutError, VisionProvider
from app.services.template_service import TemplateService


class TemplateLookupError(LookupError):
    """Raised when a template cannot be found."""


class UpstreamScoringError(RuntimeError):
    """Raised when the remote scoring provider fails."""


class ScoringService:
    def __init__(
        self,
        template_service: TemplateService,
        provider: VisionProvider,
        log_service: LogService,
    ) -> None:
        self._template_service = template_service
        self._provider = provider
        self._log_service = log_service

    async def score_frame(self, payload: ScoreFrameRequest) -> ScoreFrameResponse:
        template = self._template_service.get_template(payload.template_id)
        if template is None:
            raise TemplateLookupError(f"Unknown template: {payload.template_id}")

        started = perf_counter()
        log_payload = {
            "timestamp": datetime.now(UTC).isoformat(),
            "templateId": payload.template_id,
            "deviceInfo": payload.device_info.model_dump(by_alias=True, exclude_none=True),
            "cameraParams": payload.camera_params.model_dump(by_alias=True, exclude_none=True),
            "poseSummary": payload.pose_summary.model_dump(by_alias=True, exclude_none=True)
            if payload.pose_summary
            else None,
        }

        try:
            result = await self._provider.score(payload, template)
        except ProviderTimeoutError as exc:
            log_payload["latencyMs"] = round((perf_counter() - started) * 1000, 2)
            log_payload["error"] = "timeout"
            self._log_service.write(log_payload)
            raise UpstreamScoringError("Upstream model request timed out.") from exc
        except ProviderError as exc:
            log_payload["latencyMs"] = round((perf_counter() - started) * 1000, 2)
            log_payload["error"] = str(exc)
            self._log_service.write(log_payload)
            raise UpstreamScoringError("Upstream model request failed.") from exc

        score = max(0.0, min(1.0, round(result.score, 2)))
        suggested_params = self._sanitize_suggested_params(result.suggested_params)
        response = ScoreFrameResponse(
            score=score,
            reason_tags=result.reason_tags[:6],
            suggested_params=suggested_params,
            threshold_reached=score >= template.score_threshold,
            guidance_text=result.guidance_text or template.guidance_text,
        )

        log_payload["latencyMs"] = round((perf_counter() - started) * 1000, 2)
        log_payload["response"] = response.model_dump(by_alias=True, exclude_none=True)
        self._log_service.write(log_payload)
        return response

    def _sanitize_suggested_params(
        self,
        suggested_params: SuggestedParams | None,
    ) -> SuggestedParams | None:
        if suggested_params is None:
            return None
        if suggested_params.zoom_ratio is not None and suggested_params.zoom_ratio < 1.0:
            suggested_params.zoom_ratio = 1.0
        return suggested_params.sanitized()
