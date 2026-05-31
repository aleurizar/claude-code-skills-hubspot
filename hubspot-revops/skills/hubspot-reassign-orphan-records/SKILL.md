---
name: hubspot-reassign-orphan-records
description: Find HubSpot contacts, companies, and deals owned by deactivated users and prepare them for reassignment to active reps via Baseloop. Audits ownership against the active-user list, proposes a new owner per record based on routing rules (round-robin, last-active-rep, named successor), and builds a Baseloop workflow with per-row approval before any owner change writes back to HubSpot. Use this skill whenever the user mentions orphan records, contacts owned by ex-employees, deactivated owners, unassigned leads, records sitting on inactive reps, ownership cleanup after a rep leaves, or quarterly owner audits — even if they don't say "orphan" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: data
---

# HubSpot Reassign Orphan Records

Find contacts, companies, and deals owned by deactivated HubSpot users. Propose new owners. Build a Baseloop workspace where each reassignment requires human approval.

## What this skill does

1. List active and deactivated HubSpot users via the owners API.
2. Pull every record (contact / company / deal) owned by a deactivated user.
3. Propose a new owner per record based on a routing strategy you pick at Step 0.
4. Produce `audit.csv` + `summary.md`.
5. Build a Baseloop workflow that writes `hubspot_owner_id` only on approve.

## Before you start

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-baseloop-workflow-pattern.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight + ask the user one question:

> How should orphan records be reassigned? Options:
>   1. Round-robin across all active reps.
>   2. Round-robin within the deactivated rep's team (if owner team info is available).
>   3. To a named successor (you tell me the new owner ID/email).
>   4. To a single "unassigned" pool owner (you name the user).
> What's your preference?

Pre-fill the answer if the user's original prompt named one.

## Step 1 — List users

Call the HubSpot owners API:

- Pull all owners with `archived = true` → these are the deactivated.
- Pull all owners with `archived = false` → these are the active candidates.

For routing strategy 2, also pull `team_id` per owner if the variant exposes it.

## Step 2 — Find owned records

For each deactivated owner ID, query:

```
# Contacts owned by deactivated users
search_crm_objects(
  objectType: "contacts",
  filterGroups: [{filters: [
    {propertyName: "hubspot_owner_id", operator: "IN", values: [<deactivated_ids>]}
  ]}],
  properties: [
    "hs_object_id", "email", "firstname", "lastname",
    "lifecyclestage", "hubspot_owner_id", "createdate",
    "last_activity_date", "num_associated_deals",
    "associatedcompanyid"
  ]
)

# Same for companies and deals.
```

Paginate. Combine into one work list with a `record_type` column.

## Step 3 — Propose new owner per record

Apply the chosen routing strategy:

- **Round-robin (1, 2)**: assign sequentially through the candidate pool. Maintain a counter; don't dump all records on one rep.
- **Named successor (3)**: every record → the named owner.
- **Unassigned pool (4)**: every record → the pool owner.

Tiebreakers when multiple successors are equally valid:

- Prefer the rep with the fewest currently-owned records in the same lifecycle stage (balance the load).
- For deals: prefer the rep with the most experience in that pipeline (if `pipeline` info is available).

## Step 4 — Score and write outputs

| Condition                                            | Score  |
|------------------------------------------------------|--------|
| Customer record AND open deals associated            | HIGH   |
| Active lifecycle stage (SQL, opportunity, lead)      | MEDIUM |
| Stale (no activity in 12+ months)                    | LOW    |

CSV columns:

```
hs_object_id, score, reason, recommended_action,
record_type (contact | company | deal),
current_owner_id, current_owner_name (deactivated),
proposed_owner_id, proposed_owner_name,
record_name (contact name / company name / deal name),
lifecyclestage, last_activity_date
```

`recommended_action` is always `reassign` (except LOW where it might be `review`).

`summary.md` headline: "Found {N} orphan records across {M} deactivated users. Reassigning to {N_active} active reps." Top 10 example rows. Per-team breakdown if available.

## Step 5 — Build Baseloop workflow

| Field          | Value                                                                |
|----------------|----------------------------------------------------------------------|
| Workspace      | `HubSpot Reassign — Orphan Records — {YYYY-MM-DD}`                   |
| Table          | `Orphan Records`, emoji `:arrows_counterclockwise:`                 |
| AI agent       | Skip — proposed owner is deterministic from routing strategy.        |
| Approval       | Standard four-state enum, default `pending`.                         |
| Action         | `update_contact` / `update_company` / `update_deal` setting `hubspot_owner_id = proposed_owner_id`. `autoRunCondition: "approval == 'approve'"`. Use the correct action key per `record_type`. |
| View           | `Pending Review`, filter `approval = pending`, sort `score desc`.    |

If the Baseloop integration requires a single action key per field, create three separate action fields (`reassign_contact`, `reassign_company`, `reassign_deal`) with `autoRunCondition` also matching the row's `record_type`.

## Edge cases

- **Orphaned customers with active subscriptions**: never reassign automatically; flag for CS leadership review. The "customer" relationship is human; routing to a random rep can break it.
- **Deals in late stage owned by deactivated reps**: highest urgency. Should always reassign — but to whom? Suggest the rep's manager as a default; let the user override.
- **Old contacts (3+ years, no activity)**: probably not worth reassigning. Consider routing to a "cold archive" pool owner instead. Flag LOW.
- **Deactivated rep was the deal originator**: preserve in a "reassignment_note" column for AM context.

## Why this matters

Orphan records are leads no one is working. When a rep leaves, their pipeline becomes invisible to the new team — the records still exist in HubSpot but no one sees them in their "my open" view. Quarterly cleanup is non-negotiable; the skill turns "we lost the deactivated rep's pipeline" from an open-ended salvage operation into one batch-approve.
