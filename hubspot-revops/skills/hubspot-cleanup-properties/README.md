# hubspot-cleanup-properties

Find HubSpot custom properties that are unused, sparsely populated, duplicated, or broken. Frees up custom-property slots and shrinks the property picker.

Metadata skill: audit only, no Baseloop, no writes. You archive in HubSpot's settings UI.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-cleanup-properties/{date}/
  audit.csv
  summary.md       # per-object breakdown + remaining custom property budget
```

## Prerequisites

- HubSpot MCP connected.

## What it does NOT do

- Does not archive properties.
- Does not flag HubSpot-defined properties.
- Does not flag properties used by connected integrations (cross-checks references first).

Private/internal distribution only.
