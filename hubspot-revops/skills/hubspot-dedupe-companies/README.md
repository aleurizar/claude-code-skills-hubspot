# hubspot-dedupe-companies

Find duplicate company records in HubSpot. Prepare them for safe, human-approved merging via Baseloop.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

## What it does

1. Reads every company in your HubSpot portal via the HubSpot MCP.
2. Scores duplicate candidates by domain similarity, name similarity, and association weighting.
3. Writes `audit.csv` and `summary.md` to `./outputs/hubspot-dedupe-companies/{date}/`.
4. Builds a Baseloop workspace where each pair gets per-row AI analysis and a human approval column.
5. Hands you the workspace URL. You approve in batches. Baseloop merges to HubSpot.

Claude never writes to HubSpot directly. Every merge passes through your approval.

## Prerequisites

- Claude Code with skills enabled.
- **HubSpot MCP** connected (official HubSpot MCP, Anthropic's HubSpot MCP, or compatible variant).
- **Baseloop MCP** connected.
- HubSpot connected on the Baseloop side (verify via `get_connected_platforms`) — Baseloop's merge action needs its own HubSpot integration in addition to the MCP.

## How to install

1. Download the latest `hubspot-dedupe-companies.skill` zip from the Releases page.
2. Put the extracted skill folder under `~/.claude/skills/`.
3. In Claude Code, ask something like: "Help me dedupe companies in HubSpot."

## Trigger phrases

The skill auto-triggers on phrases like:

- "find duplicate companies in HubSpot"
- "company merge audit"
- "we have a bunch of duplicate accounts in our CRM"
- "split company records, breaking attribution"
- "HubSpot's built-in dedupe misses cases"
- "quarterly CRM hygiene — start with companies"

You don't have to say "dedupe" explicitly; the description handles synonyms.

## Output

```
./outputs/hubspot-dedupe-companies/2026-05-18-1342/
  audit.csv         # one row per duplicate pair, scored HIGH/MEDIUM/LOW
  summary.md        # one-page report
  baseloop.url      # text file with the Baseloop workspace URL
```

The summary leads with the headline number ("Found 247 duplicate pairs; merging will reduce your company count from 1,847 to 1,605") and lists the top 10 pairs across the severity range so you can sanity-check the audit logic before opening Baseloop.

## What it deliberately does NOT do

- It does not write to HubSpot. Ever.
- It does not auto-merge customer + non-customer pairs (flagged `review`).
- It does not auto-merge pairs with open deals on either side (flagged `review`).
- It does not delete records. Merges preserve all associated history.

## Caveats

- HubSpot's own merge UI is the fallback. Baseloop calls the merge endpoint that HubSpot exposes; behavior matches what you'd see in the UI.
- The skill cannot tell sub-brands (`acme.com`, `acme-eu.com`) from true duplicates. Those get flagged `review` and you make the call in Baseloop.
- On portals with 100+ companies sharing a single domain (consultancies, freelancers on `gmail.com`), the skill buckets those separately and flags `review` rather than scoring every pair. Cuts run time on edge-case portals.

## Distribution

Private/internal distribution only.
