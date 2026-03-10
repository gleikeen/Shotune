from fastapi import Request

from app.services.scoring_service import ScoringService
from app.services.template_service import TemplateService


def get_template_service(request: Request) -> TemplateService:
    return request.app.state.template_service


def get_scoring_service(request: Request) -> ScoringService:
    return request.app.state.scoring_service
