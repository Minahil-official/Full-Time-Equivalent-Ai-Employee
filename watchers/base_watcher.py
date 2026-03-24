"""Base class for polling-based watchers (e.g. Gmail)."""

from __future__ import annotations

import logging
import time
from abc import ABC, abstractmethod
from pathlib import Path


class BaseWatcher(ABC):
    """Polls a data source on an interval and writes markdown into Needs_Action."""

    def __init__(self, vault_path: str, check_interval: int = 60) -> None:
        self.vault_path: Path = Path(vault_path).resolve()
        self.needs_action: Path = self.vault_path / "Needs_Action"
        self.check_interval: int = check_interval
        self.logger: logging.Logger = logging.getLogger(self.__class__.__name__)
        self.needs_action.mkdir(parents=True, exist_ok=True)

    @abstractmethod
    def check_for_updates(self) -> list[object]:
        """Return new items to process (type depends on subclass)."""
        raise NotImplementedError

    @abstractmethod
    def create_action_file(self, item: object) -> Path:
        """Create a .md file in Needs_Action for one item."""
        raise NotImplementedError

    def run(self) -> None:
        self.logger.info("Starting %s (interval=%ss)", self.__class__.__name__, self.check_interval)
        while True:
            try:
                items = self.check_for_updates()
                for item in items:
                    self.create_action_file(item)
            except Exception as exc:  # noqa: BLE001 — long-running daemon; log and continue
                self.logger.exception("Watcher error: %s", exc)
            time.sleep(self.check_interval)
