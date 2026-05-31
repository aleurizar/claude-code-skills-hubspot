# hubspot-setup-new-contact-onboarding

Build an always-on Baseloop workflow that enriches every new HubSpot contact on arrival (job title, company size, industry, geo normalization). Builds once, runs forever.

Always-on sibling of the one-shot `hubspot-populate-*` skills.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-setup-new-contact-onboarding/{date}/
  audit.csv        # architecture description (configured components)
  summary.md       # setup-and-runbook including the HubSpot wiring step
  baseloop.url
```

## Prerequisites

- HubSpot MCP connected.
- Baseloop MCP connected with the relevant enrichment actions installed.
- HubSpot connected on the Baseloop side.
- You will manually wire a HubSpot "Contact created" workflow to POST to the Baseloop webhook (instructions in the runbook).

## What it deliberately does NOT do

- Does not write to HubSpot without your approval.
- Does not enrich already-populated fields.
- Does not reach back into existing contacts (run one-shot `hubspot-populate-*` skills for backfill).

Private/internal distribution only.
