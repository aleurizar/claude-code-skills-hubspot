# hubspot-estimate-cleanup-roi

Calculate time and revenue impact per cleanup recommendation. Turns "this is high impact" into dollar numbers grounded in your portal's actual marketable count, ACV, and rep cost.

Metadata skill: audit only, no Baseloop, no writes.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-estimate-cleanup-roi/{date}/
  audit.csv        # per-finding ROI breakdown with formula + inputs
  summary.md       # business case with total annual value
```

## Prerequisites

- HubSpot MCP connected.
- A prior `hubspot-audit` or `hubspot-cleanup-roadmap` run.

## Configurable

- HubSpot Marketing Hub tier + cost per marketable contact.
- Fully-loaded AE/SDR cost.
- Average ACV (auto-derived from closed-won if not provided).

## What it does NOT do

- Does not write to HubSpot.
- Does not inflate heuristic numbers (clearly labels HARD vs HEURISTIC estimates).

Private/internal distribution only.
