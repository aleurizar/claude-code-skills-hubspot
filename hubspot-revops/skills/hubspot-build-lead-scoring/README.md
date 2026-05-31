# hubspot-build-lead-scoring

Build a transparent rule-based lead scoring model from your historical HubSpot conversion data. Approve each rule's weight in Baseloop before the score writes back to a custom property.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-build-lead-scoring/{date}/
  audit.csv         # the proposed scoring rules
  summary.md        # lift analysis per signal + projected score distribution
  baseloop.url
```

## Configurable

- **Time window**: default 12 months.
- **Scoring style**: two-axis fit + behavior (default) or single composite 0-100.

## Prerequisites

- HubSpot MCP connected.
- Baseloop MCP connected with a compute action for the backfill.
- HubSpot connected on the Baseloop side.

## What it deliberately does NOT do

- Does not write to HubSpot without your approval of every rule.
- Does not derive rules from <25 supporting observations per signal (surfaces "directional only").
- Does not use opaque ML weights — rules are transparent and editable.

Private/internal distribution only.
