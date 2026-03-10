import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4


class LogService:
    def __init__(self, logs_dir: Path) -> None:
        self._logs_dir = logs_dir
        self._logs_dir.mkdir(parents=True, exist_ok=True)

    def write(self, payload: dict) -> Path:
        timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
        path = self._logs_dir / f"{timestamp}_{uuid4().hex}.json"
        with path.open("w", encoding="utf-8") as file:
            json.dump(payload, file, ensure_ascii=False, indent=2)
        return path
