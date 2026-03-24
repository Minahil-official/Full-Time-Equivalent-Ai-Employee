"""
Silver: WhatsApp Web watcher — scans the chat list for unread threads whose
preview matches keywords, writes markdown into Needs_Action/.

Requires: pip install -r requirements-silver.txt && playwright install chromium

Env:
  AI_EMPLOYEE_VAULT     — vault root
  WHATSAPP_USER_DATA_DIR — persistent Chromium profile (QR login once, headful)
  WHATSAPP_HEADLESS     — true/false (default false; WhatsApp often blocks headless)
  WHATSAPP_CHROMIUM_EXECUTABLE — optional absolute path to Chromium executable
  WHATSAPP_KEYWORDS     — comma-separated (default: urgent,asap,invoice,payment,help)
  WHATSAPP_POLL_SEC     — seconds between scans inside the same browser (default 120)

Respect WhatsApp Terms of Service; use a dedicated test account when learning.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] whatsapp_watcher: %(message)s",
)
logger = logging.getLogger("whatsapp_watcher")


def _vault_path(arg: Path | None) -> Path:
    if arg is not None:
        return arg.resolve()
    env = os.environ.get("AI_EMPLOYEE_VAULT")
    if env:
        return Path(env).expanduser().resolve()
    return Path(__file__).resolve().parent.parent / "AI_Employee_Vault"


def _slug(s: str, max_len: int = 48) -> str:
    out = re.sub(r"[^a-zA-Z0-9]+", "_", s.strip())[:max_len].strip("_")
    return out or "chat"


def _load_state(path: Path) -> dict[str, str]:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}


def _save_state(path: Path, state: dict[str, str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2), encoding="utf-8")


def _scan_page(
    page: Any,
    *,
    needs_action: Path,
    state: dict[str, str],
    keywords: list[str],
) -> int:
    written = 0
    rows = page.locator('[data-testid="cell-frame-container"]')
    count = rows.count()
    logger.info("Found %d chat row(s)", count)
    for i in range(count):
        row = rows.nth(i)
        try:
            title = row.locator('[data-testid="cell-frame-title"]').first.inner_text(timeout=2_000).strip()
        except Exception:  # noqa: BLE001
            title = f"chat_{i}"

        try:
            preview = row.locator('[data-testid="last-msg-status"]').first.inner_text(timeout=1_000).lower()
        except Exception:  # noqa: BLE001
            preview = ""

        unread = False
        try:
            if row.locator('[data-testid="icon-unread-count"]').count() > 0:
                unread = True
            elif row.locator('[aria-label*="unread"]').count() > 0:
                unread = True
        except Exception:  # noqa: BLE001
            unread = False

        if not unread and not any(k in preview for k in keywords):
            continue
        blob = f"{title}|{preview}".lower()
        if not any(k in blob for k in keywords):
            continue

        digest = hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]
        if state.get(title) == digest:
            continue
        state[title] = digest

        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H%MZ")
        fname = f"WHATSAPP_{stamp}_{_slug(title)}.md"
        path = needs_action / fname
        body = (
            "---\n"
            "type: whatsapp\n"
            f"chat_title: {json.dumps(title)}\n"
            f"detected_utc: {datetime.now(timezone.utc).isoformat()}\n"
            "priority: high\n"
            "status: pending\n"
            "---\n\n"
            f"## Preview\n\n{preview or '(no preview)'}\n\n"
            "## Suggested actions\n\n"
            "- [ ] Open WhatsApp Web and reply from the correct thread\n"
            "- [ ] Summarize outcome in [[Dashboard]]\n"
            "- [ ] Move this file to `Done/` when handled\n"
        )
        path.write_text(body, encoding="utf-8")
        written += 1
        logger.info("Wrote %s", fname)
    return written


def main() -> None:
    parser = argparse.ArgumentParser(description="WhatsApp Web → Needs_Action watcher")
    parser.add_argument("--vault", type=Path, default=None)
    args = parser.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        logger.error(
            "Install Silver deps: pip install -r requirements-silver.txt && playwright install chromium",
        )
        raise SystemExit(1) from exc

    vault = _vault_path(args.vault)
    user_data = os.environ.get("WHATSAPP_USER_DATA_DIR", "").strip()
    if not user_data:
        logger.error("Set WHATSAPP_USER_DATA_DIR to a persistent folder for Chromium profile")
        sys.exit(1)
    user_data_dir = Path(user_data).expanduser().resolve()
    user_data_dir.mkdir(parents=True, exist_ok=True)

    headless = os.environ.get("WHATSAPP_HEADLESS", "false").lower() in ("1", "true", "yes")
    kw_raw = os.environ.get("WHATSAPP_KEYWORDS", "urgent,asap,invoice,payment,help")
    keywords = [k.strip().lower() for k in kw_raw.split(",") if k.strip()]
    interval = int(os.environ.get("WHATSAPP_POLL_SEC", "120"))

    needs_action = vault / "Needs_Action"
    needs_action.mkdir(parents=True, exist_ok=True)
    state_path = vault / ".watcher_state" / "whatsapp_snippets.json"
    state = _load_state(state_path)

    logger.info("Vault=%s profile=%s headless=%s keywords=%s", vault, user_data_dir, headless, keywords)

    with sync_playwright() as p:
        executable = os.environ.get("WHATSAPP_CHROMIUM_EXECUTABLE", "").strip() or p.chromium.executable_path
        # Force regular Playwright Chromium binary to avoid Chrome Headless Shell dependency.
        context = p.chromium.launch_persistent_context(
            str(user_data_dir),
            headless=headless,
            executable_path=executable,
            args=["--disable-blink-features=AutomationControlled"],
        )
        try:
            page = context.pages[0] if context.pages else context.new_page()
            page.goto("https://web.whatsapp.com/", wait_until="domcontentloaded", timeout=120_000)
            try:
                page.wait_for_selector(
                    '[data-testid="chat-list"], [data-testid="qrcode"]',
                    timeout=180_000,
                )
            except Exception:  # noqa: BLE001
                logger.warning("Timeout waiting for chat list / QR — is WhatsApp Web loaded?")

            while True:
                try:
                    n = _scan_page(page, needs_action=needs_action, state=state, keywords=keywords)
                    _save_state(state_path, state)
                    logger.info("Scan complete, %d new note(s); sleeping %ss", n, interval)
                except Exception:  # noqa: BLE001
                    logger.exception("Scan failed")
                time.sleep(max(30, interval))
        finally:
            context.close()


if __name__ == "__main__":
    main()
