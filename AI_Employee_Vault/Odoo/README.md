---
type: integration
last_updated: 2026-03-25
---

# Odoo (Gold)

**Odoo Community** is the system of record for accounting (and optional CRM) in this tier.

## Vault role

- Watchers surface **new customer invoices** and similar events into `Needs_Action/Business/`.
- Humans reconcile in Odoo; the agent summarizes in vault notes and weekly audits.

## Local server

See repo **`gold/docker-compose.odoo.yml`** and **`watchers/docs/ODOO_SETUP.md`**.

## MCP

Optional **`mcp-servers/odoo-mcp`** exposes read/search tools to Claude Code (configure in `.claude/mcp.json`).
