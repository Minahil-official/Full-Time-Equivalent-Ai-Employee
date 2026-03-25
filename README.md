# Personal AI Employee — Hackathon 0 (Bronze + Silver + Gold)

Local-first **AI Employee** layout: Obsidian vault, Python watchers, Claude Code **Agent Skills**, **multiple MCP servers** (email + Odoo), HITL folders, social queues (LinkedIn, Meta, X), Odoo accounting hook, weekly audit + CEO briefing scripts, Ralph loop helpers, and structured audit logging.

## Tiers in this repo

| Tier | What you get here |
|------|-------------------|
| **Bronze** | `AI_Employee_Vault/` (`Dashboard`, `Company_Handbook`, `Inbox`, `Needs_Action`, `Done`, `Templates`, `Plans`), filesystem + Gmail watchers, `.claude/skills/` |
| **Silver** | WhatsApp + LinkedIn watchers, `Pending_Approval` / `Approved` / `Rejected`, `Social/LinkedIn_*`, email MCP (`mcp-servers/email-mcp`), plan-loop scripts, Task Scheduler / cron samples |
| **Gold** | Cross-domain `Needs_Action/Personal` & `Business`, Odoo Docker + `odoo_watcher`, Meta + X watchers, `Audits/` + `Briefings/`, `Logs/audit.jsonl`, odoo MCP, 8× `ai-employee-gold-*` skills, `docs/GOLD_ARCHITECTURE.md` |

**Platinum** is out of scope until you explicitly ask to add it.

## Quick start (vault + Claude Code)

1. Open **`AI_Employee_Vault`** as your Obsidian vault.
2. Run Claude Code with **project root = `AI_Employee_Vault`** so `.claude/skills/` loads.
3. For **email + Odoo MCP**, merge **`AI_Employee_Vault/.claude/mcp.json.multiserver.example`** into your real MCP config (see `docs/MULTI_MCP.md`, `mcp-servers/README.md`).

## Watchers

```powershell
cd watchers
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
pip install -r requirements-silver.txt
playwright install chromium
$env:AI_EMPLOYEE_VAULT = "..\AI_Employee_Vault"
python filesystem_watcher.py
```

Details: **`watchers/README.md`**, Gmail **`watchers/docs/GMAIL_SETUP.md`**, Odoo **`watchers/docs/ODOO_SETUP.md`**, Meta **`watchers/docs/FACEBOOK_INSTAGRAM_SETUP.md`**, X **`watchers/docs/X_SETUP.md`**.

## Gold pieces

| Path | Purpose |
|------|---------|
| `gold/docker-compose.odoo.yml` | Local Odoo 17 + Postgres |
| `watchers/odoo_watcher.py` | New posted customer invoices → `Needs_Action/Business/` |
| `watchers/meta_social_watcher.py` | Approved Meta posts → Graph API |
| `watchers/x_watcher.py` | Approved X posts → API v2 |
| `watchers/audit_logger.py` | JSONL audit stream |
| `mcp-servers/odoo-mcp/` | Odoo XML-RPC MCP |
| `scripts/run_gold_weekly_audit.ps1` / `.sh` | Weekly audit stub + prompt |
| `scripts/run_gold_ceo_briefing.ps1` / `.sh` | Monday briefing stub |
| `scripts/run_gold_ralph_loop.ps1` / `.sh` | Ralph iteration prompts |
| `scheduling/windows/register-gold-tasks.ps1` | Task Scheduler: audit + Monday briefing |
| `scheduling/linux/crontab-gold.example` | cron samples |
| `docs/GOLD_ARCHITECTURE.md`, `docs/MULTI_MCP.md`, `docs/AUDIT_LOGGING.md`, `docs/ERROR_RECOVERY.md`, `docs/RALPH_WIGGUM_SETUP.md` | Architecture and ops |

## Silver pieces (unchanged)

| Path | Purpose |
|------|---------|
| `mcp-servers/email-mcp/` | SMTP email MCP + HITL approval file check |
| `scripts/run_silver_plan_pass.ps1` / `.sh` | Plan-loop prompt helper |
| `scheduling/` | Windows Task Scheduler + Linux crontab examples |
| `AI_Employee_Vault/.claude/skills/ai-employee-hitl` | HITL playbook |
| `AI_Employee_Vault/.claude/skills/ai-employee-silver-plan-loop` | `Plans/PLAN_*.md` loop |
| `AI_Employee_Vault/.claude/skills/ai-employee-linkedin-queue` | LinkedIn draft → approve → post |

## Docs

- Hackathon source: `Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md`
- Gold architecture: `docs/GOLD_ARCHITECTURE.md`
