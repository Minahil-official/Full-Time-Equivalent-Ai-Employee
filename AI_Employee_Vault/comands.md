## Obsidian Vault 
C:\Users\User\Desktop\shortcut\FTE\AI_Employee_Vault

##  Filesystem Watcher
cd C:\Users\User\Desktop\shortcut\FTE\watchers
set AI_EMPLOYEE_VAULT=C:\Users\User\Desktop\shortcut\FTE\AI_Employee_Vault
python filesystem_watcher.py

## Gmail Watcher 
cd C:\Users\User\Desktop\shortcut\FTE\watchers
python gmail_watcher.py --credentials credentials.json

##  WhatsApp Watcher 
set WHATSAPP_USER_DATA_DIR=C:\Users\User\Desktop\shortcut\FTE\whatsapp_session
set AI_EMPLOYEE_VAULT=C:\Users\User\Desktop\shortcut\FTE\AI_Employee_Vault
python whatsapp_watcher.py

## HITL Approval Workflow

###  Show Pending_Approval folder

## CEO Briefing

cd C:\Users\User\Desktop\shortcut\FTE
.\scripts\run_gold_ceo_briefing.ps1

##  Weekly Audit
.\scripts\run_gold_weekly_audit.ps1

##  Ralph Wiggum Loop
.\scripts\run_gold_ralph_loop.ps1

## Cloud Deployment 

ssh root@207.180.198.42
ps aux | grep python