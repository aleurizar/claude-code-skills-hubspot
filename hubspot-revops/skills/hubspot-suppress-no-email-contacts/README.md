# hubspot-suppress-no-email-contacts

Find HubSpot contacts with no email address. Suppress them so they stop counting against marketable billing. Every write goes through human approval in Baseloop.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-suppress-no-email-contacts/{date}/
  audit.csv         # one row per contact, scored HIGH/MEDIUM/LOW
  summary.md        # projected marketable-contact reduction + monthly billing impact
  baseloop.url      # workspace URL
```

## Prerequisites

- HubSpot MCP connected.
- Baseloop MCP connected.
- HubSpot connected on the Baseloop side.

## Install

Download `hubspot-suppress-no-email-contacts.skill` from Releases, extract it under `~/.claude/skills/`, then ask Claude Code to suppress contacts with no email.

## What it deliberately does NOT do

- Does not write to HubSpot. Ever (without your approval).
- Does not touch customers, contacts with open deals, or contacts created in the last 30 days.
- Does not delete records — suppression sets `hs_marketable_status = non-marketing` (reversible).

Private/internal distribution only.
