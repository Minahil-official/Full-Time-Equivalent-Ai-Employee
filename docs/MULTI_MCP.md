# Multiple MCP servers (Gold)

Claude Code reads MCP config from your project or user settings. This repo ships:

| Server | Path | Role |
|--------|------|------|
| `ai-employee-email` | `mcp-servers/email-mcp` | SMTP send + approval file gate |
| `ai-employee-odoo` | `mcp-servers/odoo-mcp` | Odoo XML-RPC read tools |

## Merge example

Copy **`AI_Employee_Vault/.claude/mcp.json.multiserver.example`** and replace `REPLACE_WITH_ABSOLUTE_PATH_TO_REPO` with your machine’s absolute path to this repo.

## Secrets

- Prefer **environment variables** in MCP config, not inline secrets in committed files.
- Keep `.env` local; never commit passwords or API keys.

## Ordering

MCP servers are independent; Claude picks tools by task. Name servers clearly (`ai-employee-*`) so prompts can refer to them explicitly.
