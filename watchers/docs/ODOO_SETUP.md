# Odoo setup (Gold)

## 1. Start Odoo (Docker)

From the repo root:

```powershell
docker compose -f gold/docker-compose.odoo.yml up -d
```

Open **http://localhost:8069**, create a database, and install **Accounting** (and optional CRM).

## 2. API user

Create a dedicated internal user with a strong password or API key (Odoo 17+ supports API keys on the user form). Use that login in watchers / MCP — not your admin session on every device.

## 3. Watcher env

| Variable | Example |
|----------|---------|
| `AI_EMPLOYEE_VAULT` | Path to vault |
| `ODOO_URL` | `http://localhost:8069` |
| `ODOO_DB` | your database name |
| `ODOO_USER` | api.user@example.com |
| `ODOO_PASSWORD` | app password / API key |
| `ODOO_POLL_SEC` | `300` |

```powershell
cd watchers
.\.venv\Scripts\activate
python odoo_watcher.py --once
```

## 4. Output

New **posted customer invoices** produce notes under `Needs_Action/Business/ODOO_*.md`.

## 5. MCP

See `mcp-servers/odoo-mcp/README.md` for Claude Code tools (`odoo_ping`, `odoo_search_read`).
