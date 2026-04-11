"""
Poll Gmail for unread + important messages and write Needs_Action markdown notes.

Setup (Google Cloud Console):
1. Enable Gmail API.
2. Create OAuth desktop credentials → download as credentials.json.
3. First run opens browser to authorize; token.json is written next to credentials.json.

Install: pip install -r requirements-gmail.txt (or uv sync --extra gmail)
"""

from __future__ import annotations

import argparse
import http.client
import json
import logging
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, cast

from base_watcher import BaseWatcher

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("gmail_watcher")


def _load_google_libs() -> tuple[Any, Any, Any]:
    try:
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError as exc:
        raise RuntimeError(
            "Gmail watcher needs google libraries. Run: pip install -r requirements-gmail.txt",
        ) from exc
    return Credentials, InstalledAppFlow, build


SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

# OAuth token exchange (browser redirect + HTTPS call to Google) — slow networks
OAUTH_HTTP_TIMEOUT_SEC = 60
OAUTH_FETCH_RETRIES = 3


def _is_retryable_token_error(exc: BaseException | None) -> bool:
    """True for disconnect / transport failures that often succeed on retry."""
    if exc is None:
        return False
    if isinstance(exc, (http.client.RemoteDisconnected, ConnectionError, TimeoutError, BrokenPipeError)):
        return True
    if type(exc).__name__ == "RemoteDisconnected":
        return True
    try:
        from google.auth.exceptions import TransportError

        if isinstance(exc, TransportError):
            return True
    except ImportError:
        pass
    try:
        import urllib3.exceptions as urllib3_exc

        if isinstance(
            exc,
            (
                urllib3_exc.ProtocolError,
                urllib3_exc.MaxRetryError,
                urllib3_exc.ReadTimeoutError,
            ),
        ):
            return True
    except ImportError:
        pass
    try:
        import requests.exceptions as req_exc

        if isinstance(
            exc,
            (
                req_exc.ConnectionError,
                req_exc.ChunkedEncodingError,
                req_exc.Timeout,
            ),
        ):
            return True
    except ImportError:
        pass
    return _is_retryable_token_error(exc.__cause__)


def _run_local_server_with_retry(flow: Any, *, timeout_seconds: int, max_attempts: int) -> Any:
    """Run InstalledAppFlow.run_local_server with timeout and retries on flaky networks."""
    last_exc: BaseException | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            return flow.run_local_server(port=0, timeout_seconds=timeout_seconds)
        except BaseException as exc:
            last_exc = exc
            if isinstance(exc, (KeyboardInterrupt, SystemExit)):
                raise
            if not _is_retryable_token_error(exc):
                raise
            if attempt >= max_attempts:
                raise
            logger.warning(
                "OAuth token fetch failed (%s: %s), retry %s/%s after %.1fs",
                type(exc).__name__,
                exc,
                attempt,
                max_attempts,
                min(2.0 ** (attempt - 1), 8.0),
            )
            time.sleep(min(2.0 ** (attempt - 1), 8.0))
    assert last_exc is not None
    raise last_exc


def _make_request_with_timeout(timeout_sec: float) -> Callable[..., Any]:
    """Build a google.auth.transport.Request-compatible callable with fixed timeout."""
    from google.auth.transport.requests import Request

    base = Request()

    def request(
        url: str,
        method: str = "GET",
        body: bytes | None = None,
        headers: dict[str, str] | None = None,
        **kwargs: Any,
    ) -> Any:
        return base(url, method=method, body=body, headers=headers, timeout=timeout_sec, **kwargs)

    return request


def _refresh_credentials_with_retry(creds: Any, *, timeout_sec: float, max_attempts: int) -> None:
    request_fn = _make_request_with_timeout(timeout_sec)
    last_exc: BaseException | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            creds.refresh(request_fn)
            return
        except BaseException as exc:
            last_exc = exc
            if isinstance(exc, (KeyboardInterrupt, SystemExit)):
                raise
            if not _is_retryable_token_error(exc):
                raise
            if attempt >= max_attempts:
                raise
            logger.warning(
                "Token refresh failed (%s: %s), retry %s/%s after %.1fs",
                type(exc).__name__,
                exc,
                attempt,
                max_attempts,
                min(2.0 ** (attempt - 1), 8.0),
            )
            time.sleep(min(2.0 ** (attempt - 1), 8.0))
    assert last_exc is not None
    raise last_exc


