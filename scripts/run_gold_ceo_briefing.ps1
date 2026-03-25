# Gold: Monday CEO briefing — creates/refreshes Briefings/BRIEFING_<week>.md stub and prints Claude prompt.
param(
    [string]$VaultPath = ""
)

$ErrorActionPreference = "Stop"

if (-not $VaultPath) {
    $VaultPath = Join-Path $PSScriptRoot "..\AI_Employee_Vault" | Resolve-Path
}

$weekStart = (Get-Date).Date
while ($weekStart.DayOfWeek -ne [DayOfWeek]::Monday) {
    $weekStart = $weekStart.AddDays(-1)
}
$weekLabel = $weekStart.ToString("yyyy-MM-dd")
$briefDir = Join-Path $VaultPath "Briefings"
$briefFile = Join-Path $briefDir "BRIEFING_$weekLabel.md"
$template = Join-Path $VaultPath "Templates\CEO_Briefing_Template.md"

New-Item -ItemType Directory -Force -Path $briefDir | Out-Null

if (-not (Test-Path $briefFile)) {
    $header = @"
---
type: ceo_briefing
week_starting: $weekLabel
---

# CEO briefing — week of $weekLabel

## Executive summary

- *3 bullets max*

## Top 5 priorities

1.
2.
3.
4.
5.

## Cash & AR (Odoo)

-

## Team / personal boundaries

-

## Calendar asks

-

---
*Seed from Templates/CEO_Briefing_Template.md; expand with Claude Code.*
"@
    Set-Content -Path $briefFile -Value $header -Encoding UTF8
}

$prompt = @"
Monday CEO briefing (Gold):
- Open ``$briefFile`` and ``Templates/CEO_Briefing_Template.md``
- Summarize from ``Dashboard.md``, latest weekly audit under ``Audits/WEEKLY_AUDIT_LOG/``, and ``Needs_Action/Business/``
- Keep tone executive; link to plans and Odoo notes only (no secrets)
- Refresh ``Dashboard.md`` **At a glance** if priorities shifted
"@

Write-Host "Briefing file: $briefFile"
if (Test-Path $template) { Write-Host "Template: $template" }
Write-Host "--- Claude prompt ---"
Write-Host $prompt
