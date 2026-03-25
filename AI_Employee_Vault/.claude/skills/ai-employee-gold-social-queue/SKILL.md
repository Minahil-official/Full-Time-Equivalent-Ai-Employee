---
name: ai-employee-gold-social-queue
description: Draft and route Facebook, Instagram, and X posts through vault queues with HITL, matching Meta and X watcher frontmatter. Use for social publishing workflow questions.
---

# Gold — Meta + X social queues

## Folders

| Network | Draft | Approved | Posted |
|---------|-------|----------|--------|
| Meta (FB/IG) | `Social/Meta_Queue/` | `Social/Meta_Approved/` | `Social/Meta_Posted/` |
| X | `Social/X_Queue/` | `Social/X_Approved/` | `Social/X_Posted/` |

## Templates

- `Templates/Meta_Post_Template.md` — set `network: facebook` or `instagram`; Instagram needs public `image_url`.
- `Templates/X_Post_Template.md` — short text; respect platform limits.

## HITL

- Require `Pending_Approval` → `Approved/` when the handbook says so.
- Frontmatter must include `approval_slug` matching `Approved/` when env `META_REQUIRE_APPROVAL_FILE` / `X_REQUIRE_APPROVAL_FILE` are true (default).

## Docs

- `watchers/docs/FACEBOOK_INSTAGRAM_SETUP.md`
- `watchers/docs/X_SETUP.md`