def _is_invalid_grant_refresh_error(exc: BaseException) -> bool:
    """
    Return True when Google rejects refresh token as expired/revoked.
    """
    text = str(exc).lower()
    return "invalid_grant" in text and (
        "expired or revoked" in text or "token has been expired or revoked" in text
    )


def _collect_header_map(payload: dict[str, Any]) -> dict[str, str]:
    """Merge headers from the root part and all nested MIME parts (multipart emails)."""

    merged: dict[str, str] = {}

    def absorb_headers(raw: object) -> None:
        if not isinstance(raw, list):
            return
        for h in raw:
            if isinstance(h, dict) and "name" in h and "value" in h:
                merged[str(h["name"])] = str(h["value"])

    def walk(part: dict[str, Any]) -> None:
        absorb_headers(part.get("headers"))
        nested = part.get("parts")
        if isinstance(nested, list):
            for child in nested:
                if isinstance(child, dict):
                    walk(child)

    walk(payload)
    return merged


class GmailWatcher(BaseWatcher):
    """Fetches unread+important messages and mirrors them into Needs_Action."""

    def __init__(
        self,
        vault_path: str,
        credentials_path: str,
        token_path: str | None = None,
        query: str = "is:unread is:important",
        poll_interval_sec: int = 120,
    ) -> None:
        super().__init__(vault_path, check_interval=max(30, poll_interval_sec))
        Credentials, InstalledAppFlow, build = _load_google_libs()
        self._build = build
        self._query = query.strip() or "is:unread is:important"
        creds_path = Path(credentials_path).expanduser().resolve()
        self._token_path = (
            Path(token_path).expanduser().resolve()
            if token_path
            else creds_path.parent / "token.json"
        )
        self._state_path = self.vault_path / ".watcher_state" / "gmail_processed_ids.json"
        self._state_path.parent.mkdir(parents=True, exist_ok=True)
        self.processed_ids: set[str] = self._load_processed_ids()

        creds = self._authorize(Credentials, InstalledAppFlow, creds_path)
        self.service = self._build("gmail", "v1", credentials=creds)

    def _load_processed_ids(self) -> set[str]:
        if not self._state_path.is_file():
            return set()
        try:
            data = json.loads(self._state_path.read_text(encoding="utf-8"))
            ids = data.get("ids", [])
            return set(cast(list[str], ids)) if isinstance(ids, list) else set()
        except (json.JSONDecodeError, OSError):
            return set()

    def _save_processed_ids(self) -> None:
        payload = {"ids": sorted(self.processed_ids)}
        self._state_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def _write_latest_email_pointer(self, filepath: Path) -> None:
        latest_path = self.needs_action / "EMAIL_LATEST.md"
        local_now = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")
        content = (
            "# Latest Email File\n\n"
            f"- Updated: {local_now}\n"
            f"- File: `{filepath.name}`\n"
        )
        latest_path.write_text(content, encoding="utf-8")

    def _authorize(self, Credentials: Any, InstalledAppFlow: Any, creds_path: Path) -> Any:
        creds: Any = None
        if self._token_path.is_file():
            logger.info("Using Gmail token file: %s", self._token_path)
            creds = Credentials.from_authorized_user_file(str(self._token_path), SCOPES)
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    _refresh_credentials_with_retry(
                        creds,
                        timeout_sec=float(OAUTH_HTTP_TIMEOUT_SEC),
                        max_attempts=OAUTH_FETCH_RETRIES,
                    )
                except Exception as exc:
                    if not _is_invalid_grant_refresh_error(exc):
                        raise
                    logger.warning(
                        "Saved Gmail refresh token is expired/revoked at %s. Re-running browser authorization.",
                        self._token_path,
                    )
                    flow = InstalledAppFlow.from_client_secrets_file(str(creds_path), SCOPES)
                    creds = _run_local_server_with_retry(
                        flow,
                        timeout_seconds=OAUTH_HTTP_TIMEOUT_SEC,
                        max_attempts=OAUTH_FETCH_RETRIES,
                    )
            else:
                flow = InstalledAppFlow.from_client_secrets_file(str(creds_path), SCOPES)
                creds = _run_local_server_with_retry(
                    flow,
                    timeout_seconds=OAUTH_HTTP_TIMEOUT_SEC,
                    max_attempts=OAUTH_FETCH_RETRIES,
                )
            self._token_path.write_text(creds.to_json(), encoding="utf-8")
        return creds

    def check_for_updates(self) -> list[dict[str, str]]:
        result = (
            self.service.users()
            .messages()
            .list(userId="me", q=self._query, maxResults=20)
            .execute()
        )
        messages = result.get("messages", [])
        out: list[dict[str, str]] = []
        for m in messages:
            mid = m.get("id")
            if isinstance(mid, str) and mid not in self.processed_ids:
                out.append({"id": mid})
        return out

    def create_action_file(self, item: object) -> Path:
        if not isinstance(item, dict) or "id" not in item:
            raise TypeError("Expected dict with id from check_for_updates")
        message_id = str(item["id"])
        msg = self.service.users().messages().get(userId="me", id=message_id, format="full").execute()

        payload = msg.get("payload", {})
        headers = _collect_header_map(payload) if isinstance(payload, dict) else {}

        received = datetime.now(timezone.utc).isoformat()
        snippet = str(msg.get("snippet", ""))
        subject = headers.get("Subject", "No subject")
        from_addr = headers.get("From", "Unknown")

        content = f"""---
type: email
from: {json.dumps(from_addr)}
subject: {json.dumps(subject)}
received: {received}
priority: high
status: pending
gmail_message_id: {message_id}
---

## Email content

{snippet}

## Suggested actions

- [ ] Reply to sender
- [ ] Forward to relevant party
- [ ] Archive after processing
"""
        # Prefix with local timestamp so newest emails are obvious in file explorer.
        local_timestamp = datetime.now().astimezone().strftime("%Y-%m-%d_%H-%M-%S")
        filepath = self.needs_action / f"EMAIL_{local_timestamp}_{message_id}.md"
        filepath.write_text(content, encoding="utf-8")
        self._write_latest_email_pointer(filepath)
        self.processed_ids.add(message_id)
        self._save_processed_ids()
        logger.info("Wrote %s", filepath.name)
        return filepath


