import base64
import binascii

from pydantic import BaseModel, ConfigDict, Field, field_validator


class DeviceInfo(BaseModel):
    brand: str | None = None
    model: str | None = None
    sdk_int: int | None = Field(default=None, alias="sdkInt")


class CameraParams(BaseModel):
    exposure_compensation: int | None = Field(default=None, alias="exposureCompensation")
    awb_mode: str | None = Field(default=None, alias="awbMode")
    af_mode: str | None = Field(default=None, alias="afMode")
    zoom_ratio: float | None = Field(default=None, alias="zoomRatio")


class PoseSummary(BaseModel):
    subject_count: int | None = Field(default=None, alias="subjectCount")
    center_offset_x: float | None = Field(default=None, alias="centerOffsetX")
    center_offset_y: float | None = Field(default=None, alias="centerOffsetY")
    body_scale: float | None = Field(default=None, alias="bodyScale")
    head_pitch: float | None = Field(default=None, alias="headPitch")
    head_yaw: float | None = Field(default=None, alias="headYaw")


class HistoryContext(BaseModel):
    recent_scores: list[float] = Field(default_factory=list, alias="recentScores")
    recent_param_changes: list[str] = Field(default_factory=list, alias="recentParamChanges")


class SuggestedParams(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    exposure_compensation: int | None = Field(default=None, alias="exposureCompensation")
    awb_mode: str | None = Field(default=None, alias="awbMode")
    af_mode: str | None = Field(default=None, alias="afMode")
    zoom_ratio: float | None = Field(default=None, alias="zoomRatio")

    def sanitized(self) -> "SuggestedParams | None":
        if not self.model_dump(exclude_none=True):
            return None
        return self


class ScoreFrameRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    template_id: str = Field(alias="templateId")
    device_info: DeviceInfo = Field(default_factory=DeviceInfo, alias="deviceInfo")
    camera_params: CameraParams = Field(default_factory=CameraParams, alias="cameraParams")
    pose_summary: PoseSummary | None = Field(default=None, alias="poseSummary")
    history_context: HistoryContext = Field(default_factory=HistoryContext, alias="historyContext")
    frame_image_base64: str = Field(alias="frameImageBase64")

    @field_validator("frame_image_base64")
    @classmethod
    def validate_base64(cls, value: str) -> str:
        try:
            base64.b64decode(value, validate=True)
        except (binascii.Error, ValueError) as exc:
            raise ValueError("frameImageBase64 must be valid base64 data.") from exc
        return value


class ProviderScoreResult(BaseModel):
    score: float
    reason_tags: list[str] = Field(default_factory=list)
    suggested_params: SuggestedParams | None = None
    guidance_text: str | None = None


class ScoreFrameResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    score: float
    reason_tags: list[str] = Field(default_factory=list, alias="reasonTags")
    suggested_params: SuggestedParams | None = Field(default=None, alias="suggestedParams")
    threshold_reached: bool = Field(alias="thresholdReached")
    guidance_text: str | None = Field(default=None, alias="guidanceText")
