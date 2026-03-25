# AI Employee watchers (Bronze + Silver)

Python **sentinels** that fill `AI_Employee_Vault/Needs_Action/` and (Silver) publish approved LinkedIn posts.

## Scripts

| Script | Tier | Purpose |
|--------|------|---------|
| `base_watcher.py` | Bronze | Base class for polling watchers |
| `filesystem_watcher.py` | Bronze | Watches vault `Inbox/` → copies + `.handoff.md` in `Needs_Action/` |
| `gmail_watcher.py` | Bronze/Silver | Gmail API → `Needs_Action/` (see `docs/GMAIL_SETUP.md`) |
| `whatsapp_watcher.py` | Silver | Playwright + WhatsApp Web → `Needs_Action/` (keywords + unread heuristics) |
| `linkedin_watcher.py` | Silver | Polls `Social/LinkedIn_Approved/` → LinkedIn API → `LinkedIn_Posted/` |
| `odoo_watcher.py` | Gold | Odoo XML-RPC → new posted invoices → `Needs_Action/Business/` |
| `meta_social_watcher.py` | Gold | `Social/Meta_Approved/` → Facebook / Instagram Graph API → `Meta_Posted/` |
| `x_watcher.py` | Gold | `Social/X_Approved/` → X API v2 → `X_Posted/` |
| `audit_logger.py` | Gold | Library: append `Logs/audit.jsonl` |
| `error_recovery.py` | Gold | `retry_call()` helper for transient errors |
| `watchdog_process.py` | Bronze+ | Restarts child processes (`AI_WATCHER_CHILDREN` JSON env) |
| `watchdog.py` | — | Shim that runs `watchdog_process` |

## Setup

```powershell
cd watchers
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

**Silver extras:**

```powershell
pip install -r requirements-silver.txt
playwright install chromium
```

**Gold:** no extra pip packages for Odoo (stdlib `xmlrpc`). Optional: `pip install -r requirements-gold.txt` (marker file).

## Environment

| Variable | Used by |
|----------|---------|
| `AI_EMPLOYEE_VAULT` | All watchers (path to vault) |
| `WHATSAPP_USER_DATA_DIR` | WhatsApp — persistent Chromium profile dir |
| `WHATSAPP_HEADLESS` | `true` / `false` (default false) |
| `WHATSAPP_CHROMIUM_EXECUTABLE` | Optional explicit Chromium executable path |
| `WHATSAPP_KEYWORDS` | Comma list, default `urgent,asap,invoice,payment,help` |
| `WHATSAPP_POLL_SEC` | Seconds between scans (default **30**; raise for production) |
| `WHATSAPP_DEBUG` | `true` — log per-selector match counts + first row samples |
| `WHATSAPP_RELAX_MATCH` | `true` — allow keyword match in **title** as well as preview |
| `WHATSAPP_INCLUDE_ALL_UNREAD` | `true` — emit a note for **every** unread row (ignores keywords; good for testing detection) |
| `GOOGLE_CREDENTIALS_PATH`, `GOOGLE_TOKEN_PATH` | Gmail OAuth credentials and token file paths |
| `GMAIL_QUERY`, `GMAIL_POLL_SEC` | Gmail search query and poll interval |
| `LINKEDIN_ACCESS_TOKEN`, `LINKEDIN_AUTHOR_URN` | LinkedIn UGC API |
| `LINKEDIN_REQUIRE_APPROVAL_FILE` | LinkedIn requires `approval_slug` + matching `Approved/` file (default true) |
| `DRY_RUN` | LinkedIn: log only, no POST |
| `AI_WATCHER_CHILDREN` | Watchdog: JSON array of command strings |
| `ODOO_URL`, `ODOO_DB`, `ODOO_USER`, `ODOO_PASSWORD`, `ODOO_POLL_SEC` | Odoo watcher |
| `META_PAGE_ACCESS_TOKEN`, `META_PAGE_ID`, `META_IG_USER_ID`, `META_REQUIRE_APPROVAL_FILE` | Meta watcher |
| `X_BEARER_TOKEN`, `X_REQUIRE_APPROVAL_FILE` | X watcher (token = user OAuth2 access with tweet write) |

## Run examples

```powershell
$env:AI_EMPLOYEE_VAULT = "C:\path\to\AI_Employee_Vault"
python filesystem_watcher.py
```

```powershell
$env:GOOGLE_CREDENTIALS_PATH = "C:\secrets\credentials.json"
$env:GMAIL_QUERY = "is:unread newer_than:2d"
python gmail_watcher.py
```

```powershell
$env:WHATSAPP_USER_DATA_DIR = "C:\secrets\whatsapp-chrome-profile"
python whatsapp_watcher.py
```

```powershell
$env:LINKEDIN_ACCESS_TOKEN = "..."
$env:LINKEDIN_AUTHOR_URN = "urn:li:person:XXXX"
$env:LINKEDIN_REQUIRE_APPROVAL_FILE = "true"
$env:DRY_RUN = "true"
python linkedin_watcher.py
```

```powershell
python watchdog_process.py
```

```powershell
$env:ODOO_URL = "http://localhost:8069"
python odoo_watcher.py --once
```

```powershell
$env:DRY_RUN = "true"
python meta_social_watcher.py
```

```powershell
$env:DRY_RUN = "true"
python x_watcher.py
```

## Silver deliverable (hackathon)

- **≥2 watchers** running (e.g. filesystem + Gmail + WhatsApp).
- **LinkedIn:** approved markdown → `linkedin_watcher.py` → posted + archived.
- Pair with **email MCP** + **HITL** folders in the vault (see repo `README.md`).

Respect WhatsApp and LinkedIn **terms of service**; use test accounts while learning.

## Gold deliverable

- **Odoo:** `gold/docker-compose.odoo.yml` + `docs/ODOO_SETUP.md`; watcher → `Needs_Action/Business/`.
- **Meta + X:** queue → approved → watcher; see `docs/FACEBOOK_INSTAGRAM_SETUP.md`, `docs/X_SETUP.md`.
- **Audit:** `Logs/audit.jsonl` + weekly scripts in `scripts/run_gold_*.ps1`.
- **MCP:** `mcp-servers/odoo-mcp` + `AI_Employee_Vault/.claude/mcp.json.multiserver.example`.

Details: repo `README.md`, `docs/GOLD_ARCHITECTURE.md`.
