# hubspot-normalize-geo-values

Standardize country and state values across HubSpot contacts and companies (e.g., "US" / "USA" / "United States" all map to your canonical form). Writes go through a human-approved Baseloop workflow.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-normalize-geo-values/{date}/
  audit.csv
  summary.md
  baseloop.url
```

## Configurable

- **Canonical form for countries**: full names ("United States") or ISO-2 codes ("US"). Default: full names.
- **Canonical form for states**: full names or codes. Default: codes.

## Prerequisites

- HubSpot MCP connected.
- Baseloop MCP connected.
- HubSpot connected on the Baseloop side.

## What it deliberately does NOT do

- Does not write to HubSpot without your approval.
- Does not normalize empty values (run a populate-* skill first).
- Does not touch non-US state values without a per-country mapping (configurable).

Private/internal distribution only.
