"""Small retry helpers for long-running watchers (Gold)."""

from __future__ import annotations

import logging
import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")

logger = logging.getLogger(__name__)


def retry_call(
    fn: Callable[[], T],
    *,
    retries: int = 3,
    delay_sec: float = 2.0,
    label: str = "call",
) -> T:
    """Run ``fn``; on exception retry up to ``retries`` times with fixed delay."""
    last_exc: BaseException | None = None
    attempts = max(1, retries)
    for attempt in range(1, attempts + 1):
        try:
            return fn()
        except Exception as exc:
            last_exc = exc
            logger.warning("%s failed (%s/%s): %s", label, attempt, attempts, exc)
            if attempt < attempts:
                time.sleep(delay_sec)
    assert last_exc is not None
    raise last_exc
