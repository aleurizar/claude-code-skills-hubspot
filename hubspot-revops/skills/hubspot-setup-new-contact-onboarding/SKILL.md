---
name: hubspot-setup-new-contact-onboarding
description: Build an always-on Baseloop workflow that enriches every new HubSpot contact on arrival (job title, company size, industry, geo normalization) so the database stays clean as new contacts flow in. Replaces the manual "run enrichment after every quarterly import" pattern. Builds the workflow once; it runs forever. Use this skill whenever the user mentions automating contact enrichment on intake, always-on enrichment, new-lead onboarding, post-form-submit enrichment, post-CSV-import enrichment, or "set it up once and stop running quarterly cleanups" — even if they don't say "automation" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: data
---

# HubSpot Setup New Contact Onboarding

Build an always-on Baseloop workflow that enriches every new HubSpot contact on arrival. The workflow runs forever after Claude builds it. The user approves new-contact enrichments row-by-row from a continuously updating workspace.

This is the always-on sibling of the one-shot enrichment skills (`hubspot-populate-job-titles`, `hubspot-populate-industries`, etc.). Use those for backfill on existing data; use this skill so new contacts arrive clean.

## What this skill does

1. Verify the prereq enrichment Baseloop actions are connected (job-title, company-size, industry, geo normalization).
2. Build a Baseloop workspace with a webhook-triggered ingestion from HubSpot's "contact created" event.
3. Set up enrichment fields with the same prompts as the one-shot skills.
4. Set up a human approval gate per row and a write-back action.
5. Hand off the webhook URL; the user wires HubSpot's "contact created" workflow to POST to it.

The skill builds the architecture, not a one-time audit. The CSV output here describes what the user is enabling, not a backlog to clear.

## Before you start

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-baseloop-workflow-pattern.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight + ask which enrichment dimensions to include:

> Default: job title, industry, company size, geo normalization. Anything to add or skip?

Also confirm the user is ready to wire a HubSpot workflow to the Baseloop webhook (an ops task they'll do after the skill finishes).

## Step 1 — Build the Baseloop workspace

| Field          | Value                                                                |
|----------------|----------------------------------------------------------------------|
| Workspace      | `HubSpot Auto-Onboarding — New Contacts`                             |
| Table          | `Incoming Contacts`, emoji `:door:`                                  |
| Trigger        | `send_webhook_data` webhook receiving HubSpot's contact-created payload (configured at the table level). |

Columns:

```
hs_object_id, email, firstname, lastname, jobtitle,
associatedcompanyid, country, state,
ingestion_timestamp, source (webhook|backfill)
```

## Step 2 — Add enrichment fields (one per dimension)

For each selected dimension, add an AI agent field with the same prompt as the corresponding one-shot skill:

- `proposed_jobtitle` — from `hubspot-populate-job-titles` prompt.
- `proposed_industry` — from `hubspot-populate-industries` prompt, constrained to the portal's industry enum.
- `proposed_employees` and `proposed_revenue` — from `hubspot-populate-company-size` prompt.
- `proposed_country_normalized` / `proposed_state_normalized` — from `hubspot-normalize-geo-values` prompt.

Each enrichment field's `autoRunCondition` gates on the row arriving + the current value being empty / non-canonical. Don't burn enrichment credits on rows where the value is already correct.

## Step 3 — Approval and write-back

| Field          | Value                                                                |
|----------------|----------------------------------------------------------------------|
| Approval       | `approval` enum: `pending`, `approve`, `reject`, `skip`. Default `pending`. |
| Action         | `update_contact` writing back any populated proposed-* fields. `autoRunCondition: "approval == 'approve'"`. |
| View 1         | `Pending Review` — `approval = pending`. The user's daily landing.  |
| View 2         | `Approved Today` — `approval = approve` AND `ingestion_timestamp >= today`. For audit. |
| View 3         | `Skipped / Rejected` — for periodic review of patterns.             |

## Step 4 — Write outputs

CSV columns per shared convention — for this skill, the CSV is the architecture description, not a backlog:

```
component, status, configured_value, notes
```

Example rows:

```
webhook_endpoint, configured, <baseloop-webhook-url>, "wire to HubSpot 'contact created' workflow"
field_proposed_jobtitle, configured, ai_agent (person enrichment action), "gated on email notNull and jobtitle empty"
approval_gate, configured, four-state enum, "default pending"
write_action, configured, update_contact, "fires only on approval == 'approve'"
```

`summary.md` is a setup-and-runbook document, not an audit summary:

```markdown
# HubSpot Auto-Onboarding — Setup Complete

## What you have now
Always-on enrichment for every new contact arriving in HubSpot.
{N} enrichment dimensions configured.

## Wire it up (do this manually in HubSpot)
1. In HubSpot, go to Workflows → Create workflow.
2. Trigger: "Contact created".
3. Action: "Send a webhook" → POST to: {baseloop_webhook_url}
4. Activate.

## How to operate it
- Open the Baseloop workspace at {url}
- Each morning, review the "Pending Review" view.
- Bulk-approve high-confidence rows, individually review low-confidence.
- Anything you skip stays in the view until you decide.

## What it won't do
- Won't enrich without your approval.
- Won't reach back into existing contacts (run the one-shot populate-* skills for backfill).
- Won't fire on contact updates, only creations.
```

## Edge cases

- **Webhook back-pressure**: if HubSpot sends a burst of 1000 new contacts, the AI agent fields take time to run. The workspace accumulates rows in `pending`. That's the design — no auto-writes. The user catches up at their pace.
- **Duplicate webhook deliveries**: HubSpot may retry on failure. The table should dedupe on `hs_object_id` + `ingestion_timestamp` (use Baseloop's row-uniqueness constraint).
- **Contacts created via API vs UI vs form**: the HubSpot "contact created" trigger covers all three. No skill-side handling needed.
- **GDPR + new contacts**: if the contact's country is in the EU, the AI enrichment might pull data from public sources. Make sure the user's privacy policy covers this; surface in the runbook.

## Why this matters

The hygiene + enrichment one-shot skills clean today's mess. Without an always-on workflow, the mess returns immediately as new contacts flow in. This skill is pillar #3 of the pack ("set it up once, runs forever") in practice. Every new contact gets enriched on intake; the user reviews in batches; the database stays clean without recurring manual cleanup.
