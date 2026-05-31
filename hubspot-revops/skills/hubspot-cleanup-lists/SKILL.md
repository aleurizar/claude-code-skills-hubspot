---
name: hubspot-cleanup-lists
description: Identify HubSpot lists that are stale, empty, broken, or duplicated and recommend which to archive or delete. Audits every list in the portal, cross-references workflow and campaign usage, classifies each list by status, and produces a CSV plus markdown report — never writes to HubSpot. The user does the cleanup in HubSpot's UI from the recommended action list. Use this skill whenever the user mentions stale HubSpot lists, list cleanup, too many lists, list picker hard to navigate, broken smart lists, lists with deleted properties, duplicate lists, old webinar lists, archive-eligible lists, or a quarterly portal cleanup that should start with lists — even if they don't say "cleanup-lists" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: metadata
---

# HubSpot Cleanup Lists

Identify HubSpot lists that are stale, empty, broken, or duplicated. Recommend which to archive or delete. The user does the cleanup manually in HubSpot's UI.

This is the **canonical metadata-skill template** in the HubSpot RevOps pack. Metadata skills audit HubSpot's configuration layer (lists, forms, workflows, dashboards, properties) and produce reports — they do NOT build Baseloop workflows. Baseloop does not manage HubSpot's UI metadata, and forcing it to would be wrong. The honest split is what makes the pack credible.

## What this skill does

1. Read every list from HubSpot via the HubSpot MCP.
2. For each list, check whether it's referenced by any active workflow or campaign.
3. Classify each list as ACTIVE, STALE, EMPTY, BROKEN, DUPLICATE, or TEST.
4. Produce `audit.csv` and `summary.md` with the recommended action per list.
5. Tell the user where in HubSpot's UI to do the cleanup.

The skill does NOT write to HubSpot. There is no Baseloop workflow. Cleanup happens in HubSpot directly because list management is a configuration task, not a data task.

## Before you start (read once)

- `references/_shared-architecture-overview.md` — the three-actor model, including why metadata skills don't go through Baseloop.
- `references/_shared-hubspot-data-model.md` — list types (static, dynamic, smart) and their semantics.
- `references/_shared-revops-rules.md` — never auto-recommend touching default HubSpot lists.
- `references/_shared-output-conventions.md` — required CSV columns and `summary.md` structure.

## Step 0 — Discovery & pre-flight

### 0.1 Pre-flight check

Verify the environment. Halt and tell the user what to fix if any check fails.

- **HubSpot MCP** connected. Must support: list reading, workflow reading, campaign reading. Tool names vary; discover what's installed.
- **Baseloop MCP** is NOT required for this skill. Metadata skills produce a report only.

If the HubSpot MCP variant doesn't support reading workflows or campaigns, the skill can still produce a useful classification — degrade gracefully by skipping the cross-reference check and noting it in `summary.md`. Tell the user upfront ("Your HubSpot MCP variant doesn't expose workflows; I can't tell which lists are referenced. I'll still classify by staleness and emptiness").

### 0.2 Scope summary

State what you're about to do and ask one confirmation:

> Here's what I'll do: scan every list in your HubSpot portal, check which are referenced by active workflows or campaigns, classify each as ACTIVE / STALE / EMPTY / BROKEN / DUPLICATE / TEST, and produce a CSV plus summary. No HubSpot writes. You do the actual archiving in HubSpot's UI from the recommended-action list. Sound good?

If the portal has 500+ lists, name the expected scan time.

## Step 1 — Pull lists from HubSpot

For each list, gather:

```
list_id, name, list_type (static | dynamic | smart),
created_at, updated_at,
size (member count), last_size_change_at,
creator_user_id, description,
filter_definition (for smart lists)
```

Paginate fully. Verify the total count matches HubSpot's reported total.

## Step 2 — Cross-reference workflows and campaigns

For each list:

- Call the workflow listing API and grep for the list ID in trigger criteria and action targets.
- Call the campaign / email listing API and grep for the list ID in audience definitions.
- Record `references_workflows: [ids]` and `references_campaigns: [ids]`.

If the MCP variant doesn't support either call, set the relevant column to `unknown` and surface the limitation in `summary.md`.

## Step 3 — Classify each list

Apply classifications in this order. First match wins.

| Classification | Conditions                                                                                       |
|----------------|--------------------------------------------------------------------------------------------------|
| TEST           | Name starts with `TEMP`, `TEST`, `tmp_`, `[TEST]`, or similar test markers (case-insensitive).   |
| BROKEN         | Smart or dynamic list with `filter_definition` referencing deleted properties or invalid criteria. |
| DUPLICATE      | Lists with identical normalized names (case-insensitive, whitespace-collapsed) AND 80%+ overlapping members. |
| EMPTY          | `size = 0` AND `created_at > 90 days ago`.                                                        |
| STALE          | `last_size_change_at > 12 months ago` AND not referenced by any workflow or campaign.            |
| ACTIVE         | Anything that doesn't match the above.                                                            |

