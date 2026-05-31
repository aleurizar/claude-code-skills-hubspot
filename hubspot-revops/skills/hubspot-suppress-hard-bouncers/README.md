# hubspot-suppress-hard-bouncers

Find HubSpot contacts that have hard-bounced. Suppress their marketable status to protect sender reputation and stop billing waste. Every write goes through human approval in Baseloop.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-suppress-hard-bouncers/{date}/
  audit.csv
  summary.md        # bouncer count + projected marketable-contact reduction + deliverability note
  baseloop.url
```

## Prerequisites

- HubSpot MCP connected.
- Baseloop MCP connected.
- HubSpot connected on the Baseloop side.

## Install

Download `hubspot-suppress-hard-bouncers.skill` from Releases, extract it under `~/.claude/skills/`, then ask Claude Code to suppress hard bouncers.

## What it deliberately does NOT do

- Does not write to HubSpot without your approval.
- Does not auto-suppress customers (they might have changed domains; flag for the AM).
- Does not touch already-unsubscribed contacts.
- Does not delete records.

Private/internal distribution only.
