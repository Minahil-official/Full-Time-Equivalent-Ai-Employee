---
name: ai-employee-gold-weekly-audit
description: Run the weekly business audit and Monday CEO briefing using Audits/, Briefings/, Dashboard, and Odoo context. Use when the user asks for weekly review, CEO summary, or audit prep.
---

# Gold — weekly audit + CEO briefing

## Weekly audit

1. Open the latest `Audits/WEEKLY_AUDIT_LOG/AUDIT_*.md` (or create via `scripts/run_gold_weekly_audit.ps1`).
2. Pull facts from `Needs_Action/Business/`, `Plans/Business/`, and (if MCP enabled) Odoo.
3. Fill sections: revenue/pipeline, operations, social queues, risks, CEO decisions.
4. Append a row to `Audits/AUDIT_INDEX.md` with a one-line summary.

## Monday CEO briefing

1. Open `Briefings/BRIEFING_<week>.md` (from `scripts/run_gold_ceo_briefing.ps1`).
2. Start from `Templates/CEO_Briefing_Template.md`.
3. Keep **executive** tone: top priorities, cash/AR, calendar asks, boundaries.
4. Refresh `Dashboard.md` “At a glance” if priorities changed.

## Scheduler

Windows: `scheduling/windows/register-gold-tasks.ps1`.
