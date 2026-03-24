# Silver: trigger a Claude Code "plan loop" pass from the vault root.
# Schedule this with Task Scheduler (see scheduling/windows/).
#
# Prerequisites: `claude` CLI on PATH, or edit $ClaudeCmd below.

param(
    [string]$VaultPath = "",
    [switch]$DailyBriefing
)

$ErrorActionPreference = "Stop"

if (-not $VaultPath) {
    $VaultPath = Join-Path $PSScriptRoot "..\AI_Employee_Vault" | Resolve-Path
}

Set-Location $VaultPath

$prompt = @"
Follow the Agent Skill ai-employee-silver-plan-loop:
- List Needs_Action/*.md
- For each open item without a linked plan, create Plans/PLAN_<slug>.md from Templates/Plan_Template.md
- Link plans from the source notes; flag HITL steps per Company_Handbook.md
- Refresh Dashboard.md sections for pending work
"@

if ($DailyBriefing) {
    $prompt = @"
Run a Silver daily briefing + plan pass:
- Summarize today's priorities from Needs_Action into Dashboard.md
- Draft/update a daily briefing note from Templates/CEO_Briefing_Template.md
- Then follow ai-employee-silver-plan-loop to create/link any missing Plans/PLAN_<slug>.md
- Mark HITL-gated items clearly in Dashboard.md and linked notes
"@
}

# Claude Code CLI flags vary by version — try non-interactive print mode if available:
$claude = Get-Command claude -ErrorAction SilentlyContinue
if (-not $claude) {
    Write-Host "Install Claude Code CLI and ensure 'claude' is on PATH, then run interactively in this folder with the prompt from this script."
    Write-Host "Vault: $VaultPath"
    Write-Host "---"
    Write-Host $prompt
    exit 1
}

# If your CLI supports -p / --print, uncomment:
# & claude -p $prompt

Write-Host "Run Claude Code in: $VaultPath"
Write-Host "Paste this prompt (or use your CLI's non-interactive flag):"
Write-Host "---"
Write-Host $prompt
