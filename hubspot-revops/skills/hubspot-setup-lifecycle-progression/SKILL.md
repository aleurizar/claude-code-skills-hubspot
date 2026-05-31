---
name: hubspot-setup-lifecycle-progression
description: Build an always-on Baseloop workflow that detects HubSpot contacts whose lifecycle stage should change (lead with high engagement → MQL, MQL with sales acceptance → SQL, SQL with closed-won → customer) and queues the change for human approval. Sibling of hubspot-repair-lifecycle-stages but always-on instead of one-shot. Use this skill whenever the user mentions automating lifecycle transitions, lifecycle progression workflows, MQL/SQL handoff automation, customer-stage auto-promotion, or "set up lifecycle progression once" — even if they don't say "automation" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: data
---

# HubSpot Setup Lifecycle Progression

Build an always-on Baseloop workflow that watches HubSpot for contacts whose lifecycle stage should move (up or down). User approves transitions per-row from a continuously updating workspace.

Always-on sibling of `hubspot-repair-lifecycle-stages`. Run that one first as a backfill; then run this skill to keep transitions happening as new signals come in.

## What this skill does

1. Confirm transition rules with the user (defaults derived from `hubspot-repair-lifecycle-stages`).
2. Build a Baseloop workspace with a scheduled job (daily or weekly) that detects transition candidates.
3. Set up the human approval gate and write-back action.

## Before you start

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-baseloop-workflow-pattern.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight. Ask:

> Run cadence — default daily (most useful for catching closed-won → customer fast). Alternative: weekly.
>
> Which transitions should be in scope? Default: closed-won → customer (highest value), lead → MQL based on engagement (medium value), MQL stale-downgrade to lead (housekeeping). Want to add SQL → opportunity or stale-SQL → lead?

## Step 1 — Build the Baseloop workspace

| Field          | Value                                                                |
|----------------|----------------------------------------------------------------------|
| Workspace      | `HubSpot Auto-Progression — Lifecycle`                               |
| Table          | `Transition Candidates`, emoji `:railway_track:`                     |
| Trigger        | Scheduled compute action that runs the transition queries (same logic as `hubspot-repair-lifecycle-stages` Step 2). Upserts rows by `hs_object_id`. |

Columns mirror the one-shot skill's audit CSV.

## Step 2 — Approval and write-back

| Field          | Value                                                                |
|----------------|----------------------------------------------------------------------|
| AI agent       | `lifecycle_analysis` (same as one-shot skill) for MEDIUM rows requiring reasoning. |
| Approval       | `approval` enum, default `pending`.                                  |
| Action         | `update_contact` setting `lifecyclestage = proposed_lifecyclestage`. `autoRunCondition: "approval == 'approve'"`. |
| View 1         | `Pending Review` — `approval = pending`, sort `score desc`.          |
| View 2         | `Closed-Won Pending Promotion` — `signal = 'closed_won_deal'` AND `approval = 'pending'`. Surface separately because these are the highest-value transitions and reps love seeing them. |
| View 3         | `Stale Downgrades Pending` — `change_type = 'demote'` AND `approval = 'pending'`. Politically sensitive — should always be reviewed individually. |

## Step 3 — Write outputs

Architecture-description CSV (same shape as `hubspot-setup-new-contact-onboarding`).

`summary.md` runbook:

```markdown
# HubSpot Auto-Progression — Setup Complete

## What you have now
Daily detection of contacts ready for a lifecycle transition.
Each candidate lands in the Baseloop workspace's "Pending Review" view.

## How to operate it
- Open the workspace each morning at {url}.
- Promote (closed-won → customer) is the highest-leverage view — usually fast to approve.
- Stale downgrades (MQL > 180 days → lead) — review individually; sometimes the contact is a slow burn.
- Bulk-approve where confidence is HIGH; spot-check MEDIUM.

## What it won't do
- Won't change a lifecycle stage without your approval.
- Won't move stages that were manually edited in the last 30 days (respects human override).
- Won't make second-order changes (e.g., demoting an MQL and immediately considering them a stale lead).
```

## Edge cases

- **Race condition with HubSpot's native workflow**: if the user already has a HubSpot workflow promoting `lead → MQL` based on engagement, this skill would double-fire. The skill detects this — if a HubSpot workflow with a matching trigger is already active (via `workflow listing` in pre-flight), surface a warning and ask if it should stay disabled or be replaced.
- **Closed-won deal but contact removed from deal**: occasionally an admin un-associates a contact from a closed-won deal after the fact. The skill's check uses current associations; an un-associated contact won't fire. That's correct.
- **Customer → evangelist auto-progression**: not enabled by default. Evangelist is a relationship signal, not a data signal. Surface as a manual-only path.

## Why this matters

Lifecycle progression is the most common HubSpot workflow people set up — and the most common to set up incorrectly. A native HubSpot workflow with a "set lifecycle stage to customer" action fires automatically and can mis-promote in subtle ways. The skill's approval-gated alternative gives the same automation benefit while keeping a human checkpoint on every transition.
