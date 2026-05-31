# hubspot-dedupe-contacts

Find duplicate contact records in HubSpot. Build a Baseloop workspace with per-row AI merge analysis and human approval before any merge fires.

Sibling skill of `hubspot-dedupe-companies` — same architecture, different pairing heuristics (email normalization with Gmail dot/alias handling, name+company, phone matching).

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-dedupe-contacts/{date}/
  audit.csv         # one row per pair, scored HIGH/MEDIUM/LOW
  summary.md        # pair count + projected contact-count reduction + top 10 examples
  baseloop.url
```

## Prerequisites

- HubSpot MCP connected.
- Baseloop MCP connected.
- HubSpot connected on the Baseloop side.

## What it deliberately does NOT do

- Does not write to HubSpot without your approval.
- Does not auto-merge pairs where one side is a customer and the other isn't.
- Does not auto-merge pairs with open deals on either side.

Private/internal distribution only.
