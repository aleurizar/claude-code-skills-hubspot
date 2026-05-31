# Compliance Basics

For skills that touch suppression, marketing-eligibility, or unsubscribes. The pack doesn't enforce regional compliance automatically — that's the user's HubSpot configuration job — but the skills are designed to never put the user in a worse compliance position than they started.

## Three regulations that matter

| Regulation | Geography           | Key requirement                                                                      |
|------------|---------------------|--------------------------------------------------------------------------------------|
| GDPR       | EU residents        | Explicit opt-in for marketing email. Honor unsubscribe within 30 days. Right to deletion. |
| CAN-SPAM   | US recipients       | Unsubscribe link in every commercial email. Honor within 10 business days. Accurate sender info. Penalty up to $50,120 per violating email. |
| CCPA       | California residents | Opt-out option. Data deletion rights on request. Slightly weaker than GDPR.        |

## Rules of thumb baked into the skills

### 1. Suppress, don't delete

Deletion is permanent and removes records sales might still need for context (a former evaluator who returns 18 months later). Suppression — setting `hs_marketable_status = 'non-marketing'` — is reversible and preserves history. Every hygiene skill defaults to suppress.

Exception: the user has a documented deletion request (GDPR Article 17, CCPA Section 1798.105). That's not a hygiene operation — it's a separate per-request action, not a bulk skill.

### 2. Never re-activate an unsubscriber

If `hs_email_optout = true`, the contact has unsubscribed. Skills NEVER write `hs_email_optout = false`. They also never write `hs_marketable_status = 'marketing'` on a contact with `hs_email_optout = true` — that would put the user in violation by re-marketing to an explicit opt-out.

`hubspot-suppress-unsubscribers` is the one skill that touches this axis, and only in the safe direction: it propagates `hs_email_optout = true` to `hs_marketable_status = 'non-marketing'` when HubSpot's integration left them out of sync.

### 3. Bouncer suppression is a deliverability AND a billing fix

Hard-bounced contacts that remain `hs_marketable_status = 'marketing'`:
- Cost real money (HubSpot bills on marketable count).
- Degrade sender reputation (Gmail/Outlook see bounces and downgrade the domain).
- Are technically a soft GDPR/CAN-SPAM issue if the user keeps sending to them.

`hubspot-suppress-hard-bouncers` suppresses on the first hard bounce by default. `hubspot-setup-bounce-threshold` is the always-on version (suppress after N bounces in a window).

### 4. Surface, don't enforce, regional rules

The skills don't auto-detect "this contact is an EU resident, apply stricter rules." That's HubSpot's job (via its privacy data settings) and the user's responsibility.

What the skills DO is preserve enough information that a human reviewing in the Baseloop UI can spot regional issues — the contact's `country` and `hs_country_code` (where available) are surfaced in the audit CSV so the user sees them while approving.

### 5. The audit trail is the compliance backstop

Every action that touches a contact (suppress, merge, reassign) is logged in Baseloop's run history — timestamped, attributed to the approving user, with the input and output values captured. If a regulator or internal audit ever asks "why was this contact suppressed?", the answer is in the workspace.

## What the skills don't do

- **No bulk GDPR/CCPA deletion.** Per-request only; not a hygiene operation.
- **No "send a re-permission email" workflows.** Re-permission campaigns are a content + legal question, not a skill question.
- **No double opt-in setup.** That's a HubSpot configuration step, not something the skill pack handles.
- **No DSAR (Data Subject Access Request) export.** Use HubSpot's native DSAR export.

## When in doubt

If a skill is about to act on a contact and the legal status is ambiguous (no clear opt-in record, missing country, conflicting flags), the row goes to the audit as `LOW` severity with `recommended_action: review` and an explanation in the `reason` column. Never silently treat ambiguous compliance state as "approve."