def main() -> None:
    parser = argparse.ArgumentParser(description="Gmail → Needs_Action watcher")
    parser.add_argument(
        "--vault",
        type=Path,
        default=None,
        help="Path to AI_Employee_Vault",
    )
    parser.add_argument(
        "--credentials",
        type=Path,
        default=None,
        help="Path to Google OAuth credentials.json",
    )
    parser.add_argument(
        "--token",
        type=Path,
        default=None,
        help="Path to token.json (default: next to credentials file)",
    )
    parser.add_argument(
        "--query",
        default="",
        help="Gmail search query (default: env GMAIL_QUERY or 'is:unread is:important')",
    )
    parser.add_argument(
        "--poll-sec",
        type=int,
        default=120,
        help="Polling interval in seconds (min 30)",
    )
    args = parser.parse_args()
    import os

    vault = args.vault
    if vault is None:
        env = os.environ.get("AI_EMPLOYEE_VAULT")
        vault = Path(env) if env else Path(__file__).resolve().parent.parent / "AI_Employee_Vault"
    vault = vault.resolve()

    credentials_path = args.credentials
    if credentials_path is None:
        env_creds = os.environ.get("GOOGLE_CREDENTIALS_PATH", "").strip()
        if env_creds:
            credentials_path = Path(env_creds)
    if credentials_path is None:
        logger.error("Pass --credentials or set GOOGLE_CREDENTIALS_PATH")
        sys.exit(1)

    token_path = args.token
    if token_path is None:
        env_token = os.environ.get("GOOGLE_TOKEN_PATH", "").strip()
        if env_token:
            token_path = Path(env_token)

    query = args.query.strip() or os.environ.get("GMAIL_QUERY", "is:unread is:important")
    poll_interval = int(os.environ.get("GMAIL_POLL_SEC", str(args.poll_sec)))

    try:
        watcher = GmailWatcher(
            str(vault),
            str(credentials_path),
            str(token_path) if token_path else None,
            query=query,
            poll_interval_sec=poll_interval,
        )
    except RuntimeError as exc:
        logger.error("%s", exc)
        sys.exit(1)

    watcher.run()


if __name__ == "__main__":
    main()
