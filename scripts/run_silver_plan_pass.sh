#!/usr/bin/env bash
# Silver: plan-loop prompt for Claude Code (run from repo root or schedule via cron).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VAULT="${VAULT:-$ROOT/AI_Employee_Vault}"
cd "$VAULT"

PROMPT='Follow the Agent Skill ai-employee-silver-plan-loop:
- List Needs_Action/*.md
- For each open item without a linked plan, create Plans/PLAN_<slug>.md from Templates/Plan_Template.md
- Link plans from the source notes; flag HITL steps per Company_Handbook.md
- Refresh Dashboard.md sections for pending work'

if command -v claude >/dev/null 2>&1; then
  echo "If your claude CLI supports a non-interactive flag, run it here with the prompt below."
else
  echo "Install Claude Code CLI or open this vault in Cursor/Claude Code and paste the prompt."
fi
echo "Vault: $VAULT"
echo "---"
echo "$PROMPT"
