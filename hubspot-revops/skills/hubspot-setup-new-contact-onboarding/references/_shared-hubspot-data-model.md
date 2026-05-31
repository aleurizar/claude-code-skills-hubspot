# HubSpot Data Model — Crash Course

Reference for every skill in the pack. Read once.

## Three core record types

HubSpot organizes everything around three primary objects:

### Contacts (people)

| Property              | Type           | Notes                                                       |
|-----------------------|----------------|-------------------------------------------------------------|
| `hs_object_id`        | number         | Stable HubSpot ID. Use this, never `email`, as the key.     |
| `email`               | string         | Primary identifier in practice. May be missing or invalid.  |
| `firstname`           | string         |                                                             |
| `lastname`            | string         |                                                             |
| `jobtitle`            | string         | Frequently missing or stuffed with the email address.       |
| `lifecyclestage`      | enum           | `subscriber`, `lead`, `marketingqualifiedlead`, `salesqualifiedlead`, `opportunity`, `customer`, `evangelist`, `other` |
| `hubspot_owner_id`    | number         | User ID of the assigned rep. Orphans when the user deactivates. |
| `hs_email_optout`     | boolean        | True = unsubscribed. Honor it.                              |
| `hs_marketable_status`| enum           | `marketing` (HubSpot bills you) or `non-marketing` (suppressed). |
| `hs_email_bounce`     | boolean        | Hard-bounce flag.                                           |
| `hs_email_hard_bounce_reason` | string |                                                             |
| `last_activity_date`  | datetime       | Last touch from any channel.                                |
| `createdate`          | datetime       |                                                             |
| `associatedcompanyid` | number         | One associated company (HubSpot enforces 1-to-1 primary).   |
| `num_associated_deals`| number         |                                                             |
| `hs_lead_status`      | enum           | Optional sales status (NEW, OPEN, IN_PROGRESS, etc.).       |

### Companies (organizations)

| Property              | Type           | Notes                                                       |
|-----------------------|----------------|-------------------------------------------------------------|
| `hs_object_id`        | number         |                                                             |
| `name`                | string         |                                                             |
| `domain`              | string         | The unique business identifier. Normalize before matching.  |
| `industry`            | string         | Frequently missing.                                         |
| `numberofemployees`   | number         |                                                             |
| `annualrevenue`       | number         |                                                             |
| `city`                | string         |                                                             |
| `country`             | string         | Often inconsistent (US / USA / United States).              |
| `hubspot_owner_id`    | number         |                                                             |
| `createdate`          | datetime       |                                                             |
| `hs_lastmodifieddate` | datetime       |                                                             |
| `num_associated_contacts` | number     |                                                             |
| `num_associated_deals`| number         |                                                             |
| `lifecyclestage`      | enum           | Same enum as contacts. Companies have lifecycle stages too. |

### Deals (sales opportunities)

| Property            | Type     | Notes                                                       |
|---------------------|----------|-------------------------------------------------------------|
| `hs_object_id`      | number   |                                                             |
| `dealname`          | string   |                                                             |
| `dealstage`         | enum     | Pipeline-specific stage IDs. Resolve labels via the pipelines API. |
| `pipeline`          | string   | Pipeline ID. Portals have multiple pipelines.              |
| `amount`            | number   | Deal value.                                                 |
| `closedate`         | datetime |                                                             |
| `dealtype`          | enum     | `newbusiness`, `existingbusiness`, etc.                     |
| `hs_is_closed`      | boolean  | True = closed (won or lost).                                |
| `hs_is_closed_won`  | boolean  |                                                             |
| `hubspot_owner_id`  | number   | Deal owner (the rep).                                       |

Associations: deals associate to contacts and companies; contacts associate to one primary company.

## Lifecycle stages — the funnel

In order:

1. `subscriber` — gave us an email, no buying intent.
2. `lead` — in the database, not qualified yet.
3. `marketingqualifiedlead` (MQL) — marketing thinks sales should look.
4. `salesqualifiedlead` (SQL) — sales accepted; real opportunity.
5. `opportunity` — active sales process; deal record exists.
6. `customer` — closed-won.
7. `evangelist` — happy customer who refers others.
8. `other` — explicit non-funnel state.

Records can also be in `closed-lost` (didn't buy), kept for context. They are not deleted.

Common breakage:
- Customers showing as `subscriber` or `lead` because lifecycle progression wasn't wired up.
- Leads showing as `customer` because someone hand-edited.
- The reverse: `customer` stuck because no one moves them after churn.

`hubspot-repair-lifecycle-stages` exists to fix these.

## Marketable contacts (billing axis)

HubSpot bills based on the count of contacts where `hs_marketable_status = 'marketing'`. Dead-email contacts in this state cost real money.

**Suppression = setting `hs_marketable_status = 'non-marketing'`.** Never delete the contact record — suppression is reversible, deletion is not. Most hygiene skills (`hubspot-suppress-*`) do exactly this.

## Owners

Every record has a `hubspot_owner_id`. When that user deactivates, the record orphans: still owned by an account that can't be assigned or notified. Sales can't act on it. This is what `hubspot-reassign-orphan-records` fixes.

To look up owners: HubSpot's owners API. `archived = true` means deactivated.

## Lists, workflows, sequences

Metadata-tier objects, not data records:

- **List** — a set of contacts. Static (frozen) or smart (dynamic, defined by filter criteria).
- **Workflow** — automation. Trigger plus actions. Marketing and ops use this heavily.
- **Sequence** — sales-only follow-up automation (per rep). Not the same as workflow.
- **Form** — lead capture. Submissions create or update contacts.
- **Dashboard** — saved report set.
- **Property** — a field on a record. Standard (HubSpot-provided) or custom (per portal).

Metadata skills in this pack audit these objects. They don't write — humans clean up in the HubSpot UI.

## Useful query patterns

**Search closed-won deals in last 12 months:**
```
search_crm_objects(
  objectType: "deals",
  filterGroups: [{filters: [
    {propertyName: "hs_is_closed_won", operator: "EQ", value: "true"},
    {propertyName: "closedate", operator: "GTE", value: "<unix-ms-12-months-ago>"}
  ]}],
  properties: [...],
  limit: 200
)
```

**Find contacts with no email:**
```
search_crm_objects(
  objectType: "contacts",
  filterGroups: [{filters: [
    {propertyName: "email", operator: "NOT_HAS_PROPERTY"}
  ]}],
  limit: 200
)
```

**Find orphan contacts (owner deactivated):**
Two-step. First list deactivated owner IDs via the owners API. Then:
```
search_crm_objects(
  objectType: "contacts",
  filterGroups: [{filters: [
    {propertyName: "hubspot_owner_id", operator: "IN", values: [<deactivated_ids>]}
  ]}]
)
```

## Tool-name discovery

HubSpot MCP tool names vary by variant (official HubSpot MCP, Anthropic's HubSpot MCP, third-party builds). Discover what's installed rather than hardcoding:

- Search/filter: usually `search_crm_objects`.
- Properties listing: usually `get_properties` or `search_properties`.
- CRM read: usually `get_crm_objects`.
- Owners: often a separate `search_owners`.

If a needed tool isn't available, halt and tell the user which variant is missing the call.
