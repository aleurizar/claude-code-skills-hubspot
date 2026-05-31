# hubspot-cleanup-integrations

Find HubSpot integrations that are disconnected (auth failed), noisy (creating bad records), or dormant.

Metadata skill: audit only, no Baseloop, no writes.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-cleanup-integrations/{date}/
  audit.csv
  summary.md
```

## Prerequisites

- HubSpot MCP connected (integration listing may require Super Admin scope).

## What it does NOT do

- Does not disconnect integrations.
- Does not auto-recommend disconnecting bi-directional integrations (Salesforce sync, etc.).

Private/internal distribution only.
