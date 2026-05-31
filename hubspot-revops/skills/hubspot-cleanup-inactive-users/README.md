# hubspot-cleanup-inactive-users

Find HubSpot users (seats) who are inactive, dormant, or deactivated but still owning records. License audit framing for renewal-season planning.

Metadata skill: audit only, no Baseloop, no writes. Run `hubspot-reassign-orphan-records` afterward to reassign owned records.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## Output

```
./outputs/hubspot-cleanup-inactive-users/{date}/
  audit.csv
  summary.md       # projected seat savings
```

## Prerequisites

- HubSpot MCP connected (last-login data requires Super Admin scope).

## What it does NOT do

- Does not deactivate users.
- Does not flag partner / view-only / service-account seats as INACTIVE.

Private/internal distribution only.
