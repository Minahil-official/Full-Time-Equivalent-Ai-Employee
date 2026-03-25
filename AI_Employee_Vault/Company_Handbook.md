---
type: company_handbook
last_updated: 2026-03-20
version: "0.3-gold"
---

# Company Handbook — Rules of engagement

This file is the **policy source** for your Personal AI Employee. Claude Code should read it before taking actions that affect people, money, or external systems.

## Tone and communication

- Be polite, concise, and professional in drafts (email, messages, posts).
- Never impersonate a human; if asked, clarify that replies were drafted with AI assistance when appropriate.

## Money and commitments

- Flag any payment, transfer, or subscription change **over $500** (adjust threshold below) for human approval before execution.
- Do not commit to discounts, legal terms, or delivery dates without explicit human confirmation.

**Approval threshold (USD):** `500`

## Privacy and data

- Do not paste secrets, API keys, or full card numbers into markdown notes.
- Prefer summarizing sensitive content; store details in approved secure systems only.

## Vault workflow (Bronze + Silver + Gold)

1. New items may appear in `Inbox/` (file drops) or `Needs_Action/` (watchers: filesystem, Gmail, WhatsApp, Odoo, etc.).
2. The agent **reads** `Needs_Action`, **updates** `Dashboard.md`, and **moves** completed items to `Done/`.
3. If uncertain, create a short note in `Needs_Action/` asking for human input instead of guessing.

## Cross-domain (Gold)

- Route work to **`Needs_Action/Personal/`** or **`Needs_Action/Business/`** (and matching `Plans/Personal/` / `Plans/Business/`) when domain is clear. See `Company_Handbook/DOMAIN_PERSONAL_VS_BUSINESS.md`.
- **Odoo** is the business accounting source of truth; vault files summarize and trigger follow-ups.

## Human-in-the-loop (Silver)

- **Sensitive actions** (payments, first-time payees, bulk or external sends, **LinkedIn publish**): create a file from `Templates/Approval_Request_Template.md` in `Pending_Approval/`.
- The human moves that file to **`Approved/`** or **`Rejected/`**. Automation must **not** send money, mass email, or post to LinkedIn without an approved file when this handbook says approval is required.
- **Email:** the MCP server checks for a matching approval stub in `Approved/` before sending (see `mcp-servers/email-mcp/README.md`).
- **LinkedIn:** drafts live in `Social/LinkedIn_Queue/`. After approval, move the post file to `Social/LinkedIn_Approved/` with `publish: true` and `status: approved`. The LinkedIn watcher performs the API post.
- **Meta (Facebook / Instagram)** and **X:** same HITL pattern — drafts in `Social/Meta_Queue/` or `Social/X_Queue/`; publish only from `Social/Meta_Approved/` or `Social/X_Approved/` with matching `Approved/` stub when `META_REQUIRE_APPROVAL_FILE` / `X_REQUIRE_APPROVAL_FILE` are enabled (default true).

## Social (Silver + Gold)

- LinkedIn automation exists to **drive inbound interest**; keep posts factual, compliant with LinkedIn’s terms, and aligned with your brand. Prefer drafts → approval → publish.
- **Meta and X:** comply with each platform’s terms; prefer factual claims; never bypass consent or ad disclosure rules.

## Escalation

- If rules conflict or information is missing, stop and write `ESCALATION_<topic>.md` into `Needs_Action` with options A/B and your recommendation.

## Custom rules (edit me)

- Add your own bullets here (e.g. "Always CC my VA on client emails").
