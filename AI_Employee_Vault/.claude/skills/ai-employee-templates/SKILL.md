---
name: ai-employee-templates
description: Apply vault markdown templates for tasks, plans, email-derived actions, business goals, and CEO briefings. Use when creating new structured notes in the AI Employee vault or when the user asks for a template-based document.
---

# AI Employee templates

Templates live in `Templates/`:

| File | Use when |
|------|----------|
| `Task_Item_Template.md` | New actionable item you create manually or from a meeting note |
| `Plan_Template.md` | Multi-step work with checkboxes |
| `Needs_Action_Email_Template.md` | Structuring email-sourced items (e.g. from Gmail watcher) |
| `Business_Goals_Template.md` | Quarterly goals and metric table |
| `CEO_Briefing_Template.md` | Weekly executive summary output |
| `Approval_Request_Template.md` | HITL approval stub → `Pending_Approval/` |
| `LinkedIn_Post_Template.md` | LinkedIn draft → `Social/LinkedIn_Queue/` |

## How to use

1. Copy the template into the target folder (`Needs_Action/`, `Done/`, or a new `Plans/` / `Briefings/` folder).
2. Replace placeholders (`<title>`, dates, `$0`, etc.).
3. Set frontmatter `status` and `created` / `last_updated` to real ISO dates.

## Conventions

- Keep YAML frontmatter valid (quoted strings if they contain colons).
- Prefer links between related notes using Obsidian wikilinks when helpful: `[[Dashboard]]`.
