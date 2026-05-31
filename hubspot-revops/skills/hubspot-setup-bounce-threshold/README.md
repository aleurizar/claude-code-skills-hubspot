# hubspot-setup-bounce-threshold

Build an always-on Baseloop workflow that auto-suppresses HubSpot contacts after they cross a hard-bounce threshold (default: first hard bounce). Near-real-time deliverability protection with human approval on every write.

Always-on sibling of `hubspot-suppress-hard-bouncers`.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-setup-bounce-threshold/{date}/
  audit.csv
  summary.md       # setup-and-runbook
  baseloop.url
```

## Configurable

- **Threshold rule**: first hard bounce (default) or N bounces in a window.
- **Run cadence**: default daily; alternative hourly.

## Prerequisites

- HubSpot MCP connected.
- Baseloop MCP connected with scheduling.
- HubSpot connected on the Baseloop side.

## What it deliberately does NOT do

- Does not suppress without your approval.
- Does not auto-suppress customers (separate review queue for AM/CS).
- Does not silence mail-provider outage events (surfaces alerts instead).

Private/internal distribution only.
