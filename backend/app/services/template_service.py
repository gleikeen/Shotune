import json
from pathlib import Path

from app.models.template import TemplateConfig


class TemplateService:
    def __init__(self, templates_path: Path) -> None:
        self._templates_path = templates_path
        self._templates = self._load_templates()

    def _load_templates(self) -> dict[str, TemplateConfig]:
        with self._templates_path.open("r", encoding="utf-8") as file:
            items = json.load(file)
        return {
            template.template_id: template
            for template in (TemplateConfig.model_validate(item) for item in items)
        }

    def list_templates(self) -> list[TemplateConfig]:
        return list(self._templates.values())

    def get_template(self, template_id: str) -> TemplateConfig | None:
        return self._templates.get(template_id)
