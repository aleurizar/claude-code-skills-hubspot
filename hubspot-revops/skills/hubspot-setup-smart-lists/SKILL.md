---
name: hubspot-setup-smart-lists
description: Design and create the HubSpot smart lists your funnel needs (engaged-but-not-MQL, dormant-customers, tier-1-no-activity, ICP-fit-untouched) via Baseloop with human approval before any list is created. Audits the existing list inventory for gaps, proposes a small set of high-utility smart lists with filter definitions, and builds a Baseloop workspace where the user reviews each proposed list and approves the create action. Use this skill whenever the user mentions setting up smart lists, missing audience segments, "we don't have a list for X", funnel-stage lists, lifecycle-stage segments, or routine list-architecture work — even if they don't say "smart lists" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: data
---

# HubSpot Setup Smart Lists

Design the smart lists your funnel needs and create them via a human-approved Baseloop workflow. Replaces the manual "build the same 10 segments every quarter" task.

## What this skill does

1. Pull the existing list inventory.
2. Compare against a canonical "funnel-stage lists every B2B portal needs" template.
3. Propose new lists or fix broken ones with concrete filter definitions.
4. Produce `audit.csv` + `summary.md`.
5. Build a Baseloop workspace where each proposed list is its own row; user approves; HubSpot list create action fires.

## Before you start

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-baseloop-workflow-pattern.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight. Confirm scope:

> I'll audit your existing HubSpot smart lists, identify gaps against the standard B2B funnel-stage segments, and propose a set of lists to create. You approve each one in Baseloop before it's created. Sound good?

## Step 1 — Pull existing lists

Pull every list, normalize names (lowercase, collapse whitespace). Index by intent — match against keywords:

- "engaged", "active", "warm" → engagement segment
- "dormant", "stale", "cold" → re-engagement segment
- "MQL", "lead" → funnel-stage segment
- "tier 1", "tier 2", "tier 3" → ICP segment
- "customer", "expansion", "churn risk" → customer segment

## Step 2 — Compare against template

Canonical list set every B2B portal benefits from (each is a smart list with HubSpot filter definitions):

| List name                                | Definition (HubSpot filter sketch)                                       |
|-----------------------------------------|--------------------------------------------------------------------------|
| Engaged MQLs (Last 30 Days)              | `lifecyclestage = mql` AND `last_activity_date >= 30 days ago`           |
| Stale MQLs (>90 Days)                    | `lifecyclestage = mql` AND `last_activity_date < 90 days ago`            |
| SQLs by Owner                            | `lifecyclestage = sql` (one list, with owner filter views)               |
| Active Customers                         | `lifecyclestage = customer` AND `last_activity_date >= 90 days ago`      |
| Dormant Customers (Churn Risk)           | `lifecyclestage = customer` AND `last_activity_date < 180 days ago`      |
| Tier 1 ICP — No Recent Touch             | `icp_tier = 1` AND `notes_last_updated < 30 days ago`                    |
| Tier 1 ICP — Hot                         | `icp_tier = 1` AND `last_activity_date >= 7 days ago`                    |
| Hard Bouncers (Hygiene Queue)            | `hs_email_hard_bounce_reason notNull` AND `hs_marketable_status = marketing` |
| Opted-out but Marketable                 | `hs_email_optout = true` AND `hs_marketable_status = marketing`          |
| Recent New Logos (Last 30 Days)          | `lifecyclestage = customer` AND `hs_lifecyclestage_customer_date >= 30 days ago` |
| Webinar Attendees — Last Quarter         | placeholder — depends on portal's webinar property                       |

Skip a template list if the existing inventory has a near-equivalent (compare by intent + filter shape).

## Step 3 — Score gap items

| Condition                                                  | Score  | Action  |
|------------------------------------------------------------|--------|---------|
| Template list missing entirely                              | HIGH   | create  |
| Equivalent list exists but is broken (deleted property)     | MEDIUM | review  |
| Equivalent list exists but uses different filter definition | LOW    | review  |

## Step 4 — Write outputs

CSV columns per shared convention plus:
`proposed_list_name, list_type (always 'smart'), filter_definition_yaml, similar_existing_list (if any), reason_for_proposal`.

`summary.md` headline: "Proposing {N} new smart lists. Filling gaps in {categories}. {M} broken lists to fix."

## Step 5 — Build Baseloop workflow

| Field          | Value                                                                |
|----------------|----------------------------------------------------------------------|
| Workspace      | `HubSpot Setup — Smart Lists — {YYYY-MM-DD}`                         |
| Table          | `Proposed Smart Lists`, emoji `:clipboard:`                          |
| AI agent       | Skip — definitions are deterministic from the template.              |
| Approval       | Standard four-state enum, default `pending`.                         |
| Action         | `create_list` with the proposed filter definition. `autoRunCondition: "approval == 'approve'"`. |
| View           | `Pending Review`, filter `approval = pending`, sort `score desc`.    |

## Edge cases

- **Portals with custom lifecycle stages** (some teams add stages between SQL and customer): the template lists use HubSpot defaults; if custom stages exist, the AI should propose template equivalents with the custom stage names. Surface in `summary.md` so the user can sanity-check.
- **List naming conflicts**: if a proposed name collides with an existing list (even a broken one), append a date suffix and surface the conflict.
- **Filter definitions referencing custom properties that don't exist**: skip the list and flag — those need `hubspot-cleanup-properties` first.
- **Tier-based lists** require the `icp_tier` property. If missing, propose `hubspot-define-icp-tiers` first.

## Why this matters

Most portals have hundreds of stale one-off lists and no consistent backbone of operational segments. Marketing can't run an "engaged MQL" campaign without an "Engaged MQLs" list. The skill defines a canonical backbone you can rely on and creates them in one batch-approve, so the list architecture matches the funnel architecture.
