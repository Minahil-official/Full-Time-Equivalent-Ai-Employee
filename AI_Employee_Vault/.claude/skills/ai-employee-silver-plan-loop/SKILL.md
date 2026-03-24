---
name: ai-employee-silver-plan-loop
description: Silver reasoning loop—ensure every open Needs_Action item has a corresponding Plan under Plans/ (Plan.md or PLAN_*.md), with checkboxes and links. Use when the user asks for a plan pass, reasoning loop, or to sync tasks with plans.
---

# Silver plan loop (Plan.md files)

## Goal

For **each** non-trivial item in `Needs_Action/` (email, WhatsApp note, file drop, escalation):

1. If there is **no** linked plan yet, create one under `Plans/`:
   - Filename: `PLAN_<short-slug>.md` or `YYYY-MM-DD_PLAN_<slug>.md`.
   - Start from `Templates/Plan_Template.md`.
2. In the plan, include:
   - **Objective** tied to the source note.
   - **Steps** as checkboxes.
   - **Approval** subsection if any step needs HITL (email send, LinkedIn, payment).
3. Add a backlink line at the top of the source `Needs_Action` note: `Plan: [[PLAN_...]]`.

## Loop behavior

- Prefer **one plan per thread**; merge duplicates if two notes are the same incident.
- When all plan steps are done, move the source artifact(s) to `Done/` and update `Dashboard.md`.

## Optional automation

Humans or Task Scheduler can run `scripts/run_silver_plan_pass.ps1` (Windows) or `scripts/run_silver_plan_pass.sh` (Unix) to open Claude Code with a fixed prompt; the agent should still follow this skill when executing that prompt.
