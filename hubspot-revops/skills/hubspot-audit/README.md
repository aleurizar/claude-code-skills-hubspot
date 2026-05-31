# hubspot-audit

A comprehensive one-shot scan of a HubSpot portal. Aggregates findings from every hygiene axis into a single ranked report. **Start here** when running the pack for the first time.

Metadata skill: audit only, no Baseloop, no writes.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

Generic requests like "Audit my HubSpot" start with a short scoping questionnaire before any portal queries run. The user can pick full sweep, data hygiene only, or metadata only; skip noisy axes; choose the report audience; and name any current portal concern.

## Output

```
./outputs/hubspot-audit/{date}/
  audit.csv        # one row per finding across all axes
  summary.md       # scope, audience, portal grade + top 10 fix-now items
```

## Prerequisites

- HubSpot MCP connected.

## What comes next

After running this, the recommended next step is `hubspot-cleanup-roadmap` (sequences findings into waves) and/or `hubspot-estimate-cleanup-roi` (attaches dollar numbers).

## What it does NOT do

- Does not write to HubSpot.
- Does not build any Baseloop workflows (that happens in the per-skill remediation runs).

Private/internal distribution only.
