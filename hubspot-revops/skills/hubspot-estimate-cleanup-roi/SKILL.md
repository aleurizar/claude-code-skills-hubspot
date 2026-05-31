---
name: hubspot-estimate-cleanup-roi
description: Calculate time and revenue impact per cleanup recommendation in a HubSpot audit / roadmap output. Turns the qualitative "this is high impact" labels into concrete dollar and hour estimates tied to portal-specific numbers (HubSpot bill, deal velocity, sales-rep cost). Audit-only metadata skill. Use this skill whenever the user mentions ROI estimation for cleanup work, "what's the dollar value of fixing this", justifying cleanup work to leadership, building a business case for hygiene, or attaching numbers to a quarterly roadmap — even if they don't say "ROI" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: metadata
---

# HubSpot Estimate Cleanup ROI

Calculate concrete time and revenue impact per cleanup recommendation. Produces the dollar numbers RevOps needs to justify the cleanup work to finance / leadership.

## What this skill does

1. Read the most recent `hubspot-audit` or `hubspot-cleanup-roadmap` output.
2. Pull portal-specific inputs: marketable contact count, HubSpot plan tier, deal velocity, rep headcount.
3. Estimate ROI per finding using transparent formulas.
4. Produce `audit.csv` (per-finding ROI) + `summary.md` (totals + business case).

## Before you start

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight. Read prior audit/roadmap output. Ask one question if the user hasn't provided context:

> Quick inputs for the ROI math (any defaults you don't have are best-guesses I'll use, and you can override afterward):
>   - HubSpot Marketing Hub tier (Starter / Professional / Enterprise)?
>   - Approximate cost per marketable contact above your plan's free tier?
>   - Fully-loaded cost per AE/SDR per year? (default: $150k)
>   - Average ACV? (will pull from closed-won data if not provided)

Defaults are visible in `summary.md` so the user can override.

## Step 1 — Pull portal-specific inputs

If not user-provided, derive from HubSpot:

- **Marketable contact count**: query for `hs_marketable_status = marketing`.
- **Average ACV**: from closed-won deals in last 12 months.
- **Median deal velocity**: from closed-won deals in last 12 months.
- **Active rep count**: from owners API (excluding deactivated).

## Step 2 — Apply ROI formulas

| Axis                  | Formula                                                                                  |
|-----------------------|------------------------------------------------------------------------------------------|
| unsubscribers         | `affected_count × monthly_cost_per_marketable × 12` + compliance risk (qualitative)      |
| bouncers              | `affected_count × monthly_cost_per_marketable × 12` + sender-reputation lift (qualitative) |
| ghost contacts        | `affected_count × monthly_cost_per_marketable × 12` (annualized billing reduction)       |
| dedupe companies      | `pair_count × $40 reporting-error cost × 4 quarters` (heuristic)                          |
| dedupe contacts       | `pair_count × $20 attribution-error cost × 4 quarters` (heuristic)                        |
| orphan records        | `affected_count × $80 per record sales-productivity unblock` (heuristic)                  |
| missing firmographics | `affected_count × $5 per record outbound-list-quality lift` (heuristic)                   |
| inactive_users        | `inactive_seat_count × annual_seat_cost`                                                   |
| metadata cleanup      | `cleanup_count × 0.5 hours × loaded_revops_cost_per_hour` (RevOps time savings)            |

Where heuristics are used, label them HEURISTIC clearly in the summary. They're directional, not auditable; the user can swap in their own numbers.

## Step 3 — Write outputs

```
./outputs/hubspot-estimate-cleanup-roi/{YYYY-MM-DD-HHMM}/
  audit.csv         # per-finding ROI breakdown
  summary.md        # business case
```

`audit.csv` columns per shared convention plus:
`axis, finding_type, count, formula, inputs_used, estimated_annual_value_usd, estimate_quality (HARD | HEURISTIC), notes`.

`summary.md` structure:

```markdown
# Cleanup ROI Estimate — {date}

Inputs used (override these and re-run if wrong):
- Marketable contact cost: ${X}/month above your plan's free tier.
- AE fully-loaded cost: ${Y}/year ({rep_count} reps).
- Median ACV: ${Z} from closed-won data.

## Total estimated annual value
${total}/year across all findings.

  Hard-numbered: ${hard_total}/year
  Heuristic: ${heuristic_total}/year

## Top items by value
| Rank | Item                                       | Annual value | Quality   |
|------|--------------------------------------------|--------------|-----------|
| 1    | Suppress 1,247 divergent unsubscribers     | $X           | HARD      |
| 2    | Reassign 89 orphan records                 | $Y           | HEURISTIC |
| ...  | ...                                        | ...          | ...       |

## Cost to achieve
- One-shot skills: ~{hours} hours of RevOps time (mostly Baseloop review/approval).
- Always-on setups: one-time {hours} hour setup + ongoing ~10 min/week review.

## Net first-year value
${total} − ${cost} = **${net}**

## How to use this
- Take the headline to finance for budget conversations.
- Use the per-item breakdown to defend specific cleanups in the roadmap.
- The HEURISTIC labels are honest — when finance asks "where did this number come from", the formula and inputs are in the CSV.
```

## Edge cases

- **No closed-won deals to derive ACV**: ask the user for it directly; default to $20k as a B2B-SaaS sanity number with a clear caveat.
- **Free HubSpot plan**: marketable-cost axis is $0; skill skips that category in the value calculation but still surfaces the count for non-monetary impact.
- **Enterprise plan with custom contracts**: marketable-cost is often opaque; user provides their actual cost per contact and the skill uses it.
- **Heuristic numbers are honest about being heuristic**: the skill never inflates. If finance pushes back on heuristics, the user can swap in their own number — the formula is transparent.

## Why this matters

"Why should we spend a week cleaning up HubSpot?" is the most common question RevOps gets when proposing this work. Without dollar numbers, the answer is "trust me." With this skill, the answer is "here's $X/year in line items finance can verify." That's the difference between getting the cleanup approved and not.
