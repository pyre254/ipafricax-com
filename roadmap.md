# IP trading message and production inventory
- [x] State clearly that IP Africa Exchange trades intellectual property and assists IP holders who lack capacity to scale and sell their IP; homepage metadata, hero, commercialization section, CTA and footer verified at 1280px and 375px.
- [x] Configure the GitHub Actions production inventory with required environment-variable names only, without secret values; 8 inventory tests and the workflow-equivalent generation/validation commands pass.

# Deployment diagnostics
- [x] Add automated post-deployment browser checks, release-bound names-only environment-inventory validation, validator regressions, and a production GitHub workflow without changing app permissions or exposing secrets; all 22 local browser checks (including real temporary-account password sign-in) and 8 inventory tests pass. Local inventory is synthetic, not production evidence.
- [x] Configure the GitHub production workflow for https://ipafricax.com, manual release-ID input, names-only deployment inventory, and TEST_USER_EMAIL / TEST_USER_PASSWORD GitHub secrets; the production origin returns HTTP 200.
- [x] Run the public routes-only suite against production: sign-in direct loads/refreshes and signed-out redirects pass at desktop/mobile sizes; Marketplace direct loads and navigation fail with HTTP 500.
- [ ] Run the full suite on production: requires the dedicated confirmed ordinary test-account credentials in the protected GitHub production environment (the owner confirmed these secrets are not added yet). The workflow now generates a declared names-only inventory, which is not host attestation.
- [x] Add names-only Marketplace runtime diagnostics and a separate GitHub inventory comparison step; report all missing required names without values or raw errors, with regression tests and an explicit no-post-quantum-certification boundary.
- [ ] Resolve the production Marketplace HTTP 500: publish the sanitized diagnostics, then use the deployed release's runtime inventory/private logs to distinguish missing server settings from a backend read failure; do not weaken public-read permissions.
- [x] Add a linked production checklist covering Marketplace/sign-in direct loads, refreshes, authentication continuations, password recovery, required browser/server settings, and safe troubleshooting; distinguish automated public smoke checks from manual signed-in production checks.

# Visibility regressions and page loading
- [x] Add 26 isolated profile/super-admin visibility checks for owner, administrator, reviewer, active-listing viewer, and both deal participants, including denied reads; all 129 database checks and 45 unit tests pass.
- [x] Retain and run page navigation/direct-refresh regressions for Marketplace and sign-in at 1280px and 375px; both pages return 200 with no page errors.
- [x] Explain supported publishing; no app-loading failure reproduced here, and Cloudflare export hosting cannot be repaired through this integration; use Lovable Publish.

# Professional account categories
- [x] Remove Services discovery and submission pages/links, preserving existing listing/payment records.
- [x] Add professional categories to account creation and editable profiles without changing privileges.
- [x] Verify real signup and all five saved categories, old-page redirects, and account creation at 1280px/631px/375px; 45 unit tests pass.

# Admin verification and per-listing renewals
- [x] Move verification forms, history, reports, and journals into authenticator-protected Admin; ordinary accounts cannot create or run evidence checks.
- [x] Confirm introductory periods, separate subscriptions, immediate expiry hiding, verified payment restoration, and retained history for IP and services.
- [x] Add dashboard filters/publication dates, complete caller-scoped revenue totals, a stable public callback, and idempotent payment-failure notices/audits.
- [x] Verify signed-in dashboard, all Admin verification MFA gates, legacy-page redirects and Services at 1280px/631px/375px with no browser errors; pricing, visibility and notifications pass isolated checks.
- [ ] Complete real-browser review/renewal: administrator authenticator code and an approved listing owned by a consenting payer are required; live payments remain off.
- [ ] Activate the public payment callback: publish the app (currently returns 404 at the public URL).

# Discovery and Admin navigation
- [x] Keep Marketplace in the main navigation on desktop and smaller screens; verification is only inside Admin and professional categories are inside account creation.
- [x] Preserve authorized Admin destinations after sign-in and redirect former Services links to account creation/profile.
- [x] Verify public pages and signed-in navigation at 1280px, 631px and 375px; 39 unit tests pass and no browser errors.

# Registration and verification checks
- [x] Confirm authenticator-protected IP review at the server boundary and test decision/history/privacy rules.
- [x] Track successful verification submissions, review outcomes and listing renewal requests/confirmations without personal data; four catalog schemas registered and validated.
- [ ] Configure verification/renewal sender domain: waiting for the owner to complete the email-domain dialog.
- [x] Add a Daraja preflight and explicit phone/amount confirmation before requesting a payment; keep live payments off.
- [x] Extract printed ownership details from private certificates and preserve uncertain or missing fields for review; real-certificate inference still awaits a supplied certificate.
- [x] Set up the designated existing administrator account and explain secure sign-in.
- [x] Add buyer/seller account profiles and administrator role management with enforced privileges.
- [x] Run 43 isolated identity/asset/permission checks; fix missing audit and notifications on certificate changes.
- [x] Verify private identity and certificate links through the administrator screens; deny unrelated buyer and public access.
- [x] Rerun live signup/sign-in/submission/profile/role tests; verify approval notifications, audit and publication in isolation.

# Password recovery and navigation
- [x] Add forgot-password and public reset-password pages for all accounts, preserving administrator MFA.
- [x] Create an IP brand favicon and a homepage icon on every content page.
- [x] Verify buyer/admin recovery, existing authenticator checks, expired links, favicon, homepage navigation, and registration tests; inbox delivery remains unverified.

# KIPI IP verification centre
- [x] Discover 28 official source links spanning 2008–2026; import January 2008 evidence with physical page citations.
- [x] Add private verification requests, evidence, results, reviews and auditable journal processing.
- [x] Build centre, submission, history, results, administrator journal/review screens and listing integration.
- [x] Add bounded native PDF processing, certificate comparison and clear manual-review flags for scanned pages (OCR declined).
- [x] Add private PDF reports, in-app notifications, daily source discovery/indexing at 08:00 Nairobi and failure/coverage states.
- [x] Verify a real 2008 application match and report download/readback; test privacy, MFA and review semantics in isolation.
- [ ] Verify real-browser administrator review and certificate AI extraction: requires administrator authenticator code and an actual certificate.

# Listing visibility and M-Pesa renewals
- [x] Add per-listing three-calendar-month introductory visibility from approval/publication and KSh 1,000 / 30-day renewals.
- [x] Add professional service listings, owner renewal controls and administrator visibility/payment monitoring.
- [x] Add direct Daraja STK Push, independent callback status queries, payment leases and transactional deduplication; direct authorization verified.
- [x] Enforce expiry on public reads immediately; daily in-app reminders use free 14/7/3 and paid 7/3 days.
- [x] Test exact prices/durations, early/late renewal, duplicate and test payments, expiry privacy and service approval; 74 database checks and 29 unit tests pass.
- [ ] Verify M-Pesa prompt/payment end-to-end: requires an approved listing owned by a test payer and phone confirmation; live mode remains off.
- [ ] Add/send email reminders: sender domain setup required; no email domain currently configured.
