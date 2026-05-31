# hubspot-populate-industries

Find HubSpot companies with missing industry values. Propose corrections via Baseloop AI enrichment, constrained to your portal's industry enum, with per-row human approval before any write.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-populate-industries/{date}/
  audit.csv
  summary.md
  baseloop.url
```

## Prerequisites

- HubSpot MCP connected.
- Baseloop MCP connected with at least one company-enrichment action installed.
- HubSpot connected on the Baseloop side.

## What it deliberately does NOT do

- Does not write to HubSpot without your approval.
- Does not invent industry values outside your portal's enum.
- Does not overwrite existing valid industries.

Private/internal distribution only.
