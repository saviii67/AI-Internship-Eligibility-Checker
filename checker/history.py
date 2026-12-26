"""JSON-backed check history."""

import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from flask import current_app


def _path() -> Path:
    return Path(current_app.config["HISTORY_FILE"])


def all_records() -> list[dict]:
    path = _path()
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def save_record(record: dict) -> dict:
    records = all_records()
    saved = {"id": uuid4().hex, "created_at": datetime.now(timezone.utc).isoformat(), **record}
    records.insert(0, saved)
    _write(records[:500])
    return saved


def get_record(record_id: str) -> dict | None:
    return next((item for item in all_records() if item["id"] == record_id), None)


def delete_record(record_id: str) -> bool:
    records = all_records()
    kept = [item for item in records if item["id"] != record_id]
    if len(kept) == len(records):
        return False
    _write(kept)
    return True


def clear_history() -> None:
    _write([])


def _write(records: list[dict]) -> None:
    path = _path()
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)
