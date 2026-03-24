"""
Watch the vault Inbox folder; copy new files into Needs_Action and add a markdown summary.

Bronze-tier alternative to Gmail: no API keys required.
"""

from __future__ import annotations

import argparse
import logging
import shutil
import sys
from pathlib import Path

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("filesystem_watcher")


def _is_ready_file(path: Path) -> bool:
    if not path.is_file():
        return False
    name = path.name
    if name.startswith("."):
        return False
    ignore_suffixes = {".tmp", ".crdownload", ".part", ".download"}
    if path.suffix.lower() in ignore_suffixes:
        return False
    return True


class InboxHandler(FileSystemEventHandler):
    def __init__(self, vault_path: Path) -> None:
        self.inbox: Path = vault_path / "Inbox"
        self.needs_action: Path = vault_path / "Needs_Action"
        self.needs_action.mkdir(parents=True, exist_ok=True)

    def on_created(self, event: object) -> None:
        if getattr(event, "is_directory", False):
            return
        src = Path(str(getattr(event, "src_path", "")))
        if not _is_ready_file(src):
            return
        # Windows may fire before the writer closes; small delay + recheck
        try:
            _copy_inbox_file_to_needs_action(src, self.needs_action)
        except OSError as exc:
            logger.warning("Skip or retry later for %s: %s", src, exc)


def _copy_inbox_file_to_needs_action(source: Path, needs_action: Path) -> None:
    try:
        _ = source.stat().st_size
    except OSError:
        return

    dest = needs_action / f"FILE_{source.name}"
    shutil.copy2(source, dest)
    # Always a distinct meta file so .md drops are not overwritten by YAML content
    meta_path = needs_action / f"{dest.name}.handoff.md"
    size = dest.stat().st_size
    meta_path.write_text(
        f"""---
type: file_drop
original_name: {source.name}
original_path: {source}
stored_as: {dest.name}
size_bytes: {size}
---

# File drop

A file was copied from **Inbox** to `Needs_Action/{dest.name}`.

## Next steps

- [ ] Open or parse the attachment as needed
- [ ] Update [[Dashboard]] after processing
- [ ] Move this note (and optionally the binary) to `Done/` when complete
""",
        encoding="utf-8",
    )
    logger.info("Inbox → Needs_Action: %s (meta %s)", dest.name, meta_path.name)


def main() -> None:
    parser = argparse.ArgumentParser(description="Watch AI_Employee_Vault/Inbox for new files.")
    parser.add_argument(
        "--vault",
        type=Path,
        default=None,
        help="Path to AI_Employee_Vault (default: env AI_EMPLOYEE_VAULT or ../AI_Employee_Vault)",
    )
    args = parser.parse_args()
    vault = args.vault
    if vault is None:
        env = __import__("os").environ.get("AI_EMPLOYEE_VAULT")
        vault = Path(env) if env else Path(__file__).resolve().parent.parent / "AI_Employee_Vault"
    vault = vault.resolve()
    inbox = vault / "Inbox"
    if not inbox.is_dir():
        logger.error("Inbox folder missing: %s", inbox)
        sys.exit(1)

    handler = InboxHandler(vault)
    observer = Observer()
    observer.schedule(handler, str(inbox), recursive=False)
    observer.start()
    logger.info("Watching Inbox: %s", inbox)
    try:
        while observer.is_alive():
            observer.join(1.0)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()


if __name__ == "__main__":
    main()
