# MCP servers (Bronze / Silver / Gold)

| Folder | Tier | Description |
|--------|------|-------------|
| `email-mcp/` | Silver | SMTP send + vault `Approved/` gate |
| `odoo-mcp/` | Gold | Odoo XML-RPC `odoo_ping`, `odoo_search_read` |

## Multi-server config

Use **`AI_Employee_Vault/.claude/mcp.json.multiserver.example`** as a template (see `docs/MULTI_MCP.md`).

Each server runs as its own process; configure env vars per server in MCP JSON.
