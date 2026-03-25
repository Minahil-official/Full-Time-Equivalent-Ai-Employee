# Gold architecture

Personal AI Employee — how **Personal** and **Business** domains connect to watchers, Odoo, social queues, and MCPs.

```mermaid
flowchart LR
  subgraph vault [AI_Employee_Vault]
    NA_P[Needs_Action/Personal]
    NA_B[Needs_Action/Business]
    Social[Social queues]
    Audits[Audits]
    Logs[Logs/audit.jsonl]
  end
  subgraph watchers [Python watchers]
    FS[filesystem]
    GM[gmail]
    WA[whatsapp]
    OD[odoo_watcher]
    ME[meta_social_watcher]
    XW[x_watcher]
    LI[linkedin_watcher]
  end
  subgraph mcp [MCP servers]
    EM[email-mcp]
    OM[odoo-mcp]
  end
  OD --> NA_B
  FS --> NA_P
  GM --> NA_P
  WA --> NA_P
  ME --> Social
  XW --> Social
  LI --> Social
  EM --> HITL[HITL Approved/]
  OM --> Odoo[(Odoo)]
```

## Principles

1. **Business financial truth** in Odoo; vault holds human-readable signals and tasks.
2. **HITL** for external side effects (email send, social post, payments) via `Pending_Approval` / `Approved/`.
3. **Audit** via append-only `Logs/audit.jsonl` plus weekly markdown under `Audits/`.

See also `MULTI_MCP.md`, `AUDIT_LOGGING.md`, and `ERROR_RECOVERY.md`.
