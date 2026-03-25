# Ralph Wiggum loop setup (Gold)

**Goal:** Repeat a tight **plan → one action → verify** cycle until done or blocked.

## Guardrails

- Max iterations: `scripts/run_gold_ralph_loop.ps1 -MaxIterations 5`
- **HITL:** no payments, social publish, or bulk email without `Approved/` per `Company_Handbook.md`.
- **Stop:** same step blocked twice → `Needs_Action/ESCALATION_ralph_<topic>.md`.

## How to run

1. Ensure plans exist (`ai-employee-silver-plan-loop`).
2. Run the script; paste each printed block into Claude Code with **vault root** = `AI_Employee_Vault`.
3. Optionally append audit lines to `Logs/audit.jsonl` (event `ralph_iteration`) via automation later.

## Vault reference

- `Plans/RALPH_LOOP.md` — policy
- Skill `ai-employee-gold-ralph-loop` — agent behavior

This is **not** unattended infinite autonomy; it is a structured multi-pass workflow you still supervise.
