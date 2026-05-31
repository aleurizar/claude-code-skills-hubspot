---
name: hubspot-weekly-portal-checkup
description: Produce a 5-minute weekly health report for a HubSpot portal — counts of new bouncers, new orphan records, lifecycle-stuck contacts, broken forms/workflows since last week. Audit-only; the user reviews the report and triggers individual remediation skills as needed. Use this skill whenever the user mentions weekly portal check-in, Monday CRM hygiene check, "what's been happening in HubSpot this week", routine portal health monitoring, or quick weekly review — even if they don't say "weekly checkup" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: metadata
---

# HubSpot Weekly Portal Checkup

A 5-minute weekly health report for a HubSpot portal. Counts of what's drifted since last week. Pointers to the remediation skills.

## What this skill does

1. Query HubSpot for the standard health-axis counters (bouncers, orphans, lifecycle mismatches, broken lists/forms/workflows).
2. Compare against last week's run (if available) to show deltas.
3. Produce `audit.csv` with one row per weekly counter plus a single-page `summary.md`.
4. Suggest which remediation skill(s) to run next.

## Before you start

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight (HubSpot MCP only; no Baseloop needed). Confirm scope:

> I'll run a 5-minute health checkup on your HubSpot portal and give you a one-page report comparing against last week. No HubSpot writes; no Baseloop workflow. Sound good?

## Step 1 — Gather counters

Run lightweight counting queries — don't pull full record properties, just counts:

- **New hard bouncers** in the last 7 days (filter on `hs_email_hard_bounce_reason` + `createdate` or `hs_lastmodifieddate`).
- **New orphan records** — owned by users deactivated in the last 7 days.
- **Stuck MQLs** — `lifecyclestage = mql` AND `hs_lifecyclestage_marketingqualifiedlead_date < 30 days ago` AND no SQL transition.
- **Closed-won not promoted** — contacts with `closed_won_deal` in last 7 days but `lifecyclestage != 'customer'`.
- **New unsubscribers still marketable** — `hs_email_optout = true` AND `hs_marketable_status = 'marketing'` AND `hs_email_optout_date` in last 7 days.
- **New empty lists** — created 7+ days ago, still 0 members.
- **Broken form-submission errors** (if accessible) — count from the last 7 days.
- **Marketable contact count** today vs last week.
- **New customer count** in last 7 days.
- **Total open deals** today vs last week.

## Step 2 — Compare to last week

If a previous run's `summary.md` exists in `./outputs/hubspot-weekly-portal-checkup/`, parse the counters and compute deltas. Otherwise, mark deltas as "(first run)".

## Step 3 — Write outputs

Path:

```
./outputs/hubspot-weekly-portal-checkup/{YYYY-MM-DD-HHMM}/
  audit.csv
  summary.md
```

`audit.csv` is a compact counter table, not a remediation backlog. Required columns per shared convention plus:
`axis, current_value, previous_value, delta, suggested_skill`.

Use `hs_object_id = axis` for counter rows because these are aggregate findings, not individual HubSpot records.

```markdown
# Weekly Portal Checkup — {date}

## Health snapshot
| Axis                          | Today        | Last week    | Δ            |
|-------------------------------|--------------|--------------|--------------|
| Marketable contacts            | 11,247       | 11,289       | -42          |
| New hard bouncers              | 18           | 12           | +6           |
| New orphan records              | 4            | 0            | +4           |
| Stuck MQLs (>30d, no SQL)       | 247          | 231          | +16          |
| Closed-won not promoted         | 3            | 1            | +2 ⚠️          |
| New unsubs still marketable     | 2            | 0            | +2 ⚠️          |
| New empty lists                  | 1            | 0            | +1           |
| New customers (week)            | 4            | 2            | +2 ✅          |
| Total open deals                 | 89           | 91           | -2           |

## What needs action this week
- 3 closed-won deals haven't been promoted to customer → run `hubspot-repair-lifecycle-stages`
- 4 new orphan records → run `hubspot-reassign-orphan-records`
- 2 unsubscribers still marketable → run `hubspot-suppress-unsubscribers`

## What's stable
- Marketable count drifted -42 (probably from existing always-on suppression).
- 18 new hard bouncers in line with the 30-day average (no provider outage detected).

## What to ignore this week
- Stuck MQLs grew by 16 — within noise. Watch next week before acting.
- New empty list is a one-off; auto-archives at 90 days if unused.
```

## Edge cases

- **First run** (no previous): deltas show "(first run)". The headline becomes a snapshot rather than a deltas report.
- **Large portals**: counter queries can be slow. Cache where Baseloop or HubSpot supports it; otherwise accept the 30-60 second runtime.
- **Calendar effects**: a Monday-after-holiday week shows different patterns than a normal week. The report doesn't auto-correct; the user reads with that context.

## Why this matters

The weekly checkup is the ritual that keeps RevOps from rediscovering the same hygiene issues every quarter. 5 minutes per week beats 5 days per quarter. The skill gives the user a single page they can scan in 60 seconds and decide whether to act now or batch with the next quarterly review.
