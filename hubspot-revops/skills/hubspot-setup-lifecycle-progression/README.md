# hubspot-setup-lifecycle-progression

Build an always-on Baseloop workflow that detects HubSpot contacts whose lifecycle stage should change (closed-won → customer, lead with engagement → MQL, stale MQL → lead) and queues each transition for human approval.

Always-on sibling of `hubspot-repair-lifecycle-stages`. Run that first for backfill, then this for ongoing progression.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-setup-lifecycle-progression/{date}/
  audit.csv
  summary.md       # setup-and-runbook with separate views for promotion and demotion
  baseloop.url
```

## Configurable

- **Run cadence**: default daily.
- **In-scope transitions**: default closed-won→customer (high value), lead→MQL (medium), stale MQL→lead (housekeeping). Optional: SQL→opportunity, stale SQL→lead.

## Prerequisites

- HubSpot MCP connected (must support deal associations).
- Baseloop MCP connected with scheduling.
- HubSpot connected on the Baseloop side.

## What it deliberately does NOT do

- Does not change lifecycle stages without your approval.
- Does not touch manually-edited stages from the last 30 days.
- Does not stack second-order transitions.
- Does not auto-promote to evangelist (manual-only).

Private/internal distribution only.
