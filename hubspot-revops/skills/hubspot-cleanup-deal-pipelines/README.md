# hubspot-cleanup-deal-pipelines

Find HubSpot deal pipelines that are unused, have dead stages, or duplicate other pipelines.

Metadata skill: audit only, no Baseloop, no writes.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-cleanup-deal-pipelines/{date}/
  audit.csv        # pipelines and stages, classified
  summary.md
```

## Prerequisites

- HubSpot MCP connected.

## What it does NOT do

- Does not modify or archive pipelines.
- Does not flag the default pipeline.

Private/internal distribution only.
