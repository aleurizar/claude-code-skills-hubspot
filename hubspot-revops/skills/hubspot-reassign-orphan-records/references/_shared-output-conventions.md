# Output Conventions

Every skill in the pack produces output in this exact shape so the user can navigate any skill the same way.

## File locations

Default output directory:

```
./outputs/{skill-name}/{YYYY-MM-DD-HHMM}/
  audit.csv          # required for every skill
  summary.md         # required for every skill
  baseloop.url       # data skills only; one-line text file with the workspace URL
```

The timestamp goes down to minutes so re-running the same skill on the same day doesn't clobber the previous run. If the user is on a system without a writeable filesystem (restricted environments), inline the CSV as a fenced code block and the summary as the response body — name the destination explicitly so the user knows.

## audit.csv — required columns

Every skill's CSV includes these columns first, in this order:

| Column                | Type     | Example                                  | Notes                                          |
|-----------------------|----------|------------------------------------------|------------------------------------------------|
| `hs_object_id`        | string   | `12345678901`                            | The HubSpot record ID. Stable across renames. Aggregate-only reports may use a stable synthetic ID such as the axis name. |
| `score`               | enum     | `HIGH`, `MEDIUM`, `LOW`                  | Severity tier. See revops-rules.md for definitions. |
| `reason`              | string   | `Hard-bounced 4 times since 2025-11-02` | One-sentence human-readable explanation.       |
| `recommended_action`  | enum     | `suppress`, `merge`, `enrich`, `archive`, `review`, `reassign`, `repair`, `create` | The action the Baseloop workflow will take if approved. Use `review` for manual HubSpot fixes where the exact edit happens in the UI. |

After these four, the skill adds its own columns. Conventions:

- **Pairing rows** (dedupe skills) prefix paired columns with `primary_` and `secondary_`.
- **Enrichment skills** include both the current value (e.g. `current_industry: NULL`) and the proposed value (e.g. `proposed_industry: SaaS`).
- **Owner reassignment** includes both `current_owner_id` (the deactivated user) and `proposed_owner_id`.

Don't invent new severity values. If a row doesn't fit `HIGH/MEDIUM/LOW`, the audit logic needs fixing — not a fourth tier.

## summary.md — required structure

A one-page report. The user reads this first, the CSV second.

```markdown
# {Skill name} — {Date}

## Headline
One sentence with the top number. Example: "Found 1,247 hard-bounced contacts still flagged as marketable, costing roughly $X/mo in HubSpot billing."

## Severity distribution
- HIGH: N records
- MEDIUM: N records
- LOW: N records (review individually)

## Top 10 examples
Table with the most-severe rows, including company name, contact name, the reason, and the recommended action. Concrete enough that a RevOps lead can sanity-check the audit logic by reading 10 rows.

## Recommended action
What the user should do next. For data skills: "Open the Baseloop workspace [URL], review the Pending Review view, approve in batches." For metadata skills: "Open HubSpot {section}, archive the {N} candidates in the CSV."

## Estimated impact
Concrete number. Examples:
- "Suppressing these will reduce marketable contacts from 12,400 to 11,153, lowering monthly HubSpot bill by ~$X."
- "Merging these will reduce company records from 1,847 to 1,605, fixing 242 cases of split account ownership."
- "Reassigning these to active owners unblocks 89 contacts currently unreachable by sales."

## Edge cases excluded
List of categories the audit deliberately did NOT flag, with reasons. Examples:
- "Skipped 23 customers with lifecycle = customer (never flag paying customers)."
- "Skipped 41 contacts with open deals (sales may still be working them)."
- "Skipped 117 contacts created in the last 30 days (too new to classify)."

## Next step
For data skills: a direct link to the Baseloop workspace's Pending Review view.
For metadata skills: a HubSpot deep link to the section to clean up, plus the CSV path.
```

The "Edge cases excluded" section is non-decorative. It tells the user *what the audit deliberately ignored*, which is often more informative than what it flagged. A RevOps lead reading this builds trust in the audit ("you skipped the customers — good") in a way they can't from the CSV alone.

## baseloop.url (data skills only)

A single-line text file containing the Baseloop workspace URL. Lets the user open the workspace from the command line (`open $(cat outputs/.../baseloop.url)`) or from any tool that follows file links.

The URL is also printed to stdout at the end of the skill run, so this file is a convenience, not the primary handoff.

## What NOT to produce

- No JSON output. The CSV is the structured artifact. JSON would duplicate without adding value.
- No per-record markdown files. The summary aggregates; the CSV iterates. A markdown file per record would overwhelm.
- No charts / PNG. Numbers in the summary are enough; charts add weight without proportional clarity.
- No HTML report. Markdown renders everywhere the user reads (terminal, GitHub, Notion, Obsidian).
