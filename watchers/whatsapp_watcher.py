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
  WHATSAPP_POLL_SEC     — seconds between scans inside the same browser (default 30)
  WHATSAPP_DEBUG        — true/false: log selector diagnostics and row samples
  WHATSAPP_RELAX_MATCH  — true: also consider rows that match keywords in title only
                           (still skips rows with no keyword and no unread heuristics
                           unless WHATSAPP_INCLUDE_ALL_UNREAD=true)
  WHATSAPP_INCLUDE_ALL_UNREAD — true: write Needs_Action for every row detected as unread
                           (ignores keyword filter; useful for verifying detection)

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

# WhatsApp Web DOM changes often — try several strategies (pane-side scoped).
_CHAT_ROW_SELECTOR_CANDIDATES: list[str] = [
    # Classic (older builds)
    '#pane-side [data-testid="cell-frame-container"]',
    '[data-testid="chat-list"] [data-testid="cell-frame-container"]',
    # Common React/Web roles (2024+)
    "#pane-side div[role=\"row\"]",
    '[data-testid="chat-list"] div[role="row"]',
    "#pane-side div[role=\"listitem\"]",
    '[data-testid="chat-list"] div[role="listitem"]',
    # Grid pattern sometimes used in virtualized lists
    "#pane-side div[role=\"grid\"] div[role=\"row\"]",
    # Generic: direct rows under list inside side pane
    "#pane-side [role=\"list\"] > div",
]


def _env_bool(name: str, default: bool = False) -> bool:
    v = os.environ.get(name)
    if v is None:
        return default
    return v.strip().lower() in ("1", "true", "yes", "on")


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


def _log_selector_diagnostics(page: Any) -> None:
    """Count matches for each candidate selector + pane-side presence."""
    try:
        counts: dict[str, Any] = page.evaluate(
            """(selectors) => {
                const out = {};
                for (const sel of selectors) {
                    try {
                        out[sel] = document.querySelectorAll(sel).length;
                    } catch (e) {
                        out[sel] = -1;
                    }
                }
                const pane = document.querySelector("#pane-side");
                out["__pane_side_exists"] = pane ? 1 : 0;
                out["__pane_side_divs"] = pane ? pane.querySelectorAll("div").length : 0;
                const chatList = document.querySelector('[data-testid="chat-list"]');
                out["__chat_list_exists"] = chatList ? 1 : 0;
                return out;
            }""",
            _CHAT_ROW_SELECTOR_CANDIDATES,
        )
        logger.info("WHATSAPP_DEBUG selector counts: %s", json.dumps(counts, indent=2))
    except Exception as exc:  # noqa: BLE001
        logger.warning("WHATSAPP_DEBUG selector diagnostics failed: %s", exc)


def _pick_chat_rows_locator(page: Any) -> tuple[Any, str]:
    """Return (locator, selector_used) for the first strategy with count > 0."""
    for sel in _CHAT_ROW_SELECTOR_CANDIDATES:
        loc = page.locator(sel)
        try:
            n = loc.count()
        except Exception:  # noqa: BLE001
            continue
        if n > 0:
            return loc, sel
    # Fallback: last resort — any row under pane-side (may be noisy; user can tighten)
    fallback_css = "#pane-side div[role=\"row\"], #pane-side div[role=\"listitem\"]"
    fallback = page.locator(fallback_css)
    return fallback, fallback_css


def _row_inner_text_snippet(row: Any, max_len: int = 200) -> str:
    try:
        t = row.inner_text(timeout=1_500)
        t = re.sub(r"\s+", " ", t).strip()
        return t[:max_len] if t else ""
    except Exception:  # noqa: BLE001
        return ""


def _row_title(row: Any) -> str:
    """Best-effort chat title for a list row."""
    title_selectors = [
        '[data-testid="cell-frame-title"]',
        '[data-testid="conversation-info"]',
        "span[dir=\"auto\"][title]",
        "span[dir=\"auto\"]",
    ]
    for sel in title_selectors:
        try:
            els = row.locator(sel)
            if els.count() == 0:
                continue
            text = els.first.inner_text(timeout=1_000).strip()
            if text:
                return text
        except Exception:  # noqa: BLE001
            continue
    snippet = _row_inner_text_snippet(row, max_len=80)
    return snippet.split("\n")[0].strip() if snippet else "unknown_chat"


def _row_preview(row: Any) -> str:
    """Last message preview text if available."""
    preview_selectors = [
        '[data-testid="last-msg-status"]',
        '[data-testid="msg-meta"]',
        "span[dir=\"auto\"]",
    ]
    for sel in preview_selectors:
        try:
            els = row.locator(sel)
            c = els.count()
            if c == 0:
                continue
            # Often title is first span; preview may be second — try last short line
            if c >= 2:
                text = els.nth(c - 1).inner_text(timeout=800).strip().lower()
                if text:
                    return text
            text = els.first.inner_text(timeout=800).strip().lower()
            if text:
                return text
        except Exception:  # noqa: BLE001
            continue
    return _row_inner_text_snippet(row).lower()