### Exclusion rules

Skip the following from classification entirely:

- Lists created in the last 30 days (too new).
- HubSpot's default system lists (the seeded "All contacts", "Marketing contacts", etc.). These have known IDs and names — skip by both checks.
- Lists owned by deactivated users with `size = 0` get classified TEST instead of EMPTY only if name suggests test usage; otherwise EMPTY is still the right call.

## Step 4 — Write outputs

Per `references/_shared-output-conventions.md`. Default path:

```
./outputs/hubspot-cleanup-lists/{YYYY-MM-DD-HHMM}/
  audit.csv
  summary.md
```

No `baseloop.url` — this is a metadata skill, there's no workspace.

### audit.csv columns

Required prefix (per shared convention):
`hs_object_id`, `score`, `reason`, `recommended_action`

`hs_object_id` is the list ID. `recommended_action` is one of: `archive`, `review`.

Additional columns:

```
list_name, list_type, classification, member_count,
last_modified, references_workflows, references_campaigns,
broken_property (if BROKEN), duplicate_of (if DUPLICATE)
```

Severity mapping:

| Classification | `score` | `recommended_action` |
|----------------|---------|----------------------|
| TEST           | LOW     | archive              |
| BROKEN         | HIGH    | review               |
| DUPLICATE      | MEDIUM  | review               |
| EMPTY          | LOW     | archive              |
| STALE          | MEDIUM  | archive              |
| ACTIVE         | (omit)  | omit from CSV        |

ACTIVE lists are skipped from the CSV entirely — the audit's purpose is to surface candidates for action, not to enumerate the healthy ones. Their count is in `summary.md` for context.

### summary.md

Follow the shared template. Headline must include the total list count, the percentage that's actionable, and the top one or two categories by volume. Examples:

> Headline: "Scanned 642 lists. 287 (45%) are candidates for cleanup. 89 stale, 142 empty, 38 duplicates, 14 broken, 4 test artifacts. Archiving these will shrink the list picker by 45%."

Top sections:

- **Top 10 to archive** (largest member counts among STALE/EMPTY/DUPLICATE).
- **Top 5 to fix** (BROKEN, with the specific broken property named).
- **Duplicates worth investigating** (clusters where 3+ lists share a name).

Recommended action ends with a HubSpot UI deep link if the variant supplies the portal ID:

> Open https://app.hubspot.com/contacts/{portal_id}/objects/0-1/views/all/list to review.

If the portal ID isn't available, skip the deep link and just name the path (`Lists & Workflows → Lists`).

## Step 5 — Hand off to the user

Print:

```
Audit complete.

Scanned {N} lists.
  ACTIVE:    {n_active} (no action needed)
  STALE:     {n_stale}
  EMPTY:     {n_empty}
  DUPLICATE: {n_duplicate}
  BROKEN:    {n_broken}
  TEST:      {n_test}

Outputs:
  outputs/hubspot-cleanup-lists/{date}/audit.csv
  outputs/hubspot-cleanup-lists/{date}/summary.md

Next step: open HubSpot → Lists & Workflows → Lists, and archive
the candidates flagged in the CSV. Start with the top-10 by size.
```

This skill does NOT prompt the user to do anything in Baseloop. There is no workspace. The CSV is the work list; the cleanup happens in HubSpot directly.

## Edge cases & known gotchas

- **Static lists with members but unreferenced**: probably stale, but might be a manually-maintained working list a rep uses. Classification is STALE (`score: MEDIUM`, `recommended_action: archive`) with a `reason` of "static list, unreferenced, no membership change in 12+ months — confirm with the owner before archiving."
- **Smart lists with broken filters**: these silently fail (the list returns zero members because the filter is bad). Flag BROKEN with the specific property name in `broken_property` so the user can fix the filter rather than archive the list.
- **Default HubSpot lists** ("All Contacts" etc.): never flag. Hardcode the exclusion list of known default list names and check before classification.
- **Sales-owned lists** (e.g. AE saved-search lists): often look "stale" by member churn but are actively used. The skill can't distinguish — `reason` column on STALE rows explicitly says "confirm with the owner."
- **Portals with thousands of lists**: cross-referencing workflows and campaigns becomes the slow step. Cache results per portal session; don't re-fetch the workflow list for every classification iteration.

## Why this matters (RevOps reasoning)

HubSpot portals accumulate hundreds of one-off lists over time. Old webinar lists, abandoned campaign segments, broken smart lists from deleted properties, leftover audience experiments. The list picker in workflows and emails becomes unusable. Reporting gets confusing. The team can't find the list they need in 5 seconds, so they create yet another list, compounding the problem.

Cleaning this up pays back every time someone has to find a list. The skill's job is to make the "what should I archive?" decision instant: hand the user a CSV, sorted by archive-priority, with a one-sentence reason per row.
