---
name: hubspot-suppress-unsubscribers
description: Find HubSpot contacts who have unsubscribed (hs_email_optout = true) but are still flagged as hs_marketable_status = marketing, and propagate the suppression. Audits the divergence (a known integration-bug pattern), builds a Baseloop workflow with per-row human approval, and writes hs_marketable_status = non-marketing only after you approve. Use this skill whenever the user mentions unsubscribes not being respected, opt-out compliance, GDPR/CAN-SPAM hygiene, marketing emails going to opted-out contacts, audit before a deliverability review, or the integration bug where opt-out doesn't propagate to marketable status — even if they don't say "suppress-unsubscribers" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: data
  touches_compliance: true
---

# HubSpot Suppress Unsubscribers

Find contacts who unsubscribed but are still marked marketable (a compliance gap and integration-bug pattern). Propagate the suppression through a human-approved Baseloop workflow.

## What this skill does

1. Query HubSpot for contacts where `hs_email_optout = true` AND `hs_marketable_status = 'marketing'`.
2. Score by recency of the opt-out (recent ones are the most urgent compliance gap).
3. Produce `audit.csv` + `summary.md`.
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

Standard pack pre-flight. Confirm scope:

> I'll find every contact in HubSpot who has unsubscribed (`hs_email_optout = true`) but is still flagged `hs_marketable_status = marketing`. These are a compliance risk (you're being billed for them and could legally email them). I'll build a Baseloop workspace where you approve setting them to non-marketing row-by-row. Sound good?

If this is the user's first run, also recommend running `hubspot-suppress-hard-bouncers` and `hubspot-suppress-ghost-contacts` afterward — those handle the other two reasons marketable counts bloat.

## Step 1 — Pull divergent contacts

```
search_crm_objects(
  objectType: "contacts",
  filterGroups: [{filters: [
    {propertyName: "hs_email_optout", operator: "EQ", value: "true"},
    {propertyName: "hs_marketable_status", operator: "EQ", value: "marketing"}
  ]}],
  properties: [
    "hs_object_id", "email", "firstname", "lastname",
    "lifecyclestage", "hubspot_owner_id", "createdate",
    "hs_marketable_status", "hs_email_optout",
    "hs_email_optout_date", "hs_email_optout_reason",
    "num_associated_deals", "associatedcompanyid",
    "country", "hs_country_code"
  ],
  limit: 200
)
```

If the variant doesn't expose `hs_email_optout_date`, fall back to `hs_lastmodifieddate` as a proxy — recent modifications are more likely to be the recent opt-outs.

## Step 2 — Score

Compliance urgency is the scoring axis here, not engagement.

| Condition                                                              | Score  |
|------------------------------------------------------------------------|--------|
| Opted out in the last 30 days                                          | HIGH   |
| Opted out 30–180 days ago                                              | HIGH   |
| Opted out 6–24 months ago                                              | MEDIUM |
| Opted out >24 months ago                                               | LOW    |
| EU country (DE, FR, NL, etc.) AND any opt-out date                     | HIGH   |

The EU-country override exists because GDPR has the strictest opt-out enforcement; even older opt-outs are a higher-risk gap if the contact is GDPR-covered.

## Step 3 — Write outputs

CSV columns per shared convention plus:
`email, firstname, lastname, lifecyclestage, hs_email_optout_date, hs_email_optout_reason, country, current_marketable_status, days_divergent`.

`days_divergent` = days since opt-out date.

`summary.md` headline: count of divergent contacts and the longest-divergent date (e.g. "Found 1,247 contacts opted out but still marketable. Oldest divergence: 1,432 days. Highest-priority: 89 EU contacts."). Include a per-country breakdown.

## Step 4 — Build Baseloop workflow

| Field          | Value                                                                |
|----------------|----------------------------------------------------------------------|
| Workspace      | `HubSpot Suppress — Unsubscribers — {YYYY-MM-DD}`                    |
| Table          | `Divergent Unsubscribers`, emoji `:octagonal_sign:`                  |
| AI agent       | Skip — no per-row reasoning needed.                                  |
| Approval       | Standard four-state enum, default `pending`.                         |
| Action         | `update_contact` setting `hs_marketable_status = non-marketing`. Never writes `hs_email_optout` — that property is sacred. `autoRunCondition: "approval == 'approve'"`. |
| View           | `Pending Review`, filter `approval = pending`, sort `score desc`.    |

## Edge cases

- **Why does this divergence happen?** Most often: HubSpot's CMS form submitted an unsubscribe that didn't trigger the marketable-status workflow, or a CSV import landed contacts as `marketing` regardless of their opt-out state, or a third-party integration (Outreach, Apollo) wrote opt-outs back to HubSpot without syncing marketable status. The skill doesn't fix the root cause — it cleans the result. Note in `summary.md` so the user investigates.
- **Re-subscribe requests**: never auto-flip `hs_email_optout = false`. That's a re-permission action that requires explicit consent. The skill is one-directional: opt-out propagates to suppressed, never the reverse.
- **Customers who opted out of marketing but still receive transactional emails**: their `hs_email_optout = true` is correct, and `hs_marketable_status = non-marketing` is the right end state. The skill's action is correct; transactional sends use a separate channel.

## Why this matters

This is the single highest-leverage compliance hygiene skill in the pack. An opted-out contact still flagged marketable is:
1. A legal liability (CAN-SPAM, GDPR violation if you email them).
2. A billing waste (you pay marketable rates for someone you can't email).
3. A reporting distortion (your "marketable" segment includes contacts who will never engage).

Running this skill quarterly is non-negotiable for any team that takes deliverability or compliance seriously.
