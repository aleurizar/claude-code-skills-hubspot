# hubspot-reassign-orphan-records

Find contacts, companies, and deals owned by deactivated HubSpot users. Propose new owners. Approve reassignments in Baseloop before any write hits HubSpot.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-reassign-orphan-records/{date}/
  audit.csv         # one row per orphan record, scored HIGH/MEDIUM/LOW
  summary.md        # per-deactivated-user breakdown + routing strategy used
  baseloop.url
```

## Routing strategies

The skill asks you which routing strategy to use:
1. Round-robin across all active reps.
2. Round-robin within the deactivated rep's team (requires team info).
3. To a named successor (you supply the new owner).
4. To a single "unassigned pool" owner.

## Prerequisites

- HubSpot MCP connected (must support owners API).
- Baseloop MCP connected.

## What it deliberately does NOT do

- Does not write to HubSpot without your approval.
- Does not reassign customer accounts with active subscriptions (flagged for CS leadership review).
- Does not change record ownership for contacts created in the last 30 days.

Private/internal distribution only.
