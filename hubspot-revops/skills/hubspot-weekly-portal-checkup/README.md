# hubspot-weekly-portal-checkup

A 5-minute weekly health report for a HubSpot portal. Counts of bouncers, orphan records, lifecycle-stuck contacts, broken lists/forms/workflows — compared against last week.

Metadata skill: audit only, no Baseloop, no writes.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-weekly-portal-checkup/{date}/
  summary.md       # one-page digest with deltas vs last week
```

No CSV — this is a roll-up, not a backlog.

## Prerequisites

- HubSpot MCP connected.

## What it does NOT do

- Does not write to HubSpot.
- Does not auto-trigger remediation skills (suggests them; you decide).

Private/internal distribution only.
