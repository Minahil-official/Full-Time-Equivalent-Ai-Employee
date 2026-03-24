---
name: ai-employee-hitl
description: Human-in-the-loop workflow for the vault—Pending_Approval, Approved, Rejected, and how they gate email MCP and LinkedIn posting. Use when drafting approvals, sending sensitive email, publishing social content, or explaining what the human must move where.
---

# Human-in-the-loop (Silver)

## Folders

| Folder | Meaning |
|--------|---------|
| `Pending_Approval/` | Claude places **approval request** markdown here (from `Templates/Approval_Request_Template.md`). |
| `Approved/` | Human moved the file here → automation may proceed **only** for the action described in that file. |
| `Rejected/` | Human declined; keep for audit. |

## Email (MCP)

1. Draft the email body in `Needs_Action` or the task note.
2. Create `Pending_Approval/APPROVAL_<slug>.md` (or descriptive name) describing recipient, subject intent, and risk.
3. Human moves **`APPROVAL_<slug>.md`** to **`Approved/`** (filename must match what you pass as `approval_slug` to the `send_email` tool—see `mcp-servers/email-mcp/README.md`).
4. Call MCP `send_email` with `approval_slug` set to that basename (e.g. `APPROVAL_invoice_client_a.md` or `invoice_client_a` per server rules).

## LinkedIn

1. Draft with `Templates/LinkedIn_Post_Template.md` under `Social/LinkedIn_Queue/`.
2. Create matching approval note in `Pending_Approval/` and get human move to `Approved/`.
3. Add `approval_slug` to post frontmatter.
4. Human edits, then moves file to `Social/LinkedIn_Approved/` with `publish: true` and `status: approved`.
5. `linkedin_watcher.py` verifies `approval_slug` (default policy), posts, and archives to `Social/LinkedIn_Posted/`.

## Rules

- Never skip approval when `Company_Handbook.md` requires it.
- Do not store OAuth tokens or SMTP passwords in vault markdown.
