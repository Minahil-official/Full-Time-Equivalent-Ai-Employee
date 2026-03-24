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

## Environment

| Variable | Used by |
|----------|---------|
| `AI_EMPLOYEE_VAULT` | All watchers (path to vault) |
| `WHATSAPP_USER_DATA_DIR` | WhatsApp — persistent Chromium profile dir |
| `WHATSAPP_HEADLESS` | `true` / `false` (default false) |
| `WHATSAPP_CHROMIUM_EXECUTABLE` | Optional explicit Chromium executable path |
| `WHATSAPP_KEYWORDS` | Comma list, default `urgent,asap,invoice,payment,help` |
| `WHATSAPP_POLL_SEC` | Seconds between scans inside open browser |
| `GOOGLE_CREDENTIALS_PATH`, `GOOGLE_TOKEN_PATH` | Gmail OAuth credentials and token file paths |
| `GMAIL_QUERY`, `GMAIL_POLL_SEC` | Gmail search query and poll interval |
| `LINKEDIN_ACCESS_TOKEN`, `LINKEDIN_AUTHOR_URN` | LinkedIn UGC API |
| `LINKEDIN_REQUIRE_APPROVAL_FILE` | LinkedIn requires `approval_slug` + matching `Approved/` file (default true) |
| `DRY_RUN` | LinkedIn: log only, no POST |
| `AI_WATCHER_CHILDREN` | Watchdog: JSON array of command strings |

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

## Silver deliverable (hackathon)

- **≥2 watchers** running (e.g. filesystem + Gmail + WhatsApp).
- **LinkedIn:** approved markdown → `linkedin_watcher.py` → posted + archived.
- Pair with **email MCP** + **HITL** folders in the vault (see repo `README.md`).

Respect WhatsApp and LinkedIn **terms of service**; use test accounts while learning.
