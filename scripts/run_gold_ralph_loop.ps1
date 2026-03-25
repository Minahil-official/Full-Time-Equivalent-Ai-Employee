# Gold: Ralph Wiggum loop helper — prints N iterations of the same Claude prompt (no CLI assumption).
param(
    [string]$VaultPath = "",
    [int]$MaxIterations = 5
)

$ErrorActionPreference = "Stop"

if (-not $VaultPath) {
    $VaultPath = Join-Path $PSScriptRoot "..\AI_Employee_Vault" | Resolve-Path
}

$basePrompt = @"
Ralph loop iteration (Gold) — follow ``Plans/RALPH_LOOP.md`` and skill **ai-employee-gold-ralph-loop**:
- Pick the **highest priority** open ``Plans/PLAN_*.md`` (Personal or Business) with unchecked steps
- Execute **one** concrete next step that does not violate ``Company_Handbook.md`` HITL rules
- Log a short line you would append to ``Logs/audit.jsonl`` (event: ralph_iteration) — or ask the human to run a small script if automation is off
- If blocked twice on the same step, write ``Needs_Action/ESCALATION_ralph_<topic>.md`` and STOP
"@

Write-Host "Vault: $VaultPath"
Write-Host "Max iterations: $MaxIterations"
for ($i = 1; $i -le $MaxIterations; $i++) {
    Write-Host ""
    Write-Host "=== Ralph iteration $i / $MaxIterations ==="
    Write-Host $basePrompt
}
