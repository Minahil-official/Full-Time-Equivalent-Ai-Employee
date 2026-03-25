---
type: dashboard
last_updated: 2026-03-25
status: active
---

# AI Employee Dashboard

> Single place for **what needs attention** and **current context**. Claude Code should update this file when it processes items from `Needs_Action` or completes work in `Done`.

## At a glance

| Area | Status | Notes |
|------|--------|--------|
| Inbox | — | New drops and raw inputs |
| Needs_Action | — | Items waiting for the agent |
| Done | — | Completed work (archive / audit trail) |
| Pending_Approval | — | HITL — awaiting your decision |
| Approved | — | Cleared for automation (email MCP, etc.) |
| Social / LinkedIn | — | Queue → Approved → Posted |
| Social / Meta (FB/IG) | — | Meta_Queue → Meta_Approved → Meta_Posted |
| Social / X | — | X_Queue → X_Approved → X_Posted |
| Personal vs Business | — | `Needs_Action/Personal` & `Business`; see handbook |
| Odoo / Accounting | — | `Odoo/README.md` + local compose |
| Audits / Briefings | — | `Audits/`, `Briefings/` (Gold) |

## Pending actions (summary)

- [ ] *(none — add bullets when items land in Needs_Action)*

## Bank / finance snapshot

- *Optional for Bronze: add balances or links when you have data sources.*

## Active projects

- *List 1–3 projects you care about this week.*

## Recent decisions

- *Claude or you can append dated one-liners after each session.*

## Silver: approvals queue

- **Pending:** list filenames in `Pending_Approval/` that block work.
- **LinkedIn:** drafts in `Social/LinkedIn_Queue/`; ready-to-post in `Social/LinkedIn_Approved/`.

## Silver: plans

- Open `Plans/` — one `Plan.md` (or `PLAN_*.md`) per multi-step `Needs_Action` thread when the plan-loop skill runs.

## Gold: weekly audit & CEO briefing

- **Weekly audit:** `Audits/WEEKLY_AUDIT_LOG/` + `Audits/AUDIT_INDEX.md` (script: `scripts/run_gold_weekly_audit.ps1`).
- **Monday CEO briefing:** `Briefings/` (scheduler: `AIEmployee_MondayCEOBriefing`).
- **Ralph loop:** `Plans/RALPH_LOOP.md` + `scripts/run_gold_ralph_loop.ps1`.

## Gold: audit trail

- Structured events: `Logs/audit.jsonl` (see skill `ai-employee-gold-audit-log`).

---

*Convention: After triaging `Needs_Action`, refresh this dashboard and move processed task files to `Done`.*
