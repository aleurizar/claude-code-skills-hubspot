# hubspot-cleanup-lists

Identify HubSpot lists that are stale, empty, broken, or duplicated. Get back a CSV of archive candidates and clean up in HubSpot's UI.

Part of the **HubSpot RevOps skill pack** — 34 skills that audit and clean a HubSpot portal without ever giving Claude write access to your CRM.

This is a **metadata skill**. It reads HubSpot's configuration (lists, in this case), produces a report, and tells you where in the UI to act. There is no Baseloop workflow — list management is a UI configuration task, not a data task, so the cleanup happens directly in HubSpot.

## What it does

1. Reads every list in your HubSpot portal via the HubSpot MCP.
2. Cross-references which lists are used by active workflows and campaigns.
3. Classifies each list: ACTIVE, STALE, EMPTY, BROKEN, DUPLICATE, or TEST.
4. Writes `audit.csv` and `summary.md` to `./outputs/hubspot-cleanup-lists/{date}/`.
5. Tells you where in HubSpot's UI to do the archiving.

## Prerequisites

- Claude Code with skills enabled.
- **HubSpot MCP** connected with at minimum: list listing, workflow listing, campaign listing.
- Baseloop MCP is NOT required (this is a metadata skill).

If your HubSpot MCP variant doesn't expose workflow or campaign listing, the skill still works — it skips the cross-reference check and notes the limitation in the summary.

## How to install

1. Download the latest `hubspot-cleanup-lists.skill` zip from the Releases page.
2. Put the extracted skill folder under `~/.claude/skills/`.
3. In Claude Code, ask something like: "Help me clean up the lists in HubSpot."

## Trigger phrases

The skill auto-triggers on phrases like:

- "clean up old HubSpot lists"
- "the list picker in HubSpot is unusable"
- "we have hundreds of stale lists from old webinars"
- "find broken smart lists with deleted properties"
- "quarterly HubSpot housekeeping — start with lists"
- "duplicate lists in HubSpot"

## Output

```
./outputs/hubspot-cleanup-lists/2026-05-18-1342/
  audit.csv         # one row per actionable list, scored HIGH/MEDIUM/LOW
  summary.md        # one-page report with top-10 archive candidates
```

ACTIVE lists are deliberately omitted from the CSV — the audit's job is to surface candidates for action, not enumerate healthy lists. Their count is in the summary for context.

## What it does NOT do

- It does not write to HubSpot. Ever.
- It does not delete or archive any list automatically — the recommended actions are for you to act on in HubSpot's UI.
- It does not flag default HubSpot lists ("All Contacts" etc.).
- It does not build a Baseloop workflow — list management is a UI task, not a data task.

## Caveats

- **Static lists owned by sales reps** can look stale but be actively used (saved searches the rep refers back to). The skill flags these as STALE with a `reason` of "confirm with the owner before archiving" — don't bulk-archive without checking.
- **Smart lists with broken filters** silently return zero members. The skill catches these by parsing the filter definition; the `broken_property` column names the specific property to fix.
- **Cross-reference accuracy** depends on your HubSpot MCP variant. If it can't read workflows or campaigns, you may see lists flagged STALE that are actually referenced — the summary will tell you when this is the case.

## Distribution

Private/internal distribution only.
