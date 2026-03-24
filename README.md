# Personal AI Employee — Hackathon 0 (Bronze + Silver)

Local-first **AI Employee** layout: Obsidian vault, Python watchers, Claude Code **Agent Skills**, optional **email MCP**, HITL folders, LinkedIn queue, and scheduling examples.

## Tiers in this repo

| Tier | What you get here |
|------|-------------------|
| **Bronze** | `AI_Employee_Vault/` (`Dashboard`, `Company_Handbook`, `Inbox`, `Needs_Action`, `Done`, `Templates`, `Plans`), filesystem + Gmail watchers, `.claude/skills/` |
| **Silver** | WhatsApp + LinkedIn watchers, `Pending_Approval` / `Approved` / `Rejected`, `Social/LinkedIn_*`, email MCP (`mcp-servers/email-mcp`), extra skills, plan-loop scripts, Task Scheduler / cron samples |

**Gold** is not implemented in this repo unless you ask to continue.

## Quick start (vault + Claude Code)

1. Open **`AI_Employee_Vault`** as your Obsidian vault.
2. Run Claude Code with **project root = `AI_Employee_Vault`** so `.claude/skills/` loads.
3. Merge **`AI_Employee_Vault/.claude/mcp.json.example`** into your real Claude Code MCP config if you want email sending (see `mcp-servers/email-mcp/README.md`).

## Watchers

```powershell
cd watchers
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
# Silver (Gmail + WhatsApp + LinkedIn helpers):
# pip install -r requirements-silver.txt
# playwright install chromium
$env:AI_EMPLOYEE_VAULT = "..\AI_Employee_Vault"
python filesystem_watcher.py
```

Details: **`watchers/README.md`**, Gmail **`watchers/docs/GMAIL_SETUP.md`**, LinkedIn **`watchers/docs/LINKEDIN_SETUP.md`**.

## Silver pieces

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

When you are ready for **Gold**, say so explicitly; otherwise this repo stays at Silver scope.
