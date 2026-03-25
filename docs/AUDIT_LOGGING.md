# Audit logging (Gold)

## JSONL stream

`watchers/audit_logger.py` exposes `log_audit(vault_root, event, details)`:

- Writes to **`AI_Employee_Vault/Logs/audit.jsonl`** (append-only).
- Values are **sanitized** (long strings truncated; nested structures capped).
- **No secrets** should be passed in `details`.

## Events (examples)

| Event | Source |
|-------|--------|
| `odoo_invoice_note` | `odoo_watcher.py` |
| `odoo_poll_error` | `odoo_watcher.py` |
| `meta_post_archived` / `meta_post_error` | `meta_social_watcher.py` |
| `x_post_archived` / `x_post_error` | `x_watcher.py` |
| `ralph_iteration` | Claude / manual (documented in skill) |

## Retention

Rotate or archive `audit.jsonl` periodically on your machine. Paths under `Logs/*.jsonl` are gitignored.

## PII

Do not log full email bodies, DMs, or card data. Prefer IDs and file names.
