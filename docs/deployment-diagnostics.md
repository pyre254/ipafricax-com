# IP Africa Exchange — production deployment diagnostics

Use this checklist after every publish, environment change, or domain change. A passing preview is not proof that production works. Record **PASS / FAIL / BLOCKED**, time (UTC), deployed version, and production origin for each section; do not record credentials, tokens, private documents, or full recovery URLs.

## 1. Confirm the deployment target

- [ ] Confirm the actual published HTTPS origin in the Publish dialog. Do not use the editor preview URL or assume the chosen domain `ipafricax.com` is connected.
- [ ] Publish the current changes. App code and server-secret changes require a new publish; database changes apply immediately.
- [ ] Confirm the home page, Marketplace, and sign-in are served by the same deployment and HTTPS origin, with no mixed-content errors.
- [ ] For a self-hosted export, deploy the complete TanStack Start server application and client assets, not just the static home page. Follow the [self-hosting guide](https://docs.lovable.dev/tips-tricks/deployment-hosting-ownership). Confirm requests reach the server entry configured in `vite.config.ts`, including page loaders and server functions. A static-only upload is not a successful deployment of this app.

## 2. Verify required environment settings

Check **presence only** in the build/deployment settings and secret manager. Never print values, dump the environment, expose an environment-check endpoint, or put private keys in browser code.

| Setting | Where required | Verification / effect if missing |
| --- | --- | --- |
| `VITE_SUPABASE_URL` | Browser build | Public Lovable Cloud connection address; must target the intended backend, not a local or editor-only address. Missing/wrong configuration can prevent sign-in from loading or connecting. |
| `VITE_SUPABASE_PUBLISHABLE_KEY` | Browser build | Matching public connection key. Public keys are not administrator credentials. Rebuild and redeploy after changing build-time settings. |
| `SUPABASE_URL` | Server runtime | Required by the public Marketplace loader and authenticated functions. Must be reachable from production and target the same backend as the browser settings. |
| `SUPABASE_PUBLISHABLE_KEY` | Server runtime | Required by Marketplace and authentication middleware. Missing settings can leave home working while Marketplace fails. Confirm a public Marketplace read succeeds; do not broaden read permissions as a deployment fix. |

Lovable Cloud manages generated connection files and privileged credentials. Do not edit generated clients or `.env` in this project. The Cloud database password and service-role key are not available for export; do not invent them. Verify any separately hosted backend through that host's secure provisioning process instead.

Feature-specific settings are **not prerequisites for ordinary Marketplace browsing or password sign-in**:

- AI search/certificate extraction: server-side `LOVABLE_API_KEY`, provisioned on Lovable hosting. Do not put it in a `VITE_` variable. Verify AI access separately if self-hosting; do not assume credentials transfer with source code.
- Privileged operations: generated server client expects `SUPABASE_SERVICE_ROLE_KEY`; Lovable Cloud manages it. Do not expose or request the Cloud-managed value.
- M-Pesa: `MPESA_CONSUMER_KEY`, `MPESA_CONSUMER_SECRET`, `MPESA_PASSKEY`, `MPESA_SHORTCODE`; confirm `MPESA_ENVIRONMENT` is the intended `sandbox` or `live` value and `MPESA_TRANSACTION_TYPE` matches the Daraja account. Keep live payments disabled until a consenting payer completes a verified test. Check the stable callback in `src/lib/payment-callback.ts` points to a published deployment; a domain change alone does not change that constant.
- Scheduled maintenance: server-side `LOVABLE_CRON_SECRET` (and `LOVABLE_CRON_SECRET_PREVIOUS` only during rotation); verify the scheduler's authorized request separately.
- Renewal emails: a configured, verified sending domain is required independently of route loading. Do not mark email delivery passed without an inbox check.

## 3. Public route and asset checks

Use a fresh signed-out browser on the **production** origin:

| Check | Expected result |
| --- | --- |
| Open `/marketplace` directly, then refresh | HTTP 200; heading **Discover IP across Africa**; approved visible listings or a genuine empty state, not a loading/error screen. No sign-in requirement. |
| Open `/auth?mode=signin` directly, then refresh | HTTP 200; heading **Welcome back**; Email and Password inputs visible and usable. |
| Home → Marketplace → Sign in | Both pages load without a full-page error, missing assets, or broken links. |
| Repeat on desktop and mobile | Same destinations and usable controls, including the mobile menu. |
| Check browser Console and Network | No page exceptions, failed JS/CSS chunks, HTML responses served as scripts, blocked backend requests, or unexpected 401/403/5xx responses. |

Run the existing read-only browser smoke test from a machine with Python and Playwright configured, replacing the example origin with your actual published origin:

```sh
APP_TEST_URL='https://your-published-origin.example' python3 tests/public_page_navigation.py
```

This checks direct loads, refreshes, headings, sign-in inputs, and home navigation at 1280px and 375px. Any assertion failure means **FAIL**. It does not sign in, validate production secret presence, prove listing visibility, or verify email delivery; complete the next section too. Do not mistake a run with the default localhost URL for production evidence.

## 4. Authentication redirects and session checks

Use a dedicated test account; do not paste passwords, session cookies, or recovery links into logs or tickets.

- [ ] In Lovable Cloud authentication settings, confirm the site URL is the published origin and the redirect allowlist permits the exact production origin and `/reset-password`. If multiple domains are intentionally supported, check each; do not add unrestricted external redirects.
- [ ] Signed out, open `/dashboard` and `/profile` directly: both settle on `/auth?mode=signin`, not a loop or blank page.
- [ ] Sign in with a confirmed test account: ordinary sign-in ends at `/dashboard`. Refresh it and confirm the session remains valid and the account's data loads.
- [ ] Sign out, then reopen `/dashboard`: private content must not remain accessible.
- [ ] Sign in from `/auth?mode=signin&next=list-service`: ends at `/profile` (legacy continuation), not the removed Services page.
- [ ] Sign in from `/auth?mode=signin&next=admin-verification`: ends at `/admin/ip-verification`. Ordinary accounts must be denied review access; an administrator must complete the authenticator gate before reviewing documents. No role or MFA bypass is a passing result.
- [ ] Sign in with an unknown or external `next` value: ends at `/dashboard`, never another website. Only `admin-verification` and `list-service` are accepted continuations.
- [ ] Request a password reset for the test account. Open the delivered link privately: it returns to the production `/reset-password`, not localhost or the editor. Set a new password and confirm a fresh sign-in uses it; an invalid/expired link must not permit an update. Existing administrator authenticator requirements still apply.
- [ ] If testing new account confirmation, its delivered link returns to the production root (`emailRedirectTo` uses the current origin), then password sign-in works after confirmation.
- [ ] For protected data calls, inspect that requests are authorized and successful without copying their authorization headers. The existing client bearer middleware in `src/start.ts` must remain installed; do not bypass authentication to silence errors.

This app currently uses email/password sign-in; do not treat an unconfigured social provider as a required production check.

## 5. Diagnose failures without weakening security

| Symptom | Next check |
| --- | --- |
| Home loads; direct Marketplace/sign-in returns 404 | Confirm the full application, not only static files, was deployed and the intended route reaches the application server. Verify route declarations in `src/routes`; never edit generated `src/routeTree.gen.ts` or add a generic SPA fallback as a substitute for this server app. |
| Marketplace returns 500 or “Marketplace unavailable” | Check presence of server `SUPABASE_URL` / `SUPABASE_PUBLISHABLE_KEY`, production connectivity, and deployment logs. Sign-in's browser settings alone do not configure the server loader. |
| Sign-in page is blank / chunks fail | Check production browser settings, uploaded assets, content types, stale cached HTML/chunk versions, and console errors. Redeploy a consistent release; do not restart or rewrite authentication blindly. |
| Sign-in works but redirects loop | Check site/allowed redirect origins, session persistence, and protected client-only layout behavior. OAuth callbacks, if added later, must land on a public same-origin page before protected navigation. |
| Dashboard calls return 401/403 | Check the session and bearer middleware, then intended role/MFA restrictions. Do not relax database policies or disable MFA. |
| Works in preview but fails in production | Confirm latest publish and secret propagation; inspect production logs for unsupported server dependencies or module-scope environment/browser access. Local success does not verify the production runtime. |

## Release sign-off

- [ ] Public route checks pass on the actual published origin.
- [ ] Required browser build and server-runtime settings are confirmed present and target the same backend.
- [ ] Real test-account sign-in, refresh, sign-out, continuation safety, and password recovery pass.
- [ ] Admin denial/MFA behavior is preserved; private data is not exposed.
- [ ] Record any blocked checks and their required next action. Mark feature checks such as AI, payments, and email separately; never declare them working from a successful home-page load.

Evidence template (no sensitive values):

```text
UTC time:
Production origin:
Deployed version:
Public routes: PASS / FAIL / BLOCKED
Required environment presence: PASS / FAIL / BLOCKED
Authentication and redirects: PASS / FAIL / BLOCKED
Admin access boundaries: PASS / FAIL / BLOCKED
Optional feature checks:
Failure symptom and sanitized log reference:
Next action / responsible person:
```