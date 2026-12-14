# Evidence register

Risk tier: **T2** (public internet; the owner's sales data and store accounts;
single owner account, no tenants, no bookings or payments taken here).

## 2026-12-10 — release assessment (security, integrity, dependencies)

Environment: local Postgres 16 (same major as Neon), Node 22, Python 3.11,
Chromium via Playwright. Candidate: branch `claude/epic-brown-e3dc63` on top of
`main` b9dffb9. Gumroad, Etsy and Claude are mocked; not run against live APIs.

| ID | Check | Result | State |
|---|---|---|---|
| Q-SEC-01 | Secret scan of all git history (Neon passwords, Postgres URLs with credentials, Anthropic/GitHub/AWS keys, private keys, the cron secret and panel password) | Only the local CI test URL (`postgres:postgres@localhost`) | VERIFIED |
| Q-SEC-02 | Paid PDF exposed through the public repo: Raket.ph listing pack wrote an "anyone with the link" Drive share link into `content/`, which the workflow commits | Link removed; test asserts no share link in the pack | VERIFIED (fixed) |
| Q-SEC-03 | Drive folder ID in public `config.yml`; a link-shared folder would expose every PDF | ID removed from `config.yml`; folder set in the panel or `GDRIVE_FOLDER_ID`. Panel tells the owner to keep General access on Restricted. The ID remains in git history | IMPLEMENTED, NOT VERIFIED — owner must confirm the folder is Restricted |
| Q-SEC-04 | Panel sign-in brute force: no rate limit (only a 400 ms delay) | DB-backed limit: 10 failures/IP and 100 overall per 15 min → 429 + Retry-After; the right password is refused while locked out | VERIFIED (`api.test.mjs`, 32/32) |
| Q-SEC-05 | Security headers: none on the panel or `/admin` (clickjacking) | CSP (frame-ancestors 'none', no external sources), X-Frame-Options DENY, nosniff, Referrer-Policy, Permissions-Policy, X-Robots-Tag noindex in `vercel.json` | IMPLEMENTED; live response check after deploy |
| Q-SEC-06 | XSS in the panel: every interpolation of server data | All escaped, or set as text, or numbers/fixed values | VERIFIED (review) |
| Q-SEC-07 | State API leaks secret values | Only yes/no flags; test asserts no values | VERIFIED |
| Q-SEC-08 | Cron endpoint | Fails closed without CRON_SECRET (503), constant-time compare, 401 otherwise; idempotent per-day upsert | VERIFIED (`daily.test.mjs`) |
| Q-DEP-01 | Dependency audit | Before: pillow 10.4.0, pypdf 5.1.0, requests 2.32.3, gdown 5.2.0 with known CVEs; zod (npm, high). After: pillow 13.0.0, pypdf 6.21.4, requests 2.34.2, gdown 5.2.2, zod fixed. `pip-audit`: no known vulnerabilities; `npm audit`: 0 | VERIFIED |
| Q-FUN-01 | Folder precedence: a `GDRIVE_FOLDER_ID` variable silently overrode the panel's folder; runs recorded config.yml's value, not the folder watched | Panel setting wins; runs record the effective folder | VERIFIED (smoke) |
| Q-REG-01 | Regression suites | `npm test` 32/32; `smoke.py` 49 (files) / 45 (Postgres); `etsy_test.py` all passed; panel in Chromium (desktop light, phone dark): no page errors, no sideways scroll | VERIFIED |

## 2026-12-14 — follow-up on the same branch (leak check)

Checked every file in the tree and all 29 commits of history for Drive links and IDs.

| ID | Check | Result | State |
|---|---|---|---|
| Q-SEC-10 | The folder ID was still public after Q-SEC-03: in `README.md`, a `config.yml` comment and `docs/status.json` | Removed from all three | VERIFIED (`git grep`) |
| Q-SEC-11 | Q-SEC-03's precedence change made each run write the effective folder (panel or `GDRIVE_FOLDER_ID`) into `docs/status.json`, which the workflow commits to the public repo (production runs in files mode, Q-OPS-02) | The committed file never names the folder; the database run record still does, for the panel's link | VERIFIED (smoke: fails without the fix) |
| Q-SEC-12 | The Actions log (public for a public repo) printed the folder ID and any `books.json` download link | Log says only whether a folder is set; link never logged | VERIFIED (smoke) |
| Q-SEC-13 | `books.json` held an "anyone with the link" share link to a paid, live PDF (Mermaid Friends Coloring Book 3) | Link removed (the book is already live, so the publisher no longer needs it); README warns against links for paid books | IMPLEMENTED — the link stays in git history, so it works until the owner sets that file to Restricted in Drive |
| Q-SEC-14 | `content/` share links (Q-SEC-02) in history | `content/` has never been committed; nothing to clean | VERIFIED |
| Q-REG-02 | Regression suites after the follow-up | `npm test` 32/32; `smoke.py` 51 (files) / 46 (Postgres); `etsy_test.py` all passed; `publish.py plan` OK | VERIFIED |

## Blocked or not assessed

| ID | Item | State | Next action / owner |
|---|---|---|---|
| Q-OPS-01 | Live publisher has no Google service account (log: "no service account configured") — new PDFs in Drive are never found | BLOCKED | Owner adds `GOOGLE_SERVICE_ACCOUNT_JSON` secret and shares the folder with it |
| Q-OPS-02 | Live publisher writes `docs/status.json` instead of the database — `DATABASE_URL` GitHub secret not set; panel can't see its runs | BLOCKED | Owner adds `DATABASE_URL` GitHub secret |
| Q-OPS-03 | Daily report has never run — `GUMROAD_ACCESS_TOKEN` missing in Vercel | BLOCKED | Owner adds it in Vercel and redeploys |
| Q-INT-01 | Gumroad and Etsy field names | IMPLEMENTED, NOT VERIFIED | First real runs; mocks only so far |
| Q-REC-01 | Backup restore (Neon point-in-time) | NOT ASSESSED | Owner: try a restore to a branch once, record time and data point |
| Q-OPS-04 | Alerting on failed runs or a missed daily report | NOT IMPLEMENTED | GitHub emails on failed workflow runs by default; nothing alerts on a missed cron |
| Q-SEC-09 | Neon password was pasted in chat twice | BLOCKED | Owner resets it in Neon and updates `DATABASE_URL` everywhere |
| Q-LOAD-01 | Load testing | NOT APPLICABLE | One owner account; traffic is the owner plus one cron a day and an hourly job |
| Q-SEC-15 | Folder ID and one PDF share link remain in public git history | BLOCKED | Owner: set the Drive folder and the Mermaid Friends PDF to Restricted (or move the books to a new private folder). Rewriting history or making the repo private is the owner's call |
| Q-SEC-16 | Lockout as denial of service: 100 wrong passwords from anywhere lock the owner out for 15 minutes | ACCEPTED RISK | Tradeoff of the overall limit; revisit if it ever happens |
