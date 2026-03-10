import shutil
from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.config import Settings
from app.main import create_app
from app.services.provider import MockVisionProvider, ProviderTimeoutError, VisionProvider


class FailingProvider(VisionProvider):
    async def score(self, payload, template):
        raise ProviderTimeoutError("forced timeout for tests")


@pytest.fixture
def test_data_dir(tmp_path: Path) -> Path:
    data_dir = tmp_path / "data"
    templates_dir = data_dir / "templates"
    logs_dir = data_dir / "logs"
    templates_dir.mkdir(parents=True, exist_ok=True)
    logs_dir.mkdir(parents=True, exist_ok=True)
    source = Path(__file__).resolve().parents[1] / "data" / "templates" / "templates.json"
    shutil.copy2(source, templates_dir / "templates.json")
    return data_dir


@pytest.fixture
async def client(test_data_dir: Path):
    app = create_app(
        settings=Settings(
            SHOTUNE_SCORING_MODE="mock",
            SHOTUNE_DATA_DIR=test_data_dir,
        ),
        provider=MockVisionProvider(),
    )
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver",
    ) as async_client:
        yield async_client


@pytest.fixture
async def failing_client(test_data_dir: Path):
    app = create_app(
        settings=Settings(
            SHOTUNE_SCORING_MODE="remote",
            SHOTUNE_DATA_DIR=test_data_dir,
            SHOTUNE_MODEL_BASE_URL="https://example.com",
            SHOTUNE_MODEL_API_KEY="test-key",
            SHOTUNE_MODEL_NAME="test-model",
        ),
        provider=FailingProvider(),
    )
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver",
    ) as async_client:
        yield async_client
