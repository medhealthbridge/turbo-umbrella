# autopost

Drop a PDF in a Google Drive folder. It becomes a live, fully-written product
listing — cover art, marketing copy, tags, receipt, refund policy — plus a
ready-to-post social pack, on the schedule you set.

Runs entirely in GitHub Actions. No PC, no desktop app, no manual step per book.

```
Google Drive                  GitHub Actions (hourly)              Gumroad
  ocean-buddies.pdf   ──►   notice it's new                  ──►   listing, published
                            wait for the posting window            cover + thumbnail
                            read the real page count               tags, summary, receipt
                            write the listing copy
                            render cover / thumbnail / pin   ──►   content/social/
                            record it, rebuild the dashboard       captions + images
```

---

## What changed from v1

The first version created a product with a name, a price and a description,
and nothing else. It stalled in draft, and a re-run would have made a
duplicate. Everything below is new:

| | v1 | now |
|---|---|---|
| **New files** | had to be listed in `books.json` first | detected automatically; `books.json` is optional |
| **Schedule** | a cron line in UTC | `publish_at` + `timezone` in `config.yml`, checked hourly |
| **Cover art** | none — the usual reason a listing won't leave draft | cover, thumbnail, Pinterest pin and social card, rendered from page 1 |
| **Copy** | whatever was typed in `books.json` | full listing: hook, what-you-get, guarantees, how-to-print, SEO title, summary, tags, receipt |
| **Page count** | hard-coded and already wrong | read from the PDF, and stale counts in your own copy are corrected |
| **Re-runs** | would create a duplicate | finds the existing listing by name and repairs it |
| **Other platforms** | — | adapter layer; Payhip / Lemon Squeezy / Etsy wired in |
| **Social** | — | caption + sized image per network, written to the repo |
| **Visibility** | read the logs | a dashboard page, rebuilt every run |
| **Tests** | — | `tests/smoke.py`, run in CI on every push |

---

## Setup

### 1. Gumroad token

Gumroad → **Settings → Advanced → Applications** → create an application →
generate an access token (it needs product-edit permission).

Repo → **Settings → Secrets and variables → Actions → New repository secret**:

| Name | Value |
|---|---|
| `GUMROAD_ACCESS_TOKEN` | the token |

### 2. Google Drive access

1. <https://console.cloud.google.com/> → create a project (any name).
2. **APIs & Services → Library** → "Google Drive API" → **Enable**.
3. **Credentials → Create credentials → Service account** → name it, skip the
   optional steps, Done.
4. Click it → **Keys → Add key → Create new key → JSON**. A file downloads.
5. Add the whole file as the secret `GOOGLE_SERVICE_ACCOUNT_JSON` (paste
   everything, including the outer `{ }`).
6. In that JSON find `"client_email"` — something like
   `name@project.iam.gserviceaccount.com`. **Share your Drive books folder
   with that address** (Viewer is enough). This step is the one people miss.
7. Tell the publisher which folder to watch: paste the folder's link in the
   control panel (Start here → Use a different folder), or set the
   `GDRIVE_FOLDER_ID` repository variable. Don't put it in `config.yml`:
   this repository is public. Keep the folder's General access on
   **Restricted**; the service account is all that needs to see it.

### 3. Optional — Claude writes the copy

Add `ANTHROPIC_API_KEY` as a secret and the hook, summary, tags and social
captions get a rewrite pass. Without it you still get a complete listing;
the generator is deterministic and needs no key.

### 4. Turn on the control panel and the scheduler

You run the shop from a web page: a calendar, every listing, covers, the
schedule and the copy, all saved in your Neon database. You never open the
code. **`docs/PANEL.md` walks through the one-time setup**: a GitHub token,
`DATABASE_URL` in GitHub and Vercel, a panel password, and one `neon deploy`
for the scheduler.

---

## Daily report

A Vercel Cron job writes a morning summary of your Gumroad sales, three promo drafts and a template idea to `/admin`. Drafts only; nothing is posted. See `docs/DAILY.md`.

## Etsy

Etsy is built in but off by default. Setup and requirements are in `docs/ETSY.md`.

## First run

**Actions → Publish → Run workflow**, with `command: run`, `dry_run: ✓`,
`force: ✓`.

Nothing is sent. Download the **previews** artifact from the run page and
check the cover, the thumbnail and the Pinterest pin. The log shows the exact
listing that would be created.

Then run it again with `dry_run` off. It will find any existing draft of the
same name and repair it rather than creating a second one.

---

## Day to day

You drop PDFs in the Drive folder. That is the whole workflow.

The filename becomes the slug and the title:
`ocean-buddies-coloring.pdf` → `Ocean Buddies Coloring`. Anything with
`draft`, `wip`, `test` or `copy of` in the name is skipped, so
work-in-progress can live in the same folder.

Everything else happens in **the panel**: schedule a book for a date and a
time, edit any listing, upload a cover, change the posting time, days, prices
and copy, and copy each book's ready-made social posts.

`config.yml` still holds the documented defaults. Whatever you set in the
panel is stored in the database and overrides it.

### Run it by hand

From the panel's Overview tab, or **Actions → Publish → Run workflow**:

