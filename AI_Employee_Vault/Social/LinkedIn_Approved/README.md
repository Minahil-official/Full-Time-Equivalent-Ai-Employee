# LinkedIn approved (ready to post)

Place markdown here **only after** human review. Required frontmatter:

- `publish: true`
- `status: approved`
- `approval_slug: ...` (required by default watcher policy)

The `linkedin_watcher.py` process posts via the LinkedIn API (see `watchers/docs/LINKEDIN_SETUP.md`), then moves the file to `../LinkedIn_Posted/`.

**Dry run:** set environment variable `DRY_RUN=true` on the watcher to log without posting.
