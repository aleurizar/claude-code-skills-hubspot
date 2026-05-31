# hubspot-setup-smart-lists

Design the smart lists your funnel needs (engaged-MQLs, dormant-customers, tier-1-no-touch, hard-bouncer-queue, etc.) and create them via a human-approved Baseloop workflow.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-setup-smart-lists/{date}/
  audit.csv         # proposed lists, one row per list
  summary.md
  baseloop.url
```

## Prerequisites

- HubSpot MCP connected (must support list creation).
- Baseloop MCP connected.
- HubSpot connected on the Baseloop side.

## What it deliberately does NOT do

- Does not create lists without your approval.
- Does not propose tier-based lists if the `icp_tier` property doesn't exist (recommends `hubspot-define-icp-tiers` first).
- Does not propose lists with filters referencing deleted properties.

Private/internal distribution only.