| Command | What it does |
|---|---|
| `run` | the normal cycle (this is what the hourly schedule uses) |
| `scan` | notice new files, publish nothing |
| `plan` | print the schedule, the config and the queue |
| `dashboard` | rebuild the status page from existing state |

`slug` publishes one specific book. `force` ignores the schedule window.
`dry_run` builds everything and sends nothing.

Locally, the same thing:

```bash
pip install -r requirements.txt
python scripts/publish.py plan
python scripts/publish.py --dry-run --force --slug ocean-buddies-coloring
```

---

## Using your own cover

Covers are rendered from page 1 of the PDF. To use your own instead, drop an
image in the same Drive folder, named after the PDF:

```
ocean-buddies.pdf                 the book
ocean-buddies-cover.jpg           → the product page cover   (16:9)
ocean-buddies-thumbnail.jpg       → the grid thumbnail       (1:1)
ocean-buddies-pin.jpg             → the Pinterest pin        (2:3)
ocean-buddies-social.jpg          → Instagram / Facebook / X (1:1)
```

A bare `ocean-buddies.jpg` counts as the cover, which is the usual case.
JPEG, PNG and WebP all work, and each image is resized to the shape that slot
needs. Any slot you do not supply is still rendered from the PDF, so you can
hand-make just the cover and let the rest generate.

---

## Overriding one book

Auto-detection covers everything. When you want to hand-write a particular
listing, add an entry to `books.json` matched by `slug` — every field is
optional, and anything you leave out is generated:

```json
{
  "slug": "ocean-buddies-coloring",
  "name": "Ocean Buddies Coloring Book for Kids Ages 3-5",
  "price": "4.99",
  "description": "Dive into 25 big, bold coloring pages…",
  "tags": ["coloring book", "ocean", "preschool"]
}
```

A `"link"` field still works for a book that is not in the Drive folder, but
avoid it for paid books: this repository is public, and a share link that
downloads the PDF gives the book away to anyone who reads `books.json`. Put
the PDF in the Drive folder instead. Once a book is live, remove its link.

---

## Social

Every publish writes `content/social/<slug>/`:

```
pinterest.txt   caption + hashtags + the product URL, ready to paste
instagram.txt
facebook.txt
x.txt
pin.jpg         1000×1500, the ratio Pinterest wants
social.jpg      1080×1080
pack.json       the same thing as data
```

These are committed, so they are on your phone in the GitHub app. Posting is
deliberately manual for now: Instagram, TikTok and Pinterest all require a
reviewed app and a business account before an API will accept a post, which
is weeks of setup for something that takes ninety seconds by hand.

When you are ready to automate one, the copy and images are already there —
see `docs/PLATFORMS.md`.

---

## Adding a selling platform

`platforms:` in `config.yml` lists Gumroad (live), plus Payhip, Lemon Squeezy
and Etsy, which are wired in and waiting on an implementation. Turning one on
without one gives a clear message rather than a crash. `docs/PLATFORMS.md`
walks through writing one — it is one class with one method, because the
scheduling, copy, cover art and state tracking are already shared.

---

## When something goes wrong

The dashboard's **Needs attention** section, and the run's summary on the
Actions page, both say what happened. Common ones:

| Symptom | Cause |
|---|---|
| "could not read Drive folder" | the folder is not shared with the service account's `client_email` |
| "only 0.01 MB, looks like a partial upload" | the upload had not finished; it will be picked up next hour |
| "too early / too late" | working as intended — outside the window in `config.yml`. Use `force` to publish now |
| "only Nh since the last publish" | `min_hours_between` is doing its job |
| a product stuck in draft | almost always a missing cover — check the previews artifact from a dry run |

Nothing is ever published twice: every attempt is recorded in
`state/published.json`, and a listing is looked up by name on the platform
before anything is created.

---

## Layout

```
config.yml              documented defaults (the panel overrides them)
db/schema.sql           the database, shared by the publisher and the panel
neon.ts                 the Neon scheduler function + its 5-minute trigger
neon/scheduler.ts       starts a publish run when a calendar post is due
api/                    the panel's API (Vercel), on Neon
docs/index.html         the control panel itself
books.json              imported into the database once, then unused
scripts/publish.py      entry point
scripts/autopost/
  config.py             config.yml + defaults + env overrides
  scheduler.py          is this the moment to publish?
  sources.py            Drive / local / link
  metadata.py           filename → book, PDF → page count
  marketing.py          the listing copy, SEO and captions
  images.py             cover, thumbnail, pin, social card
  platforms/            gumroad.py + the adapter layer
  social.py             the ready-to-post packs
  dashboard.py          the status page
  store.py              Postgres (DATABASE_URL) or JSON files, one interface
  state.py              what we have seen and published
  runner.py             one run: calendar posts first, then the daily slot
state/                  only used when there is no database
docs/status.json        a snapshot written after every run
content/social/         the social packs
assets/artwork/         covers uploaded in the panel
tests/                  end-to-end tests, run on JSON files and on Postgres
```

Still manual on Gumroad, because its CLI has no flag for them: the
"Additional details" rows and the receipt *button* text.
