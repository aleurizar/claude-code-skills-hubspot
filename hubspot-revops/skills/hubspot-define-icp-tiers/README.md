# hubspot-define-icp-tiers

Generate ICP tier definitions from your closed-won deal patterns. Review tier rules in Baseloop before any tagging or list creation fires.

Sibling of `gtm-icp-definition` (the broader ICP-document skill). This one focuses on the tighter output of 3-5 tier rules.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-define-icp-tiers/{date}/
  audit.csv         # the proposed tier rules
  summary.md        # supporting evidence — industry/size/geo distributions
  baseloop.url
```

## Configurable

- **Time window for closed-won deals**: default 12 months.
- **Number of tiers**: default 3.

## Prerequisites

- HubSpot MCP connected.
- Baseloop MCP connected.
- HubSpot connected on the Baseloop side.

## What it deliberately does NOT do

- Does not write to HubSpot without your approval.
- Does not propose tiers from <25 deals (surfaces sample-size caveats).
- Does not invent firmographics — uses medians, never means, to avoid outlier skew.

Private/internal distribution only.
