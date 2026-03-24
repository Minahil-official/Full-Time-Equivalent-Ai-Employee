# LinkedIn auto-post (Silver)

`linkedin_watcher.py` publishes markdown from `Social/LinkedIn_Approved/` using the **LinkedIn UGC Posts API**.
By default, it also enforces HITL approval by checking `approval_slug` against a file in `AI_Employee_Vault/Approved/`.

## Compliance

- Respect [LinkedIn’s terms](https://www.linkedin.com/legal/user-agreement) and API policies.
- Use **human-approved** content only (`publish: true`, `status: approved` in frontmatter).
- This integration is for hackathon / personal automation; production use may require app review.

## 1. LinkedIn Developer app

1. Go to [LinkedIn Developers](https://www.linkedin.com/developers/apps) → **Create app**.
2. Under **Products**, request **Share on LinkedIn** / **Sign In with LinkedIn using OpenID Connect** as needed to obtain `w_member_social` (post as member).
3. OAuth redirect: use the redirect URL from your auth flow (desktop or local server).
4. Complete OAuth to obtain an **access token** with `w_member_social`.  
   - For long-running posting, use the documented **refresh token** flow where available; many setups refresh manually during development.

## 2. Person URN

Your author URN looks like `urn:li:person:XXXXXXXX`. Retrieve it from the LinkedIn API (e.g. `/v2/userinfo` with OpenID product) or from developer tooling linked to your app docs.

Set:

```text
LINKEDIN_ACCESS_TOKEN=...
LINKEDIN_AUTHOR_URN=urn:li:person:XXXX
```

## 3. Run the watcher

```powershell
$env:AI_EMPLOYEE_VAULT = "C:\path\to\AI_Employee_Vault"
$env:LINKEDIN_ACCESS_TOKEN = "..."
$env:LINKEDIN_AUTHOR_URN = "urn:li:person:..."
$env:LINKEDIN_REQUIRE_APPROVAL_FILE = "true"
$env:DRY_RUN = "true"   # log only, no POST
python linkedin_watcher.py
```

Approved posts are moved to `Social/LinkedIn_Posted/` after a successful publish (or after dry-run log).

## 4. Required frontmatter for queue -> approved flow

In `Social/LinkedIn_Approved/*.md`:

- `publish: true`
- `status: approved`
- `approval_slug: ...` (required when `LINKEDIN_REQUIRE_APPROVAL_FILE=true`)

`approval_slug` must match one of:

- `Approved/APPROVAL_<slug>.md`, or
- `Approved/<slug>.md`

## 5. Token storage

Do **not** store tokens in the vault. Use environment variables, OS keychain, or a local `.env` file **gitignored** at repo root.
