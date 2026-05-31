---
name: hubspot-cleanup-roadmap
description: Turn the output of hubspot-audit into a prioritized fix plan with sequencing, dependencies, ROI estimates, and per-skill execution pointers. Audit-only metadata skill; reads the most recent hubspot-audit run and proposes the order to tackle the work. Use this skill whenever the user mentions cleanup roadmap, prioritized fix plan, "what should we do first", sequencing the audit findings, quarterly cleanup plan, or "turn this audit into a project plan" — even if they don't say "roadmap" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: metadata
---

# HubSpot Cleanup Roadmap

Turn a HubSpot audit into a prioritized, dependency-aware fix plan with ROI estimates and per-skill execution order.

## What this skill does

1. Read the most recent `hubspot-audit` output.
2. Sequence the findings by dependency (e.g., dedupe before tier, populate before normalize, repair lifecycle before progression).
3. Estimate ROI per fix (time saved, billing reduced, revenue protected).
4. Produce `audit.csv` (the work list, ordered) + `summary.md` (the plan).

## Before you start

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight. Look for the most recent `outputs/hubspot-audit/` directory:

- **Found**: parse the audit's `audit.csv` as input.
- **Not found**: tell the user to run `hubspot-audit` first.

## Step 1 — Apply dependency ordering

Build the sequence using known dependencies:

- **Backfill before always-on**: run one-shot suppress/populate/repair skills before the always-on counterparts.
- **Enrich before normalize**: populate-* before normalize-geo-values (no point normalizing empty values).
- **Repair before tier**: repair-lifecycle-stages before define-icp-tiers (closed-won-but-not-customer skew tier analysis).
- **Define before assign**: define-icp-tiers before tier-target-accounts.
- **Clean before automate**: reassign-orphan-records → suppress-unsubscribers → setup-engagement-suppression.
- **Audit before clean (metadata)**: cleanup-properties before cleanup-lists (lists depend on properties).

## Step 2 — Estimate ROI

For each axis, compute a rough ROI:

| Axis                  | ROI signal                                                              |
|-----------------------|-------------------------------------------------------------------------|
| unsubscribers         | Compliance risk × annual billing per marketable contact × affected count |
| bouncers              | Sender-reputation impact (qualitative) + billing per contact             |
| ghost contacts        | Billing per contact × affected count                                     |
| dedupe                | Reporting accuracy + reps' time × duplicate pair count                   |
| orphan records        | Sales productivity unblock × affected record count                       |
| missing firmographics | Tier-1 outbound list quality × affected count                            |
| metadata cleanup      | RevOps time savings (qualitative)                                        |

Don't promise exact dollar figures unless the inputs support it. "Roughly $X/mo at $Y per marketable contact" is honest; "$50k/year saved" is overclaim.

## Step 3 — Sequence into waves

Group into waves the team can execute in order:

- **Wave 1 (this week)**: HIGH compliance + sales-unblock items.
- **Wave 2 (this month)**: HIGH-volume hygiene.
- **Wave 3 (this quarter)**: enrichment + segmentation.
- **Wave 4 (ongoing)**: always-on setups + metadata housekeeping.

Sequence respects dependencies. Don't put a `setup-engagement-suppression` (always-on) before `suppress-ghost-contacts` (backfill).

## Step 4 — Write outputs

```
./outputs/hubspot-cleanup-roadmap/{YYYY-MM-DD-HHMM}/
  audit.csv         # the work list, ordered
  summary.md        # the plan, presentation-ready
```

`audit.csv` columns per shared convention plus:
`wave, sequence_order, axis, suggested_skill, estimated_records_affected, estimated_runtime, depends_on (skill names), roi_signal, roi_estimate`.

`summary.md` structure:

```markdown
# HubSpot Cleanup Roadmap — {date}

Built from audit dated {audit_date}.

## Executive overview
The portal has {N} actionable issues across {M} axes. Total estimated effort: ~{hours}. Top ROI from {top_axis} and {second_axis}.

## Wave 1 — This week (~{hours})
1. **hubspot-suppress-unsubscribers** — 1,247 contacts, compliance + ~$X/mo billing reduction. Run first.
2. **hubspot-reassign-orphan-records** — 89 records, sales unblock. Run second.
3. ...

## Wave 2 — This month (~{hours})
...

## Wave 3 — This quarter (~{hours})
...

## Wave 4 — Ongoing setups
- **hubspot-setup-engagement-suppression** — run after Wave 2 backfill.
- **hubspot-setup-bounce-threshold** — run after Wave 1 backfill.

## How to execute
For each item, the skill name is exactly what to invoke in Claude. The Baseloop workspaces accumulate over time; you don't lose state between sessions.
```

## Edge cases

- **No prior audit**: skill halts and tells the user to run `hubspot-audit` first.
- **Audit older than 30 days**: warn the user that the numbers may have drifted; offer to re-run audit first.
- **Single critical issue dominates** (e.g., 100k+ unsubscribers in the divergent state): roadmap becomes one wave. That's the correct answer; surface it.

## Why this matters

Audits without sequencing become a wall of "everything is broken" that paralyzes the team. The roadmap turns "fix everything" into "do these three things this week" — a concrete, achievable next step. The dependency awareness avoids the common mistake of setting up always-on suppression before clearing the existing ghost-contact backlog.
