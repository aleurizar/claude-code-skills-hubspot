# hubspot-cleanup-roadmap

Turn a `hubspot-audit` output into a prioritized fix plan with waves, dependencies, and per-skill execution pointers.

Metadata skill: audit only, no Baseloop, no writes.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-cleanup-roadmap/{date}/
  audit.csv        # ordered work list
  summary.md       # plan with waves and per-skill pointers
```

## Prerequisites

- HubSpot MCP connected.
- A prior `hubspot-audit` run (the skill reads its output).

## What it does NOT do

- Does not write to HubSpot.
- Does not auto-trigger remediation skills.

Private/internal distribution only.
