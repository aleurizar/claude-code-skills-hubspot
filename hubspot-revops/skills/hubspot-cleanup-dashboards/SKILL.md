---
name: hubspot-cleanup-dashboards
description: Identify HubSpot dashboards that are stale (nobody views them), broken (reports reference deleted properties), or duplicated. Audit-only metadata skill; user archives in HubSpot's UI based on the report. Use this skill whenever the user mentions dashboard sprawl, stale dashboards from former employees, broken reports, "we have 40 dashboards and people only use 5", or routine reporting housekeeping — even if they don't say "cleanup-dashboards" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: metadata
---

# HubSpot Cleanup Dashboards

Find HubSpot dashboards that are stale, broken, or duplicated. Produce a CSV of cleanup candidates for the user to act on in HubSpot's UI.

## What this skill does

1. Pull every dashboard + its reports via the HubSpot MCP.
2. Check view counts (last 90 days), report validity, sharing visibility.
3. Classify each dashboard: ACTIVE, STALE, BROKEN, DUPLICATE.
4. Produce `audit.csv` + `summary.md`.

## Before you start

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight. The HubSpot MCP variant must support dashboard reading; degrade if not (note in `summary.md`).

## Step 1 — Pull dashboards + reports

```
dashboard_id, name, owner_user_id (active?),
shared_with (users, teams, "everyone"),
report_count, report_list (id, type, config_summary),
created_at, updated_at, last_viewed_at, view_count_90d
```

For each report on each dashboard:

```
report_id, name, source_object (contact/company/deal/etc.),
properties_referenced (any deleted?),
filter_definitions (any reference deleted lists/owners?)
```

## Step 2 — Per-dashboard checks

- **STALE**: `view_count_90d == 0` AND `updated_at > 6 months ago` AND owner is not a customer-facing executive (CEO, CMO, VP dashboards stay even if quiet).
- **BROKEN**: any report on the dashboard references a deleted property, list, or filter target.
- **DUPLICATE**: another dashboard has 80%+ overlapping report titles.
- **ACTIVE**: anything else.

## Step 3 — Score and write outputs

| Classification    | Score  | Action  |
|-------------------|--------|---------|
| BROKEN            | HIGH   | review  |
| STALE             | MEDIUM | archive |
| DUPLICATE         | MEDIUM | review  |
| ACTIVE            | (skip — not in CSV)        |

CSV columns per shared convention plus:
`dashboard_name, owner_name, view_count_90d, broken_reports (list), duplicate_of (if any), shared_scope`.

`summary.md` headline: total dashboards + cleanup-candidate count + per-classification breakdown.

## Step 4 — Hand off

```
Audit complete. Open HubSpot → Reports → Dashboards.
Top priorities: {N broken dashboards} (reports silently fail), {M stale}.
Default HubSpot dashboards ("Sales Overview", etc.) skipped.
```

## Edge cases

- **Owner deactivated, but dashboard shared widely**: don't archive — others use it. Suggest reassigning ownership instead.
- **Quarterly-use dashboards**: an exec-team dashboard might have 0 views in a 90-day window but be opened for the next QBR. Skip if shared with executives.
- **Default HubSpot dashboards**: skip these (Sales Overview, Marketing Performance, etc.). They're seeded and can't be deleted anyway.

## Why this matters

Dashboard sprawl makes the reports tab unusable. New team members can't find the "right" dashboard. Stale dashboards with broken reports actively mislead (a broken funnel report still shows numbers, just wrong ones). The skill scoped to "are people actually looking at these" + "do the reports work" finds 60-80% of dashboards safely archivable on most portals.
