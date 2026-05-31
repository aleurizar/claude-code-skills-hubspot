# hubspot-tier-target-accounts

Score every company in HubSpot against your ICP tier definitions and write the tier back to a custom property via a human-approved Baseloop workflow.

Typically run after `hubspot-define-icp-tiers`.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-tier-target-accounts/{date}/
  audit.csv
  summary.md
  baseloop.url
```

## Prerequisites

- HubSpot MCP connected.
- Baseloop MCP connected.
- HubSpot connected on the Baseloop side.
- Either: prior `hubspot-define-icp-tiers` run, OR you paste tier rules into the skill.

## What it deliberately does NOT do

- Does not write to HubSpot without your approval.
- Does not auto-demote existing tiered companies — surfaces demotions as MEDIUM and requires explicit approval per row.
- Does not tier companies with missing firmographics (flags as `outside_icp` with reason).

Private/internal distribution only.
