---
name: hubspot-dedupe-contacts
description: Find duplicate contact records in HubSpot and prepare them for safe, human-approved merging via Baseloop. Detects duplicates by email normalization (case, plus-aliases, trailing dots in Gmail), name + company pairing, and phone-number matching, then builds a Baseloop workflow with per-row AI merge analysis behind a human approval gate. Use this skill whenever the user mentions duplicate contacts, duplicate leads, the same person under multiple records, contact merge, splitting of contact history across records, attribution errors from duplicates, or routine contact-hygiene audits — even if they don't say "dedupe" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: data
---

# HubSpot Dedupe Contacts

Find duplicate contact records in HubSpot. Build a Baseloop workspace where each pair gets per-row AI merge analysis and a human approval column before any merge fires.

Sibling skill of `hubspot-dedupe-companies`. Same shape, different pairing heuristics.

## What this skill does

1. Pull every contact from HubSpot.
2. Score candidate duplicate pairs using email normalization, name+company pairing, and phone matching.
3. Produce `audit.csv` and `summary.md`.
4. Build a Baseloop workflow with AI merge analysis + approval gate + HubSpot merge action.
5. Hand off the workspace URL.

## Before you start

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-baseloop-workflow-pattern.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight. Confirm.

Scope recap:

> I'll scan every contact, score duplicate candidates, and build a Baseloop workspace where you approve merges row-by-row. No HubSpot writes until you approve. Sound good?

## Step 1 — Pull contacts

Required properties:

```
hs_object_id, email, firstname, lastname, jobtitle,
phone, mobilephone, hubspot_owner_id, createdate,
hs_lastmodifieddate, lifecyclestage, associatedcompanyid,
num_associated_deals, last_activity_date
```

Paginate. Verify count.

## Step 2 — Normalize and pair

### 2.1 Email normalization

For every contact with a non-empty email:

- Lowercase.
- For Gmail/Google addresses: strip `+suffix` and remove dots in the local part (`john.doe+work@gmail.com` → `johndoe@gmail.com`). Gmail treats these as equivalent.
- For other providers: strip `+suffix` only. Keep dots — most non-Gmail providers treat them as distinct.

Group by normalized email. Any group with 2+ contacts is a duplicate set.

### 2.2 Name + company pairing

For contacts with no email or that didn't match in 2.1:

- Normalize names: lowercase, collapse whitespace, drop punctuation.
- Group by (normalized first name + normalized last name + `associatedcompanyid`).
- Pairs in the same group are candidates.

### 2.3 Phone matching

For contacts with phone numbers:

- Normalize: strip non-digits, drop leading country code if portal is region-locked.
- Group by normalized phone. Pairs are candidates if name OR company also matches.

### 2.4 Scoring

| Score  | Conditions                                                           |
|--------|----------------------------------------------------------------------|
| HIGH   | Identical normalized email.                                          |
| MEDIUM | Same name + same `associatedcompanyid` AND last activity within 90 days of each other. |
| LOW    | Phone match + name match.                                            |

### 2.5 Pick the primary

Tiebreakers in order:

1. More populated property count wins.
2. More recent `last_activity_date` wins.
3. Older `createdate` wins.
4. Lower `hs_object_id` wins.

## Step 3 — Exclusions

- One side is a customer and the other isn't: flag `LOW`, `recommended_action: review`.
- Either side has open deals: flag `LOW`, `recommended_action: review`.
- Contacts created in the last 30 days: skip silently.

## Step 4 — Write outputs

Per shared convention. CSV columns:

```
pair_id, primary_contact_id, primary_email, primary_name,
secondary_contact_id, secondary_email, secondary_name,
match_type (email | name_company | phone),
primary_company, secondary_company,
primary_last_activity, secondary_last_activity,
recommended_action_reason
```

`recommended_action` is `merge` or `review`.

## Step 5 — Build Baseloop workflow

Per `_shared-baseloop-workflow-pattern.md`. Skill-specific:

| Field          | Value                                                                |
|----------------|----------------------------------------------------------------------|
| Workspace      | `HubSpot Dedupe — Contacts — {YYYY-MM-DD}`                           |
| Table          | `Duplicate Contact Pairs`, emoji `:broom:`                           |
| AI agent       | `merge_analysis` — adapted from `hubspot-dedupe-companies` to focus on which contact-level fields (jobtitle, phone, owner, etc.) to keep from primary vs secondary. Wrap inputs in `---DATA---` block. |
| Approval       | Standard four-state enum, default `pending`.                         |
| Action         | HubSpot contact merge action. `autoRunCondition: "approval == 'approve'"`. |
| View           | `Pending Review`, filter `approval = pending`, sort `score desc`.    |

## Edge cases

- **Gmail dot/alias variants**: handled in 2.1. The normalization is provider-specific because Gmail is unusual in collapsing dots; most providers don't.
- **Personal vs work email for the same person** (`john@gmail.com` and `john@acme.com`): the skill catches these via name+company pairing only if both records have a company. If one is personal-only, it stays distinct — surface a count in summary.
- **Shared inbox aliases** (`sales@acme.com`, `info@acme.com`): the skill cannot tell these from individuals. AI agent's job to flag `verdict: needs_human` when the email pattern looks aliased.

## Why this matters

Duplicate contacts split engagement history across records. A rep emails the wrong one, the timeline shows zero activity, the deal looks cold. Marketing attribution credits the wrong record. The contact gets multiple newsletters because they're in two different lists. The skill makes individual merge review fast while the merge analysis keeps the right fields from the right side.
