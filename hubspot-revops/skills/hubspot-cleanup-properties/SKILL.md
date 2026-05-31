---
name: hubspot-cleanup-properties
description: Identify HubSpot custom properties that are unused, sparsely populated, duplicated, or broken (referenced by deleted lists/workflows). Audit-only metadata skill; user archives in HubSpot's UI based on the report. Use this skill whenever the user mentions custom property sprawl, unused properties, "the property picker is unusable", duplicate fields tracking the same thing, properties from former employees, or routine property housekeeping — even if they don't say "cleanup-properties" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: metadata
---

# HubSpot Cleanup Properties

Find custom properties on contacts, companies, and deals that are unused, sparsely populated, or duplicated. Produce a CSV of archive candidates.

## What this skill does

1. Pull every custom property on contacts, companies, and deals via the HubSpot MCP.
2. For each, check populated count, last modification, references from workflows / lists / forms / reports.
3. Classify: ACTIVE, SPARSE, UNUSED, DUPLICATE, ORPHAN.
4. Produce `audit.csv` + `summary.md`.

## Before you start

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight. Confirm scope.

## Step 1 — Pull properties per object type

```
property_name, label, object_type (contact|company|deal),
field_type (string, number, enum, datetime),
populated_count (records with non-null value),
total_records (for this object type),
populated_pct,
last_modified (any record where this property changed in last 90d?),
created_at (property creation date),
creator_user_id
```

## Step 2 — Cross-reference usage

For each property, search:

- Workflows: is the property in any trigger or action? `references_workflows: [ids]`.
- Lists: is the property in any list's filter definition? `references_lists: [ids]`.
- Forms: is the property mapped to any form field? `references_forms: [ids]`.
- Reports: is the property in any report config? `references_reports: [ids]`.

## Step 3 — Classify

- **UNUSED**: `populated_count == 0` AND `created_at > 90 days ago` AND no references.
- **SPARSE**: `populated_pct < 1%` AND `created_at > 6 months ago` AND no references.
- **ORPHAN**: creator is deactivated AND no references AND populated_pct < 5%.
- **DUPLICATE**: another property has the same field_type AND its label is 80%+ similar AND both are populated on the same records (likely tracking the same thing). e.g., `industry_v2` and `industry`.
- **ACTIVE**: anything else.

## Step 4 — Score and write outputs

| Classification | Score  | Action  |
|----------------|--------|---------|
| UNUSED         | HIGH   | archive |
| ORPHAN         | MEDIUM | archive |
| SPARSE         | MEDIUM | review  |
| DUPLICATE      | LOW    | review  |
| ACTIVE         | (skip — not in CSV)        |

CSV columns per shared convention plus:
`property_label, object_type, field_type, populated_pct, references_workflows, references_lists, references_forms, references_reports, creator_user_id, duplicate_of (if any)`.

`summary.md` headline: total custom properties + cleanup-candidate count per object type. Note: HubSpot has a custom property limit on some plans (most commonly 1,000 per object); the headline should call out remaining budget.

## Step 5 — Hand off

```
Audit complete. Open HubSpot → Settings → Properties.
Top priorities: {N unused properties} on {object_type}. Archive frees up custom-property slots.
DUPLICATE candidates need a human call — "industry" vs "industry_v2" might be intentional during a migration.
```

## Edge cases

- **Properties feeding into integrations**: a property may have 0% populated in HubSpot but be the destination for a sync from Salesforce / another system. Cross-check connected integrations before recommending archive.
- **Hidden properties** (used by HubSpot internal workflows): skip system properties. Distinguish via `hubspotDefined: true`.
- **Recently created sparse properties**: a new property created last month with 2% populated is normal early adoption — don't flag SPARSE if `created_at < 90 days ago`.
- **Properties that look duplicate but track different things** (`industry` for HubSpot's standard enum vs `industry_custom` for an internal taxonomy): the AI cannot tell intent; surface `duplicate_of` and the user decides.

## Why this matters

Custom property sprawl makes the property picker unusable. Reps can't find the field they need. Forms grow long with stale options. The HubSpot property limit becomes a constraint that blocks legitimate new properties. The skill is the quarterly accountability moment: every property defends its existence with a non-zero populated_pct AND/OR a real reference somewhere.
