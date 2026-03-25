---
name: ai-employee-gold-error-recovery
description: Retry, dry-run, and escalation patterns for watcher and MCP failures. Use when automation errors or stuck social/email/Odoo steps need a playbook.
---

# Gold — error recovery

## Quick checks

1. Turn on **`DRY_RUN=true`** for social watchers and email MCP while debugging.
2. Use **`odoo_watcher.py --once`** to test Odoo connectivity without a loop.
3. Read the last lines of `Logs/audit.jsonl` for `*_error` events.

## Escalation

- Write `ESCALATION_<topic>.md` into `Needs_Action/` with user choices when business logic is unclear.
- For permanent platform failures, move failed post files out of `*_Approved/` manually (see `docs/ERROR_RECOVERY.md`).

## Code helpers

- `watchers/error_recovery.py` — `retry_call` for transient faults.
