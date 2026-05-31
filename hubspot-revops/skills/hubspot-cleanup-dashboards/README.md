# hubspot-cleanup-dashboards

Find HubSpot dashboards that are stale (no views), broken (reports reference deleted properties), or duplicated.

Metadata skill: audit only, no Baseloop, no writes.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-cleanup-dashboards/{date}/
  audit.csv
  summary.md
```

## Prerequisites

- HubSpot MCP connected (must support dashboard reading).

## What it does NOT do

- Does not modify or archive dashboards.
- Does not flag default HubSpot seeded dashboards.

Private/internal distribution only.
