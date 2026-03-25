"""Append-only JSONL audit log under the vault Logs/ folder (Gold)."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

_MAX_STR = 500


def _sanitize(value: Any) -> Any:
    if isinstance(value, str):
        if len(value) > _MAX_STR:
            return value[:_MAX_STR] + "…"
        return value
    if isinstance(value, dict):
        return {str(k): _sanitize(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_sanitize(v) for v in value[:50]]
    if isinstance(value, (int, float, bool)) or value is None:
        return value
    return str(value)[:_MAX_STR]


def log_audit(vault_root: Path, event: str, details: dict[str, Any]) -> None:
    """Write one JSON line to Logs/audit.jsonl. Never raises to callers."""
    try:
        logs_dir = vault_root.resolve() / "Logs"
        logs_dir.mkdir(parents=True, exist_ok=True)
        payload = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "event": event,
            **_sanitize(details),
        }
        line = json.dumps(payload, ensure_ascii=False)
        path = logs_dir / "audit.jsonl"
        with path.open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")
    except OSError as exc:
        logger.warning("audit log write failed: %s", exc)
