---
name: hubspot-define-icp-tiers
description: Generate ICP tier definitions from closed-won deal patterns in HubSpot and propose tier rules via Baseloop with human approval before any tagging rollout. Pulls closed-won deals over a 12+ month window, derives firmographic signatures (industry, size, geo, deal velocity), proposes 3-5 ICP tiers ranked by fit-to-revenue, and builds a Baseloop workspace where the user reviews and approves tier definitions. Use this skill whenever the user mentions defining ICP, building a tier framework, "tier 1 / tier 2 / tier 3" account segmentation, ICP refresh from real customer data, or replacing intuition-based tiering with data-driven tiers — even if they don't say "ICP tiers" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: data
---

# HubSpot Define ICP Tiers

Generate ICP tier definitions from your closed-won deal patterns. Build a Baseloop workspace where you review and approve tier rules before any tagging fires.

This skill is a sibling to `gtm-icp-definition` (a separate broader skill that produces a written ICP document). This one focuses on a tighter output: 3-5 tier definitions + the rules that assign records to them.

## What this skill does

1. Pull closed-won deals from HubSpot (12-month default window).
2. Aggregate firmographic patterns: industry distribution, size bands, geo concentrations, deal velocity, ACV bands.
3. Cluster into 3-5 proposed tiers (Tier 1 = top fit + revenue, Tier 3 = marginal fit).
4. Produce `audit.csv` with the proposed tier rules and `summary.md` with the analysis.
5. Build a Baseloop workspace where the user reviews and approves tier definitions. Account tagging happens later in `hubspot-tier-target-accounts`.

## Before you start

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-baseloop-workflow-pattern.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight. Ask:

> Time window for the closed-won deals — default 12 months. Common alternatives: 24 months (more data, but might span a strategy change), 6 months (only recent, but small sample). What works?

Also confirm:
> How many tiers — default 3 (Tier 1 / 2 / 3). Larger orgs sometimes want 5. Smaller datasets work better with 2 (Strong fit / Weak fit). What works?

## Step 1 — Pull closed-won deals + associated companies

```
search_crm_objects(
  objectType: "deals",
  filterGroups: [{filters: [
    {propertyName: "hs_is_closed_won", operator: "EQ", value: "true"},
    {propertyName: "closedate", operator: "GTE", value: "<unix-ms-N-months-ago>"}
  ]}],
  properties: ["hs_object_id", "amount", "closedate", "pipeline",
               "hubspot_owner_id", "dealtype"],
  limit: 200
)
```

For each deal, pull the associated company's firmographics (`industry`, `numberofemployees`, `country`, `annualrevenue`).

## Step 2 — Aggregate patterns

For each axis:

- **Industry**: count deals per industry. Compute win rate per industry (need `lifecyclestage = customer` denominator from all companies in that industry).
- **Size**: bucket employees (1-10, 11-50, 51-200, 201-1000, 1001+) and revenue (`<$1M`, `$1-10M`, `$10-50M`, `$50-500M`, `$500M+`).
- **Geo**: count per country; if 80%+ in one country, derive state/region within it.
- **Deal velocity**: median days from `createdate` to `closedate`.
- **ACV**: bucket deal `amount` (small / mid / large per portal-relative distribution).

Surface concentration patterns: "60% of closed-won is in SaaS + Marketing/Adtech + Fintech, with 200-1000 employees, in NA + UK + DACH."

## Step 3 — Propose tiers

Compose 3-5 tiers using the highest-concentration patterns:

```
Tier 1 (Ideal):
  industry IN ("SaaS", "Adtech")
  numberofemployees BETWEEN 200 AND 1000
  country IN ("US", "GB", "DE")
  -- median 47% close rate, $84k median ACV

Tier 2 (Strong):
  industry IN ("Fintech", "EdTech")
  numberofemployees BETWEEN 50 AND 1000
  country IN ("US", "GB", "DE", "NL", "FR")
  -- median 28% close rate, $52k median ACV

Tier 3 (Marginal):
  industry IN (the rest of top-10 industries)
  numberofemployees BETWEEN 50 AND 2000
  -- median 12% close rate, $34k median ACV
```

Anything outside these is "Outside ICP" — flag for review, don't tier.

## Step 4 — Write outputs

CSV columns per shared convention. This skill's CSV is a tier-definition file, not a per-record one — `hs_object_id` is the tier number (1, 2, 3), `score` is the close rate band (HIGH/MEDIUM/LOW), `reason` is the pattern summary, `recommended_action` is `review`:

```
tier_id, tier_name, rule_industry, rule_employees_min, rule_employees_max,
rule_country, rule_other, projected_companies_matched,
median_close_rate, median_acv, median_velocity_days
```

`summary.md` headline: "Derived {N} ICP tiers from {N_deals} closed-won deals. Tier 1 covers {N_co} companies in your portal with a {X}% historical close rate and ${ACV} median ACV."

Show the supporting data — top-10 industries by deal count, employee-size distribution, geo distribution. Make the user able to sanity-check the tiers from the evidence, not just trust the output.

## Step 5 — Build Baseloop workflow

| Field          | Value                                                                |
|----------------|----------------------------------------------------------------------|
| Workspace      | `HubSpot ICP — Tier Definitions — {YYYY-MM-DD}`                      |
| Table          | `ICP Tier Definitions`, emoji `:dart:`                               |
| AI agent       | Skip — tier definitions are deterministic from the analysis.         |
| Approval       | Standard four-state enum, default `pending`. The user approves each tier definition (or rejects + tweaks).    |
| Action         | No HubSpot write action in this skill. When `approval == 'approve'`, mark the tier rule as approved and write the approved rule set to `outputs/hubspot-define-icp-tiers/{date}/approved-tiers.md` for `hubspot-tier-target-accounts` to consume. |
| View           | `Pending Review`, filter `approval = pending`, sort `tier_id asc`.   |

If the portal doesn't have an `icp_tier` custom property, note it in `summary.md` as a prerequisite for `hubspot-tier-target-accounts`. Do not create it here.

## Edge cases

- **Small datasets** (<25 closed-won deals): tiers are tentative. Surface explicitly in `summary.md`: "These tiers are derived from only N deals; treat as directional rather than locked."
- **Industry concentration risk**: if 80% of closed-won is in one industry, tiers collapse — surface as "single-industry pattern; consider broader tiering only after expansion into other industries."
- **Outliers**: one $5M deal can skew ACV medians. Use medians, not means, throughout. Report outliers separately ("1 deal > $1M, not used in tier ACV calculation").

## Why this matters

ICP tiers drive routing (Tier 1 → AE, Tier 2 → SDR, Tier 3 → marketing-nurture), prioritization (build outbound lists from Tier 1), and pricing (Tier 1 commands premium). Without data-driven tiers, the tiering is opinion-based and changes whenever leadership changes. The skill grounds tiers in actual closed-won evidence and makes the assignment one batch-approve.
