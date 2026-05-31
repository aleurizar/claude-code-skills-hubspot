# hubspot-populate-company-size

Find HubSpot companies with missing employee-count or annual-revenue values. Propose corrections via Baseloop AI enrichment with per-row human approval.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-populate-company-size/{date}/
  audit.csv
  summary.md
  baseloop.url
```

## Prerequisites

- HubSpot MCP connected.
- Baseloop MCP connected with a company-enrichment action installed.
- HubSpot connected on the Baseloop side.

## What it deliberately does NOT do

- Does not write to HubSpot without your approval.
- Does not invent values when sources are unavailable (low-disclosure jurisdictions, freelancers).
- Does not overwrite existing valid values.

Private/internal distribution only.
