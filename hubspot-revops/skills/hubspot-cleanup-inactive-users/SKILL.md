---
name: hubspot-cleanup-inactive-users
description: Identify HubSpot users (seats) who are inactive (no login in 90+ days, no ownership of recent records, deactivated but still owning records). Audit-only metadata skill; user takes action in HubSpot's user management UI. Use this skill whenever the user mentions inactive seats, user cleanup, seat audit before renewal, deactivated reps still owning records, license consolidation, or routine user housekeeping — even if they don't say "cleanup-users" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: metadata
---

# HubSpot Cleanup Inactive Users

Find HubSpot users who are inactive, no longer needed, or have left but still own records. Produce a CSV for the user to act on in HubSpot's user management UI.

Sibling-context: this skill identifies the *users*. To reassign their orphaned records, run `hubspot-reassign-orphan-records` separately.

## What this skill does

1. Pull every HubSpot user via the owners API + user-settings API.
2. Per user: check last login, last record activity, record ownership counts.
3. Classify: ACTIVE, DORMANT, INACTIVE, DEACTIVATED-WITH-RECORDS.
4. Produce `audit.csv` + `summary.md`.

## Before you start

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight. The user-settings API may require Super Admin scope; if not available, the skill produces a partial report (no login data).

## Step 1 — Pull users

```
user_id, email, first_name, last_name, role,
seat_type (paid_seat | view_only | partner),
team_id (if team feature enabled),
status (active | deactivated),
created_at, last_login (if accessible),
owned_contacts_count, owned_companies_count,
owned_deals_count, owned_workflows_count
```

## Step 2 — Classify

- **DEACTIVATED-WITH-RECORDS**: status = deactivated AND any owned record count > 0.
- **INACTIVE**: status = active AND `last_login > 90 days ago` AND no recent record activity.
- **DORMANT**: status = active AND `last_login > 30 days ago` AND `< 91 days ago`.
- **ACTIVE**: anything else.

## Step 3 — Score and write outputs

| Classification              | Score  | Action               |
|-----------------------------|--------|----------------------|
| DEACTIVATED-WITH-RECORDS    | HIGH   | reassign + audit     |
| INACTIVE                    | MEDIUM | deactivate or review |
| DORMANT                     | LOW    | watch                |
| ACTIVE                      | (skip — not in CSV)             |

CSV columns per shared convention plus:
`user_email, full_name, role, seat_type, status, last_login, owned_contacts, owned_companies, owned_deals, owned_workflows`.

`summary.md` headline: total paid seats + inactive count + projected seat savings if inactives are deactivated. License audit framing.

## Step 4 — Hand off

```
Audit complete. Open HubSpot → Settings → Users & Teams.
Top priorities: {N deactivated-with-records users}. Run `hubspot-reassign-orphan-records` to reassign their records before fully deleting them.
Inactive paid seats: {M}. Total potential annual savings at $X/seat: {M * X * 12}.
```

## Edge cases

- **Partner / agency users**: external accounts that log in occasionally. Don't flag INACTIVE if `seat_type = partner` (different cadence).
- **View-only seats**: low activity is normal; don't flag.
- **Recently created users not yet logged in**: skip if `created_at > now-30d`.
- **Service accounts** (integration users that don't log in but write via API): identify by email pattern (e.g., `*@api.acme.com`, `*-integration@`); skip from INACTIVE classification but include in the report as "API user" for awareness.

## Why this matters

User seats are a recurring cost. Most paid HubSpot plans charge per seat. Inactive seats are pure waste — easy to find with this audit, easy to deactivate manually. The DEACTIVATED-WITH-RECORDS category is more urgent: those records are orphan-eligible the moment the user is deactivated, and most teams never reassign them, so the records sit invisible to sales for years. The skill makes the renewal-season seat audit a one-shot operation.
