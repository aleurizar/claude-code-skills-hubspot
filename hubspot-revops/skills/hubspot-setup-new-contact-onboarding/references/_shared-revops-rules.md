# Cross-cutting RevOps Rules

Every skill in this pack respects these. Violating them turns a helpful audit into a production incident.

## The five non-negotiables

### 1. Never flag a closed-won customer

If `lifecyclestage = 'customer'` (or `'evangelist'`), the record stays. Customers are paying you. They are not stale, not duplicate-suspects to merge away, not suppression candidates. Whatever the audit logic says, customers are excluded from the action list — not because the data isn't dirty, but because the cost of being wrong about a customer is catastrophic (sales calls "lost prospect", marketing sends discount to existing buyer, etc.).

Exception: skills explicitly designed to act on customers (e.g. `hubspot-repair-lifecycle-stages` correcting a misclassified customer). These name the exception in their audit logic and still default to flag-but-warn, never auto-execute.

### 2. Never auto-flag contacts with open deals

If `num_associated_deals > 0` AND any of those deals is in an open stage (not closed-won, not closed-lost), sales might still be working the contact. Flag-but-warn — show it in the report, mark it for human review, but do NOT recommend any auto-suppress / auto-merge / auto-archive action.

Auto-acting on a contact while a rep is mid-deal is the fastest way to lose RevOps internal trust.

### 3. Respect opt-out status

If `hs_email_optout = true`, the contact has unsubscribed. Two implications:

- Hygiene skills don't try to "suppress" them again — they're already out. Skip silently.
- `hubspot-suppress-unsubscribers` is the one skill that touches opt-out state, and only to ensure `hs_marketable_status` reflects the opt-out (sometimes integration bugs leave a `hs_email_optout = true` contact in `hs_marketable_status = marketing`, which is the bug the skill fixes).

Never write `hs_email_optout = false`. That's reactivating an unsubscriber, which is a compliance violation in most jurisdictions.

### 4. Skip records created in the last 30 days

Default exclusion in every audit. New contacts haven't had time to be classified as stale, engaged, deliverable, or even properly enriched. Audit logic that touches "stale" / "engagement decay" / "missing data" should add the 30-day exclusion implicitly.

Exception: bounce-based suppression. If a contact created 3 days ago has already hard-bounced, suppress immediately — the bounce is the signal, not the age.

### 5. Suppress, don't delete

HubSpot deletes are permanent and cascade through associations. Suppression is a single property change (`hs_marketable_status = 'non-marketing'` and/or moving to a "do not contact" list). Reversible. Auditable.

No skill in this pack calls the delete endpoint. If a user has a legal deletion request, handle it outside this hygiene pack with the portal's normal deletion process and audit trail. Default action for every hygiene skill is suppress.

## Two operational defaults

### Flag-but-warn is the safe move when in doubt

If audit logic produces ambiguous candidates, the right output is HIGH/MEDIUM/LOW scoring with the LOW row marked "review required" rather than an auto-suppress recommendation. The Baseloop gate column defaults to `pending`, which means a human must explicitly approve. This is by design — even with a perfect audit, the writer is the human, not Claude.

### Severity scoring is meaningful, not decorative

Every audit CSV has a `score` column with values `HIGH`, `MEDIUM`, or `LOW`. Meaningful definitions:

- **HIGH** — high-confidence action. The data clearly indicates the recommended action. Almost no rep would disagree.
- **MEDIUM** — likely-correct action but worth a glance. Edge cases here.
- **LOW** — possible action but ambiguous. Should be reviewed individually; bulk-approving LOW rows is risky.

These tiers drive the user's bulk-approve confidence in Baseloop. They are not aesthetic.

## Naming convention

All skills in the pack are prefixed `hubspot-`. This makes the pack identifiable in Claude Code's skill list and avoids collisions with other CRM skills (Salesforce, Pipedrive variants are conceivable).

Skill IDs use kebab-case: `hubspot-dedupe-companies`, not `hubspot_dedupe_companies` or `HubspotDedupeCompanies`.
