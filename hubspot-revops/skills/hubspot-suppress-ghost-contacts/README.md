# hubspot-suppress-ghost-contacts

Find HubSpot contacts with 12+ months of zero engagement. Suppress their marketable status through a human-approved Baseloop workflow.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-suppress-ghost-contacts/{date}/
  audit.csv
  summary.md        # ghost count + projected marketable-contact reduction + per-lifecycle breakdown
  baseloop.url
```

## Prerequisites

- HubSpot MCP connected.
- Baseloop MCP connected.
- HubSpot connected on the Baseloop side.

## Configurable

- **Silence threshold**: default 12 months. The skill asks once if you'd like a different value (6 conservative / 18 aggressive).

## What it deliberately does NOT do

- Does not write to HubSpot without your approval.
- Does not touch customers, evangelists, or contacts with open deals.
- Does not touch contacts in active sales sequences.
- Does not re-marketable previously suppressed contacts (compliance: requires explicit re-opt-in).

Private/internal distribution only.
