---
name: ai-employee-gold-cross-domain
description: Route work between Personal and Business vault folders (Needs_Action and Plans), align with Odoo for finance, and keep HITL rules. Use when the user mixes life and work items or asks for domain routing.
---

# Gold — cross-domain (Personal + Business)

## Rules

1. **Classify** each new item: personal, business, or mixed.
2. **File** into `Needs_Action/Personal/` or `Needs_Action/Business/` once clear; mixed items can stay at `Needs_Action/` root until split.
3. **Plans** go to `Plans/Personal/` or `Plans/Business/` and link back to the source note.
4. **Money and clients** default to **Business** unless the user says otherwise.
5. **Odoo** references belong in Business notes; do not store Odoo passwords in markdown.

## Dashboard

Update `Dashboard.md` rows for Personal vs Business when you re-file items.

## Policy doc

Read `Company_Handbook/DOMAIN_PERSONAL_VS_BUSINESS.md` when unsure.
