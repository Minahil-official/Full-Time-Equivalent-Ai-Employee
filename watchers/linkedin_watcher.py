"""
Silver: publish approved LinkedIn posts from the vault via LinkedIn UGC API.

Reads markdown from AI_Employee_Vault/Social/LinkedIn_Approved/*.md
with frontmatter publish: true and status: approved, posts text, then moves
the file to Social/LinkedIn_Posted/.

Env:
  AI_EMPLOYEE_VAULT   — vault root
  LINKEDIN_ACCESS_TOKEN — OAuth token with w_member_social
  LINKEDIN_AUTHOR_URN   — urn:li:person:XXXX
  DRY_RUN=true          — log only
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

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] linkedin_watcher: %(message)s",
)
logger = logging.getLogger("linkedin_watcher")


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
    """Prefer content under '## Post body'; else strip obvious headings."""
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


def _post_ugc(*, token: str, author_urn: str, text: str, dry_run: bool) -> None:
    if dry_run:
        logger.info("[DRY_RUN] Would post %d chars as %s", len(text), author_urn)
        return

    payload = {
        "author": author_urn,
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {"text": text[:3000]},
                "shareMediaCategory": "NONE",
            }
        },
        "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"},
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        "https://api.linkedin.com/v2/ugcPosts",
        data=data,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "X-Restli-Protocol-Version": "2.0.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            logger.info("LinkedIn API %s: %s", resp.status, body[:500])
    except urllib.error.HTTPError as exc:
        err = exc.read().decode("utf-8", errors="replace")
        logger.error("LinkedIn API error %s: %s", exc.code, err)
        raise


def _vault_path(arg: Path | None) -> Path:
    if arg is not None:
        return arg.resolve()
    env = os.environ.get("AI_EMPLOYEE_VAULT")
    if env:
        return Path(env).expanduser().resolve()
    return Path(__file__).resolve().parent.parent / "AI_Employee_Vault"


def _process_file(
    path: Path,
    *,
    vault: Path,
    token: str,
    author: str,
    dry_run: bool,
    require_approval_file: bool,
    posted_dir: Path,
) -> bool:
    """Return True if file was handled (archived or skipped permanently)."""
    raw = path.read_text(encoding="utf-8")
    fm, body = _parse_frontmatter(raw)
    if fm.get("publish", "").lower() != "true":
        logger.warning("Skip %s (publish: true required)", path.name)
        return True
    if fm.get("status", "").lower() != "approved":
        logger.warning("Skip %s (status: approved required)", path.name)
        return True
    if require_approval_file:
        approval_slug = fm.get("approval_slug", "")
        if not _approval_file_exists(vault, approval_slug):
            logger.warning(
                "Skip %s (approval_slug required and matching file must exist in Approved/)",
                path.name,
            )
            return True
    text = _extract_post_body(body)
    if not text:
        logger.warning("Skip %s (empty post body)", path.name)
        return True
    _post_ugc(token=token, author_urn=author, text=text, dry_run=dry_run)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H%MZ")
    dest = posted_dir / f"{stamp}_{path.name}"
    path.replace(dest)
    logger.info("Archived to %s", dest.name)
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="LinkedIn approved-post publisher")
    parser.add_argument("--vault", type=Path, default=None)
    parser.add_argument("--interval", type=int, default=60, help="Poll seconds")
    args = parser.parse_args()

    vault = _vault_path(args.vault)
    approved = vault / "Social" / "LinkedIn_Approved"
    posted = vault / "Social" / "LinkedIn_Posted"
    approved.mkdir(parents=True, exist_ok=True)
    posted.mkdir(parents=True, exist_ok=True)

    token = os.environ.get("LINKEDIN_ACCESS_TOKEN", "").strip()
    author = os.environ.get("LINKEDIN_AUTHOR_URN", "").strip()
    dry_run = os.environ.get("DRY_RUN", "").lower() in ("1", "true", "yes")
    require_approval_file = os.environ.get("LINKEDIN_REQUIRE_APPROVAL_FILE", "true").lower() in (
        "1",
        "true",
        "yes",
    )

    if not dry_run and (not token or not author):
        logger.error("Set LINKEDIN_ACCESS_TOKEN and LINKEDIN_AUTHOR_URN, or DRY_RUN=true")
        sys.exit(1)

    logger.info(
        "Watching %s (interval=%ss, dry_run=%s, require_approval_file=%s)",
        approved,
        args.interval,
        dry_run,
        require_approval_file,
    )

    while True:
        for path in sorted(approved.glob("*.md")):
            if path.name.upper() == "README.MD":
                continue
            try:
                _process_file(
                    path,
                    vault=vault,
                    token=token,
                    author=author,
                    dry_run=dry_run,
                    require_approval_file=require_approval_file,
                    posted_dir=posted,
                )
            except Exception:  # noqa: BLE001
                logger.exception("Failed processing %s — will retry next cycle", path.name)
        time.sleep(max(10, args.interval))


if __name__ == "__main__":
    main()
