# Audit logs (machine-readable)

- **`audit.jsonl`** — append-only JSON lines written by `watchers/audit_logger.py` and Gold watchers (no secrets; values truncated).
- This folder may contain `.jsonl` files that are **gitignored** — keep README tracked for team clarity.

Do not commit API keys or raw email bodies into this folder.
