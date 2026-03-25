"""
Gold: poll Odoo (XML-RPC) for new customer invoices → Needs_Action/Business/.

Env:
  AI_EMPLOYEE_VAULT — vault root
  ODOO_URL            — e.g. http://localhost:8069
  ODOO_DB             — database name
  ODOO_USER           — login email
  ODOO_PASSWORD       — password or API key
  ODOO_POLL_SEC       — default 300
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import re
import sys
import time
import xmlrpc.client
from datetime import datetime, timezone
from pathlib import Path
from typing import cast

from audit_logger import log_audit
from error_recovery import retry_call

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] odoo_watcher: %(message)s",
)
logger = logging.getLogger("odoo_watcher")


def _vault_path(arg: Path | None) -> Path:
    if arg is not None:
        return arg.resolve()
    env = os.environ.get("AI_EMPLOYEE_VAULT")
    if env:
        return Path(env).expanduser().resolve()
    return Path(__file__).resolve().parent.parent / "AI_Employee_Vault"


def _state_path(vault: Path) -> Path:
    return vault / ".watcher_state" / "odoo_last_invoice_id.json"


def _load_last_id(path: Path) -> int:
    if not path.exists():
        return 0
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return int(data.get("last_invoice_id", 0))
    except (OSError, ValueError, json.JSONDecodeError, TypeError):
        return 0


def _save_last_id(path: Path, last_id: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"last_invoice_id": last_id}), encoding="utf-8")


def _slugify(name: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", name.strip())[:80]
    return cleaned or "invoice"


def main() -> None:
    parser = argparse.ArgumentParser(description="Odoo customer invoice → vault notes")
    parser.add_argument("--vault", type=Path, default=None)
    parser.add_argument("--once", action="store_true", help="Single poll then exit")
    args = parser.parse_args()

    vault = _vault_path(args.vault)
    needs_business = vault / "Needs_Action" / "Business"
    needs_business.mkdir(parents=True, exist_ok=True)

    base_url = os.environ.get("ODOO_URL", "").rstrip("/")
    db = os.environ.get("ODOO_DB", "").strip()
    user = os.environ.get("ODOO_USER", "").strip()
    password = os.environ.get("ODOO_PASSWORD", "")
    poll_sec = int(os.environ.get("ODOO_POLL_SEC", "300"))

    if not base_url or not db or not user:
        logger.error("Set ODOO_URL, ODOO_DB, ODOO_USER, ODOO_PASSWORD")
        sys.exit(1)

    common = xmlrpc.client.ServerProxy(f"{base_url}/xmlrpc/2/common", allow_none=True)
    models = xmlrpc.client.ServerProxy(f"{base_url}/xmlrpc/2/object", allow_none=True)

    def authenticate() -> int:
        uid = common.authenticate(db, user, password, {})
        if not isinstance(uid, int):
            raise RuntimeError("Odoo authentication failed (check URL, DB, user, password)")
        return uid

    state_file = _state_path(vault)
    last_id = _load_last_id(state_file)

    logger.info("Polling Odoo invoices (last_id=%s, interval=%ss)", last_id, poll_sec)

    while True:
        try:
            uid = retry_call(authenticate, retries=3, delay_sec=3.0, label="odoo_authenticate")

            domain: list[tuple[str, str, int | str]] = [
                ("move_type", "=", "out_invoice"),
                ("state", "=", "posted"),
                ("id", ">", last_id),
            ]

            def search_read() -> object:
                return models.execute_kw(
                    db,
                    uid,
                    password,
                    "account.move",
                    "search_read",
                    [domain],
                    {
                        "fields": ["id", "name", "partner_id", "amount_total", "invoice_date"],
                        "order": "id asc",
                        "limit": 50,
                    },
                )

            raw_rows = retry_call(search_read, retries=3, delay_sec=3.0, label="odoo_search_read")
            rows: list[dict[str, object]] = []
            if isinstance(raw_rows, list):
                for item in raw_rows:
                    if isinstance(item, dict):
                        rows.append(cast(dict[str, object], item))
            else:
                logger.error("Unexpected Odoo response (not a list)")
            max_seen = last_id
            for row in rows:
                inv_id = int(row["id"])  # type: ignore[arg-type]
                max_seen = max(max_seen, inv_id)
                name = str(row.get("name") or inv_id)
                partner = row.get("partner_id")
                partner_name = ""
                if isinstance(partner, (list, tuple)) and len(partner) > 1:
                    partner_name = str(partner[1])
                amount = row.get("amount_total", "")
                inv_date = row.get("invoice_date", "")
                stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H%MZ")
                slug = _slugify(name)
                out = needs_business / f"ODOO_{stamp}_{slug}_{inv_id}.md"
                if out.exists():
                    continue
                body = f"""---
type: odoo_invoice
source: odoo_watcher
invoice_id: {inv_id}
invoice_name: {name}
domain: business
---

# Odoo customer invoice

- **ID:** {inv_id}
- **Number:** {name}
- **Partner:** {partner_name or "—"}
- **Amount:** {amount}
- **Invoice date:** {inv_date}

## Next steps

- Reconcile in Odoo; link any related `Plans/Business/` file here.
"""
                out.write_text(body, encoding="utf-8")
                logger.info("Wrote %s", out.name)
                log_audit(
                    vault,
                    "odoo_invoice_note",
                    {"invoice_id": inv_id, "file": out.name},
                )

            if max_seen > last_id:
                last_id = max_seen
                _save_last_id(state_file, last_id)
        except Exception:
            logger.exception("Odoo poll failed")
            log_audit(vault, "odoo_poll_error", {"message": "see_logs"})

        if args.once:
            break
        time.sleep(max(30, poll_sec))


if __name__ == "__main__":
    main()