def _preview_is_you_or_empty(preview: str) -> bool:
    p = preview.strip().lower()
    if not p:
        return True
    return p in ("(you)", "you")


def _read_last_message_text(page: Any, *, debug: bool, keywords: list[str] | None = None) -> str:
    """
    Read the last visible message bubble text from the open chat pane.

    WhatsApp shows '(you)' in the chat list preview for messages sent by the
    current user. Opening the chat and reading the actual message bubble
    gives the real text.
    """
    selector_order = [
        "#main div[data-pre-plain-text] span.copyable-text",
        "#main .message-in span.copyable-text",
        "#main .message-out span.copyable-text",
        "#main span[dir='ltr']",
        "#main div[role='row'] span",
    ]

    # Try selectors in order, returning the last non-empty match.
    for sel in selector_order:
        try:
            if debug:
                logger.info("WHATSAPP_DEBUG trying message selector: %s", sel)
            # Keep this short: chat panes often update asynchronously.
            page.wait_for_selector(sel, timeout=2_500)
            texts = page.evaluate(
                """(selector) => {
                  const els = Array.from(document.querySelectorAll(selector));
                  return els
                    .map(e => (e && e.innerText ? e.innerText : '').trim())
                    .filter(Boolean);
                }""",
                sel,
            )
            if isinstance(texts, list) and texts:
                last = str(texts[-1]).strip()
                if last:
                    if debug:
                        logger.info("WHATSAPP_DEBUG message selector matched. last=%r", last)
                    return last
            if debug:
                logger.info("WHATSAPP_DEBUG selector matched but no usable text: %s", sel)
        except Exception:  # noqa: BLE001
            continue

    # Fallback: grab all visible text from #main and extract a keyword-containing excerpt.
    try:
        main_text = page.locator("#main").inner_text(timeout=4_000)
        main_text = re.sub(r"\s+", " ", main_text).strip()
        if not main_text:
            return ""

        if keywords:
            lower = main_text.lower()
            last_idx = -1
            for kw in keywords:
                kw_l = kw.strip().lower()
                if not kw_l:
                    continue
                idx = lower.rfind(kw_l)
                if idx > last_idx:
                    last_idx = idx
            if last_idx >= 0:
                start = max(0, last_idx - 120)
                end = min(len(main_text), last_idx + 260)
                excerpt = main_text[start:end].strip()
                if excerpt:
                    if debug:
                        logger.info("WHATSAPP_DEBUG fallback excerpt from keyword. excerpt=%r", excerpt)
                    return excerpt

        # If no keywords matched (or keywords not provided), return the last chunk.
        return main_text[-500:]
    except Exception:  # noqa: BLE001
        if debug:
            logger.exception("Failed reading fallback message text from chat pane")
        return ""


def _return_to_chat_list(page: Any, *, debug: bool) -> None:
    try:
        pane = page.locator("#pane-side")
        if pane.count() > 0:
            pane.first.click(timeout=2_000)
            return
    except Exception:  # noqa: BLE001
        if debug:
            logger.warning("Could not click pane-side; trying Escape fallback")
    try:
        # Escape usually returns focus to the sidebar/list.
        if hasattr(page, "keyboard") and page.keyboard is not None:
            page.keyboard.press("Escape")
    except Exception:  # noqa: BLE001
        return


def _row_has_unread_heuristic(row: Any) -> bool:
    try:
        if row.locator('[data-testid="icon-unread-count"]').count() > 0:
            return True
        if row.locator('[data-testid="unread-count"]').count() > 0:
            return True
        if row.locator('[aria-label*="unread" i]').count() > 0:
            return True
        if row.locator("span[aria-label*=\"unread\" i]").count() > 0:
            return True
    except Exception:  # noqa: BLE001
        return False
    return False


