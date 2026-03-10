from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import get_template_service
from app.models.template import TemplateConfig
from app.services.template_service import TemplateService

router = APIRouter(tags=["templates"])


@router.get("/templates", response_model=list[TemplateConfig], response_model_by_alias=True)
async def list_templates(
    template_service: TemplateService = Depends(get_template_service),
) -> list[TemplateConfig]:
    return template_service.list_templates()


@router.get("/templates/{template_id}", response_model=TemplateConfig, response_model_by_alias=True)
async def get_template(
    template_id: str,
    template_service: TemplateService = Depends(get_template_service),
) -> TemplateConfig:
    template = template_service.get_template(template_id)
    if template is None:
        raise HTTPException(status_code=404, detail=f"Unknown template: {template_id}")
    return template
