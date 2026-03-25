"""
Gold: post approved X (Twitter) posts from Social/X_Approved/*.md.

Uses X API v2 POST /2/tweets with OAuth 2.0 bearer **user** token that has write scope,
or falls back to DRY_RUN.

Env:
  AI_EMPLOYEE_VAULT
  X_BEARER_TOKEN — user access token with tweet.write (not app-only bearer)
  X_REQUIRE_APPROVAL_FILE — default true
  DRY_RUN — default recommended true until token is configured
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from audit_logger import log_audit

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] x_watcher: %(message)s",
)
logger = logging.getLogger("x_watcher")


def _parse_frontmatter(raw: str) -> tuple[dict[str, str], str]:
    raw = raw.lstrip("\ufeff")
    if not raw.startswith("---"):
        return {}, raw
    parts = raw.split("---", 2)
    if len(parts) < 3:
        return {}, raw
    fm: dict[str, str] = {}
    for line in parts[1].strip().splitlines():
        if ":" in line:
            key, val = line.split(":", 1)
            fm[key.strip()] = val.strip()
    return fm, parts[2].strip()


def _extract_post_body(markdown_body: str) -> str:
    m = re.search(r"^##\s+Post body\s*\n(.*)$", markdown_body, re.DOTALL | re.IGNORECASE)
    text = m.group(1).strip() if m else markdown_body
    lines = [ln for ln in text.splitlines() if not ln.strip().startswith("#")]
    return "\n".join(lines).strip()


def _approval_file_exists(vault: Path, approval_slug: str) -> bool:
    slug = approval_slug.strip()
    if not slug:
        return False
    if slug != pathlib.Path(slug).name or ".." in slug:
        return False
    approved_dir = vault / "Approved"
    with_prefix = approved_dir / f"APPROVAL_{slug}.md"
    plain = approved_dir / (slug if slug.endswith(".md") else f"{slug}.md")
    return with_prefix.exists() or plain.exists()


def _vault_path(arg: Path | None) -> Path:
    if arg is not None:
        return arg.resolve()
    env = os.environ.get("AI_EMPLOYEE_VAULT")
    if env:
        return Path(env).expanduser().resolve()
    return Path(__file__).resolve().parent.parent / "AI_Employee_Vault"


def _post_tweet(*, token: str, text: str, dry_run: bool) -> None:
    if dry_run:
        logger.info("[DRY_RUN] Would post tweet (%d chars)", len(text))
        return
    payload = json.dumps({"text": text[:280]}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.twitter.com/2/tweets",
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            logger.info("X API %s: %s", resp.status, body[:500])
    except urllib.error.HTTPError as exc:
        err = exc.read().decode("utf-8", errors="replace")
        logger.error("X API error %s: %s", exc.code, err[:800])
        raise


def main() -> None:
    parser = argparse.ArgumentParser(description="X approved-post publisher")
    parser.add_argument("--vault", type=Path, default=None)
    parser.add_argument("--interval", type=int, default=120)
    args = parser.parse_args()

    vault = _vault_path(args.vault)
    approved = vault / "Social" / "X_Approved"
    posted = vault / "Social" / "X_Posted"
    approved.mkdir(parents=True, exist_ok=True)
    posted.mkdir(parents=True, exist_ok=True)

    token = os.environ.get("X_BEARER_TOKEN", "").strip()
    dry_run = os.environ.get("DRY_RUN", "true").lower() in ("1", "true", "yes")
    require_approval_file = os.environ.get("X_REQUIRE_APPROVAL_FILE", "true").lower() in (
        "1",
        "true",
        "yes",
    )

    if not dry_run and not token:
        logger.error("Set X_BEARER_TOKEN (user OAuth2 access token) or keep DRY_RUN=true")
        sys.exit(1)

    logger.info("Watching %s (dry_run=%s)", approved, dry_run)

    while True:
        for path in sorted(approved.glob("*.md")):
            if path.name.upper() == "README.MD":
                continue
            raw = path.read_text(encoding="utf-8")
            fm, body = _parse_frontmatter(raw)
            if fm.get("publish", "").lower() != "true":
                continue
            if fm.get("status", "").lower() != "approved":
                continue
            if require_approval_file and not _approval_file_exists(vault, fm.get("approval_slug", "")):
                logger.warning("Skip %s (approval file missing)", path.name)
                continue
            text = _extract_post_body(body)
            if not text:
                continue
            try:
                _post_tweet(token=token, text=text, dry_run=dry_run)
                stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H%MZ")
                dest = posted / f"{stamp}_{path.name}"
                path.replace(dest)
                logger.info("Archived to %s", dest.name)
                log_audit(vault, "x_post_archived", {"file": dest.name})
            except (urllib.error.HTTPError, urllib.error.URLError, OSError) as exc:
                logger.error("Failed %s: %s", path.name, exc)
                log_audit(vault, "x_post_error", {"file": path.name, "detail": str(exc)[:200]})

        time.sleep(max(15, args.interval))


if __name__ == "__main__":
    main()
