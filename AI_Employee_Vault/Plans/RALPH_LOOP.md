---
type: process
last_updated: 2026-03-25
---

# Ralph Wiggum loop (Gold)

**Idea:** repeat a tight plan → act → verify cycle until work is done or a stop condition is hit (named after the “keep trying” meme — use with guardrails).

## Guardrails

1. **Max iterations** — set in `scripts/run_gold_ralph_loop.ps1` (default 5).
2. **HITL** — never send money, post social, or mass-email without `Approved/` per `Company_Handbook.md`.
3. **Stop** — if a plan step is blocked for >1 iteration, write `ESCALATION_<topic>.md` to `Needs_Action/` and stop the loop.

## Tie-in

- Each iteration should follow **`ai-employee-silver-plan-loop`** plus execute **one** concrete next step from the newest `Plans/PLAN_*.md`.
- Log each iteration to `Logs/audit.jsonl` via the agent (event `ralph_iteration`) when automation runs.

See also **`docs/RALPH_WIGGUM_SETUP.md`** in the repo root.
