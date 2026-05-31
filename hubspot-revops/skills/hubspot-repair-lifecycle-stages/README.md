# hubspot-repair-lifecycle-stages

Find HubSpot contacts in the wrong lifecycle stage (customers stuck as leads, leads showing as customers, MQLs sitting forever). Propose corrections via Baseloop with per-row human approval.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-repair-lifecycle-stages/{date}/
  audit.csv
  summary.md       # customer-stuck-as-lead is the highest-value finding category
  baseloop.url
```

## Prerequisites

- HubSpot MCP connected (must support deal-association lookups).
- Baseloop MCP connected.
- HubSpot connected on the Baseloop side.

## What it deliberately does NOT do

- Does not write to HubSpot without your approval.
- Does not change lifecycle stages that were manually edited in the last 30 days (respects human override).
- Does not auto-downgrade customers (always flagged `needs_human` via the AI agent).

Private/internal distribution only.
