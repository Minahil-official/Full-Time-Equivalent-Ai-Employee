# LinkedIn queue (drafts)

1. Claude drafts a post using `Templates/LinkedIn_Post_Template.md` and saves it here with `status: draft`.
2. You edit the text, set `status: pending_approval`.
3. Create a matching approval file in `../../Pending_Approval/` (use `Templates/Approval_Request_Template.md`).
4. Human moves approval file to `../../Approved/`.
5. Set `approval_slug` in the post frontmatter to match that file.
6. Move post file to `../LinkedIn_Approved/` (not public yet until the watcher posts).

The **LinkedIn watcher** only publishes files from `LinkedIn_Approved/` with `publish: true`, `status: approved`, and a valid `approval_slug` (when `LINKEDIN_REQUIRE_APPROVAL_FILE=true`).
