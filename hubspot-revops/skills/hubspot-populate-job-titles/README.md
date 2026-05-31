# hubspot-populate-job-titles

Find HubSpot contacts with missing or junk job titles. Propose corrections via Baseloop person-enrichment (LinkedIn-style lookup) with per-row human approval.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-populate-job-titles/{date}/
  audit.csv
  summary.md
  baseloop.url
```

## Prerequisites

- HubSpot MCP connected.
- Baseloop MCP connected with a person-enrichment action installed.
- HubSpot connected on the Baseloop side.

## What it deliberately does NOT do

- Does not write to HubSpot without your approval.
- Does not invent titles for contacts with no email or company context.
- Does not overwrite existing valid titles.

Private/internal distribution only.
