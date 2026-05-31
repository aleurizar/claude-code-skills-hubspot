# hubspot-suppress-unsubscribers

Find HubSpot contacts who unsubscribed (`hs_email_optout = true`) but are still flagged `hs_marketable_status = marketing`. Propagate the suppression through a human-approved Baseloop workflow.

This is the single highest-leverage compliance hygiene skill in the pack. An opted-out contact still flagged marketable is a CAN-SPAM/GDPR risk, a billing waste, and a reporting distortion.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-suppress-unsubscribers/{date}/
  audit.csv
  summary.md        # divergent-contact count + oldest divergence + per-country breakdown
  baseloop.url
```

## Prerequisites

- HubSpot MCP connected.
- Baseloop MCP connected.
- HubSpot connected on the Baseloop side.

## What it deliberately does NOT do

- Does not write to HubSpot without your approval.
- Does NEVER write `hs_email_optout = false` (re-subscribing requires explicit consent).
- Does not delete records.

Private/internal distribution only.
