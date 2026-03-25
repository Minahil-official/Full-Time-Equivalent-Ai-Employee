#!/usr/bin/env bash
# Gold: print Ralph loop prompts (run Claude per iteration manually).
set -euo pipefail
MAX="${1:-5}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
echo "Vault: $ROOT/AI_Employee_Vault"
i=1
while [[ "$i" -le "$MAX" ]]; do
  echo ""
  echo "=== Ralph iteration $i / $MAX ==="
  echo "Follow Plans/RALPH_LOOP.md and skill ai-employee-gold-ralph-loop; one plan step; respect HITL."
  i=$((i + 1))
done
