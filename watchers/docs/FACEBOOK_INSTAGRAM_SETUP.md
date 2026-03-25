# Facebook & Instagram (Meta) setup (Gold)

## Prerequisites

- A **Facebook Page** linked to an **Instagram Business** account.
- A Meta developer app with **pages_manage_posts** (and Instagram publishing permissions as required by Meta’s current policy).

## Tokens

Use a **Page access token** with the right scopes. Store it in env — never in the vault markdown.

| Variable | Purpose |
|----------|---------|
| `META_PAGE_ACCESS_TOKEN` | Page token |
| `META_PAGE_ID` | Numeric Page ID |
| `META_IG_USER_ID` | Instagram Business account ID (Graph API) |
| `META_REQUIRE_APPROVAL_FILE` | `true` — require `Approved/` stub matching `approval_slug` |
| `DRY_RUN` | `true` while testing (still moves files to `Meta_Posted/` after simulated success) |

## Vault flow

1. Draft in `Social/Meta_Queue/`.
2. HITL → move to `Social/Meta_Approved/` with `Templates/Meta_Post_Template.md` frontmatter:
   - `publish: true`
   - `status: approved`
   - `network: facebook` **or** `instagram`
   - `image_url:` **required for Instagram** (public HTTPS image URL for the Graph media container flow)

## Run

```powershell
$env:AI_EMPLOYEE_VAULT = "C:\path\to\AI_Employee_Vault"
$env:DRY_RUN = "true"
python meta_social_watcher.py
```

## Compliance

Follow Meta’s branding, advertising, and data-use policies. This repo does not bypass platform review or consent rules.
