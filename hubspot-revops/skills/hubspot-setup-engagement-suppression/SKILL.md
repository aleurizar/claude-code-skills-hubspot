---
name: hubspot-setup-engagement-suppression
description: Build an always-on Baseloop workflow that flags HubSpot contacts for marketable-status suppression once they cross the engagement-decay threshold (e.g. 12 months silent), so the marketable count stays trim without quarterly manual cleanups. Sibling of hubspot-suppress-ghost-contacts but always-on instead of one-shot. Use this skill whenever the user mentions automating ghost-contact cleanup, ongoing engagement decay suppression, ongoing marketable-count maintenance, or "set up the suppression workflow once and stop running it manually" — even if they don't say "automation" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: data
  touches_compliance: true
---

# HubSpot Setup Engagement Suppression

Build an always-on Baseloop workflow that automatically queues contacts for marketable-suppression once they've been silent past your threshold. The user approves in batches from a continuously-updating workspace.

Always-on sibling of `hubspot-suppress-ghost-contacts` (one-shot version). Run this skill once; the workflow runs forever after.

## What this skill does

1. Confirm the silence threshold with the user (default 12 months).
2. Build a Baseloop workspace with a scheduled job that runs weekly: queries HubSpot for contacts newly crossed past the silence threshold.
3. Set up a human approval gate per row.
4. Set up an action that writes `hs_marketable_status = non-marketing` on approve.

The skill builds the architecture, not a one-time cleanup.

## Before you start

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-baseloop-workflow-pattern.md`
- `references/_shared-compliance-basics.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight. Ask:

> Silence threshold — default 12 months. Common alternatives: 18 months (conservative), 9 months (aggressive). What works?
>
> Run cadence for the discovery query — default weekly (Sundays). Alternative: monthly.

## Step 1 — Build the Baseloop workspace

| Field          | Value                                                                |
|----------------|----------------------------------------------------------------------|
| Workspace      | `HubSpot Auto-Suppress — Ghost Contacts`                             |
| Table          | `Suppression Queue`, emoji `:ghost:`                                 |
| Trigger        | Scheduled compute action (weekly default) that runs the same query as `hubspot-suppress-ghost-contacts` Step 1 + Step 2. Rows are upserted into the table by `hs_object_id`. |

Same exclusions as the one-shot skill (customer, evangelist, open deals, recent contacts, already non-marketing, opted out, in active sequences). The exclusions live in the scheduled query, not in a post-filter, so excluded contacts never appear in the workspace at all.

Columns mirror the one-shot skill's audit CSV.

## Step 2 — Approval and write-back

Same shape as the one-shot skill's Baseloop workflow:

| Field          | Value                                                                |
|----------------|----------------------------------------------------------------------|
| Approval       | `approval` enum, default `pending`.                                  |
| Action         | `update_contact` setting `hs_marketable_status = non-marketing`. `autoRunCondition: "approval == 'approve'"`. |
| View 1         | `Pending Review` — `approval = pending`, sort `score desc`.          |
| View 2         | `Approved This Week` — for visibility.                              |
| View 3         | `Skipped / Rejected` — patterns the user kept marketable.           |

## Step 3 — Write outputs

CSV columns mirror `hubspot-setup-new-contact-onboarding` (architecture description). `summary.md` is the setup-and-runbook:

```markdown
# HubSpot Auto-Suppress Ghost Contacts — Setup Complete

## What you have now
Weekly automatic discovery of contacts newly past the {N}-month silence threshold.
Each discovered contact lands in the Baseloop workspace's "Pending Review" view.
You approve. Baseloop writes `hs_marketable_status = non-marketing` to HubSpot.

## How to operate it
- Each Monday, open the workspace at {url}.
- Review the new "Pending Review" rows (typically 20-100 per week depending on portal size and threshold).
- Bulk-approve HIGH-severity rows (long-silent, never engaged).
- Spot-check MEDIUM/LOW.
- Skip rows you want to keep marketable (the workflow won't re-queue them next week).

## What it won't do
- Won't suppress without your approval. Ever.
- Won't reach back into existing-but-not-newly-stale contacts (run `hubspot-suppress-ghost-contacts` once for backfill).
- Won't auto-unsuppress contacts that re-engage (compliance: requires explicit consent).
```

## Edge cases

- **Skipped rows that later cross a deeper threshold**: if the user keeps a 12-month-silent contact and they hit 18 months, the row re-surfaces. That's intentional; the user gets a second look.
- **Contacts that re-engage after suppression**: the workflow never re-marketables. If the user wants to re-engage a contact, they handle it manually (compliance — requires explicit re-opt-in).
- **Scheduled job failures**: surface the run history in the Baseloop UI. The skill's runbook tells the user where to check.
- **Threshold changes**: if the user changes the silence threshold later, edit the scheduled query in Baseloop directly. The skill can be re-run to update via `update_field`.

## Why this matters

The one-shot ghost-contact cleanup is a recurring task. Without automation, RevOps does the same audit + approval cycle every quarter. With this workflow in place, the cycle becomes a 10-minute weekly review of newly-stale contacts — the work is the same, but spread out and lower-stakes, with no big quarterly cleanup project.
