"""
Gold: publish approved Meta (Facebook Page / Instagram) posts from the vault.

Reads Social/Meta_Approved/*.md with frontmatter publish/status/network.
Moves processed files to Social/Meta_Posted/.

Env:
  AI_EMPLOYEE_VAULT
  META_PAGE_ACCESS_TOKEN — Page access token with pages_manage_posts etc.
  META_PAGE_ID           — Facebook Page ID
  META_IG_USER_ID        — Instagram Business account id (for instagram network)
  META_REQUIRE_APPROVAL_FILE — true/false (default true)
  DRY_RUN                — log only, still archives file after simulated success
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
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from audit_logger import log_audit

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] meta_social_watcher: %(message)s",
)
logger = logging.getLogger("meta_social_watcher")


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


def _post_facebook_feed(*, page_id: str, token: str, message: str, dry_run: bool) -> None:
    if dry_run:
        logger.info("[DRY_RUN] Would post %d chars to Facebook page %s", len(message), page_id)
        return
    data = urllib.parse.urlencode(
        {"message": message[:63206], "access_token": token},
    ).encode("utf-8")
    url = f"https://graph.facebook.com/v19.0/{page_id}/feed"
    req = urllib.request.Request(url, data=data, method="POST")
    with urllib.request.urlopen(req, timeout=60) as resp:
        body = resp.read().decode("utf-8", errors="replace")
        logger.info("Facebook API %s: %s", resp.status, body[:500])


def _post_instagram_media(*, ig_user_id: str, token: str, caption: str, image_url: str, dry_run: bool) -> None:
    if not image_url.strip():
        raise ValueError("Instagram posts require image_url in frontmatter (public URL)")
    if dry_run:
        logger.info("[DRY_RUN] Would create IG media for user %s", ig_user_id)
        return
    step1 = urllib.parse.urlencode(
        {
            "image_url": image_url[:2048],
            "caption": caption[:2200],
            "access_token": token,
        },
    ).encode("utf-8")
    url1 = f"https://graph.facebook.com/v19.0/{ig_user_id}/media"
    req1 = urllib.request.Request(url1, data=step1, method="POST")
    with urllib.request.urlopen(req1, timeout=90) as r1:
        raw = r1.read().decode("utf-8", errors="replace")
    payload = json.loads(raw)
    creation_id = payload.get("id")
    if not creation_id:
        raise RuntimeError(f"Instagram media container failed: {raw[:500]}")
    step2 = urllib.parse.urlencode(
        {"creation_id": creation_id, "access_token": token},
    ).encode("utf-8")
    url2 = f"https://graph.facebook.com/v19.0/{ig_user_id}/media_publish"
    req2 = urllib.request.Request(url2, data=step2, method="POST")
    with urllib.request.urlopen(req2, timeout=90) as r2:
        body = r2.read().decode("utf-8", errors="replace")
        logger.info("Instagram publish %s: %s", r2.status, body[:500])


def _process_file(
    path: Path,
    *,
    vault: Path,
    page_id: str,
    ig_user_id: str,
    token: str,
    dry_run: bool,
    require_approval_file: bool,
    posted_dir: Path,
) -> None:
    raw = path.read_text(encoding="utf-8")
    fm, body = _parse_frontmatter(raw)
    if fm.get("publish", "").lower() != "true":
        logger.warning("Skip %s (publish: true required)", path.name)
        return
    if fm.get("status", "").lower() != "approved":
        logger.warning("Skip %s (status: approved required)", path.name)
        return
    if require_approval_file:
        approval_slug = fm.get("approval_slug", "")
        if not _approval_file_exists(vault, approval_slug):
            logger.warning("Skip %s (missing Approved/ stub for approval_slug)", path.name)
            return
    network = fm.get("network", "").lower()
    text = _extract_post_body(body)
    if not text:
        logger.warning("Skip %s (empty post body)", path.name)
        return

    if network == "facebook":
        _post_facebook_feed(page_id=page_id, token=token, message=text, dry_run=dry_run)
    elif network == "instagram":
        image_url = fm.get("image_url", "")
        _post_instagram_media(
            ig_user_id=ig_user_id,
            token=token,
            caption=text,
            image_url=image_url,
            dry_run=dry_run,
        )
    else:
        logger.warning("Skip %s (network must be facebook or instagram)", path.name)
        return

    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H%MZ")
    dest = posted_dir / f"{stamp}_{path.name}"
    path.replace(dest)
    logger.info("Archived to %s", dest.name)
    log_audit(vault, "meta_post_archived", {"file": dest.name, "network": network})


def main() -> None:
    parser = argparse.ArgumentParser(description="Meta approved-post publisher")
    parser.add_argument("--vault", type=Path, default=None)
    parser.add_argument("--interval", type=int, default=120)
    args = parser.parse_args()

    vault = _vault_path(args.vault)
    approved = vault / "Social" / "Meta_Approved"
    posted = vault / "Social" / "Meta_Posted"
    approved.mkdir(parents=True, exist_ok=True)
    posted.mkdir(parents=True, exist_ok=True)

    token = os.environ.get("META_PAGE_ACCESS_TOKEN", "").strip()
    page_id = os.environ.get("META_PAGE_ID", "").strip()
    ig_user_id = os.environ.get("META_IG_USER_ID", "").strip()
    dry_run = os.environ.get("DRY_RUN", "").lower() in ("1", "true", "yes")
    require_approval_file = os.environ.get("META_REQUIRE_APPROVAL_FILE", "true").lower() in (
        "1",
        "true",
        "yes",
    )

    if not dry_run and (not token or not page_id):
        logger.error("Set META_PAGE_ACCESS_TOKEN and META_PAGE_ID, or DRY_RUN=true")
        sys.exit(1)
    if not dry_run and not ig_user_id:
        logger.warning("META_IG_USER_ID empty — Instagram posts will fail until set")

    logger.info(
        "Watching %s (interval=%ss, dry_run=%s)",
        approved,
        args.interval,
        dry_run,
    )

    while True:
        for path in sorted(approved.glob("*.md")):
            if path.name.upper() == "README.MD":
                continue
            try:
                _process_file(
                    path,
                    vault=vault,
                    page_id=page_id,
                    ig_user_id=ig_user_id,
                    token=token,
                    dry_run=dry_run,
                    require_approval_file=require_approval_file,
                    posted_dir=posted,
                )
            except (urllib.error.HTTPError, urllib.error.URLError, ValueError, OSError) as exc:
                logger.error("Failed %s: %s", path.name, exc)
                log_audit(vault, "meta_post_error", {"file": path.name, "detail": str(exc)[:200]})
            except Exception:
                logger.exception("Failed processing %s", path.name)
        time.sleep(max(15, args.interval))


if __name__ == "__main__":
    main()
