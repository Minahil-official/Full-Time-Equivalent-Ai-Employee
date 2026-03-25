# Meta — approved to publish

The **`meta_social_watcher.py`** polls this folder. Required frontmatter:

- `publish: true`
- `status: approved`
- `approval_slug:` matching a file in `Approved/` (when `META_REQUIRE_APPROVAL_FILE=true`)
- `network: facebook` or `instagram`

Posted files move to **`Social/Meta_Posted/`**.
