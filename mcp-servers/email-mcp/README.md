# Email MCP (Silver)

Stdio MCP server for Claude Code: sends email over **SMTP** using [nodemailer](https://nodemailer.com/). Supports **dry run** and **vault-based approval** files.

For **email + Odoo together**, see `../README.md` and `../../docs/MULTI_MCP.md` (Gold).

## Install

```bash
cd mcp-servers/email-mcp
npm install
npm run typecheck
```

Copy `.env.example` to your own local env source and fill real values (do not commit secrets).

## Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `AI_EMPLOYEE_VAULT` | If `EMAIL_REQUIRE_APPROVAL=true` | Absolute path to `AI_Employee_Vault` (contains `Approved/`) |
| `SMTP_HOST` | Yes (unless `DRY_RUN`) | SMTP hostname |
| `SMTP_PORT` | Yes | e.g. `587` or `465` |
| `SMTP_USER` | Yes | Username |
| `SMTP_PASS` | Yes | Password or app password |
| `EMAIL_FROM` | Yes | From address |
| `SMTP_SECURE` | No | `true` for TLS on 465 (default: `true` if port is 465) |
| `DRY_RUN` | No | `true` = log only, no send |
| `EMAIL_REQUIRE_APPROVAL` | No | Default `true` — requires `approval_slug` and a matching file in vault `Approved/` |

## Approval files

When `EMAIL_REQUIRE_APPROVAL=true`, the tool argument `approval_slug` must match **either**:

- `Approved/APPROVAL_<slug>.md`, or  
- `Approved/<slug>.md` (if `<slug>` already ends with `.md`, that exact name is used)

The slug must be a **single filename** (no `/`, `\`, or `..`).

## Tool: `send_email`

- `to`, `subject`, `body` (strings)
- `approval_slug` (optional if approval disabled; **required** when approval is on)

## Run locally (stdio)

```bash
export AI_EMPLOYEE_VAULT="/absolute/path/to/AI_Employee_Vault"
export SMTP_HOST="smtp.example.com"
export SMTP_PORT="587"
export SMTP_USER="you@example.com"
export SMTP_PASS="secret"
export EMAIL_FROM="you@example.com"
export DRY_RUN=true
npm start
```

Windows PowerShell:

```powershell
$env:AI_EMPLOYEE_VAULT="C:\path\to\AI_Employee_Vault"
$env:SMTP_HOST="smtp.gmail.com"
$env:SMTP_PORT="587"
$env:SMTP_USER="you@gmail.com"
$env:SMTP_PASS="app-password"
$env:EMAIL_FROM="you@gmail.com"
$env:DRY_RUN="true"
npm start
```

## Claude Code

Add the server to your Claude Code MCP config (UI or JSON). Example `command` / `args` (adjust paths):

```json
{
  "mcpServers": {
    "ai-employee-email": {
      "command": "npx",
      "args": ["tsx", "C:/path/to/FTE/mcp-servers/email-mcp/src/index.ts"],
      "env": {
        "AI_EMPLOYEE_VAULT": "C:/path/to/FTE/AI_Employee_Vault",
        "SMTP_HOST": "smtp.gmail.com",
        "SMTP_PORT": "587",
        "SMTP_USER": "you@gmail.com",
        "SMTP_PASS": "app-password",
        "EMAIL_FROM": "you@gmail.com",
        "EMAIL_REQUIRE_APPROVAL": "true"
      }
    }
  }
}
```

Copy the pattern from `AI_Employee_Vault/.claude/mcp.json.example` in this repo and merge into your real config.

**Development:** set `EMAIL_REQUIRE_APPROVAL=false` only on a safe test inbox.
