# Error recovery (Gold)

## Watchers

Long-running daemons should **not exit** on transient failures:

- `watchers/base_watcher.py` — logs exceptions and sleeps.
- `watchers/error_recovery.py` — `retry_call()` for short XML-RPC / network bursts.
- Social watchers — HTTP errors log + `log_audit(...)`; file stays in queue for retry unless you move it manually.

## Escalation path

1. Repeated failure on the same item → note in `Needs_Action/` with `ESCALATION_` prefix.
2. Disable automation via `DRY_RUN=true` or stop the scheduled task.
3. Fix credentials / network, then re-run watcher with `--once` where supported (`odoo_watcher.py --once`).

## Dead letter pattern

For social posts that will never succeed (bad token, policy violation), **move** the markdown from `*_Approved/` to a manual folder you create (e.g. `Social/Meta_Failed/`) and document why in the file — this repo does not auto-create that folder to avoid accidental data loss.
