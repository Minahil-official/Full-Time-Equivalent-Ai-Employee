# X (Twitter) setup (Gold)

## API access

Posting requires a **user context** OAuth 2.0 access token with **`tweet.write`** (X API v2). An **app-only bearer token** cannot create tweets.

Create a Project + App in the X developer portal, complete user authorization, and store the **user access token** securely.

## Env

| Variable | Purpose |
|----------|---------|
| `X_BEARER_TOKEN` | **User** OAuth 2.0 access token with tweet write (variable name is historical; it is not app-only bearer) |
| `X_REQUIRE_APPROVAL_FILE` | `true` — require `Approved/` stub |
| `DRY_RUN` | Default **`true`** in code path until you intentionally set `false` |

## Vault flow

1. Draft in `Social/X_Queue/`.
2. After approval, place file in `Social/X_Approved/` with `Templates/X_Post_Template.md` frontmatter (`publish: true`, `status: approved`, `approval_slug`).

## Run

```powershell
$env:AI_EMPLOYEE_VAULT = "C:\path\to\AI_Employee_Vault"
$env:DRY_RUN = "true"
python x_watcher.py
```

## Limits

The sample watcher truncates to **280** characters. Long-form posts need different API product access.