def _scan_page(
    page: Any,
    *,
    needs_action: Path,
    state: dict[str, str],
    keywords: list[str],
    debug: bool,
    relax_match: bool,
    include_all_unread: bool,
) -> int:
    written = 0
    if debug:
        _log_selector_diagnostics(page)

    rows, selector_used = _pick_chat_rows_locator(page)
    count = rows.count()
    logger.info("Found %d chat row(s) via %s", count, selector_used)

    if debug and count > 0:
        sample_n = min(5, count)
        for si in range(sample_n):
            try:
                t = _row_title(rows.nth(si))
                p = _row_preview(rows.nth(si))[:80]
                u = _row_has_unread_heuristic(rows.nth(si))
                logger.info(
                    "WHATSAPP_DEBUG sample row %s: title=%r preview=%r unread_heuristic=%s",
                    si,
                    t,
                    p,
                    u,
                )
            except Exception as exc:  # noqa: BLE001
                logger.info("WHATSAPP_DEBUG sample row %s failed: %s", si, exc)

    for i in range(count):
        row = rows.nth(i)
        title = _row_title(row)
        preview = _row_preview(row)
        unread = _row_has_unread_heuristic(row)
        # When WhatsApp shows "(you)" in the chat list, we read the real last
        # message from the chat pane. We then use that text for keyword gating
        # and note content.
        message_text_for_match: str | None = None

        # If the preview is '(you)' (or empty), open the chat to read the
        # real last message text, then return to the chat list.
        if _preview_is_you_or_empty(preview):
            try:
                if debug:
                    logger.info(
                        "Preview is '(you)'/empty for %r; opening chat to read last message (selector=%s, index=%s)",
                        title,
                        selector_used,
                        i,
                    )

                # Click via JS to avoid Playwright timing issues on virtualized rows.
                page.evaluate(
                    """(sel, idx) => {
                        const els = document.querySelectorAll(sel);
                        const el = els && els[idx] ? els[idx] : null;
                        if (!el) return false;
                        try {
                            el.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, view: window }));
                        } catch (e) {
                            el.click();
                        }
                        return true;
                    }""",
                    selector_used,
                    i,
                )

                # Wait for the chat pane to update (load-state + main pane existence).
                try:
                    page.wait_for_load_state("domcontentloaded", timeout=5_000)
                except Exception:  # noqa: BLE001
                    # WhatsApp is a SPA; load_state may not change every time.
                    pass
                page.wait_for_selector("#main", timeout=8_000)
                time.sleep(0.8)  # small buffer for render

                message_text_for_match = _read_last_message_text(
                    page,
                    debug=debug,
                    keywords=keywords,
                )
                if message_text_for_match:
                    preview = message_text_for_match

                time.sleep(0.3)
                _return_to_chat_list(page, debug=debug)
            except Exception:  # noqa: BLE001
                # Last resort: attempt locator click with longer timeout.
                try:
                    if debug:
                        logger.warning("JS click failed; trying locator click with 5000ms for %r", title)
                    row.click(timeout=5_000)
                    page.wait_for_selector("#main", timeout=8_000)
                    time.sleep(0.8)
                    message_text_for_match = _read_last_message_text(
                        page,
                        debug=debug,
                        keywords=keywords,
                    )
                    if message_text_for_match:
                        preview = message_text_for_match
                    _return_to_chat_list(page, debug=debug)
                except Exception:  # noqa: BLE001
                    if debug:
                        logger.exception("Failed to open chat and read last message for %r", title)

        # Ensure keyword matching uses the real message text when we
        # successfully read it (not the original chat-list preview).
        if message_text_for_match:
            preview = message_text_for_match

        title_l = title.lower()
        preview_l = (preview or "").lower()
        blob = f"{title_l}|{preview_l}"

        if include_all_unread:
            if not unread:
                continue
        else:
            # Same gate as original script: (unread OR keyword in preview) AND keyword in title|preview
            if relax_match:
                if not unread and not any(k in preview_l for k in keywords) and not any(k in title_l for k in keywords):
                    if debug:
                        logger.info(
                            "WHATSAPP_DEBUG keyword gate fail: unread=%s title=%r preview=%r keywords=%r",
                            unread,
                            title,
                            preview_l,
                            keywords,
                        )
                    continue
            else:
                if not unread and not any(k in preview_l for k in keywords):
                    if debug:
                        logger.info(
                            "WHATSAPP_DEBUG keyword gate fail: unread=%s preview=%r keywords=%r",
                            unread,
                            preview_l,
                            keywords,
                        )
                    continue
            if not any(k in blob for k in keywords):
                if debug:
                    logger.info(
                        "WHATSAPP_DEBUG keyword gate fail on blob: preview=%r title=%r keywords=%r",
                        preview_l,
                        title_l,
                        keywords,
                    )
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
    interval = int(os.environ.get("WHATSAPP_POLL_SEC", "30"))

    debug = _env_bool("WHATSAPP_DEBUG", False)
    relax_match = _env_bool("WHATSAPP_RELAX_MATCH", False)
    include_all_unread = _env_bool("WHATSAPP_INCLUDE_ALL_UNREAD", False)

    needs_action = vault / "Needs_Action"
    needs_action.mkdir(parents=True, exist_ok=True)
    state_path = vault / ".watcher_state" / "whatsapp_snippets.json"
    state = _load_state(state_path)

    logger.info(
        "Vault=%s profile=%s headless=%s interval=%ss debug=%s keywords=%s",
        vault,
        user_data_dir,
        headless,
        interval,
        debug,
        keywords,
    )

    with sync_playwright() as p:
        executable = os.environ.get("WHATSAPP_CHROMIUM_EXECUTABLE", "").strip() or p.chromium.executable_path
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
                    '#pane-side, [data-testid="chat-list"], [data-testid="qrcode"]',
                    timeout=180_000,
                )
            except Exception:  # noqa: BLE001
                logger.warning("Timeout waiting for pane-side / chat list / QR — is WhatsApp Web loaded?")

            while True:
                try:
                    n = _scan_page(
                        page,
                        needs_action=needs_action,
                        state=state,
                        keywords=keywords,
                        debug=debug,
                        relax_match=relax_match,
                        include_all_unread=include_all_unread,
                    )
                    _save_state(state_path, state)
                    logger.info("Scan complete, %d new note(s); sleeping %ss", n, interval)
                except Exception:  # noqa: BLE001
                    logger.exception("Scan failed")
                time.sleep(max(15, interval))
        finally:
            context.close()


if __name__ == "__main__":
    main()
