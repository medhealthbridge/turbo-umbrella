# turbo-umbrella — project map

Autopost: publishes printable PDF books (kids' storybooks, coloring books) from a
Google Drive folder to Gumroad and other stores, with a control panel on Vercel.
**This repository is public.** Never commit a Drive folder ID, a share link to a
paid PDF, or any secret; the workflow commits `docs/`, `state/` and `content/`
after every run, and Actions logs are public too.

## Folders and key files
- `scripts/publish.py`, `scripts/autopost/` — the publisher (Python, runs in GitHub
  Actions `.github/workflows/publish.yml`, hourly + on demand).
  - `runner.py` detect and publish; `sources.py` Drive / local / `books.json` links;
    `config.py` settings (panel/DB > `config.yml` > `GDRIVE_FOLDER_ID`);
    `dashboard.py` writes `docs/status.json` (files mode) or a DB run record;
    `platforms/` one module per store; `store.py` files vs Postgres backend.
- `api/` — panel API (Vercel functions). `session.js` sign-in with a DB-backed
  rate limit; `state.js`, `settings.js`, `cron/daily.js` daily Gumroad report.
- `docs/index.html` — the panel (static, hand-written). Served from `docs/`;
  `.vercelignore` keeps everything else out of the deployment.
- `db/schema.sql` — Postgres schema, statements split by `-- ;;`, applied by the API.
- `neon/` — the Neon scheduler function.
- `config.yml` (public settings), `books.json` (listing overrides), `state/`.
- `docs/quality/EVIDENCE.md` — security / quality evidence register.

## Data model (Postgres, Neon)
`autopost_*` tables: settings, runs, books/artwork, credentials (values never
returned by the API), login_failures (rate limit). Without `DATABASE_URL` the
publisher uses JSON files and commits `docs/status.json` (production does this
today: the `DATABASE_URL` GitHub secret is not set).

## Tests (all must pass; CI runs them in `check.yml`)
- `python tests/smoke.py` (files) and with `AUTOPOST_TEST_DATABASE_URL` (Postgres)
- `python tests/etsy_test.py`, `npm test` (needs Postgres), `python scripts/publish.py plan`

## Decisions
- Security headers live in `vercel.json` (CSP allows inline scripts: the panel is inline).
- The Drive folder is set in the panel or `GDRIVE_FOLDER_ID`, never in `config.yml`.
- Logs and the committed status file say whether a folder is set, never its ID.
