---
name: hubspot-suppress-hard-bouncers
description: Find HubSpot contacts that have hard-bounced and suppress them so they stop degrading your domain reputation and stop costing you in marketable-contact billing. Audits every contact for hard-bounce signals, builds a Baseloop workflow with per-row human approval, and writes hs_marketable_status = non-marketing only after you approve. Use this skill whenever the user mentions hard bouncers, undeliverable emails, sender reputation drops, deliverability problems, Gmail/Outlook downranking, bounce thresholds, or quarterly deliverability hygiene — even if they don't say "suppress" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: data
  touches_compliance: true
---

# HubSpot Suppress Hard Bouncers

Find HubSpot contacts that have hard-bounced and suppress their marketable status. Every write goes through human approval in Baseloop.

## What this skill does

1. Query HubSpot for contacts flagged as hard-bounced.
2. Apply exclusions (customers, recent contacts).
3. Score by bounce recency and severity, produce `audit.csv` + `summary.md`.
4. Build a Baseloop workflow that sets `hs_marketable_status = non-marketing` on approve.
5. Hand off the workspace URL.

## Before you start (read once)

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-baseloop-workflow-pattern.md`
- `references/_shared-compliance-basics.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight (HubSpot MCP + Baseloop MCP + Baseloop-side HubSpot connection). Confirm.

Scope recap:

> I'll find every contact in HubSpot that has hard-bounced, build a Baseloop workspace, and let you approve setting `hs_marketable_status = non-marketing` row-by-row. No HubSpot writes until you approve. Sound good?

## Step 1 — Pull hard-bounced contacts

```
search_crm_objects(
  objectType: "contacts",
  filterGroups: [{filters: [
    {propertyName: "hs_email_hard_bounce_reason", operator: "HAS_PROPERTY"}
  ]}],
  properties: [
    "hs_object_id", "email", "firstname", "lastname",
    "lifecyclestage", "hubspot_owner_id", "createdate",
    "hs_marketable_status", "hs_email_optout",
    "hs_email_hard_bounce_reason", "hs_email_bounce",
    "num_associated_deals", "associatedcompanyid",
    "last_activity_date", "notes_last_updated"
  ],
  limit: 200
)
```

Also pull where `hs_email_bounce = true` if the variant doesn't expose `hs_email_hard_bounce_reason`.

## Step 2 — Apply exclusions

Skip rows where:

- `lifecyclestage == 'customer'` or `'evangelist'` — customers are paying; a bounce might be a domain change, not a dead contact. Exclude from the suppression CSV and count separately in `summary.md` as AM/CS follow-up.
- `hs_marketable_status == 'non-marketing'` already — silently skip.
- `hs_email_optout == true` — already suppressed via unsubscribe; nothing to do.
- `createdate > now-30d` AND bounce is the first/only one — could be a temporary issue; flag MEDIUM but recommend review.

## Step 3 — Score and write outputs

| Condition                                                          | Score  | Action   |
|--------------------------------------------------------------------|--------|----------|
| Hard bounce reason is "mailbox does not exist" / 550 / 5.1.1       | HIGH   | suppress |
| Hard bounce reason is generic / unknown / soft-bounce-turned-hard  | MEDIUM | suppress |
| Customer or open-deal context                                       | LOW    | review   |

Required CSV columns per shared convention, plus:
`email, firstname, lastname, lifecyclestage, hard_bounce_reason, hs_email_optout, current_marketable_status, last_activity_date`.

`summary.md` headline: total bouncers found + projected marketable-contact reduction + a one-line note about sender reputation impact.

## Step 4 — Build Baseloop workflow

Per `_shared-baseloop-workflow-pattern.md`. Skill-specific:

| Field          | Value                                                                |
|----------------|----------------------------------------------------------------------|
| Workspace      | `HubSpot Suppress — Hard Bouncers — {YYYY-MM-DD}`                    |
| Table          | `Hard Bouncers`, emoji `:postbox:`                                   |
| AI agent       | Skip; no per-row reasoning needed.                                   |
| Approval       | Standard four-state enum, default `pending`.                         |
| Action         | `update_contact` setting `hs_marketable_status = non-marketing`. `autoRunCondition: "approval == 'approve'"`. |
| View           | `Pending Review`, filter `approval = pending`, sort `score desc`.    |

## Edge cases

- **Customer hard bounce**: probably indicates the contact left the company or changed domains. Exclude from suppression candidates and summarize as AM/CS follow-up only.
- **Bounces from a one-time mail provider blip**: temporary provider outages can flag legitimate addresses as hard-bounced. The skill can't distinguish; if the user sees a sudden spike in bouncers from one provider, suggest holding off and re-running after 48 hours.
- **Already opted-out contacts that also bounced**: no action needed; they're already out of the marketing pool. Surface in the count but don't include in the work list.

## Why this matters

Hard-bounced contacts that stay `marketable` are a triple cost: HubSpot bills you for them, your sender reputation drops every send, and you waste time looking at "marketable" reports that include dead addresses. Suppressing them is the single highest-ROI deliverability move most RevOps teams aren't doing because nobody owns the bounce list. The skill makes the cleanup one batch-approve away.
