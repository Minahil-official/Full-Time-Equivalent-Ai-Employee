---
name: ai-employee-linkedin-queue
description: Draft and queue LinkedIn posts for approved publishing—Social/LinkedIn_Queue, LinkedIn_Approved, templates, and compliance with Company_Handbook. Use when the user asks for LinkedIn content, social selling, or to move posts through the approval pipeline.
---

# LinkedIn queue (Silver)

## Pipeline

1. **Draft** in `Social/LinkedIn_Queue/` using `Templates/LinkedIn_Post_Template.md`.
2. Set `status: draft` → edit → `status: pending_approval` when ready for human review.
3. Human moves to `Social/LinkedIn_Approved/` and sets:
   - `publish: true`
   - `status: approved`
4. Watcher posts via API and moves the file to `Social/LinkedIn_Posted/`.

## Content rules

- Factual, professional, on-brand; no misleading claims.
- Respect LinkedIn Terms of Service; this stack is for **approved** automation only.
- Put the **public** text under `## Post body` in the template.

## Dashboard

When a post is published, add one line under **Recent decisions** or **Silver: approvals queue** in `Dashboard.md`.
