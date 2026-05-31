# hubspot-populate-company-names

Find HubSpot companies with missing or junk names (blank, equal to domain, just "Inc"). Propose corrections via Baseloop AI enrichment with per-row human approval before any write.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-populate-company-names/{date}/
  audit.csv
  summary.md       # total junk-name companies + how many are enrichable
  baseloop.url
```

## Prerequisites

- HubSpot MCP connected.
- Baseloop MCP connected with at least one company-enrichment / web-research action installed.
- HubSpot connected on the Baseloop side.

## What it deliberately does NOT do

- Does not write to HubSpot without your approval.
- Does not invent names for companies with no domain (flagged `review`).
- Does not overwrite existing valid names — only proposes for missing/junk values.

Private/internal distribution only.
