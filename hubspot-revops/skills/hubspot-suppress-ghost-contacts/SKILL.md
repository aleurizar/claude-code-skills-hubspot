---
name: hubspot-suppress-ghost-contacts
description: Find HubSpot contacts with 12+ months of zero engagement and suppress them so they stop counting against marketable-contact billing. Audits engagement signals (opens, clicks, replies, meetings, form fills, page visits) across the lookback window, builds a Baseloop workflow with per-row human approval, and writes hs_marketable_status = non-marketing only after you approve. Use this skill whenever the user mentions ghost contacts, dead leads, contacts who never open, marketable-billing bloat, dormant database cleanup, engagement decay, or "we're paying for contacts no one is touching" — even if they don't say "ghost" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: data
  touches_compliance: true
---

# HubSpot Suppress Ghost Contacts

Find contacts with 12+ months of zero engagement. Suppress their marketable status through a human-approved Baseloop workflow.

## What this skill does

1. Pull contacts whose engagement signals are all stale.
2. Apply exclusions (customers, active deals, recent contacts, in-progress sequences).
3. Score by silence duration and produce `audit.csv` + `summary.md`.
4. Build a Baseloop workflow that sets `hs_marketable_status = non-marketing` on approve.
5. Hand off the workspace URL.

## Before you start

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-baseloop-workflow-pattern.md`
- `references/_shared-compliance-basics.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight. Ask one question if the user hasn't specified:

> What's the engagement silence threshold? Default is 12 months. Common alternatives: 18 months (conservative), 6 months (aggressive). What works for your team?

Default silently to 12 if the user doesn't push back.

## Step 1 — Pull candidates

```
search_crm_objects(
  objectType: "contacts",
  filterGroups: [{filters: [
    {propertyName: "last_activity_date", operator: "LT",
     value: "<unix-ms-{N}-months-ago>"},
    {propertyName: "hs_marketable_status", operator: "EQ",
     value: "marketing"}
  ]}],
  properties: [
    "hs_object_id", "email", "firstname", "lastname",
    "lifecyclestage", "hubspot_owner_id", "createdate",
    "hs_marketable_status", "hs_email_optout",
    "last_activity_date", "num_associated_deals",
    "associatedcompanyid",
    "hs_email_open", "hs_email_click",
    "hs_email_last_open_date", "hs_email_last_click_date",
    "hs_analytics_last_visit_timestamp",
    "notes_last_updated", "hs_lifecyclestage_lead_date"
  ],
  limit: 200
)
```

Use the broadest engagement signal available — `last_activity_date` is HubSpot's roll-up but variants differ. If the property isn't exposed, fall back to `notes_last_updated` plus `hs_email_last_open_date` plus `hs_analytics_last_visit_timestamp` and take the max.

## Step 2 — Apply exclusions

Skip:

- `lifecyclestage == 'customer'` or `'evangelist'` — customers stay regardless of engagement.
- `num_associated_deals > 0` AND any deal is open — sales may still be working them; flag-but-warn.
- `createdate > now-30d` — too new.
- `hs_marketable_status == 'non-marketing'` already.
- `hs_email_optout == true` — already out of marketing.
- Contacts currently enrolled in an active sales sequence (if the variant exposes `hs_sequences_enrolled_count > 0`).

## Step 3 — Score

| Condition                                                  | Score  |
|------------------------------------------------------------|--------|
| Silence > 24 months                                        | HIGH   |
| Silence 12–24 months AND no opens / clicks ever            | HIGH   |
| Silence 12–18 months AND had earlier engagement            | MEDIUM |
| Silence just past threshold AND active in last campaign    | LOW    |

CSV columns per shared convention plus:
`email, firstname, lastname, lifecyclestage, months_silent, last_activity_date, total_opens, total_clicks, current_marketable_status, company_name`.

`summary.md` headline: total ghost count, projected marketable-contact reduction, and rough monthly billing impact. Include a per-lifecycle-stage breakdown — `lead` and `subscriber` should dominate; if `MQL` or `SQL` shows up, it's a routing/scoring bug worth noting.

## Step 4 — Build Baseloop workflow

| Field          | Value                                                                |
|----------------|----------------------------------------------------------------------|
| Workspace      | `HubSpot Suppress — Ghost Contacts — {YYYY-MM-DD}`                   |
| Table          | `Ghost Contacts`, emoji `:ghost:`                                    |
| AI agent       | Skip — no per-row reasoning needed.                                  |
| Approval       | Standard four-state enum, default `pending`.                         |
| Action         | `update_contact` setting `hs_marketable_status = non-marketing`. `autoRunCondition: "approval == 'approve'"`. |
| View           | `Pending Review`, filter `approval = pending`, sort `score desc`.    |

## Edge cases

- **Re-engagement after suppression**: a contact could later open an email or fill a form, indicating renewed interest. The skill doesn't re-marketable automatically (that's a compliance question — was there explicit re-opt-in?). Surface the count of "previously suppressed but now active" in a footnote in `summary.md`.
- **Account-based exclusions**: target accounts where the user wants to keep all contacts marketable regardless of engagement (ABM motion). Ask the user upfront if there's a "do not suppress" account list; respect it.
- **Time-zone edge cases on the 12-month threshold**: contacts that opened an email at 11:59pm 12 months and 1 day ago will look "12 months silent" depending on the timezone you compare in. Use UTC for the threshold; document in `summary.md`.

## Why this matters

The "marketable" count on HubSpot's bill includes every contact you're not actively reaching. Ghost contacts make up 30-50% of most B2B databases. Suppressing them drops the bill, sharpens the marketable list, and improves sender metrics (a smaller, more-engaged audience has better open rates). The skill makes the cleanup a one-batch operation per quarter.
