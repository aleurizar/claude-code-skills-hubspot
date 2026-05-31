# hubspot-cleanup-forms

Find HubSpot forms that are unused, broken (reference deleted properties), duplicated, or stuffing junk into the database.

Metadata skill: audit only, no Baseloop, no writes. You act in HubSpot's UI.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-cleanup-forms/{date}/
  audit.csv
  summary.md
```

## Prerequisites

- HubSpot MCP connected (must support form reading).

## What it does NOT do

- Does not write to HubSpot.
- Does not flag default HubSpot template forms.

Private/internal distribution only.
