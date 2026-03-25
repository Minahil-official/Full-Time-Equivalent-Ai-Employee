---
name: ai-employee-gold-ralph-loop
description: Ralph Wiggum style iterative plan execution with strict HITL and escalation stops. Use when the user wants repeated plan passes until completion or explicit stop.
---

# Gold — Ralph loop

## Read first

- `Plans/RALPH_LOOP.md`
- `docs/RALPH_WIGGUM_SETUP.md` (repo root)

## Each iteration

1. Choose **one** active `Plans/PLAN_*.md` with unchecked steps (highest priority).
2. Complete **exactly one** next step that is safe under `Company_Handbook.md`.
3. Update the plan checkboxes and backlinks from `Needs_Action/`.
4. If the same step fails twice, **stop** and add `Needs_Action/ESCALATION_ralph_<topic>.md` with options A/B.

## Audit

Record a conceptual line: `ralph_iteration`, plan file, step id — align with `docs/AUDIT_LOGGING.md` (human or future automation).

## Not allowed

Unbounded posting, payments, or bulk email without `Approved/`.
