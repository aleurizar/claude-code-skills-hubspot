---
name: hubspot-cleanup-deal-pipelines
description: Identify HubSpot deal pipelines that are unused, contain dead stages (no deals ever moved through), or duplicate other pipelines. Audit-only metadata skill; user fixes in HubSpot's UI. Use this skill whenever the user mentions pipeline cleanup, dead deal stages, "we have 8 pipelines and use 3", obsolete pipelines from legacy product lines, or routine pipeline housekeeping — even if they don't say "cleanup-deal-pipelines" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: metadata
---

# HubSpot Cleanup Deal Pipelines

Find HubSpot deal pipelines and stages that are unused or duplicated. Produce a CSV of cleanup candidates.

## What this skill does

1. Pull every deal pipeline + its stages via the HubSpot MCP.
2. Count deals per stage; check for dead stages (no deals ever) and dead pipelines (no deals created in 12+ months).
3. Classify each pipeline/stage.
4. Produce `audit.csv` + `summary.md`.

## Before you start

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight. Confirm scope.

## Step 1 — Pull pipelines + stages

```
pipeline_id, name,
stage_id, stage_label, stage_order, stage_probability,
deal_count_in_stage (currently),
total_deals_passed_through (historical, if available)
```

Plus per pipeline:

```
total_pipeline_deal_count, deals_created_last_12_months,
last_deal_close_date
```

## Step 2 — Classify

**Pipeline level:**
- **DEAD_PIPELINE**: 0 deals created in last 12 months AND no open deals AND not the default pipeline.
- **STALE_PIPELINE**: < 5 deals created in last 12 months AND not default.
- **DUPLICATE_PIPELINE**: stage set matches another pipeline's >80% AND name suggests overlap.
- **ACTIVE_PIPELINE**: anything else.

**Stage level (for pipelines that aren't DEAD/STALE):**
- **DEAD_STAGE**: 0 deals currently AND no deals passed through in last 12 months.
- **ORPHAN_STAGE**: stage is in the pipeline but not in any active workflow / report.
- **ACTIVE_STAGE**: anything else.

## Step 3 — Score and write outputs

| Classification         | Score  | Action  |
|------------------------|--------|---------|
| DEAD_PIPELINE          | HIGH   | archive |
| DEAD_STAGE             | MEDIUM | archive |
| DUPLICATE_PIPELINE     | MEDIUM | review  |
| STALE_PIPELINE         | LOW    | review  |
| ORPHAN_STAGE           | LOW    | review  |
| ACTIVE_*               | (skip)                     |

CSV columns per shared convention plus:
`pipeline_name, scope (pipeline | stage), stage_label (if stage), deal_count, last_deal_date, duplicate_of (if any), notes`.

`summary.md` headline: total pipelines + dead pipeline count + total stages + dead stage count. Per-pipeline summary table.

## Step 4 — Hand off

```
Audit complete. Open HubSpot → Settings → Pipelines.
Top priorities: {N dead pipelines}. Note: HubSpot won't let you delete a pipeline with deals in it — archive instead, or move deals first.
```

## Edge cases

- **The default pipeline** can't be deleted; flag only stages within it.
- **Pipelines for retired product lines**: the user knows this; archiving is safe but irreversible (HubSpot keeps deals but they become hard to find). Surface explicitly.
- **New pipelines** (created in last 6 months) with low counts: don't flag — they're ramping.
- **Multi-tenant org pipelines** (one pipeline per business unit): a pipeline with no deals in 12 months might still be the active pipeline for a small business unit. Cross-check ownership before flagging.

## Why this matters

Deal pipelines are the structural backbone of revenue reporting. Wrong pipeline architecture distorts every funnel report. Dead stages waste rep clicks. Duplicate pipelines split historical reporting. Most teams accumulate pipelines as products launch and never retire the obsolete ones — the skill makes the cleanup possible by surfacing exactly what's dead vs alive.
