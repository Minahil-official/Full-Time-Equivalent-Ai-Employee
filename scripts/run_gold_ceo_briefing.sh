#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VAULT="${VAULT_PATH:-$ROOT/AI_Employee_Vault}"
WEEK_START=$(date -d 'last monday' +%F 2>/dev/null || date -v-monday +%F 2>/dev/null || date +%F)
mkdir -p "$VAULT/Briefings"
FILE="$VAULT/Briefings/BRIEFING_${WEEK_START}.md"
if [[ ! -f "$FILE" ]]; then
  printf '%s\n' "---" "type: ceo_briefing" "week_starting: ${WEEK_START}" "---" "" "# CEO briefing" "" "*Expand with Claude using skill ai-employee-gold-weekly-audit.*" >"$FILE"
fi
echo "Briefing: $FILE"
echo "Prompt: Summarize Dashboard, Audits, Needs_Action/Business into this file."
