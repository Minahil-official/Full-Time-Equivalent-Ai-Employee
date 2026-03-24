# Scheduling (Silver)

Use **Windows Task Scheduler** or **cron** to run watchers and optional plan passes.

## What to schedule

| Job | Example |
|-----|---------|
| Watchers | Keep `watchers/watchdog_process.py` running at logon, or run individual watchers as background tasks |
| Plan loop | Daily run of `scripts/run_silver_plan_pass.ps1` / `.sh` (opens prompt or CLI) |
| Gmail / LinkedIn | Long-running `python gmail_watcher.py` / `linkedin_watcher.py` via the watchdog |

## Windows

Use `windows/register-silver-tasks.ps1` (edit paths, run elevated if required).

It registers:

- `AIEmployee_Watchdog` at logon
- `AIEmployee_DailyBriefingPlanPass` at `07:45`
- `AIEmployee_EveningPlanPass` at `18:00`

Run:

```powershell
powershell -ExecutionPolicy Bypass -File .\scheduling\windows\register-silver-tasks.ps1
```

## Linux / macOS

See `linux/crontab.example`.
