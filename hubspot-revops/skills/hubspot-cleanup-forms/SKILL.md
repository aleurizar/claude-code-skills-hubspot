---
name: hubspot-cleanup-forms
description: Identify HubSpot forms that are unused, broken (reference deleted properties), duplicated, or stuffing junk into the database. Audit-only metadata skill; user fixes in HubSpot's UI based on the report. Use this skill whenever the user mentions broken forms, unused forms, form sprawl, forms creating bad contact records, "we have 80 forms and use 12", or routine HubSpot housekeeping including forms — even if they don't say "cleanup-forms" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: metadata
---

# HubSpot Cleanup Forms

Find HubSpot forms that are unused, broken, duplicated, or producing junk records. Produce a CSV of cleanup candidates for the user to act on in HubSpot's UI.

## What this skill does

1. Pull every form via the HubSpot MCP.
2. For each form, check submission rate (last 90 days), field validity, references to other HubSpot objects.
3. Classify each form: ACTIVE, STALE, BROKEN, DUPLICATE, or JUNK-PRODUCING.
4. Produce `audit.csv` + `summary.md` with recommended actions.

## Before you start

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight (HubSpot MCP only; no Baseloop needed). Confirm scope.

## Step 1 — Pull forms

For each form, gather:

```
form_id, name, form_type, created_at, updated_at,
submission_count_last_90_days, total_submissions,
field_list (with property types and required-flags),
embedded_locations (pages, landing pages, popups)
```

## Step 2 — Per-form checks

For each form:

- **BROKEN**: any field references a deleted custom property, or required fields create contacts with malformed data (test by sampling recent submissions).
- **STALE**: 0 submissions in last 90 days AND form is 6+ months old AND not embedded on any active page.
- **DUPLICATE**: another form has 90%+ overlapping fields and similar name.
- **JUNK-PRODUCING**: recent submissions produce contacts where `email` is missing/invalid, OR fields get stuffed into wrong properties (form bug).
- **ACTIVE**: anything not in the above.

## Step 3 — Score and write outputs

| Classification    | Score  | Action  |
|-------------------|--------|---------|
| BROKEN            | HIGH   | review  |
| JUNK-PRODUCING    | HIGH   | review  |
| STALE             | MEDIUM | archive |
| DUPLICATE         | MEDIUM | review  |
| ACTIVE            | (skip — not in CSV)        |

CSV columns per shared convention plus:
`form_name, form_type, total_submissions, submissions_90d, broken_property (if any), duplicate_of (if any), junk_pattern (if any), embedded_count`.

`summary.md` headline: total forms + cleanup-candidate count + per-classification breakdown. Top 10 to fix (broken/junk producing) and top 10 to archive (stale).

## Step 4 — Hand off

Tell the user:

```
Audit complete. Open HubSpot → Marketing → Lead Capture → Forms.
Top priorities: {N broken forms} (fix the property references), {M junk-producing} (review submission samples in CSV).
```

## Edge cases

- **High-traffic form generating bad data**: a form with 5,000 submissions/month and an `email` field that gets stuffed with junk produces 5,000 bad contacts/month. Treat as HIGH urgency; the rate matters more than the absolute count.
- **Embedded forms on landing pages**: a form might look unused in HubSpot but be heavily embedded on an external site. Verify embed locations before recommending archive.
- **Default HubSpot forms**: skip "Contact us" template forms unless they show specific dysfunction.
- **GDPR consent forms**: these usually have zero direct submissions but are wired into other forms. Cross-reference before flagging stale.

## Why this matters

Forms are the most prolific source of junk contact records. A bad form quietly creates dozens of broken contacts per day; a quarterly cleanup of the forms themselves prevents recurring database mess. Most teams accumulate 50-100 forms over a year and audit them once when the picker becomes unusable. The skill flips that to "audit the forms; the contacts they create stay clean."
