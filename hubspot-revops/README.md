# HubSpot RevOps — Claude Desktop plugin

One drag-and-drop install for all 34 HubSpot RevOps skills.

## What's in it

A Claude Code plugin bundling the HubSpot RevOps skill pack (audit, cleanup, dedupe, suppression, enrichment, lifecycle, segmentation) and the Baseloop MCP server.

The skill source-of-truth lives at `skills/packs/hubspot-revops/` in this repo. This plugin folder is the **distribution shape** for Claude Desktop — its `skills/` subdirectory is populated at package time by `scripts/package_plugin.py`.

## Install in Claude Desktop

1. Build the zip from the repo root:
   ```
   make package-hubspot-plugin
   ```
   Output lands at `dist/hubspot-revops-<version>.zip`.

2. In Claude Desktop:
   - Open the **Cowork** tab
   - Click **Customize** → **Browse plugins** → **Personal** → **+** → **Add from file**
   - Pick `dist/hubspot-revops-<version>.zip`

Claude Desktop will install the plugin, register all 34 skills, and wire up the Baseloop MCP server.

## When to use the plugin vs. individual `.skill` zips

- **Plugin (this folder)** — one install, all 34 skills, MCP server included. Best for full-pack users.
- **Individual `.skill` zips** (built by `make package-hubspot`) — pick-and-choose, one skill at a time. Best for trying a single capability or uploading to claude.ai.

Both ship from the same source folders under `skills/packs/hubspot-revops/`.
