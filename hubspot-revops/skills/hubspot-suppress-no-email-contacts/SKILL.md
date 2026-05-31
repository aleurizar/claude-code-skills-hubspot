---
name: hubspot-suppress-no-email-contacts
description: Find and suppress HubSpot contacts that have no email address, so they stop counting against your marketable-contact billing and don't pollute reporting. Audits every contact for a missing or unusable email value, builds a Baseloop workflow with per-row human approval, and writes hs_marketable_status = non-marketing only after you approve. Use this skill when the user mentions contacts with no email, blank email fields, contacts you can't email anyway but are paying for, HubSpot marketable billing creep, or routine database hygiene where step one is "drop the records you can't reach" — even if they don't say "suppress" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: data
  touches_compliance: true
---

# HubSpot Suppress No-Email Contacts

Find HubSpot contacts with no email address. Suppress them so they stop counting against marketable billing and don't appear in marketing audiences. Every write goes through a human approval gate in Baseloop.

## What this skill does

1. Query HubSpot for contacts with no email value.
2. Apply exclusions (customers, contacts with open deals, recently created).
3. Score remaining rows and produce `audit.csv` + `summary.md`.
4. Build a Baseloop workflow that sets `hs_marketable_status = non-marketing` on approve.
5. Hand off the workspace URL.

## Before you start (read once)

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-baseloop-workflow-pattern.md`
- `references/_shared-output-conventions.md`
- `references/_shared-compliance-basics.md`

## Step 0 — Pre-flight

- HubSpot MCP connected (`search_crm_objects`, `get_properties`).
- Baseloop MCP connected; `list_organizations`. If multiple orgs, ask once.
- Baseloop side HubSpot connection verified via `get_connected_platforms`.

Scope recap to the user:

> I'll find every contact in your HubSpot with no email address, exclude customers and contacts with open deals, and build a Baseloop workspace where you approve setting `hs_marketable_status = non-marketing` row-by-row. No HubSpot writes until you approve. Sound good?

## Step 1 — Pull no-email contacts

```
search_crm_objects(
  objectType: "contacts",
  filterGroups: [{filters: [
    {propertyName: "email", operator: "NOT_HAS_PROPERTY"}
  ]}],
  properties: [
    "hs_object_id", "firstname", "lastname", "jobtitle",
    "lifecyclestage", "hubspot_owner_id", "createdate",
    "hs_marketable_status", "num_associated_deals",
    "associatedcompanyid", "last_activity_date"
  ],
  limit: 200
)
```

Also pull contacts with `email = ""` or where the email field obviously isn't an email (`@` missing, length < 5). Treat these as "no email" — they're not deliverable either way.

## Step 2 — Apply exclusions (per `_shared-revops-rules.md`)

Skip rows where:

- `lifecyclestage == 'customer'` or `'evangelist'` — never flag customers.
- `num_associated_deals > 0` AND any deal is open — flag-but-warn, mark `recommended_action: review` instead of `suppress`.
- `createdate > now-30d` — too new to suppress.
- `hs_marketable_status == 'non-marketing'` already — silently skip, nothing to do.

Surface the exclusion counts in `summary.md`.

## Step 3 — Score and write outputs

Default severity:

| Condition                                              | Score  | Action     |
|--------------------------------------------------------|--------|------------|
| No email AND no activity in 180+ days                  | HIGH   | suppress   |
| No email AND any activity in last 180 days             | MEDIUM | suppress   |
| No email BUT has associated company in target industry | LOW    | review     |

Required CSV columns per `_shared-output-conventions.md`, plus:
`firstname, lastname, jobtitle, lifecyclestage, owner_id, createdate, last_activity_date, company_name, current_marketable_status`.

`summary.md` headline names the projected marketable-contact reduction and the rough monthly billing impact (HubSpot's Marketing Hub pricing tiers around marketable count).

## Step 4 — Build Baseloop workflow

Follow `_shared-baseloop-workflow-pattern.md`. Skill-specific:

| Field          | Value                                                                |
|----------------|----------------------------------------------------------------------|
| Workspace      | `HubSpot Suppress — No-Email Contacts — {YYYY-MM-DD}`                |
| Table          | `No-Email Contacts`, emoji `:mailbox_with_no_mail:`                  |
| AI agent       | Skip — no per-row reasoning needed. Set `enrichment` column to null. |
| Approval       | Standard four-state enum, default `pending`.                         |
| Action         | `update_contact` setting `hs_marketable_status = non-marketing`. `autoRunCondition: "approval == 'approve'"`. |
| View           | `Pending Review`, filter `approval = pending`, sort `score desc`.    |

## Edge cases

- **Contact has no email but a phone number and is in lifecycle = SQL**: sales might still reach by phone. Flag `LOW`, `recommended_action: review`.
- **Form submissions with bad data** (name field stuffed with the email, email field blank): the broken form is the real bug. Surface a count in `summary.md` so the user knows to investigate the form.
- **Contacts imported from a CSV without emails**: legitimate use case (event attendees lists, conference scans). The skill can't tell — uses lifecycle + activity as the secondary signal.

## Why this matters

Contacts with no email address can't receive marketing email, can't be re-engaged, and have no inbound digital signal. If `hs_marketable_status = marketing`, HubSpot still bills you for them. Suppressing them is a near-zero-risk reduction in noise + bill. The skill exists to surface these in one place and make the approval one click per batch.
