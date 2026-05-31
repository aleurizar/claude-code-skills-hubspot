---
name: hubspot-build-lead-scoring
description: Build a lead scoring model from HubSpot's historical conversion data (MQL → SQL, SQL → closed-won) and propose scoring rules via Baseloop with human approval before any score gets written back. Pulls conversion data, fits weights to fit and behavior signals (industry, size, geo, engagement, source), proposes a transparent rule-based score, and builds a Baseloop workspace where the user reviews rules and approves writing the score to a custom HubSpot property. Use this skill whenever the user mentions lead scoring, MQL scoring, fit/behavior scoring, predictive lead scoring, sales prioritization model, or replacing intuition-based scoring with data-driven scoring — even if they don't say "scoring" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: data
---

# HubSpot Build Lead Scoring

Build a transparent rule-based lead scoring model from your historical conversion data. Approve the rules in Baseloop before any score writes back to HubSpot.

## What this skill does

1. Pull conversion data from HubSpot — contacts and their lifecycle transitions, plus deal outcomes.
2. Compute lift per fit signal (industry, size, geo) and per behavior signal (opens, clicks, demo requests, form fills).
3. Compose a rule-based scoring formula with transparent weights.
4. Produce `audit.csv` (the scoring rules) and `summary.md` (analysis + projected score distribution).
5. Build a Baseloop workspace where the user reviews each rule, then reviews scored contacts before any score writes to HubSpot.

## Before you start

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-baseloop-workflow-pattern.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight. Ask:

> Time window for historical conversions — default 12 months. Want longer?
>
> Scoring style — default "fit + behavior" two-axis (0-100 fit, 0-100 behavior). Alternative: single composite 0-100. Composite is simpler; two-axis is more diagnostic. Default works for most.

## Step 1 — Pull conversion data

Pull contacts whose lifecycle stage has transitioned in the window:

- MQL date: `hs_lifecyclestage_marketingqualifiedlead_date`
- SQL date: `hs_lifecyclestage_salesqualifiedlead_date`
- Customer date: `hs_lifecyclestage_customer_date`

For each contact, pull associated company firmographics and engagement counters (`hs_email_open`, `hs_email_click`, `hs_analytics_average_page_views`, form-fill counts).

## Step 2 — Compute lift per signal

For each candidate fit signal (industry, employee bucket, country):
- Conversion rate = `count(SQL → customer) / count(MQL → SQL)` for contacts matching that signal.
- Lift = signal-conversion-rate / baseline-conversion-rate.

For each behavior signal (open count, click count, page-view count, form fills):
- Bin into low/medium/high.
- Compute conversion lift per bin.

Surface the top 10 signals by lift with sample-size caveats. Signals with <25 supporting observations are "directional only" — don't put weight on them in the final model.

## Step 3 — Compose scoring formula

Default shape (two-axis):

```
fit_score (0-100) =
   30 if industry in (top-3 by lift)
 + 25 if employees in (top size bucket by lift)
 + 20 if country in (top geo by lift)
 + 15 if jobtitle matches a known buyer pattern
 + 10 if has_associated_company AND company is in the customer base's industry mix

behavior_score (0-100) =
   25 per high-lift behavior signal (capped at 100)
 + adjustments for recency: behaviors >90 days old count half
```

Per-rule weights are derived from the lift analysis. If a signal has near-zero lift, drop it.

## Step 4 — Write outputs

CSV columns per shared convention. This is a rules file:

```
rule_id, axis (fit | behavior), rule_name,
condition, weight, supporting_lift, sample_size,
recommended_action (review)
```

`summary.md` headline: "Derived {N} fit rules and {M} behavior rules from {N_conversions} conversions over the last {months} months. Projected score distribution: {p}% of MQLs above 60, {q}% above 80."

## Step 5 — Build Baseloop workflow

| Field          | Value                                                                |
|----------------|----------------------------------------------------------------------|
| Workspace      | `HubSpot Lead Scoring — Model — {YYYY-MM-DD}`                        |
| Table          | `Scoring Rules`, emoji `:dart:`                                      |
| AI agent       | Skip — rules are derived deterministically.                          |
| Approval       | Standard four-state enum, default `pending`.                         |
| Action         | When all rules in the model are approved, the user clicks a "build scored-contact review table" action that: (a) creates `lead_score_fit` and `lead_score_behavior` custom properties if missing, (b) computes proposed scores for contacts into a second `Scored Contacts` table, and (c) adds a per-contact approval field plus `update_contact` write action gated by `approval == 'approve'`. |
| View           | `Pending Review`, filter `approval = pending`, sort `axis asc, weight desc`. |

The model build action is gated on ALL rules being `approve` or `skip` — a single `pending` blocks the build. This forces explicit acceptance of every weight. Scores still do not write immediately: the second table is the row-level review surface, and HubSpot writes fire only for approved contacts.

## Edge cases

- **Sparse data**: <100 conversions → the model is mostly noise. Surface explicitly; recommend running a "lite" version with only fit signals.
- **Behavior recency**: a contact who opened 50 emails in 2023 but nothing in 2025 isn't engaged. The recency adjustment matters; don't drop it.
- **Negative signals**: some signals (e.g., free-email-provider domain, generic job title "consultant") have negative lift. Include as deductions (negative weights) when supported by data.
- **Overfitting risk**: if a single signal accounts for 80% of conversions, the model is one-axis. Note explicitly — that's a marketing/sourcing story, not a scoring win.

## Why this matters

Lead scoring drives sales prioritization. Without a data-grounded model, the score is the marketing director's intuition. Reps don't trust it; the score gets ignored. A rule-based, transparent model derived from actual conversion data is the only kind reps trust. The skill makes the analysis + rule-derivation a one-shot operation and gates every weight on human approval.
