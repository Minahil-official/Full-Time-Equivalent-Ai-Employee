---
name: ai-employee-gold-audit-log
description: Use Logs/audit.jsonl and related docs for structured operational audit trails without leaking secrets. Use when the user asks what to log or how to review watcher history.
---

# Gold — audit logging playbook

## Where

- **Machine stream:** `Logs/audit.jsonl` (JSON Lines), written by Python watchers via `watchers/audit_logger.py`.
- **Human narrative:** `Audits/WEEKLY_AUDIT_LOG/*.md` and `Briefings/*.md`.

## Rules

1. Log **events** (short names), **file names**, and **ids** — not full message bodies.
2. Never log API keys, tokens, or card numbers.
3. Prefer UTC timestamps (watchers already use ISO-8601).

## Review

Tail `audit.jsonl` in a text editor or jq-style tools locally when debugging watcher behavior.

See `docs/AUDIT_LOGGING.md` for event examples.
