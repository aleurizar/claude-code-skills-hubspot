---
name: hubspot-cleanup-integrations
description: Identify HubSpot integrations that are disconnected (auth failed, app deauthorized) or noisy (creating bad records, syncing junk data). Audit-only metadata skill; user disconnects or reconfigures in HubSpot's integration UI. Use this skill whenever the user mentions broken integrations, failing connectors, noisy integrations creating junk records, integration sprawl, integration audit before security review, or routine integration housekeeping — even if they don't say "cleanup-integrations" explicitly.
metadata:
  version: 0.1.0
  pack: hubspot-revops
  skill_type: metadata
---

# HubSpot Cleanup Integrations

Find HubSpot integrations that are disconnected (failing) or noisy (creating bad data). Produce a CSV for the user to disconnect or reconfigure.

## What this skill does

1. Pull every connected integration via the HubSpot MCP (apps marketplace + custom integrations).
2. Per integration: check connection status, sync errors, records created/updated last 30 days, junk-rate (if detectable).
3. Classify: ACTIVE, DISCONNECTED, NOISY, DORMANT.
4. Produce `audit.csv` + `summary.md`.

## Before you start

- `references/_shared-architecture-overview.md`
- `references/_shared-hubspot-data-model.md`
- `references/_shared-revops-rules.md`
- `references/_shared-output-conventions.md`

## Step 0 — Pre-flight

Standard pack pre-flight. The integration listing API may require Super Admin scope; if not available, the skill works from partial data and notes the limitation.

## Step 1 — Pull integrations

```
integration_id, name, connector_type (app | custom_oauth | private_app | webhook),
connection_status (connected | disconnected | error),
last_successful_sync, last_error_message,
records_created_last_30d, records_updated_last_30d,
installed_by_user_id, installed_at
```

For each integration, optionally sample recent records it created to check for junk (email-stuffed name fields, missing required properties, etc.).

## Step 2 — Classify

- **DISCONNECTED**: `connection_status` in (`disconnected`, `error`) for 7+ days.
- **NOISY**: `records_created_last_30d > 1000` AND junk-rate > 20% in sampled records.
- **DORMANT**: `connection_status = connected` AND no records created/updated in 90+ days.
- **ACTIVE**: anything else.

## Step 3 — Score and write outputs

| Classification    | Score  | Action       |
|-------------------|--------|--------------|
| DISCONNECTED      | HIGH   | reconnect or disconnect    |
| NOISY             | HIGH   | reconfigure or disconnect  |
| DORMANT           | MEDIUM | review (often safe to disconnect) |
| ACTIVE            | (skip — not in CSV)            |

CSV columns per shared convention plus:
`integration_name, connector_type, connection_status, last_successful_sync, last_error, records_created_30d, junk_rate, installed_by`.

`summary.md` headline: total integrations + per-classification breakdown. Top 5 disconnected (immediate fix), top 5 noisy (data quality risk).

## Step 4 — Hand off

```
Audit complete. Open HubSpot → Settings → Integrations → Connected Apps.
Top priorities: {N disconnected} (sync has been failing — reconnect or remove), {M noisy} (creating junk records — reconfigure mapping).
Note: do not remove an integration if it's bi-directional and another system depends on it (e.g., Salesforce sync).
```

## Edge cases

- **Bi-directional integrations** (Salesforce ↔ HubSpot sync): removing the HubSpot side may break the Salesforce side. Surface as "verify other side before disconnecting."
- **Custom integrations (private apps)**: built in-house; the company may still need them even if dormant. Flag DORMANT but don't auto-recommend disconnect.
- **Critical integrations** (payment processors, calendaring, video): even if dormant, these often must stay connected for compliance / audit reasons. Surface a "criticality" hint based on connector_type.
- **OAuth token expiry vs intentional disconnect**: DISCONNECTED could be a temporary token issue. The skill checks `last_error_message` for "token expired" vs "permission denied" — the latter is more likely to be intentional.

## Why this matters

Disconnected integrations silently fail. The data they were supposed to sync is missing; reports look correct but are wrong by some delta. Noisy integrations actively pollute the database. Most teams set up integrations during launches and never audit them. The skill is the quarterly accountability moment — every integration justifies its existence with a recent successful sync and a meaningful contribution to the data.
