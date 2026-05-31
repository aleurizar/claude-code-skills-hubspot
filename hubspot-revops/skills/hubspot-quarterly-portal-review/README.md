# hubspot-quarterly-portal-review

A full quarterly review of a HubSpot portal — every hygiene axis, trended against last quarter, with a prioritized roadmap and presentation-ready exec summary.

Heavier sibling of `hubspot-weekly-portal-checkup`.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-quarterly-portal-review/{date}/
  audit.csv        # full backlog across all axes
  summary.md       # exec-ready deck-style report (Now / Soon / Later / Watch tiers)
```

## Prerequisites

- HubSpot MCP connected.

## What it does NOT do

- Does not write to HubSpot.
- Does not auto-trigger remediation skills.

Private/internal distribution only.
