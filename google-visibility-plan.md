# Google visibility plan — rental reviews site

## Goal

- A renter who searches an address ("12 Smith St Fitzroy reviews") can land on that rental's page.
- A link pasted into WhatsApp or Slack shows the rental's address and a summary, not a blank card.
- Google gets a list of every page, so new reviews are found without waiting.

## Decisions (answered by the owner, 2026-12-20)

1. **Every rental gets its own page**: a route in the Vue app, `/rental/<address words>`.
2. **Page address**: address words, `/rental/12-smith-st-fitzroy-vic-3065`.
3. **Home page card**: a click keeps opening the read modal; the address on the card becomes a link to the page.
4. **Home page title**: "Dear Next Tenant – honest rental reviews in Australia". The site name on the pages changes to "Dear Next Tenant".

## Progress

![](https://img.shields.io/badge/PROGRESS-3%2F5_TASKS_DONE-f0ad4e?style=for-the-badge) ![](https://img.shields.io/badge/STEPS-21%2F24-f0ad4e?style=for-the-badge) ![](https://img.shields.io/badge/RENTAL_PAGES-LIVE-2ea44f?style=for-the-badge) ![](https://img.shields.io/badge/ON_GOOGLE-NOT_YET-d73a49?style=for-the-badge)

```
TASKS   🟩🟩🟩⬜⬜   3 / 5
STEPS   🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩⬜⬜⬜   21 / 24
```

| # | Task | Status | Steps |
|---|---|---|---|
| 1 | Basics on every page | ![](https://img.shields.io/badge/DONE-2ea44f?style=flat-square) | 🟩🟩🟩🟩🟩 5/5 |
| 2 | One page per rental | ![](https://img.shields.io/badge/DONE-2ea44f?style=flat-square) | 🟩🟩🟩🟩🟩🟩🟩 7/7 |
| 3 | The page arrives already filled in | ![](https://img.shields.io/badge/BUILT,_NOT_COMMITTED-f0ad4e?style=flat-square) | 🟩🟩🟩🟩🟩 5/5 |
| 4 | List of all pages for Google | ![](https://img.shields.io/badge/DONE-2ea44f?style=flat-square) | 🟩🟩🟩🟩 4/4 |
| 5 | **Tell Google (manual)** | ![](https://img.shields.io/badge/BLOCKED-8b949e?style=flat-square) | ⬜⬜⬜ 0/3 |

**Milestones**

- ✅ Task 1 live 2026-12-20 (ec2bef7): tab titles, link preview, robots file.
- ✅ Tasks 2 and 4 live 2026-12-20 (2a81795, 723bf77): a page per rental, the list of pages for Google.

**🔴 Next: commit Task 3, check a live rental page as a crawler sees it, then Task 5.**

- All four decisions answered 2026-12-20.

## Architecture

- The site stays a Vue app on Cloudflare Pages. No move to another framework.
- A new page, `/rental/<address words>`, shows one rental and all its reviews.
- A small go-between file at Cloudflare fills the page's title, summary and review text in before the page is sent.
- A second go-between file answers `/sitemap.xml` with the list of all pages.

**Tech stack:** Vue 3, Cloudflare Pages Functions, FastAPI, Alembic (database changes).

**Spec:** this file.

## Why

**Before**

- The page arrives empty; the browser fills it in. Link previews show nothing.
- Reviews live in a modal on the home page. No address has a page of its own.
- Google has no list of pages and no summary line.

**After**

- Each rental has a page whose title is its address.
- The page arrives with its text in it, for Google and for link previews.
- Google is handed the full list of pages.

**Real size**

- This makes each review findable. It does not create visitors by itself.
- With few reviews, few searches match. Every new review adds one more page that can be found.

## What's true today (checked 2026-12-06)

| Area | Fact | Evidence |
|---|---|---|
| Page body | Arrives empty: `<div id="app"></div>` | [index.html:15](apartment-review-vue/index.html#L15) |
| Pages | 6 addresses, none per rental | [router/index.ts:15](apartment-review-vue/src/router/index.ts#L15) |
| Reviews | Shown in a modal opened from the card | [HomeView.vue:32](apartment-review-vue/src/views/HomeView.vue#L32) |
| Title | "Rental reviews" (uncommitted); the live site still says "Apartment reviews" | [index.html:10](apartment-review-vue/index.html#L10) |
| Summary line | None | `grep -c 'name="description"' apartment-review-vue/index.html` gives 0 |
| robots.txt, sitemap | Missing: both addresses answer with the home page | `curl -s https://apartment-review.pages.dev/robots.txt` |
| Go-between file | One exists already, for `/api` | [functions/api/[[path]].js:3](apartment-review-vue/functions/api/%5B%5Bpath%5D%5D.js#L3): `export function onRequest({ request, env }) {` |
| Server | Can list one rental's reviews by its ID; cannot find a rental by address words; cannot list all rentals | [routers/reviews.py:58](apartment-review-fastapi/routers/reviews.py#L58) |

**Changed since:**

- Nothing yet.

## Design

```
Google / WhatsApp ──> /rental/12-smith-st-fitzroy-vic-3065
                           │  go-between file at Cloudflare
                           │  asks the server for this rental
                           ▼
              page sent with: title, summary, address, review text
                           │
                           ▼
              in a browser, the normal site then starts on top
```

**Terms, once**

- **Crawler:** Google's robot that reads pages.
- **Sitemap:** a file that lists every page address, for crawlers.
- **robots.txt:** a file that tells crawlers what to read and where the sitemap is.
- **Link preview:** the title-and-summary card shown when a link is pasted into a chat app.
- **Go-between file:** code Cloudflare runs before it sends a page (Cloudflare calls it a Pages Function).

**Options considered**

| Option | What it is | Cost | Verdict |
|---|---|---|---|
| A | The browser sets each page's title | Smallest | Google usually reads it; link previews stay blank |
| **B** | A go-between file fills the page in before sending | One small file | **Recommended** |
| C | Rebuild the site on a framework that builds pages on the server | Rewrite of the frontend | Too big for this site today |
| D | Build every page ahead, at deploy time | New build step | A new review stays invisible until the next deploy |

**Recommendation**

- B, with A as the fallback if B's first step fails.
- Unproven until Task 3 step 1 passes: that the go-between file can rewrite the page for `/rental/...` on this site.

**Decisions that can still flip**

1. The word in the address: `/rental/` or `/apartment/`.
   - `/rental/` matches the site's new wording.
2. Which pages Google is told to skip.
   - Proposed: `/my-reviews` and `/api`.

## Global constraints

- Unit numbers never reach a page, a page address or the sitemap.
- A post date the reviewer chose to hide never reaches a page or the sitemap. The sitemap carries no dates at all.
- Review text is shown as text only, never run as code.
- The read modal keeps its look.
- Page text is written for renters. No lists of search words.
- Test names say what a person sees, in plain words.

## Review focus

| # | If this happens… | …then it must | Pinned by | Task |
|---|---|---|---|---|
| 1 | Someone opens a rental address that does not exist | Say "not found" with a real not-found answer, so Google drops it | Test: "a rental that does not exist says so" | 2, 3 |
| 2 | Two rentals produce the same address words | Each gets its own address (`…-2`) | Test: "two places with the same words get two addresses" | 2 |
| 3 | The server is down when the go-between file runs | The page still opens, unfilled | Test: "the page still opens when reviews cannot be fetched" | 3 |
| 4 | A review holds `<script>` or odd characters | Show them as plain text | Test: "code typed into a review shows as text" | 3 |
| 5 | A reviewer hid their post date | No date on the page, none in the sitemap | Test: "a hidden date stays hidden on the rental page" | 2, 4 |

## How to run this plan

- 🔴 Tasks run in order, 1 to 4.
- 🔒 Task 5 waits for the new domain.
- Each task ends with the changes shown and a commit question.
- Run backend commands from `apartment-review-fastapi`, frontend commands from `apartment-review-vue` on Node 22 (`nvm use`).

## ✅ Task 1: Basics on every page

![](https://img.shields.io/badge/TASK_1-DONE-2ea44f?style=flat-square) 🟩🟩🟩🟩🟩 **5/5** · commit ec2bef7 · 2026-12-20, live

**Files**

- `apartment-review-vue/index.html`
- `apartment-review-vue/public/robots.txt` (new)
- `apartment-review-vue/src/router/index.ts`

**Interfaces**

- None.

- [x] ✅ **Step 1: Title and summary line for the home page**
  - Uses the wording from decision 4.
- [x] ✅ **Step 2: Link preview lines (title, summary, picture)**
  - Picture: a new 1200 x 630 picture of the home page, `apartment-review-vue/public/link-preview.png`.
- [x] ✅ **Step 3: Each page gets its own tab title**
  - Test: "the About page says About in the tab".
- [x] ✅ **Step 4: `robots.txt`**
  - Allows everything except `/api` and `/my-reviews`.
- [x] ✅ **Step 5: Checks**
  - Run: `cd apartment-review-vue && nvm use && npm test && npm run type-check && npm run build`
  - Expected: all pass; `grep -c 'name="description"' dist/index.html` gives 1.

## ✅ Task 2: One page per rental

![](https://img.shields.io/badge/TASK_2-DONE-2ea44f?style=flat-square) 🟩🟩🟩🟩🟩🟩🟩 **7/7** · commits 2a81795, 723bf77 · 2026-12-20, live

**Files**

- `apartment-review-fastapi/models/apartment.py`, `controllers/apartments.py`, `routers/apartments.py`, `schemas.py`
- `apartment-review-fastapi/migrations/versions/<new>_add_slug_to_apartment.py` (new)
- `apartment-review-vue/src/views/RentalView.vue` (new)
- `apartment-review-vue/src/router/index.ts`, `src/components/ApartmentCard.vue`

**Interfaces**

- `GET /apartments/by-slug/{slug}`: the address, review count, average score and reviews of one rental.
- Each rental in the home page list also carries its `slug`.

- [x] ✅ **Step 1: Save the address words with each rental**
  - A new `slug` column, no two the same.
  - The database change fills it in for rentals already saved.
- [x] ✅ **Step 2: A new rental gets its address words when first saved**
  - Pins review focus 2.
- [x] ✅ **Step 3: The server finds a rental by its address words**
  - Pins review focus 1 and 5.
- [x] ✅ **Step 4: The rental page**
  - Address as the heading, then every review in full (reuses `ReviewInFull.vue`).
  - The tab title is the address.
- [x] ✅ **Step 5: The address on a card is a real link**
  - A click still opens the read modal (decision 3).
- [x] ✅ **Step 6: Checks**
  - Run: `cd apartment-review-fastapi && uv run pytest -q && uv run black --check . && uv run flake8 .`
  - Run: `cd apartment-review-vue && nvm use && npm test && npm run type-check`
  - Expected: all pass.
- [x] ✅ **Step 7: Look at the page**
  - On a computer and a phone, with the longest review allowed and a one-word review.

## 🟡 Task 3: The page arrives already filled in

![](https://img.shields.io/badge/TASK_3-BUILT,_NOT_COMMITTED-f0ad4e?style=flat-square) 🟩🟩🟩🟩🟩 **5/5** · built 2026-12-20, not committed

**Files**

- `apartment-review-vue/functions/rental/[slug].js` (new)
- Its test file (new)

**Interfaces**

- Reads `GET /apartments/by-slug/{slug}` through the existing `BACKEND_URL` setting ([infra/index.ts:177](infra/index.ts#L177)).

- [x] ✅ **Step 1: Prove it works here, before anything else**
  - A go-between file that only changes the title of `/rental/test`.
  - Run: `cd apartment-review-vue && npm run build && npx wrangler pages dev dist --binding BACKEND_URL=http://localhost:8100`
  - Run: `curl -s http://localhost:8788/rental/test | grep -o '<title>[^<]*</title>'`
  - Expected: the changed title.
  - If it fails: stop. Fall back to option A and say so.
  - Passed 2026-12-20 on the local Cloudflare copy (`npx wrangler@4 pages dev`): the title came back changed.
- [x] ✅ **Step 2: Fill in title, summary and link preview lines**
  - Title: the address plus the site name.
  - Summary: review count and average score.
- [x] ✅ **Step 3: Put the address and review text into the page body**
  - The site replaces it when it starts in a browser.
  - Pins review focus 4.
- [x] ✅ **Step 4: Unknown rental and server down**
  - Pins review focus 1 and 3.
- [x] ✅ **Step 5: Check the page as a crawler sees it**
  - Run: `curl -s http://localhost:8788/rental/<a real slug>`
  - Expected: the address and the review text are in the output.

## ✅ Task 4: List of all pages for Google

![](https://img.shields.io/badge/TASK_4-DONE-2ea44f?style=flat-square) 🟩🟩🟩🟩 **4/4** · commits 2a81795, 723bf77 · 2026-12-20, live

**Files**

- `apartment-review-fastapi/routers/apartments.py`, `controllers/apartments.py`
- `apartment-review-vue/functions/sitemap.xml.js` (new)
- `apartment-review-vue/public/robots.txt`

**Interfaces**

- `GET /apartments/slugs`: the address words of every rental with at least one review. No dates.

- [x] ✅ **Step 1: The server lists every reviewed rental's address words**
  - Pins review focus 5.
- [x] ✅ **Step 2: `/sitemap.xml`**
  - Home, About and one line per rental.
- [x] ✅ **Step 3: `robots.txt` points at the sitemap**
- [x] ✅ **Step 4: Check**
  - Run: `curl -s http://localhost:8788/sitemap.xml`
  - Expected: one address per rental in the local database.
  - Checked on the live site 2026-12-20: `curl -s https://apartment-review.pages.dev/sitemap.xml` lists the home page, About and all 3 reviewed rentals.

## 🔒 Task 5: Tell Google (manual)

![](https://img.shields.io/badge/TASK_5-BLOCKED-8b949e?style=flat-square) ⬜⬜⬜ **0/3** · blocked until the new domain is live

> [!WARNING]
> Wait for the new domain. Pages that Google learns under `apartment-review.pages.dev` would have to be learned again under the new name.

> [!CAUTION]
> Clicks in Google's and Cloudflare's dashboards, done by the owner. The exact clicks are looked up in Google's current help pages when this task starts.

- [ ] 🔲 **Step 1: Add the site to Google Search Console**
  - Google's free dashboard for site owners.
- [ ] 🔲 **Step 2: Hand it the sitemap address**
- [ ] 🔲 **Step 3: Ask it to look at one rental page**
  - Expected: Google's copy of the page shows the address and the review text.

## Found while planning, not in this plan

🔲 **The live site is stuck on an old build**

- Cloudflare has not finished a build since 1:49 am on 2026-12-06.
- Nothing in this plan goes live until that clears.

🔲 **Suburb is being added to rentals by other work**

- Uncommitted on 2026-12-06: `migrations/versions/b7c2e9d4a1f3_add_suburb_to_apartment.py`.
- The address words in Task 2 use the suburb, so Task 2 starts after that lands.

🔲 **Domain move**

- Name picked: `dearnexttenant`. Nothing bought.
- With the move: a line in each page naming its one true address, and the old address sending visitors on to the new one.

🔲 **One page per suburb** ("rental reviews Fitzroy")

- Worth it once a suburb has several reviewed rentals. A page with one rental adds nothing.

🔲 **Stars under the Google result**

- Google shows review stars for some kinds of things only. Check its current list before building anything for it.

🔲 **Links from other sites**

- Tenant groups and local forums linking to the site. No code; the owner's outreach.

✅ done · 🟡 in progress · 🔴 not started · 🔒 blocked · 🔵 ready · steps: ✅ done · 🔲 to do · bars: 🟩 done · ⬜ open
