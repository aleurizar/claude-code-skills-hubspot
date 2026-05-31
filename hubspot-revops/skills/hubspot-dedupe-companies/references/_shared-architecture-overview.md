# HubSpot RevOps Skill Pack — Architecture Overview

Read this once. Every skill in the pack assumes this three-actor model.

## The three actors

```
   Claude  ─────────►  Baseloop  ─────────►  HubSpot
   (audit,             (enrich,              (writes
   plan,                clean,               land here)
   build workflow)      fill gaps)
                          ▲
                          │
                       Human approves
                       in Baseloop UI
```

| Actor    | Job                                                                           |
|----------|-------------------------------------------------------------------------------|
| Claude   | Read HubSpot. Run analysis. Produce CSV + markdown summary. Build the Baseloop workflow that handles the writes. Never writes to HubSpot directly. |
| Baseloop | Receive the workflow Claude built. Run enrichment / cleanup using its AI agent and action fields. Hold gating so a human approves each row. Execute approved writes to HubSpot via the native integration. |
| Human    | Trigger the skill in Claude. Review the audit report. Approve or reject in Baseloop's UI before any write fires. |

## Why this split

The naïve version of these skills gives Claude write access to HubSpot and lets it dedupe, suppress, and overwrite at will. That is reckless. Claude makes mistakes; HubSpot writes can corrupt your source of truth in ways that are expensive to reverse.

The split fixes that:

- Claude is good at *reading* and *planning*. Let it do both.
- Baseloop is built for *gated execution*: per-row approval, retries, audit trail, native HubSpot write actions. Let it do the writes.
- The human stays in the loop on every change. The approval column in Baseloop is non-optional.

## Two skill shapes

The pack contains two shapes. Every skill is one or the other — never both.

**Data skills (21).** Affect contact / company / deal data, plus the one brief-defined operational list-creation skill (`hubspot-setup-smart-lists`). Pattern:
1. Claude audits HubSpot data.
2. Claude produces `audit.csv` and `summary.md`.
3. Claude builds a Baseloop workflow: a table whose HubSpot source field imports matching records from Baseloop's internal HubSpot filters, an AI agent field for per-row analysis (where needed), a gate field (approve / reject / skip), an action field that writes to HubSpot when gated approve.
4. User reviews + approves in Baseloop UI.
5. Baseloop writes to HubSpot.

**Metadata skills (13).** Affect HubSpot configuration cleanup (lists, forms, workflows, dashboards, properties, deal pipelines, users, integrations), plus audit/planning reports. Pattern:
1. Claude audits HubSpot configuration via HubSpot MCP.
2. Claude produces `audit.csv` and `summary.md`.
3. Human cleans up manually in HubSpot UI.

Metadata cleanup skills do NOT build a Baseloop workflow. Baseloop does not manage HubSpot's UI metadata cleanup. Forcing it to do so would be wrong.

Exception: `hubspot-setup-smart-lists` is classified as a data skill by the campaign brief because it creates a small set of operational segmentation assets from approved filter definitions. It still follows the safety architecture: Claude proposes, Baseloop gates, the human approves, and no list is created until approval.

The honest split (data → Baseloop pipeline; metadata → human in HubSpot UI) is what makes the pack architecturally credible.

## Prerequisites the user must set up

Each skill assumes:

1. **HubSpot MCP** connected — used for reading HubSpot data. Either the official HubSpot MCP or Anthropic's. Tool names vary by variant; skills discover available tools rather than hardcoding namespaces.
2. **Baseloop MCP** connected (for data skills) — used for building the workflow and importing source records. Skills call `list_organizations`, `create_workspace`, `list_actions`, `get_action_schema`, `resolve_action_options`, `create_table`, `run_field`, `wait_for_run`, `create_field`, and `create_view` on the Baseloop MCP.
3. **HubSpot connected on the Baseloop side** (for data skills) — confirmed via `get_connected_platforms`. Baseloop's HubSpot write actions need this connection separately from the read-side HubSpot MCP.

If any prerequisite is missing, the skill halts and tells the user exactly what to connect. It does not silently degrade.
