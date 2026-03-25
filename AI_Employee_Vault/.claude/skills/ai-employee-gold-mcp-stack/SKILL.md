---
name: ai-employee-gold-mcp-stack
description: Combine multiple MCP servers (email + Odoo) safely in Claude Code. Use when configuring or reasoning about tool use across integrations.
---

# Gold — MCP stack

## Servers in this repo

- **`ai-employee-email`** — outbound email with approval file gate.
- **`ai-employee-odoo`** — read-only Odoo `search_read` / ping.

## Config

Merge **`AI_Employee_Vault/.claude/mcp.json.multiserver.example`** into your real MCP config after substituting absolute paths.

## Coordination

- Use **Odoo** to answer “what happened in accounting?”
- Use **email** only with `approval_slug` when `EMAIL_REQUIRE_APPROVAL=true`.
- Do not assume servers share state; pass explicit ids and file names in prompts.

Reference: `docs/MULTI_MCP.md`.
