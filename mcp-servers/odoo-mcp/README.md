# Odoo MCP (Gold)

Claude Code MCP server for **read-only** Odoo XML-RPC (`odoo_ping`, `odoo_search_read`).

## Setup

```bash
cd mcp-servers/odoo-mcp
npm install
```

## Environment

| Variable | Description |
|----------|-------------|
| `ODOO_URL` | Base URL, e.g. `http://localhost:8069` |
| `ODOO_DB` | Database name |
| `ODOO_USER` | Login |
| `ODOO_PASSWORD` | Password or API key |

## Claude Code

Merge the `ai-employee-odoo` block from `AI_Employee_Vault/.claude/mcp.json.multiserver.example` into your real MCP config (see `docs/MULTI_MCP.md`).

## Safety

- Prefer a **dedicated** Odoo user with least privilege.
- Do not paste secrets into the vault; use env vars only.
