# Gmail watcher — OAuth setup (Silver)

The watcher uses **read-only** Gmail access and writes one markdown file per matching message into `Needs_Action/`.

## 1. Google Cloud Console

1. Create a project (or pick an existing one).
2. **APIs & Services → Library** → enable **Gmail API**.
3. **APIs & Services → OAuth consent screen**  
   - User type: **External** (or Internal if Workspace).  
   - Add scopes: `https://www.googleapis.com/auth/gmail.readonly`  
   - Add your Google account as a **test user** while in Testing mode.
4. **APIs & Services → Credentials → Create credentials → OAuth client ID**  
   - Application type: **Desktop app**.  
   - Download JSON as `credentials.json`.

## 2. Install Python deps

From the `watchers/` folder:

```powershell
pip install -r requirements-gmail.txt
```

## 3. First run (browser login)

```powershell
$env:AI_EMPLOYEE_VAULT = "C:\path\to\AI_Employee_Vault"
$env:GOOGLE_CREDENTIALS_PATH = "C:\secrets\credentials.json"
# Optional:
# $env:GOOGLE_TOKEN_PATH = "C:\secrets\gmail-token.json"
# $env:GMAIL_QUERY = "is:unread newer_than:2d"
# $env:GMAIL_POLL_SEC = "120"
python gmail_watcher.py
```

A browser opens once; after consent, `token.json` is written next to `credentials.json` (or to `GOOGLE_TOKEN_PATH` if set). The watcher then polls every **120s** for `is:unread is:important` by default.

## 4. Query tuning

Preferred options:

- Set `GMAIL_QUERY` in environment.
- Or pass `--query "is:unread newer_than:1d"` on startup.

## 5. Security

- Never commit `credentials.json` or `token.json`.  
- Keep tokens outside the Obsidian vault (the vault should stay markdown-only for sync).
