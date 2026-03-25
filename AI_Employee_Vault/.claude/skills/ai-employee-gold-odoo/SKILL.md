---
name: ai-employee-gold-odoo
description: Use Odoo as the business accounting source of truth with vault summaries and the odoo-mcp tools. Use when the user asks about invoices, AR, or syncing Odoo with the AI Employee vault.
---

# Gold — Odoo workflow

## Human truth

- **Odoo** holds authoritative accounting data.
- Vault files (`Needs_Action/Business/ODOO_*.md`) are **tasks and context**, not a ledger.

## Automation

- `odoo_watcher.py` creates notes for new posted customer invoices.
- Docker: `gold/docker-compose.odoo.yml` (see `watchers/docs/ODOO_SETUP.md`).

## MCP

When `ai-employee-odoo` is enabled:

- `odoo_ping` — verify auth.
- `odoo_search_read` — read models with a JSON domain (keep limits small).

Never paste credentials into notes; use env vars only.
