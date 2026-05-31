---
name: hubspot-cleanup-workflows
description: Identify HubSpot workflows that are dead, conflicting, broken, or duplicated and recommend which to archive or fix. Audit-only metadata skill; user fixes in HubSpot's UI based on the report. Use this skill whenever the user mentions workflow sprawl, dead workflows, conflicting automations, workflows from former employees, broken workflow triggers, "we have 100 workflows and nobody knows what they do", or routine workflow housekeeping — even if they don't say "cleanup-workflows" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: metadata
---

# HubSpot Cleanup Workflows

Find HubSpot workflows that are dead, conflicting, broken, or duplicated. Produce a CSV of cleanup candidates for the user to act on in HubSpot's UI.

## What this skill does

1. Pull every workflow via the HubSpot MCP.
2. For each workflow, check enrollment rate (last 90 days), trigger validity, action targets, conflicts with other workflows.
3. Classify each: ACTIVE, INACTIVE_BUT_LIVE, DEAD, CONFLICTING, BROKEN, or DUPLICATE.
4. Produce `audit.csv` + `summary.md`.

## Before you start

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight (HubSpot MCP only).

## Step 1 — Pull workflows

For each workflow:

```
workflow_id, name, type (drip, contact-based, deal-based, etc.),
status (active | inactive | draft),
trigger_definition, action_count, action_list,
enrollment_count_last_90_days, total_enrollments,
created_at, updated_at, creator_user_id (deactivated?)
```

## Step 2 — Per-workflow checks

- **DEAD**: status = active OR inactive AND no enrollments in last 90 days AND no recent edits.
- **INACTIVE_BUT_LIVE**: status = inactive (HubSpot still keeps it around; counts against the workflow limit on some plans).
- **BROKEN**: trigger or action references a deleted property, list, or owner; OR creator is a deactivated user.
- **CONFLICTING**: two active workflows have overlapping triggers AND opposing actions (one sets `lifecyclestage = lead`, the other sets it to `customer` for the same condition). The skill detects this by pairwise comparing active workflows with same-object triggers.
- **DUPLICATE**: two workflows with 90%+ trigger + action overlap.
- **ACTIVE**: anything else, status = active.

## Step 3 — Score and write outputs

| Classification        | Score  | Action  |
|-----------------------|--------|---------|
| CONFLICTING           | HIGH   | review  |
| BROKEN                | HIGH   | review  |
| DEAD                  | MEDIUM | archive |
| INACTIVE_BUT_LIVE     | LOW    | archive |
| DUPLICATE             | MEDIUM | review  |
| ACTIVE                | (skip — not in CSV)        |

CSV columns per shared convention plus:
`workflow_name, type, status, enrollments_90d, conflicts_with (if any), broken_reference (if any), duplicate_of (if any), creator_user_id, creator_active`.

`summary.md` headline: total workflows + cleanup-candidate count + per-classification breakdown. Top 5 conflicts (most dangerous), top 5 broken, top 10 to archive.

## Step 4 — Hand off

```
Audit complete. Open HubSpot → Automation → Workflows.
Top priorities: {N conflicts} (these may be producing contradictory data; fix first), {M broken workflows} (these silently fail).
```

## Edge cases

- **Workflows triggered by external integrations** (Zapier, Make, Apollo): the skill sees them as "no native trigger" — flag separately, don't mark broken if the external integration is still active.
- **Conflict detection precision**: pairwise comparison can produce false positives if two workflows handle distinct user segments via filters not captured in the trigger summary. Surface as "possible conflict" rather than confirmed.
- **Status = draft**: skip; these are works-in-progress.
- **Native HubSpot workflows from a connected integration** (e.g., Sales Hub sequences, Marketing Hub email workflows): be conservative — flag only if clearly dysfunctional.

## Why this matters

Workflow sprawl is the silent CRM killer. Every duplicate workflow doubles the chance of a bug. Every conflict produces contradictory data that breaks reporting. Most teams have 100+ workflows by year two and can't tell which ones are load-bearing. The skill makes the question "which workflows are safe to delete?" answerable in 5 minutes.
