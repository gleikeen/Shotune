from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.api.routes.scoring import router as scoring_router
from app.api.routes.templates import router as templates_router
from app.core.config import Settings, get_settings
from app.services.log_service import LogService
from app.services.provider import VisionProvider, build_provider
from app.services.scoring_service import ScoringService
from app.services.template_service import TemplateService


def create_app(
    settings: Settings | None = None,
    provider: VisionProvider | None = None,
) -> FastAPI:
    settings = settings or get_settings()
    template_service = TemplateService(settings.templates_path)
    log_service = LogService(settings.logs_dir)
    scoring_provider = provider or build_provider(settings)
    scoring_service = ScoringService(
        template_service=template_service,
        provider=scoring_provider,
        log_service=log_service,
    )

    app = FastAPI(
        title="Shotune Backend",
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )
    app.state.settings = settings
    app.state.template_service = template_service
    app.state.scoring_service = scoring_service

    app.include_router(health_router)
    app.include_router(templates_router)
    app.include_router(scoring_router)
    return app


app = create_app()
