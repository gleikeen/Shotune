from pydantic import BaseModel, ConfigDict, Field


class TemplateConfig(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    template_id: str = Field(alias="id")
    name: str
    description: str
    subject_count: int = Field(alias="subjectCount")
    score_threshold: float = Field(alias="scoreThreshold")
    frame_style: str = Field(alias="frameStyle")
    default_lens_facing: str = Field(alias="defaultLensFacing")
    guidance_text: str = Field(alias="guidanceText")
