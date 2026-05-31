# hubspot-cleanup-workflows

Find HubSpot workflows that are dead, conflicting, broken, or duplicated. Produce a CSV of cleanup candidates for the user to act on in HubSpot's UI.

Metadata skill: audit only, no Baseloop, no writes.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-cleanup-workflows/{date}/
  audit.csv
  summary.md       # workflow conflicts surfaced first (most dangerous)
```

## Prerequisites

- HubSpot MCP connected (must support workflow reading).

## What it does NOT do

- Does not modify or archive workflows.
- Does not flag draft-status workflows.

Private/internal distribution only.
