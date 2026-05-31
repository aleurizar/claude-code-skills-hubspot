# hubspot-setup-engagement-suppression

Build an always-on Baseloop workflow that flags HubSpot contacts for marketable-status suppression once they cross the engagement-decay threshold (default: 12 months silent). Replaces quarterly ghost-contact cleanups with a 10-minute weekly review.

Always-on sibling of `hubspot-suppress-ghost-contacts`.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-setup-engagement-suppression/{date}/
  audit.csv
  summary.md       # setup-and-runbook
  baseloop.url
```

## Configurable

- **Silence threshold**: default 12 months.
- **Run cadence**: default weekly.

## Prerequisites

- HubSpot MCP connected.
- Baseloop MCP connected with scheduling support.
- HubSpot connected on the Baseloop side.

## What it deliberately does NOT do

- Does not suppress without your approval.
- Does not touch customers, contacts with open deals, or contacts in active sequences.
- Does not auto-unsuppress re-engaged contacts (compliance: requires explicit consent).

Private/internal distribution only.
