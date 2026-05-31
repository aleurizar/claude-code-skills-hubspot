---
name: hubspot-quarterly-portal-review
description: Run a full quarterly review of a HubSpot portal — comprehensive health audit, trend lines across all hygiene axes, prioritized remediation roadmap, and presentation-ready exec summary. Heavier-weight sibling of hubspot-weekly-portal-checkup. Audit-only; user runs individual remediation skills next. Use this skill whenever the user mentions quarterly portal review, QBR preparation, board-meeting CRM hygiene slides, end-of-quarter cleanup planning, or "do a full review of the HubSpot state" — even if they don't say "quarterly" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: metadata
---

# HubSpot Quarterly Portal Review

A comprehensive quarterly health audit of a HubSpot portal. Trend lines, prioritized roadmap, presentation-ready exec summary.

Heavier-weight sibling of `hubspot-weekly-portal-checkup`. Run the weekly for ongoing check-ins; run this once a quarter for the deeper review.

## What this skill does

1. Run every audit-axis check (depth + duration trends, not just counts).
2. Compare against the last quarter's run.
3. Produce `audit.csv` (full backlog across all axes) + `summary.md` (exec deck-ready).
4. Recommend a prioritized fix list with ROI estimates.

## Before you start

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight. Confirm scope:

> I'll run a full quarterly review — all hygiene axes, trended against last quarter, with a prioritized roadmap and a presentation-ready summary. ~5-10 minutes to run. Sound good?

## Step 1 — Run every health check

Aggregate the same counters as `hubspot-weekly-portal-checkup`, plus:

- **Duplicate companies count** — a quick estimate (group-by-domain).
- **Duplicate contacts count** — quick estimate (group-by-normalized-email).
- **Missing-firmographic counts** (no industry, no employees, no country).
- **Lifecycle distribution** — counts per stage, compared to last quarter.
- **Deal velocity** — median days from create to close, last quarter vs prior.
- **List inventory health** — count by classification (ACTIVE / STALE / EMPTY / BROKEN / DUPLICATE).
- **Form / workflow / dashboard inventory health** — counts active vs candidate-for-cleanup.

## Step 2 — Compute trends

Compare against the last quarter's `summary.md` (if exists). Surface notable shifts: hygiene improving / deteriorating, marketable count trajectory, deal velocity changes.

## Step 3 — Prioritize remediation

Apply a simple impact × effort ranking:

| Tier | Pattern                                                                          |
|------|----------------------------------------------------------------------------------|
| Now   | High impact, low effort. Examples: suppress-unsubscribers (compliance + billing), reassign-orphan-records (sales unblock). |
| Soon  | High impact, medium effort. Examples: dedupe-companies, repair-lifecycle-stages. |
| Later | Medium impact, low effort. Examples: cleanup-lists, cleanup-forms.               |
| Watch | Low-priority deltas to monitor before acting.                                    |

## Step 4 — Write outputs

```
./outputs/hubspot-quarterly-portal-review/{YYYY-MM-DD-HHMM}/
  audit.csv         # one row per identified issue across all axes
  summary.md        # exec-ready deck-style report
```

`audit.csv` columns per shared convention plus:
`axis (bouncers | orphans | lifecycle | dedupe | enrichment | metadata), axis_specific_id, count, last_quarter_count, delta, suggested_skill`.

`summary.md` headline: "Portal health: {grade A-F}. {X} HIGH-priority issues, {Y} MEDIUM, {Z} LOW." Followed by:

1. **Now (act this week)**: 3-5 highest-impact items with one-line rationale.
2. **Soon (act this quarter)**: 5-10 medium-priority items.
3. **Later (next quarter)**: housekeeping items.
4. **Trends**: what's improving, what's deteriorating.
5. **What's stable**: areas of the portal that are healthy.

## Edge cases

- **Portal under 6 months old**: insufficient history for trends; skill produces a snapshot rather than a trend report. Surface explicitly.
- **Portal mid-migration** (recently imported from another CRM): hygiene is going to look terrible. The report should call out the migration as the cause if `createdate` distribution shows a recent spike.
- **Multi-portal organizations** (HubSpot accounts with multiple connected portals): the skill runs against one portal. The user runs it per portal and aggregates.

## Why this matters

QBR season. RevOps needs a one-page board summary. Engineering teams need a prioritized backlog. CSMs need to know which hygiene work supports which renewals. The quarterly review produces all three from one source, grounded in the same numbers everyone is looking at.
