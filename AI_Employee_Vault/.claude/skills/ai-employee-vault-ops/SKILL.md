---
name: ai-employee-vault-ops
description: Operate the Personal AI Employee Obsidian vault—triage Needs_Action, update Dashboard.md, move completed work to Done, HITL folders, and social queues; follow Company_Handbook.md. Use when the user asks to process the vault, clear the inbox queue, refresh the dashboard, or handle tasks in Inbox, Needs_Action, Done, or Silver/Gold folders.
---

# AI Employee vault operations (Bronze + Silver + Gold)

## Before you act

1. Read `Company_Handbook.md` for tone, approval thresholds, and escalation rules.
2. Skim `Dashboard.md` for current context.

## Processing `Needs_Action`

1. List all `.md` (and any queued files) in `Needs_Action/`.
2. For each item: summarize what is needed, propose concrete next steps, and either:
   - complete the work and move the artifact to `Done/`, or
   - leave a clear update in the same file and keep it in `Needs_Action` if blocked.
3. When moving to `Done/`, prefer renaming with a date prefix: `YYYY-MM-DD_<original_name>`.

## File drops (`Inbox/`)

If the user dropped binary or non-markdown files: the filesystem watcher copies them to `Needs_Action` with a sidecar `.md` describing the drop. Process those like any other `Needs_Action` item.

## `Dashboard.md` updates

After a triage pass, update:

- **At a glance** — short counts or plain-language status for Inbox / Needs_Action / Done.
- **Pending actions** — checklist aligned with remaining `Needs_Action` items.
- **Recent decisions** — bullet with today’s date for significant outcomes.

## Plans (Silver)

For multi-step work, follow skill **`ai-employee-silver-plan-loop`**: ensure each open `Needs_Action` item has a `Plans/PLAN_*.md` with checkboxes and HITL flags where needed.

## HITL (Silver)

Sensitive sends and posts: use **`ai-employee-hitl`** — `Pending_Approval/` → human → `Approved/` or `Rejected/`. Never claim an email was sent or a LinkedIn post published without the matching approval flow.

## LinkedIn (Silver)

Drafts and moves between `Social/LinkedIn_Queue/`, `LinkedIn_Approved/`, and archives — see **`ai-employee-linkedin-queue`**.

## Gold extensions

- Route items to **`Needs_Action/Personal/`** vs **`Needs_Action/Business/`** when domain is clear — skill **`ai-employee-gold-cross-domain`**.
- Meta/X queues, Odoo, audits, briefings, MCP stack — see skills prefixed **`ai-employee-gold-*`**.

## Safety

- Do not invent payments, contracts, or legal commitments.
- If `Company_Handbook.md` requires approval for an action, create or update files in `Pending_Approval/` instead of executing the external action directly.
