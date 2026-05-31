---
name: hubspot-tier-target-accounts
description: Score existing HubSpot company records against the ICP tier definitions and write each company's tier back via Baseloop with human approval. Reads tier definitions (from hubspot-define-icp-tiers or a user-provided rule set), scores every company in the portal, and builds a Baseloop workspace where the user reviews tier assignments before they write to the icp_tier custom property. Use this skill whenever the user mentions tagging accounts by tier, applying ICP tiering to existing companies, account scoring, prioritizing target accounts, tier-1/tier-2 list building, or rolling out a tier framework to the portal — even if they don't say "tier" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: data
---

# HubSpot Tier Target Accounts

Score every company in HubSpot against your ICP tier definitions. Write the tier back to a custom property through a human-approved Baseloop workflow.

Typically run after `hubspot-define-icp-tiers`. If tier definitions don't exist, the skill asks the user to either run `hubspot-define-icp-tiers` first or provide rules manually.

## What this skill does

1. Read the ICP tier definitions (from output of `hubspot-define-icp-tiers` or supplied by the user).
2. Pull every company from HubSpot.
3. Apply the tier rules to score each company.
4. Produce `audit.csv` + `summary.md`.
5. Build a Baseloop workspace where the user reviews assignments and approves writing `icp_tier` per company.

## Before you start

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-baseloop-workflow-pattern.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight. Locate tier definitions:

- Check for a recent `outputs/hubspot-define-icp-tiers/` directory.
- If found, parse the latest `audit.csv` as the tier rules.
- If not found, ask the user to either run `hubspot-define-icp-tiers` first or paste the rules directly (industry + size + geo per tier).

Also check whether the `icp_tier` custom property exists on companies. If not, propose creating it after first approval.

## Step 1 — Pull companies

```
search_crm_objects(
  objectType: "companies",
  properties: [
    "hs_object_id", "name", "domain", "industry",
    "numberofemployees", "annualrevenue",
    "country", "state", "city",
    "hubspot_owner_id", "createdate",
    "lifecyclestage", "icp_tier",
    "num_associated_contacts", "num_associated_deals"
  ],
  limit: 200
)
```

## Step 2 — Apply tier rules

For each company, evaluate against tier rules in order (Tier 1 first; first match wins):

```python
def assign_tier(company, tiers):
    for tier in tiers:  # sorted Tier 1, Tier 2, Tier 3
        if matches(company, tier.rules):
            return tier.id
    return "outside_icp"
```

Match criteria from the tier definition: industry IN list, employees BETWEEN min/max, country IN list, optional extra signals.

## Step 3 — Score

| Condition                                              | Score  |
|--------------------------------------------------------|--------|
| Company is unassigned today AND now matches Tier 1     | HIGH   |
| Company changes tier (e.g. was Tier 2, now Tier 1)     | MEDIUM |
| Company is unassigned AND now matches Tier 2/3         | MEDIUM |
| Company falls outside any tier                          | LOW    |
| Company is already correctly tagged                     | (skip — no action needed) |

## Step 4 — Write outputs

CSV columns per shared convention plus:
`company_name, domain, industry, employees, country, current_tier, proposed_tier, change_type (assign | promote | demote | outside), reason`.

`summary.md` headline: "Scored {N} companies against {tier_count} tiers. {N_tier1} Tier 1, {N_tier2} Tier 2, {N_tier3} Tier 3, {N_outside} outside ICP."

## Step 5 — Build Baseloop workflow

| Field          | Value                                                                |
|----------------|----------------------------------------------------------------------|
| Workspace      | `HubSpot Tier — Target Accounts — {YYYY-MM-DD}`                      |
| Table          | `Tier Assignments`, emoji `:dart:`                                   |
| AI agent       | Skip — assignments are deterministic from the tier rules.            |
| Approval       | Standard four-state enum, default `pending`.                         |
| Action         | `update_company` setting `icp_tier = proposed_tier`. `autoRunCondition: "approval == 'approve'"`. |
| View           | `Pending Review`, filter `approval = pending`, sort `score desc`.    |

If `icp_tier` doesn't exist, the first action approved must create the property — show this clearly in the workspace's intro.

## Edge cases

- **Companies with sparse firmographics**: a company missing employees or country can't be tiered with confidence. Tag `outside_icp` with reason "insufficient data — run populate-* enrichment first." User can manually tier in Baseloop.
- **Tier conflicts**: a company that matches Tier 1 on industry but is the wrong size — depends on tier definition's logic. The rules use AND across axes by default; the company fails the size axis and falls through to Tier 2 (or outside).
- **Demoting an existing Tier 1 to Tier 2**: surface explicitly; this is a politically sensitive change. Require explicit approval per row (never bulk-approve demotions).
- **Re-tiering after a definition change**: if the user re-runs `hubspot-define-icp-tiers` and the rules shift, expect lots of MEDIUM (change-tier) rows. Sort `change_type` descending in the view so the changes surface first.

## Why this matters

Tier definitions are useless until every company is tagged. Manually tagging 1,000+ companies is slow and inconsistent. Bulk-tagging via a script is dangerous (a single bug mis-tiers everyone). The skill's batch-approve flow lets the user spot-check the assignments before they fire, in a way the user trusts more than a one-shot script.
