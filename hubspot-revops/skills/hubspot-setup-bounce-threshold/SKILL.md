---
name: hubspot-setup-bounce-threshold
description: "Build an always-on Baseloop workflow that auto-suppresses HubSpot contacts after they cross a hard-bounce threshold (default: first hard bounce; configurable to N bounces in a window). Sibling of hubspot-suppress-hard-bouncers but always-on instead of one-shot. Use this skill whenever the user mentions automating bouncer suppression, always-on deliverability hygiene, bounce-threshold rules, sender-reputation protection, or \"set up bounce suppression once and stop running it manually\" — even if they don't say \"automation\" explicitly."
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: data
  touches_compliance: true
---

# HubSpot Setup Bounce Threshold

Build an always-on Baseloop workflow that watches HubSpot for newly-bounced contacts and queues them for marketable-suppression. User approves in batches.

Always-on sibling of `hubspot-suppress-hard-bouncers`. Run that one first for backfill; then run this skill for ongoing protection.

## What this skill does

1. Confirm threshold rule with the user (default: suppress on first hard bounce).
2. Build a Baseloop workspace with a scheduled job that runs daily.
3. Set up the approval gate and write-back action.

## Before you start

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-baseloop-workflow-pattern.md`
- `references/_shared-compliance-basics.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight. Ask:

> Threshold rule:
>   1. First hard bounce → suppress (default; most aggressive, best for deliverability).
>   2. N hard bounces in a window (e.g., 3 in 30 days) — preserves contacts that briefly bounced during a mail provider outage.
> What works?
>
> Run cadence — default daily. Alternative: hourly (faster reputation protection, more workspace noise).

## Step 1 — Build the Baseloop workspace

| Field          | Value                                                                |
|----------------|----------------------------------------------------------------------|
| Workspace      | `HubSpot Auto-Suppress — Bouncers`                                   |
| Table          | `Bounce Suppression Queue`, emoji `:postbox:`                        |
| Trigger        | Scheduled compute action (daily default) querying HubSpot for contacts newly past the threshold. Upserts by `hs_object_id`. |

The query matches the threshold rule:

- **First bounce**: `hs_email_hard_bounce_reason notNull` AND `hs_marketable_status = 'marketing'` AND not in the workspace yet (use `not in (existing_hs_object_ids)`).
- **N in window**: requires a Baseloop compute action that counts bounce events per contact over the window.

Exclusions match `hubspot-suppress-hard-bouncers`:
- Customers / evangelists (exclude from the suppression queue; summarize separately for AM/CS follow-up).
- Already non-marketing.
- Already opted out.

## Step 2 — Approval and write-back

| Field          | Value                                                                |
|----------------|----------------------------------------------------------------------|
| Approval       | `approval` enum, default `pending`.                                  |
| Action         | `update_contact` setting `hs_marketable_status = non-marketing`. `autoRunCondition: "approval == 'approve'"`. |
| View 1         | `Pending Review` — `approval = pending`, sort `score desc`.          |
| View 2         | `Approved Today` — for audit.                                        |
| View 3         | `Customer Bounce Follow-up` — report-only view or summary section for customer/evangelist bounces. No suppression action field is attached to these rows. |

## Step 3 — Write outputs

Architecture-description CSV. `summary.md` runbook:

```markdown
# HubSpot Auto-Suppress Bouncers — Setup Complete

## What you have now
Daily detection of contacts with new hard bounces past your threshold.
{Threshold rule chosen}.

## How to operate it
- Open the workspace at {url} once or twice a day.
- Bulk-approve non-customer bouncers (HIGH-confidence).
- Customer bounces appear in a separate report-only follow-up view — AM/CS reviews individually (could be a domain change, not a dead contact).

## What it won't do
- Won't suppress without your approval. Ever.
- Won't suppress customers or put them in the approval queue; those are report-only AM/CS follow-up.
- Won't auto-suppress already-opted-out contacts (already out of marketing).
```

## Edge cases

- **Mail provider outage**: a temporary outage at a major provider (Gmail, Outlook) can flag thousands of legitimate addresses as hard-bounced in a window. Surface as an alert in the workspace ("87 bounces in the last hour from gmail.com — possible outage, consider holding"). The user can pause the workflow temporarily.
- **Customer churn signal**: a customer hard-bouncing often means they left the company. AM should follow up (the contact may have a new email at a new company). The report-only customer follow-up view is the trigger for that follow-up.
- **Catch-all domains** (`info@`, `sales@`): bounces here might be temporary or might indicate the alias was retired. Don't auto-suppress; flag for review.
- **Spam-trap bounces**: rare but disastrous for sender reputation. The skill can't distinguish from regular bounces, but the auto-suppression behavior is exactly what you'd want (suppress immediately).

## Why this matters

Hard bouncers degrade sender reputation every send. Without automation, suppression happens at quarterly cleanup time — meaning weeks of degraded deliverability per quarter. This workflow makes the response near-real-time while keeping the human in the loop on customer bounces (the high-stakes ones). The combination is what most teams want but can't build by hand.
