# Register example scheduled tasks for Silver tier (edit paths before running).
# Run PowerShell as Administrator if tasks must run at system level.

$RepoRoot = "C:\Users\User\Desktop\shortcut\FTE"
$Watchers = Join-Path $RepoRoot "watchers"
$Python = Join-Path $RepoRoot "watchers\.venv\Scripts\python.exe"
$PlanScript = Join-Path $RepoRoot "scripts\run_silver_plan_pass.ps1"
if (-not (Test-Path $Python)) {
    $Python = "python"
}

$envBlock = "`$env:AI_EMPLOYEE_VAULT='$RepoRoot\AI_Employee_Vault'"

# 1) At logon: supervisor for filesystem + optional others via AI_WATCHER_CHILDREN
$action1 = New-ScheduledTaskAction -Execute "powershell.exe" -Argument @(
    "-NoProfile", "-WindowStyle", "Hidden",
    "-Command",
    "$envBlock; Set-Location '$Watchers'; & '$Python' watchdog_process.py"
)
$trigger1 = New-ScheduledTaskTrigger -AtLogOn
Register-ScheduledTask -TaskName "AIEmployee_Watchdog" -Action $action1 -Trigger $trigger1 -Force

# 2) Daily briefing + plan pass (07:45)
$action2 = New-ScheduledTaskAction -Execute "powershell.exe" -Argument @(
    "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", $PlanScript, "-VaultPath", "$RepoRoot\AI_Employee_Vault", "-DailyBriefing"
)
$trigger2 = New-ScheduledTaskTrigger -Daily -At "07:45"
Register-ScheduledTask -TaskName "AIEmployee_DailyBriefingPlanPass" -Action $action2 -Trigger $trigger2 -Force

# 3) Optional second plan pass (18:00)
$action3 = New-ScheduledTaskAction -Execute "powershell.exe" -Argument @(
    "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", $PlanScript, "-VaultPath", "$RepoRoot\AI_Employee_Vault"
)
$trigger3 = New-ScheduledTaskTrigger -Daily -At "18:00"
Register-ScheduledTask -TaskName "AIEmployee_EveningPlanPass" -Action $action3 -Trigger $trigger3 -Force

Write-Host "Registered tasks:"
Write-Host "- AIEmployee_Watchdog (at logon)"
Write-Host "- AIEmployee_DailyBriefingPlanPass (07:45)"
Write-Host "- AIEmployee_EveningPlanPass (18:00)"
Write-Host "Edit RepoRoot and Python path before production use."
