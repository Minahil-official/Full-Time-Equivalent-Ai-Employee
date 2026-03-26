# Register Gold tier scheduled tasks (edit RepoRoot before running).

$RepoRoot = "C:\Users\User\Desktop\shortcut\FTE"
$Vault = Join-Path $RepoRoot "AI_Employee_Vault"
$WeeklyAudit = Join-Path $RepoRoot "scripts\run_gold_weekly_audit.ps1"
$MondayBrief = Join-Path $RepoRoot "scripts\run_gold_ceo_briefing.ps1"

# Single string for -Argument (older PowerShell / ScheduledTask module may not accept string[]).
$argAudit = "-NoProfile -ExecutionPolicy Bypass -File `"$WeeklyAudit`" -VaultPath `"$Vault`""
$argBrief = "-NoProfile -ExecutionPolicy Bypass -File `"$MondayBrief`" -VaultPath `"$Vault`""

# Sunday 18:00 — weekly audit stub + prompt echo
$actionAudit = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $argAudit
$triggerAudit = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At "18:00"
Register-ScheduledTask -TaskName "AIEmployee_GoldWeeklyAudit" -Action $actionAudit -Trigger $triggerAudit -Force

# Monday 07:30 — CEO briefing stub
$actionBrief = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $argBrief
$triggerBrief = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At "07:30"
Register-ScheduledTask -TaskName "AIEmployee_MondayCEOBriefing" -Action $actionBrief -Trigger $triggerBrief -Force

Write-Host "Registered:"
Write-Host "- AIEmployee_GoldWeeklyAudit (Sun 18:00)"
Write-Host "- AIEmployee_MondayCEOBriefing (Mon 07:30)"
Write-Host "Edit RepoRoot at top of this script for your machine."
