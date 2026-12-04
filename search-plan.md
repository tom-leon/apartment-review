# Search plan — apartment-review (Vue + FastAPI)

## Goal

- Type an address, a street, a suburb or a postcode and reach that place's reviews in two steps: type, pick.
- When nobody has reviewed the place yet, the site says so plainly and offers "Write the first review".
- No sign-in to search or read, nothing that points at a reviewer, no new paid service.
- A review shows the date it was posted only when its writer chose that before posting.

## Decide first

- Seven product decisions. Six wait for an answer; each has a recommended one. **One is answered: decision 7.**
- Everything below this section is drawn for the recommended answers.
- 🔲 = waiting for an answer · ✅ = answered.

> [!WARNING]
> **2026-12-03: a search bar was asked for ahead of these decisions, and is built outside the task list below.**
> - Said by the owner: one search bar for addresses, with a switch in it that turns on AI mode. Its look was left to the builder.
> - Built in its smallest form, not committed: the bar on the home page, `GET /apartments/search`, what it finds shown as cards in place of "Recently reviewed".
> - Not built: the suggestion list, the results page, the place page, the box in the top bar, AI answers.
> - Decisions 1 to 6 are still unanswered. Tasks 1, 5 and 6 must be cut again against what now exists before anyone builds them.

### 🔲 1. What can be typed into the box?

- **Recommended:** an address, a street, a suburb or a postcode, all in the one box.
- **Other choice:** full addresses only.
- **Not now, either way:** words from inside reviews ("mould"). That is browse by issue ([roadmap.md:118](roadmap.md#L118)).

### 🔲 2. What shows while typing?

- **Recommended:** only places that already have reviews, each with its score and number of reviews.
  - Every row then leads to reviews, never to an empty page.
  - OpenStreetMap forbids suggesting addresses while typing with its free look-up service.
- **Other choice:** every Australian address, through Photon, a free service built for typing. No uptime promise. Adds one task.

### 🔲 3. Nothing found. What then?

- **Recommended:** say "No reviews yet for …", offer "Write the first review", show the recently reviewed places.
  - "Write the first review" opens the review popup with that address already typed in.
  - No page exists for an address until its first review is posted.
- **Other choice:** give every looked-up address its own empty page ("No reviews yet").

### 🔲 4. Where does picking a place take you?

- **Recommended:** to a page for that place. It is new; its smallest version is in this plan (Tasks 2 and 3).
  - On it: address, street photo, score, the four averages, every review, "Review this place".
  - The home page cards open it too.
- **Other choice:** plan that page on its own. Until then search ends on the results list, and Tasks 2 and 3 drop out.

### 🔲 5. Where does the box sit on the home page?

- **Recommended:** straight under the headline, as the main action.
  - "Review an apartment" stays, as the second button.
  - The sentence under the headline becomes: "See what past tenants say before you sign, or rate a place you've rented."
- **Other choice:** its own "Find reviews" section above "Recently reviewed". Headline, sentence and button stay as they are.
- **Either way:** every other page gets a smaller box in the top bar.

### 🔲 6. Fix the review popup's address box in this plan?

- **The concern:** OpenStreetMap could stop answering this site's address look-ups. Nobody could post a review until the box is changed.
- **Today:** from the third letter on, every pause in typing (0.3 seconds) sends the half-typed address to OpenStreetMap's free look-up, straight from the visitor's browser ([CreateReviewModal.vue:202-217](apartment-review-vue/src/components/CreateReviewModal.vue#L202-L217)).
- **Its rules** ([Nominatim usage policy](https://operations.osmfoundation.org/policies/nominatim/)):
  - Suggesting addresses while typing, from the browser: "strictly forbidden and will get you banned".
  - A look-up the visitor asks for (Enter, a button) is allowed.
  - All visitors of one site together: at most 1 look-up a second.
    - It counts address look-ups, not visitors. Reading reviews, searching and signing in never ask OpenStreetMap.
    - 1 a second is 86,400 a day. With this fix one review costs 1 or 2 look-ups.
    - Today one slow typist can send 2 a second alone. This fix ends that.
  - Code written with an AI tool has to keep every one of these rules, and the site's owner has to have chosen the service knowingly.
- **What a ban does:** no addresses show under the box. A review needs an address picked from that list ([CreateReviewModal.vue:158-161](apartment-review-vue/src/components/CreateReviewModal.vue#L158-L161)), so posting stops.
  - Reading reviews and every other page keep working. Nothing saved is lost. Nothing is charged.
- **How likely:** low today; the site has almost no visitors. It grows with visitors, and "Write the first review" sends more of them into this box.
  - Two visitors using the site at once trip nothing that could be found. OpenStreetMap's public server settings show a list of blocked sites that its operators fill in (*What's true today*).
  - Not proven: how exactly its server counts. The limit itself is set outside the public files.
- **Does the site have to leave OpenStreetMap?** No.
  - With this fix it stays on the free look-up, inside the rules.
  - Busier later: the look-ups go through the site's own server, one a second, in turn (*Found while planning*).
  - Bigger still: a paid provider of the same OpenStreetMap data, or the site's own copy of the look-up program. The rules name both.
- **Recommended:** yes (Task 4). Type the address, press Enter or "Find", pick from up to 5 addresses. One look-up per address, asked for by the visitor.
- **Other choice:** leave it. "Write the first review" still works; the rule stays broken.

### ✅ 7. Does a review show the date it was posted?

- **Decided by the owner, 2026-11-29:** the writer chooses, in the review popup, before posting.
- **What it replaced:** until 2026-11-30 every review's exact posting and last-edit time went to anyone who asked, though no page showed it.
  - A landlord or agent could match that time against a move-out date and work out which tenant wrote a review.
- **Built and live since 2026-11-30** (Task 0, commit `df1664c`): the tick box is in the review popup, and no time leaves the server.
  - No page shows a date yet. The place page will, in Task 3.
- **Wording, decided by the owner 2026-11-30:** "Share the date I posted this review", with no line under it ([CreateReviewModal.vue:69-72](apartment-review-vue/src/components/CreateReviewModal.vue#L69-L72)).
  - Commit `a86cb52`, pushed 2026-12-02.
- **Still proposed, not confirmed:** flip-list item 6 (the box starts unticked, the day only).
- **What the choice cannot hide:** a new review moves its place to the front of "Recently reviewed" on the home page.
  - Someone who checks the home page often sees roughly when a review arrived, even with the date hidden.
  - Small: it shows only for the 4 newest places, and only to someone who looked before and after.
  - No small fix. Reviews are public at once (decided 2026-11-28); hiding this would mean delaying them.

## Progress

![](https://img.shields.io/badge/PROGRESS-1%2F7_TASKS_DONE-f0ad4e?style=for-the-badge) ![](https://img.shields.io/badge/STEPS-7%2F45-f0ad4e?style=for-the-badge) ![](https://img.shields.io/badge/DECISIONS-1%2F7_ANSWERED-f0ad4e?style=for-the-badge) ![](https://img.shields.io/badge/TASK_0-LIVE-2ea44f?style=for-the-badge) ![](https://img.shields.io/badge/TASKS_1_TO_6-BLOCKED-8b949e?style=for-the-badge)

```
DECISIONS   🟩⬜⬜⬜⬜⬜⬜   1 / 7
TASKS       🟩⬜⬜⬜⬜⬜⬜   1 / 7
STEPS       🟩🟩🟩⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜   7 / 45
```

| # | Task | Status | Steps |
|---|---|---|---|
| 0 | The writer chooses whether a review shows its date | ![](https://img.shields.io/badge/DONE-2ea44f?style=flat-square) | 🟩🟩🟩🟩🟩🟩🟩 7/7 |
| 1 | Search route in the API | ![](https://img.shields.io/badge/BLOCKED-8b949e?style=flat-square) | ⬜⬜⬜⬜⬜⬜⬜ 0/7 |
| 2 | One place's scores in the API | ![](https://img.shields.io/badge/BLOCKED-8b949e?style=flat-square) | ⬜⬜⬜⬜ 0/4 |
| 3 | Place page | ![](https://img.shields.io/badge/BLOCKED-8b949e?style=flat-square) | ⬜⬜⬜⬜⬜⬜⬜ 0/7 |
| 4 | Review popup: one for the whole site, address by Enter or "Find" | ![](https://img.shields.io/badge/BLOCKED-8b949e?style=flat-square) | ⬜⬜⬜⬜⬜⬜⬜ 0/7 |
| 5 | Results page | ![](https://img.shields.io/badge/BLOCKED-8b949e?style=flat-square) | ⬜⬜⬜⬜⬜⬜ 0/6 |
| 6 | Search box on the home page and in the top bar | ![](https://img.shields.io/badge/BLOCKED-8b949e?style=flat-square) | ⬜⬜⬜⬜⬜⬜⬜ 0/7 |

**Milestones**

- ✅ Plan written 2026-11-29, checked against the code, the local site, the live site and OpenStreetMap's rules.
- ✅ Read a second time against the code the same day; its findings are folded in.
- ✅ 2026-11-29: decision 7 answered by the owner. Task 0 added for it.
- ✅ 2026-11-30: Task 0 built and checked on the local site (steps 1 to 6).
- ✅ 2026-11-30: Task 0 committed (`df1664c`), pushed and live. The live server's review answer has `posted_on` and no times.
- 🟡 2026-12-03: a search bar with an AI switch is on the home page, not committed. It sits outside Tasks 1 to 6 (see the box under *Decide first*).
  - Finds reviewed places by address, street, suburb or postcode, on Enter or the button.
  - The AI switch changes the look only. A question gets the note "AI answers are coming soon."

**🔴 Next: answer the six open decisions under *Decide first*.**

- Tasks 1 to 6 are not built before that.
- Decisions 2, 4 and 6 change the task list.
- Decisions 1, 3 and 5 change details inside tasks.

---

## Architecture

- One search box, built once: big on the home page, small in the top bar of every other page.
- While typing, the box asks the site's own API for reviewed places. It never asks OpenStreetMap.
- The API looks for every typed word in the saved full address, after dropping unit numbers. A short form (`rd`) also finds its full word (road).
- Two new pages, both driven by the address bar: results at `/search?q=…`, a place at `/apartments/<id>`.
- One review popup for the whole site. Only it asks OpenStreetMap, once per Enter or button press.
- A review remembers its writer's choice about the date. The API sends the day only for a yes, and never a time.

**Tech stack:** Vue 3 · PrimeVue 4.5.4 (AutoComplete, Skeleton, ProgressBar) · vue-router · Pinia · FastAPI · SQLModel · Postgres (Neon) · OpenStreetMap Nominatim for address look-ups.

**Spec:** the *Decide first*, *Why*, *What's true today* and *Design* sections of this file, plus [VISION.md](VISION.md).

---

## Why

Before this plan:

- A visitor cannot look a place up. The site is one page.
- Only the 4 newest reviewed places show, and only the newest review of each.
- A card cannot be opened, so a place's second review cannot be read anywhere.
- The only address box sits inside the review popup, and it breaks OpenStreetMap's rules.

After this plan:

- Three typed letters show the matching reviewed places with their scores.
- Every reviewed place has a page with all of its reviews, and a link that can be shared.
- A pasted listing address ("5/12 Sample St, Fitzroy VIC 3065") just works.
- A search that finds nothing ends in "Write the first review", not in a dead end.

## What's true today (checked 2026-11-29)

| Area | Fact | Evidence |
|---|---|---|
| Pages | The site is one page, `/` | [router/index.ts:8](apartment-review-vue/src/router/index.ts#L8) |
| Home page | A headline, one button ("Review an apartment"), the 4 newest reviewed places as cards | [HomeView.vue:3-25](apartment-review-vue/src/views/HomeView.vue#L3-L25), [HomeView.vue:42](apartment-review-vue/src/views/HomeView.vue#L42) |
| Cards | Not links. Each shows only the newest review, cut to 3 lines | [ApartmentCard.vue:2](apartment-review-vue/src/components/ApartmentCard.vue#L2), [ApartmentCard.vue:36](apartment-review-vue/src/components/ApartmentCard.vue#L36) |
| Cards | The line under the address reads "Melbourne Victoria 3065". The suburb (Fitzroy) is never shown | [ApartmentCard.vue:64-68](apartment-review-vue/src/components/ApartmentCard.vue#L64-L68) |
| Top bar | The site name as plain text (no link home), sign-in on the right | [App.vue:17-26](apartment-review-vue/src/App.vue#L17-L26) |
| Address box | Exists only inside the review popup. Asks OpenStreetMap at every typing pause, Australia only, 5 answers | [CreateReviewModal.vue:12-20](apartment-review-vue/src/components/CreateReviewModal.vue#L12-L20), [CreateReviewModal.vue:202-232](apartment-review-vue/src/components/CreateReviewModal.vue#L202-L232) |
| OpenStreetMap's rules | "Auto-complete search … you must not implement such a service on the client side using the API" | [Nominatim usage policy](https://operations.osmfoundation.org/policies/nominatim/) |
| OpenStreetMap's rules | At most 1 request a second (86,400 a day), counted over all visitors. A search the visitor starts is fine. Credit must be shown. Breaking them "will get you banned" | same page |
| OpenStreetMap's rules | Bigger needs: "commercial third-party providers", or "install your own instance". Both serve the same OpenStreetMap data | same page, last section |
| OpenStreetMap's server | Refuses sites on a list its operators fill in. Automatically shuts out a single connection that keeps going over the limit. No counter found that adds up one site's visitors second by second; the limit itself is set outside the public files | its public settings: [nginx.erb:88-91](https://github.com/openstreetmap/chef/blob/master/cookbooks/nominatim/templates/default/nginx.erb#L88-L91), [default.rb:198-205](https://github.com/openstreetmap/chef/blob/master/cookbooks/nominatim/recipes/default.rb#L198-L205), [default.rb:396-402](https://github.com/openstreetmap/chef/blob/master/cookbooks/nominatim/recipes/default.rb#L396-L402) |
| Who asks OpenStreetMap | Only the review popup's address box. The API never does | `grep -rni nominatim apartment-review-vue/src apartment-review-fastapi --include='*.py' --include='*.ts' --include='*.vue' --exclude-dir=.venv` → one call, [CreateReviewModal.vue:214](apartment-review-vue/src/components/CreateReviewModal.vue#L214) |
| Review times | Until 2026-11-30 each review's exact posting and last-edit time went to anyone who asked, with no sign-in. Ended by Task 0; see *Changed since* | [routers/reviews.py:57-58](apartment-review-fastapi/routers/reviews.py#L57-L58), commit `df1664c` |
| OpenStreetMap credit | Shown nowhere on the site | `grep -rni openstreetmap apartment-review-vue/src` → two code comments |
| API | Has: the newest reviewed places, save an address, one place's reviews | [routers/apartments.py:35-62](apartment-review-fastapi/routers/apartments.py#L35-L62), [routers/reviews.py:57](apartment-review-fastapi/routers/reviews.py#L57) |
| API | Has no search and no scores for one place | [routers/apartments.py:26-62](apartment-review-fastapi/routers/apartments.py#L26-L62) |
| Saved address | Street, house number, city, state, postcode, and the full address as one text. No suburb of its own: a Fitzroy address has city "Melbourne" | [models/apartment.py:35-46](apartment-review-fastapi/models/apartment.py#L35-L46), [schemas.py:7-33](apartment-review-fastapi/schemas.py#L7-L33) |
| Full address text | Holds the suburb. A building name can come first: "The Grove, 1, Olive York Way, Brunswick West, Melbourne, Victoria, 3055, Australia" | `curl "http://localhost:8100/apartments/recent?limit=20"` |
| Listing-style addresses | OpenStreetMap answers "1 Martin Place Sydney" with the building, but "5/1 Martin Pl, Sydney NSW 2000" with the street only | two look-ups, 2026-11-29 |
| Short forms | `rd` is in no saved address ("88, Example Road, …") | `select display_name from apartment where display_name ilike '%rd%'` on the local database → 0 rows |
| Photos | Each card photo is one counted Google request per visitor, out of a free monthly amount | [HomeView.vue:40-42](apartment-review-vue/src/views/HomeView.vue#L40-L42), [next-features-plan.md:74](next-features-plan.md#L74) |
| Live site | **No reviewed place yet.** Every search there would answer "No reviews yet" | `curl "https://apartment-review-backend-dvibp.ondigitalocean.app/apartments/recent?limit=20"` → `[]` |
| Live site | A link deep into the site opens the app | `curl -s -o /dev/null -w "%{http_code}" "https://apartment-review.pages.dev/search?q=newtown"` → `200` |
| Building blocks | PrimeVue 4.5.4 is installed, with AutoComplete (row, footer and empty slots), Skeleton, ProgressBar and a centre slot in the top bar | [package.json:21](apartment-review-vue/package.json#L21), `apartment-review-vue/node_modules/primevue/` |
| Tests | Backend: 85 pass. Frontend: 43 pass | `cd apartment-review-fastapi && uv run pytest -q` · `cd apartment-review-vue && nvm use && npm test` |

**Changed since:**

- 2026-11-30, Task 0 (commit `df1664c`, live): a review's answer carries `posted_on` (the day, or nothing) and no times.
  - Seen on the live server: `curl https://apartment-review-backend-dvibp.ondigitalocean.app/openapi.json` lists `posted_on` for a review, and neither `created_at` nor `updated_at`.
- 2026-11-30: tests now, backend 92 pass, frontend 56 pass. Other open work added some of the frontend ones.

## Design

Drawn for the recommended answers. All wording on the screens is proposed.

### How a search flows

```
type in the box (home page, or the top bar of any other page)
  ├─ fewer than 3 characters → nothing happens
  └─ 3 or more, 0.3 s after the last key
       └─ GET /apartments/search?q=…&limit=5     (the site's own data; OpenStreetMap is not asked)
            ├─ places found → up to 5 rows: address · suburb · score · number of reviews
            │     ├─ pick a row ─────────────────→ place page     /apartments/<id>
            │     └─ Enter, or "See all places" ──→ results page   /search?q=…
            └─ nothing found → "No reviews yet for …"
                  └─ "Write the first review" → review popup, address already typed in
                        └─ ONE OpenStreetMap look-up → pick the building → rate → post
                              └─ place page, with the new review on it
```

Terms, once:

- **Suggestion list** = the rows that drop down under the box while typing.
- **Results page** = every match on one page, at `/search?q=…`.
- **Place page** = one building's page with all of its reviews, at `/apartments/<id>`.
- **Reviewed place** = a building with at least one review that visitors can see.
- **OpenStreetMap** = the free world map the site already uses to recognise addresses. **Nominatim** is its address look-up service.
- **Route** = one address of the API, such as `GET /apartments/search`.

### What finds what

Examples against the sample data ("12, Sample Street, Fitzroy, Melbourne, Victoria, 3065, Australia").

| Typed | Finds | Why |
|---|---|---|
| `12 sample street` | 12 Sample Street | every word is in the saved address |
| `sample fitz` | 12 Sample Street | part of a word is enough; the order does not matter |
| `fitzroy` or `3065` | every reviewed place there | suburb and postcode are part of the saved address |
| `5/12 Sample St, Fitzroy VIC 3065` | 12 Sample Street | the unit number is dropped; `St` and `VIC` are part of "Street" and "Victoria" |
| `88 example rd glebe nsw` | 88 Example Road, Glebe | `rd` also looks for "road", `nsw` for "new south wales" |
| `12 sa` (half-way through "12 sample") | 12 Sample Street | a short form is also tried as typed, so a half-typed word still finds |
| `12 sample road` | nothing | "road" is not in that address |
| `mould` | nothing | review text is not searched (decision 1) |

- Short forms that also look for their full word: `rd`, `pde`, `hwy`, `tce`, `ct`, `ln`, `blvd`, `mt`, `nsw`, `qld`, `wa`, `sa`, `act`, `nt`.
- Each is tried both ways: as typed, and as its full word. An address holding either one matches.
- `st` needs no full word: it is already part of "Street" and of "St Kilda".

### Screens

- The second row in sketches 2, 4 and 8 (40 Sample Street) is made up, to show a list.
- The sample data has one place on Sample Street.

**1. Home page on a computer**

```
┌──────────────────────────────────────────────────────────────────┐
│ Apartment reviews                        [ Sign in with Google ] │
└──────────────────────────────────────────────────────────────────┘

  Tell the next tenant what it's
  really like.

  See what past tenants say before you sign, or rate a place
  you've rented.

  ┌──────────────────────────────────────────────────┐ ┌────────┐
  │ Search an address, street or suburb              │ │ Search │
  └──────────────────────────────────────────────────┘ └────────┘
  Try a street address, a suburb or a postcode.

  [ Review an apartment ]                  <- stays, as the second button

  Recently reviewed
  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐
  │   photo    │ │   photo    │ │   photo    │ │   photo    │
  │ 12 Sample… │ │ 88 Example…│ │ 15 Demo Av…│ │ 301 Mock L…│
  └────────────┘ └────────────┘ └────────────┘ └────────────┘
  Each card now opens its place.
```

**2. Typing, places found**

```
  ┌──────────────────────────────────────────────────┐ ┌────────┐
  │ sample st                                      × │ │ Search │
  ├──────────────────────────────────────────────────┤ └────────┘
  │ 12 Sample Street                        72 / 100 │
  │ Fitzroy, Melbourne, Victoria, 3065     3 reviews │
  ├──────────────────────────────────────────────────┤
  │ 40 Sample Street                        58 / 100 │
  │ Fitzroy, Melbourne, Victoria, 3065      1 review │
  ├──────────────────────────────────────────────────┤
  │ See all places matching "sample st"            → │
  └──────────────────────────────────────────────────┘
```

**3. Typing, nothing found**

```
  ┌──────────────────────────────────────────────────┐ ┌────────┐
  │ 12 smith st newtown                            × │ │ Search │
  ├──────────────────────────────────────────────────┤ └────────┘
  │ No reviews yet for "12 smith st newtown".        │
  │ Lived there?   [ Write the first review ]        │
  └──────────────────────────────────────────────────┘
```

**4. Results page**

```
┌──────────────────────────────────────────────────────────────────┐
│ Apartment reviews   [ sample                    ]    [ Sign in ] │
└──────────────────────────────────────────────────────────────────┘

  2 places match "sample"

  ┌──────────────────────────────────────────────────────────────┐
  │ 12 Sample Street                                    72 / 100 │
  │ Fitzroy, Melbourne, Victoria, 3065                 3 reviews │
  │ "Great light and a short walk to everything, but repairs…"   │
  ├──────────────────────────────────────────────────────────────┤
  │ 40 Sample Street                                    58 / 100 │
  │ Fitzroy, Melbourne, Victoria, 3065                  1 review │
  │ "Thin walls. You hear every word from next door."            │
  └──────────────────────────────────────────────────────────────┘

  Can't see your place?   [ Write the first review ]
```

**5. Results page, nothing found**

```
┌──────────────────────────────────────────────────────────────────┐
│ Apartment reviews   [ 12 smith st newtown       ]    [ Sign in ] │
└──────────────────────────────────────────────────────────────────┘

  No reviews yet for "12 smith st newtown"

  · Check the spelling.
  · Try only the street, the suburb or the postcode.

  Lived there?   [ Write the first review ]

  Recently reviewed
  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐
  │   photo    │ │   photo    │ │   photo    │ │   photo    │
  │ 12 Sample… │ │ 88 Example…│ │ 15 Demo Av…│ │ 301 Mock L…│
  └────────────┘ └────────────┘ └────────────┘ └────────────┘
```

**6. Place page**

```
┌──────────────────────────────────────────────────────────────────┐
│ Apartment reviews   [ Search an address, street… ]   [ Sign in ] │
└──────────────────────────────────────────────────────────────────┘

  ┌────────────────┐
  │                │   12 Sample Street
  │  street photo  │   Fitzroy, Melbourne, Victoria, 3065
  │                │
  │                │   72 / 100  ·  3 reviews
  └────────────────┘

  Landlord    [######----]  62
  Location    [#########-]  93
  Condition   [########--]  75
  Quietness   [######----]  58

  [ Review this place ]

  ┌──────────────────────────────────────────────────────────────┐
  │ "Great light and a short walk to everything, but repairs     │
  │  took six weeks."                                            │
  │ Landlord 55 · Location 95 · Condition 75 · Quietness 79      │
  │ Posted 29 November 2026                                      │
  ├──────────────────────────────────────────────────────────────┤
  │ "Solid old building with thick walls. A leaking tap was      │
  │  fixed within the week."                                     │
  │ Landlord 70 · Location 90 · Condition 80 · Quietness 60      │
  └──────────────────────────────────────────────────────────────┘
  Only the first writer chose to show the date.
```

**7. Review popup, opened by "Write the first review"**

```
  ┌────────────────────────────────────────────────────────────────┐
  │ Review an apartment                                          × │
  │                                                                │
  │ Address                                                        │
  │ ┌──────────────────────────────────────────────┐ ┌──────┐      │
  │ │ 12 smith st newtown                          │ │ Find │      │
  │ └──────────────────────────────────────────────┘ └──────┘      │
  │ Pick your building:                                            │
  │ ( ) 12, Smith Street, Newtown, Sydney, New South Wales, 2042   │
  │ ( ) 12, Smith Street, Summer Hill, Sydney, New South Wales…    │
  │ Address search © OpenStreetMap contributors                    │
  │                                                                │
  │ Unit number, ratings and review: as today                      │
  │                                                                │
  │ [ ] Share the date I posted this review                        │
  │                                                                │
  │                                    [ Cancel ]  [ Post review ] │
  └────────────────────────────────────────────────────────────────┘
```

**8. Results page on a phone**

```
┌────────────────────────────────┐
│ Apartment reviews  [ Sign in ] │
│ ┌────────────────────────────┐ │
│ │ sample                   × │ │
│ └────────────────────────────┘ │
└────────────────────────────────┘

 2 places match "sample"

┌────────────────────────────────┐
│ 12 Sample Street               │
│ Fitzroy, Melbourne, Victoria   │
│ 72 / 100 · 3 reviews           │
├────────────────────────────────┤
│ 40 Sample Street               │
│ Fitzroy, Melbourne, Victoria   │
│ 58 / 100 · 1 review            │
└────────────────────────────────┘
```

### The box, state by state

| State | What shows |
|---|---|
| Empty | Grey text: "Search an address, street or suburb" |
| 1 or 2 characters | Nothing yet |
| 3 or more, answer on its way | A small spinner at the right end of the box |
| Places found | Up to 5 rows, then "See all places matching …" |
| Nothing found | "No reviews yet for …" and "Write the first review" |
| The API cannot be reached | "Search isn't working right now. Try again in a minute." |
| Text cleared with × | Empty again, list closed |

### Keys

| Key | What it does |
|---|---|
| ↓ ↑ | Move through the rows |
| Enter on a row | Open that place |
| Enter with no row picked | Open the results page for the typed text |
| Esc | Close the list, keep the text |
| Tab | Leave the box. Nothing opens, even with a row highlighted |

### The two pages, state by state

| Page | State | What shows |
|---|---|---|
| Results | Answer on its way | 3 grey rows |
| Results | More than 20 matches | "More than 20 places match …", the first 20 rows, then "Add a suburb or a street number to narrow it down." |
| Results | The API cannot be reached | "Search isn't working right now." and a "Try again" button |
| Place | Answer on its way | Grey blocks where the photo, the score and the reviews go |
| Place | No reviews (the last one was deleted) | "No reviews yet." and "Write the first review" |
| Place | A link to a place that does not exist, or a mangled link | "We can't find that place." and the search box |
| Place | The API cannot be reached | "This page can't be loaded right now." and a "Try again" button |

### Options considered

Where the rows come from while typing (decision 2).

| | **A. Reviewed places only (this plan)** | B. Every Australian address (Photon) | C. Every address (Google) |
|---|---|---|---|
| Rows while typing | Only places with reviews, with their score | Any address | Any address, down to the unit |
| Who answers | The site's own API | [photon.komoot.io](https://photon.komoot.io), then the site's API | Google Places, then the site's API |
| Cost | None | None. "extensive usage will be throttled"; "We do not guarantee for the availability" | 10,000 requests a month free, then US$2.83 per 1,000 ([price list](https://developers.google.com/maps/billing-and-pricing/pricing), 2026-11-29) |
| Rules | None to break | Allowed; it is built for typing | Google's credit on the list; limits on saving addresses from it ([policies](https://developers.google.com/maps/documentation/places/web-service/policies)) |
| Picking a row leads to | Reviews, always | Mostly "No reviews yet", until the site holds many reviews | Same as B |
| New moving parts | None | A second address service whose fields are named differently | A Google key with billing, and its session rules |

- Ruled out: asking OpenStreetMap's own look-up service while typing, which is what the review popup does today. Its rules forbid it.

**Recommendation: A.**

- It answers the reader's real question straight away: are there reviews for this place?
- Every row leads to reviews.
- B fits behind the same box later, if people ask for help spelling an address.
- C only matters for unit-level addresses, and the unit number is never shown.

### Decisions you can still flip

Smaller calls. Proposed; none is confirmed.

1. **Rows carry no photo.**
   - Suggestions and results are text rows. Photos stay on the home cards and the place page.
   - A 20-row results page with photos would spend 20 counted Google requests per view.
2. **5 suggestions, 20 results.**
   - 5 rows fit a phone screen above the keyboard; 4 to 8 is the advice for phones ([Baymard](https://baymard.com/blog/autocomplete-design)).
   - The results page asks for 21, so it can tell "20" from "more than 20".
3. **Search starts at 3 characters, 0.3 s after the last key.**
4. **Order: most reviews first**, then the newest review.
5. **The second line of a row is the rest of the saved address**: "Fitzroy, Melbourne, Victoria, 3065".
   - The home cards change to the same line. Today they read "Melbourne Victoria 3065", with no suburb.
6. **The date box starts unticked.** This sits inside decision 7, which is decided; the points here are not.
   - A review shows no date unless its writer ticks "Share the date I posted this review". That wording is the owner's (2026-11-30).
   - Shown as "Posted 29 November 2026": the day, never the time of day.
   - The day is the day in Sydney.
   - The last-edit time goes to nobody.
7. **After posting, you land on that place's page**, with "Thanks. Your review is live." and your review on it.
   - Today the home page shows the message and stays put ([HomeView.vue:14-16](apartment-review-vue/src/views/HomeView.vue#L14-L16)).
8. **One review popup for the whole site.**
   - Opened from the home button, the place page, the results page and the box's "nothing found" row.
9. **A place's link is `/apartments/<id>`**, a long id.
   - Readable addresses in links belong with pages Google can read without running the app ([next-features-plan.md:180](next-features-plan.md#L180)).
10. **Only an address with a street number can be reviewed.**
    - The popup lists only OpenStreetMap answers that have one. None: "Add the street number to find your building."
    - Today any answer can be picked, even a whole suburb or a street ([CreateReviewModal.vue:158-161](apartment-review-vue/src/components/CreateReviewModal.vue#L158-L161)).
    - It matters more now: "Write the first review" also shows after a search for just "Fitzroy".
11. **"Review this place" shows for everyone**, also for someone who has already reviewed the place.
    - They are told "You've already reviewed this place" only when they post ([review.ts:26](apartment-review-vue/src/stores/review.ts#L26)).
    - Showing "Edit your review" instead needs the API to say which review is the visitor's own. That is its own piece of work ([next-features-plan.md:166](next-features-plan.md#L166)).

## Global constraints

- **Reading and searching never need sign-in** ([VISION.md:4](VISION.md#L4)).
- **Nothing in a search or place answer points at a reviewer**: no name, no email, no unit number, no posting time.
  - The day a review was posted goes out only when its writer chose to show it (decision 7).
- **Only published reviews count**, everywhere.
- **OpenStreetMap** is asked only on Enter or a button press. Its credit shows wherever its addresses are listed.
- **Keyboard and screen readers:** every step works without a mouse, and the box is marked as the page's search.
- **No new packages, no new paid service.** PrimeVue 4.5.4 already has every part needed.
- **Backend:** tests first, results through the `returns` library, Australian English, no mocking library ([CLAUDE.md:5-10](apartment-review-fastapi/CLAUDE.md#L5-L10)).
- **Frontend tests need Node 22**: `cd apartment-review-vue && nvm use && npm test`.
- **Test names** say what a person sees, in plain words.
- **Checks before every commit:**
  - `cd apartment-review-fastapi && uv run black --check . && uv run flake8 . && uv run pytest -q`
  - `cd apartment-review-vue && nvm use && npm test && npm run build`
- **Git:** straight to `main`, one commit per task, one-line messages.

## Review focus

Where a wrong guess would show up for a visitor.

| # | If this happens… | …then it must | Pinned by | Task |
|---|---|---|---|---|
| 1 | An older answer arrives after a newer one while typing | be thrown away; the list shows the places for the newest text | test "never lets an older answer replace a newer one" | 6 |
| 2 | A place's only review is hidden | not be found anywhere | backend tests; the same published-only query the home cards use | 1, 2 |
| 3 | A search or place answer is sent | carry no name, email or unit number | backend tests | 1, 2 |
| 4 | The typed text holds `%`, `_`, quotes or `;` | be read as plain letters and digits, never as a pattern | `address_words` keeps letters and digits only; its test | 1 |
| 5 | Someone pastes "5/12 Sample St, Fitzroy VIC 3065" | find 12 Sample Street | test "a pasted listing address finds the place" | 1 |
| 6 | A visitor types in the popup's address box | send nothing to OpenStreetMap until Enter or "Find" | a test that counts the requests | 4 |
| 7 | Enter is pressed over a highlighted row | open that place, not the results page | a test that fires the key and then the form's own send (the test browser never sends a form on a key press); the hand check in Task 6 step 6 | 6 |
| 8 | A results or place link is opened directly, reloaded, or reached with Back | show the same thing again | the place and the search text come only from the address bar; test "loads new results when the text in the address bar changes" | 3, 5 |
| 9 | The API is down or slow | say so in the box or on the page; the rest of the page keeps working | tests "says search is not working …" | 5, 6 |
| 10 | The words `recent` or `search` sit where a place id goes | still reach their own routes | route order in [routers/apartments.py:47](apartment-review-fastapi/routers/apartments.py#L47); the recent and search tests | 2 |
| 11 | The screen is a phone, 390 px wide | have no sideways scrolling; the box sits on its own row in the top bar | a look in the browser at 390 px | 3–6 |
| 12 | A half-typed word looks like a short form ("12 sa", on the way to "12 sample") | still find 12 Sample Street | test "a half-typed word that looks like a short form still finds the place" | 1 |
| 13 | A review is posted from the place page itself | show the new review and the thank-you without a reload | a test; the page watches the popup's "just posted" note, because a link to the page already open does nothing | 4 |
| 14 | Tab is pressed over a highlighted row, or the mouse rests on one | open nothing; Enter still means "all results" unless an arrow key picked a row | tests; highlight-on-hover switched off | 6 |
| 15 | A search has more than 20 matches | say "More than 20 places match", not "20 places match" | the page asks for 21 and shows 20; its test | 1, 5 |
| 16 | A writer leaves the date box unticked | get no date and no time sent for that review, to anyone | test "a review shows no date unless its writer chose to show it" | 0 |
| 17 | A review is posted in the morning, Sydney time | show that day, not the day before | test "the day shown is the day in Sydney" | 0 |

## How to run this plan

- ✅ Task 0 is done and live. 🔒 Tasks 1 to 6 wait for the six open decisions.
- Order: 0 → 1 → 2 → 3 → 4 → 5 → 6. Every task leaves the site working, so each can be pushed on its own.
  - After Task 0: the review popup has the date box, and no time leaves the server.
  - After Task 3: a card opens a place page with every review, and a chosen date shows on it.
  - After Task 4: "Review this place" works there, and the popup follows OpenStreetMap's rules.
  - After Task 5: `/search?q=…` works as a link.
  - After Task 6: the box is on every page.
- Task 0 is backend and frontend. Tasks 1 and 2 are backend only. Tasks 3 to 6 are frontend only.
- A push to `main` goes live by itself: the backend after its tests pass, the frontend through Cloudflare ([ci-cd-plan.md:108](ci-cd-plan.md#L108)).
- Local site for trying things: `cd apartment-review-vue && docker compose up -d`.
  - Frontend http://localhost:5273, API http://localhost:8100.
  - Both pick up a saved file by themselves ([docker-compose.yml:36-37](apartment-review-vue/docker-compose.yml#L36-L37)).

---

## ✅ Task 0: The writer chooses whether a review shows its date

![](https://img.shields.io/badge/TASK_0-DONE-2ea44f?style=for-the-badge) 🟩🟩🟩🟩🟩🟩🟩 **7/7** · commit `df1664c` · 2026-11-30 · live

**Files**

- Edited: [models/review.py:60-78](apartment-review-fastapi/models/review.py#L60-L78), [schemas.py:90-114](apartment-review-fastapi/schemas.py#L90-L114), [tests/test_review_endpoints.py:151-236](apartment-review-fastapi/tests/test_review_endpoints.py#L151-L236)
- Created: [f8f2efa6d77e_add_show_post_date_to_review.py:22](apartment-review-fastapi/migrations/versions/f8f2efa6d77e_add_show_post_date_to_review.py#L22)
- Edited: [CreateReviewModal.vue:69-72](apartment-review-vue/src/components/CreateReviewModal.vue#L69-L72), [stores/review.ts:11-22](apartment-review-vue/src/stores/review.ts#L11-L22), [stores/review.ts:49-58](apartment-review-vue/src/stores/review.ts#L49-L58)
- Edited their tests: [CreateReviewModal.spec.ts:146-184](apartment-review-vue/src/components/__tests__/CreateReviewModal.spec.ts#L146-L184), [review.spec.ts:65](apartment-review-vue/src/stores/__tests__/review.spec.ts#L65)

**Interfaces**

- `Review.show_post_date`: yes or no. "No" unless the writer chose yes; the database fills in "no" for reviews saved before this.
- `POST /reviews` takes `show_post_date`. Left out means no.
- Every answer that carries a review loses `created_at` and `updated_at`, and gains `posted_on`:
  - the day it was posted, such as `"2026-11-29"`, when its writer chose to show it;
  - `null` when not.
- The day is the day in Sydney. The server's own clock runs 10 or 11 hours behind, so a morning post would otherwise show the day before.
- An edit leaves the choice as it was. Changing it later belongs to the edit feature ([next-features-plan.md:166](next-features-plan.md#L166)).
- The popup: a tick box under the review text, "Share the date I posted this review", unticked to start with (flip-list item 6). No line under it.
- No page shows the date yet. The place page does, in Task 3.

- [x] ✅ **Step 1: Tests first — what the server sends** — done 2026-11-30
  - In [tests/test_review_endpoints.py:151-236](apartment-review-fastapi/tests/test_review_endpoints.py#L151-L236):
    - `test_the_choice_to_show_the_date_is_saved_with_the_review`
    - `test_a_review_shows_no_date_unless_its_writer_chose_to_show_it`
    - `test_a_review_with_a_hidden_date_says_nothing_about_when_it_was_written`
    - `test_a_review_shows_the_day_it_was_posted_when_its_writer_chose_to_show_it`
    - `test_the_day_shown_is_the_day_in_sydney` (posted at 10 pm on 29 November by the server's clock: shows 30 November)
    - `test_a_review_with_a_shown_date_shows_only_the_day_it_was_posted`
    - `test_an_edit_keeps_the_choice_to_show_the_date`
  - Run: `cd apartment-review-fastapi && uv run pytest tests/test_review_endpoints.py -q`
  - Seen: `7 failed, 26 passed`.

- [x] ✅ **Step 2: The database change, before the code** — done 2026-11-30
  - Done first, so the local site's API never looked for a column that was not there yet.
  - Run: `cd apartment-review-fastapi && uv run alembic revision -m "add show post date to review"`
  - Filled in by hand: one column, `show_post_date`, with "no" as the database's own default ([f8f2efa6d77e_add_show_post_date_to_review.py:22-33](apartment-review-fastapi/migrations/versions/f8f2efa6d77e_add_show_post_date_to_review.py#L22-L33)).
  - Run: `DATABASE_URL=postgresql://tom:123@localhost:5532/apartment_review uv run alembic upgrade head`
  - Seen: `Running upgrade 27a710cccba1 -> f8f2efa6d77e`.
  - The live database gets the column by itself: the backend runs `alembic upgrade head` each time it starts ([Dockerfile:28](apartment-review-fastapi/Dockerfile#L28)).

- [x] ✅ **Step 3: Save the choice, send the day** — done 2026-11-30
  - `show_post_date` on the review ([models/review.py:60-65](apartment-review-fastapi/models/review.py#L60-L65)) and in what `POST /reviews` accepts ([schemas.py:95](apartment-review-fastapi/schemas.py#L95)).
  - `posted_on` takes the place of the two times in what is sent back ([schemas.py:113-114](apartment-review-fastapi/schemas.py#L113-L114), [models/review.py:71-78](apartment-review-fastapi/models/review.py#L71-L78)).
  - Run: `uv run pytest tests/test_review_endpoints.py -q`
  - Seen: `33 passed`.
  - Run: `DATABASE_URL=postgresql://tom:123@localhost:5532/apartment_review uv run alembic check`
  - Seen: `No new upgrade operations detected.`

- [x] ✅ **Step 4: Tests first — the tick box** — done 2026-11-30
  - In [CreateReviewModal.spec.ts:146-184](apartment-review-vue/src/components/__tests__/CreateReviewModal.spec.ts#L146-L184):
    - "sends the choice to show the date when the box is ticked"
    - "keeps the date hidden when the box is left unticked"
    - "starts with the box unticked again for the next review"
  - In [review.spec.ts:65](apartment-review-vue/src/stores/__tests__/review.spec.ts#L65): the test of what is sent with a review now expects the choice as well.
  - Run: `cd apartment-review-vue && nvm use && npm test`
  - Seen: 4 failed, the 3 new ones and the changed one.

- [x] ✅ **Step 5: Add the tick box** — done 2026-11-30
  - PrimeVue's `Checkbox` and its label ([CreateReviewModal.vue:69-72](apartment-review-vue/src/components/CreateReviewModal.vue#L69-L72)); sent with the review ([stores/review.ts:52](apartment-review-vue/src/stores/review.ts#L52)).
  - Seen: all 56 frontend tests pass.
  - Committed with the label "Show the date I posted this review" and a line under it.
  - Changed after the commit, on the owner's word: "Share the date I posted this review", no line under it — `a86cb52`, pushed 2026-12-02.

- [x] ✅ **Step 6: Checks, then try it** — done 2026-11-30
  - Run: `cd apartment-review-fastapi && uv run black --check . && uv run flake8 . && uv run pytest -q`
  - Seen: clean, `92 passed`.
  - Run: `cd apartment-review-vue && nvm use && npm test && npm run build`
  - Seen: `56 passed`, build clean.
  - Looked at http://localhost:5273 → "Review an apartment", at 1280 px and at 390 px wide: the box sits under the review text, unticked, and ticks.
  - Run: `curl "http://localhost:8100/apartments/<uid>/reviews"`
  - Seen: `posted_on` is `null` for the reviews already there. No `created_at`, no `updated_at`.
  - Not tried by hand: posting a review with the box ticked. That needs a Google sign-in; the tests cover it.

- [x] ✅ **Step 7: Commit** — `df1664c`, pushed 2026-11-30
  - Message: `let the writer choose whether a review shows the date it was posted, and tidy the review popup's sliders and hint`
  - The popup's slider styling went in with it.
  - Live: both CI runs green, and the live server's review answer has `posted_on` and no times.

---

## 🔒 Task 1: Search route in the API

![](https://img.shields.io/badge/TASK_1-BLOCKED-8b949e?style=for-the-badge) ⬜⬜⬜⬜⬜⬜⬜ **0/7** · blocked until decisions 1 and 2 are answered

> [!WARNING]
> Waits for decisions 1 and 2.

**Files**

- Create: `apartment-review-fastapi/controllers/search.py`
- Create: `apartment-review-fastapi/tests/test_search_words.py`, `apartment-review-fastapi/tests/test_search_apartments.py`
- Edit: [controllers/apartments.py:109](apartment-review-fastapi/controllers/apartments.py#L109), [routers/apartments.py:47](apartment-review-fastapi/routers/apartments.py#L47)
- Reuse: the `maps_key` fixture, `add_apartment` and `add_review` ([test_recent_apartments.py:17-63](apartment-review-fastapi/tests/test_recent_apartments.py#L17-L63)).
  - Move them into [tests/conftest.py:14](apartment-review-fastapi/tests/conftest.py#L14), so the new test files share them instead of copying them.
  - `add_apartment` gets a full address to pass in. Search reads that text, and today the helper saves one with no suburb or state ([test_recent_apartments.py:37](apartment-review-fastapi/tests/test_recent_apartments.py#L37)).

**Interfaces**

- `address_words(text) -> list[str]`: the lower-case words to look for. Unit numbers dropped, only letters and digits kept.
- `full_word(word)`: "road" for `rd`; nothing for a word that is not a short form.
- A typed word matches an address that holds it as typed, or that holds its full word.
- `search_reviewed_apartments(db, text, limit, maps_api_key)`: a `Result`, like `recently_reviewed_apartments`.
- `GET /apartments/search?q=<text>&limit=<1 to 50, default 20>`
  - Answers with the same fields as `GET /apartments/recent` ([schemas.py:140](apartment-review-fastapi/schemas.py#L140)).
  - Only places with a published review. Most reviews first, then the newest review.
  - `[]` when nothing matches.
  - "Search is unavailable right now" when the database cannot be read.

- [ ] 🔲 **Step 1: Tests first — the words taken from what was typed**
  - New file `tests/test_search_words.py`:
    - `test_typed_words_are_split_up_and_made_lower_case`
    - `test_a_unit_number_in_front_of_the_street_number_is_dropped` ("5/12 Sample St", "Unit 5, 12 Sample St")
    - `test_signs_and_symbols_are_thrown_away`
    - `test_a_short_form_knows_its_full_word` (`rd` is road; `st` has none)
  - Run: `cd apartment-review-fastapi && uv run pytest tests/test_search_words.py -q`
  - Expected: fails, `controllers.search` does not exist yet.

- [ ] 🔲 **Step 2: Write `address_words` and `full_word`**
  - Run: `uv run pytest tests/test_search_words.py -q`
  - Expected: `4 passed`.

- [ ] 🔲 **Step 3: Tests first — the route**
  - New file `tests/test_search_apartments.py`:
    - `test_a_street_name_finds_the_reviewed_place_on_it`
    - `test_a_suburb_or_a_postcode_finds_the_reviewed_places_there`
    - `test_the_words_can_be_in_any_order_and_any_letter_case`
    - `test_part_of_a_word_is_enough`
    - `test_a_pasted_listing_address_finds_the_place`
    - `test_a_short_form_finds_the_full_word` (`rd` finds Example Road, `nsw` finds New South Wales)
    - `test_a_half_typed_word_that_looks_like_a_short_form_still_finds_the_place` ("12 sa")
    - `test_a_place_nobody_has_reviewed_is_not_found`
    - `test_a_place_whose_only_review_is_hidden_is_not_found`
    - `test_the_place_with_the_most_reviews_comes_first`
    - `test_search_stops_at_the_number_of_places_asked_for`
    - `test_search_never_says_who_wrote_a_review_or_their_unit`
    - `test_words_that_match_nothing_give_an_empty_list`
    - `test_search_says_try_later_when_the_database_is_broken`
  - Run: `uv run pytest tests/test_search_apartments.py -q`
  - Expected: `14 failed`, the route does not exist yet.

- [ ] 🔲 **Step 4: Share the query the home cards already use**
  - Pull the select out of `recently_reviewed_apartments` ([controllers/apartments.py:119-144](apartment-review-fastapi/controllers/apartments.py#L119-L144)), so "recent" and "search" build on one query.
  - Run: `uv run pytest tests/test_recent_apartments.py -q`
  - Expected: still passes. Nothing about "recent" changed.

- [ ] 🔲 **Step 5: Write the search and its route**
  - Every word must be somewhere in the saved full address, in any letter case.
  - A short form may be there as typed, or as its full word.
  - The route sits next to `/apartments/recent`.
  - Run: `uv run pytest tests/test_search_apartments.py -q`
  - Expected: `14 passed`.

- [ ] 🔲 **Step 6: Checks, then try it**
  - Run: `cd apartment-review-fastapi && uv run black --check . && uv run flake8 . && uv run pytest -q`
  - Expected: all pass (92 after Task 0, plus the 18 new ones).
  - Run: `curl "http://localhost:8100/apartments/search?q=5/12+sample+st+fitzroy+vic"`
  - Expected: one place, 12 Sample Street.

- [ ] 🔲 **Step 7: Commit**
  - Message: `add address search over reviewed apartments to the API`

---

## 🔒 Task 2: One place's scores in the API

![](https://img.shields.io/badge/TASK_2-BLOCKED-8b949e?style=for-the-badge) ⬜⬜⬜⬜ **0/4** · blocked until decision 4 is answered

> [!WARNING]
> Waits for decision 4.

**Files**

- Create: `apartment-review-fastapi/tests/test_apartment_summary.py`
- Edit: [controllers/apartments.py:109](apartment-review-fastapi/controllers/apartments.py#L109), [routers/apartments.py:47](apartment-review-fastapi/routers/apartments.py#L47), [schemas.py:140](apartment-review-fastapi/schemas.py#L140)

**Interfaces**

- `GET /apartments/{apartment_uid}`
  - The card's fields, plus `landlord_average`, `location_average`, `condition_average`, `quietness_average` (whole numbers 0 to 100, or null).
  - A known place with no published review: `review_count` 0, no score, no averages.
  - An unknown id: "Apartment not found".
  - A mangled id never reaches the route; FastAPI refuses it for its shape. The page treats both answers as "We can't find that place."
- Declared below `/apartments/recent` and `/apartments/search`, so those two words are never read as an id.
- The reviews themselves already come from `GET /apartments/{apartment_uid}/reviews` ([routers/reviews.py:57](apartment-review-fastapi/routers/reviews.py#L57)).

- [ ] 🔲 **Step 1: Tests first**
  - New file `tests/test_apartment_summary.py`:
    - `test_a_place_shows_its_address_score_and_the_four_averages`
    - `test_hidden_reviews_are_left_out_of_the_count_and_the_averages`
    - `test_a_place_with_no_reviews_yet_says_so_and_has_no_score`
    - `test_a_place_that_does_not_exist_is_not_found`
    - `test_a_place_never_says_who_reviewed_it`
  - Run: `cd apartment-review-fastapi && uv run pytest tests/test_apartment_summary.py -q`
  - Expected: `4 failed, 1 passed`, the route does not exist yet.
  - The unknown-place test passes already: with no route, every address there is "not found".

- [ ] 🔲 **Step 2: Write the summary and its route**
  - Build on the shared query from Task 1.
  - Run: `uv run pytest tests/test_apartment_summary.py -q`
  - Expected: `5 passed`.

- [ ] 🔲 **Step 3: Checks, then try it**
  - Run: `cd apartment-review-fastapi && uv run black --check . && uv run flake8 . && uv run pytest -q`
  - Expected: all pass.
  - Run: `curl "http://localhost:8100/apartments/recent"`, copy the `uid` of 12 Sample Street, then `curl "http://localhost:8100/apartments/<that uid>"`
  - Expected: 3 reviews, score 72, averages 62 / 93 / 75 / 58.

- [ ] 🔲 **Step 4: Commit**
  - Message: `add one apartment's scores and review count to the API`

---

## 🔒 Task 3: Place page

![](https://img.shields.io/badge/TASK_3-BLOCKED-8b949e?style=for-the-badge) ⬜⬜⬜⬜⬜⬜⬜ **0/7** · blocked until decision 4 is answered and Task 2 is done

> [!WARNING]
> Waits for decision 4 and Task 2.

**Files**

- Create: `apartment-review-vue/src/views/ApartmentView.vue`, `apartment-review-vue/src/views/__tests__/ApartmentView.spec.ts`
- Edit: [router/index.ts:6](apartment-review-vue/src/router/index.ts#L6), [stores/apartment.ts:15](apartment-review-vue/src/stores/apartment.ts#L15), [ApartmentCard.vue:58-68](apartment-review-vue/src/components/ApartmentCard.vue#L58-L68), [HomeView.vue:21-23](apartment-review-vue/src/views/HomeView.vue#L21-L23), [App.vue:18](apartment-review-vue/src/App.vue#L18)
- Edit their tests: `stores/__tests__/apartment.spec.ts`, `components/__tests__/ApartmentCard.spec.ts`, `views/__tests__/HomeView.spec.ts`, `__tests__/App.spec.ts`

**Interfaces**

- Route `/apartments/:uid`, named `apartment`.
- In `stores/apartment.ts`: `fetchApartment(uid)`, `fetchApartmentReviews(uid)`, `addressLines(apartment)`.
  - `addressLines` gives `{ address: "12 Sample Street", suburb: "Fitzroy, Melbourne, Victoria, 3065" }`.
  - The suburb line is what follows the street in the saved full address, minus the country.
- A home page card is a link to its place.
- The site name in the top bar is a link to the home page.
- A review whose writer chose to show the date says "Posted 29 November 2026" under its ratings. The others show no date (decision 7, Task 0).

- [ ] 🔲 **Step 1: Tests first — address lines and loading a place**
  - In `stores/__tests__/apartment.spec.ts`:
    - "splits a saved address into the street line and the suburb line"
    - "keeps the suburb line right when a building name comes first"
    - "falls back to the full address when the street is unknown"
    - "loads one place and its reviews from the server"
    - "says the place cannot be found when the server does not know it"
  - Run: `cd apartment-review-vue && nvm use && npm test`
  - Expected: the 5 new tests fail.

- [ ] 🔲 **Step 2: Write `addressLines`, `fetchApartment` and `fetchApartmentReviews`**
  - Expected: the 5 tests pass.

- [ ] 🔲 **Step 3: Tests first — the page**
  - New file `views/__tests__/ApartmentView.spec.ts`:
    - "shows the address, the score, the four averages and every review"
    - "says “No reviews yet” when the place has none"
    - "says the place cannot be found for a link to nowhere, or a mangled one"
    - "says the page cannot be loaded, with a “Try again” button, when the server is down"
    - "shows the day a review was posted when its writer chose that, and no date on the others"
  - Expected: the 5 tests fail, the page does not exist yet.

- [ ] 🔲 **Step 4: Build the page and its route**
  - Layout: screen 6. The photo keeps its "Google Maps" label, as on the cards.
  - The date arrives as a day (`2026-11-29`). Print that day as it is, so a visitor's own time zone cannot move it to the day before.
  - Expected: the 5 tests pass.

- [ ] 🔲 **Step 5: Cards open their place; the site name opens the home page**
  - Tests first: "a card opens its place", "the site name opens the home page".
  - The cards take their two lines from `addressLines` (flip-list item 5).
  - Expected: both new tests pass; the card and home page tests still pass.

- [ ] 🔲 **Step 6: Checks, then look**
  - Run: `cd apartment-review-vue && nvm use && npm test && npm run build`
  - Expected: all pass, build clean.
  - Open http://localhost:5273, click a card.
  - Expected: the place page, at 1280 px and at 390 px wide, with no sideways scrolling.

- [ ] 🔲 **Step 7: Commit**
  - Message: `add a page for each apartment with all its reviews`

---

## 🔒 Task 4: Review popup: one for the whole site, address by Enter or "Find"

![](https://img.shields.io/badge/TASK_4-BLOCKED-8b949e?style=for-the-badge) ⬜⬜⬜⬜⬜⬜⬜ **0/7** · blocked until decisions 3 and 6 are answered and Task 3 is done

> [!WARNING]
> Waits for decisions 3 and 6, and Task 3.

**Files**

- Create: `apartment-review-vue/src/stores/reviewPopup.ts`, `apartment-review-vue/src/stores/__tests__/reviewPopup.spec.ts`
- Edit: [CreateReviewModal.vue:12-20](apartment-review-vue/src/components/CreateReviewModal.vue#L12-L20), [CreateReviewModal.vue:202-232](apartment-review-vue/src/components/CreateReviewModal.vue#L202-L232), [stores/review.ts:44](apartment-review-vue/src/stores/review.ts#L44), [App.vue:28](apartment-review-vue/src/App.vue#L28), [HomeView.vue:8-27](apartment-review-vue/src/views/HomeView.vue#L8-L27), `views/ApartmentView.vue`
- Edit their tests. 8 of the 10 popup tests pick an address through the old box (5 of the older 7, and all 3 from Task 0), so their helper changes with it ([CreateReviewModal.spec.ts:32](apartment-review-vue/src/components/__tests__/CreateReviewModal.spec.ts#L32)).

**Interfaces**

- `useReviewPopup().open()`: blank, as today.
- `open({ addressText })`: the address box holds the text and has already looked it up once.
- `open({ apartment: { uid, address } })`: no address box; the address shows as plain text.
- `postReview` with a known `apartmentUid` skips `POST /apartments/from-osm`. It returns the place's uid either way.
- After a post, the visitor lands on that place's page with "Thanks. Your review is live."
  - The store notes which place was just reviewed. The place page watches that note, reloads its reviews and shows the thank-you.
  - The note is needed because the visitor may already be on that page, and a link to the page already open does nothing.
- OpenStreetMap is asked once per Enter or "Find" press. A unit number in front ("5/12") is cut off first.
- Only answers with a street number are listed (flip-list item 10).

- [ ] 🔲 **Step 1: Tests first — the address box**
  - In `components/__tests__/CreateReviewModal.spec.ts`:
    - "asks for addresses only when Enter or “Find” is pressed, never while typing"
    - "drops a unit number in front of the street number before asking"
    - "credits OpenStreetMap under the addresses it found"
    - "lists only addresses that have a street number"
    - "says so when no address was found"
    - "says so when the address look-up fails"
  - Run: `cd apartment-review-vue && nvm use && npm test`
  - Expected: the 6 new tests fail.

- [ ] 🔲 **Step 2: Change the address box**
  - Layout: screen 7. A text box, a "Find" button, up to 5 addresses to pick from, the credit line. The date box from Task 0 stays where it is.
  - Expected: the 6 tests pass; the 10 older popup tests still pass, 8 of them through the new helper.

- [ ] 🔲 **Step 3: Tests first — one popup, three ways to open it**
  - "opened with an address typed in, it has already looked it up"
  - "opened for a known place, it shows the address and no address box"
  - "posts straight to a known place without saving its address again"
  - "takes the visitor to the place's page with a thank-you after posting"
  - Expected: the 4 tests fail.

- [ ] 🔲 **Step 4: Write `stores/reviewPopup.ts` and the two new ways to open**
  - Expected: the 4 tests pass.

- [ ] 🔲 **Step 5: Move the popup into `App.vue`**
  - Test first: "shows the new review and the thank-you when the visitor posts from the place page itself".
  - The home button opens it through `useReviewPopup`.
  - The place page gets a "Review this place" button, and watches the store's "just reviewed" note.
  - The two home page tests about the thank-you move to the place page ([HomeView.spec.ts:84-108](apartment-review-vue/src/views/__tests__/HomeView.spec.ts#L84-L108)).
  - Expected: all tests pass.

- [ ] 🔲 **Step 6: Checks, then look**
  - Run: `cd apartment-review-vue && nvm use && npm test && npm run build`
  - Expected: all pass, build clean.
  - Open http://localhost:5273, press "Review an apartment", type an address.
  - Expected: no request to `nominatim.openstreetmap.org` in the browser's Network tab until Enter or "Find".

- [ ] 🔲 **Step 7: Commit**
  - Message: `open the review popup from any page and look addresses up only on request`

---

## 🔒 Task 5: Results page

![](https://img.shields.io/badge/TASK_5-BLOCKED-8b949e?style=for-the-badge) ⬜⬜⬜⬜⬜⬜ **0/6** · blocked until decisions 3 and 4 are answered and Tasks 1, 3 and 4 are done

> [!WARNING]
> Waits for decisions 3 and 4, and Tasks 1, 3 and 4.

**Files**

- Create: `apartment-review-vue/src/views/SearchView.vue`, `apartment-review-vue/src/views/__tests__/SearchView.spec.ts`
- Create: `apartment-review-vue/src/components/PlaceRow.vue`, `apartment-review-vue/src/components/__tests__/PlaceRow.spec.ts`
- Edit: [router/index.ts:6](apartment-review-vue/src/router/index.ts#L6), [stores/apartment.ts:37](apartment-review-vue/src/stores/apartment.ts#L37), `stores/__tests__/apartment.spec.ts`

**Interfaces**

- Route `/search`, named `search`. The text comes from `?q=` in the address bar and nowhere else.
- `searchApartments(text, limit)` in `stores/apartment.ts`: the matching places, or a thrown message fit to show.
- `<PlaceRow :apartment>`: a link to the place. Address, suburb line, score, number of reviews.
  - With `quote`, one line of the newest review as well.
- The page asks for 21 places and shows 20, so it can say "More than 20 places match".

- [ ] 🔲 **Step 1: Tests first — asking the server, and the row**
  - "asks the server for places matching the typed text"
  - "says search is not working when the server is down"
  - "shows the address, the suburb line, the score and the number of reviews"
  - "opens its place when clicked"
  - Run: `cd apartment-review-vue && nvm use && npm test`
  - Expected: the 4 new tests fail.

- [ ] 🔲 **Step 2: Write `searchApartments` and `PlaceRow.vue`**
  - Expected: the 4 tests pass.

- [ ] 🔲 **Step 3: Tests first — the page**
  - New file `views/__tests__/SearchView.spec.ts`:
    - "lists the places matching the text in the address bar"
    - "says how many places match, and “1 place matches” for one"
    - "says “More than 20 places match” and shows the first 20 when there are more"
    - "says “No reviews yet for …” with tips, the write button and the recent cards when nothing matches"
    - "“Write the first review” opens the popup with the searched text"
    - "shows grey rows while the answer is on its way"
    - "says search is not working, with a “Try again” button"
    - "loads new results when the text in the address bar changes"
  - Expected: the 8 tests fail, the page does not exist yet.

- [ ] 🔲 **Step 4: Build the page and its route**
  - Layout: screens 4, 5 and 8.
  - Expected: the 8 tests pass.

- [ ] 🔲 **Step 5: Checks, then look**
  - Run: `cd apartment-review-vue && nvm use && npm test && npm run build`
  - Expected: all pass, build clean.
  - Open http://localhost:5273/search?q=sample
  - Expected: one row, 12 Sample Street, laid out as in screen 4.
  - Open http://localhost:5273/search?q=12+smith+st+newtown
  - Expected: screen 5.
  - Both at 1280 px and at 390 px wide.

- [ ] 🔲 **Step 6: Commit**
  - Message: `add a results page for address searches`

---

## 🔒 Task 6: Search box on the home page and in the top bar

![](https://img.shields.io/badge/TASK_6-BLOCKED-8b949e?style=for-the-badge) ⬜⬜⬜⬜⬜⬜⬜ **0/7** · blocked until decisions 2 and 5 are answered and Task 5 is done

> [!WARNING]
> Waits for decisions 2 and 5, and Task 5.

**Files**

- Create: `apartment-review-vue/src/components/SearchBox.vue`, `apartment-review-vue/src/components/__tests__/SearchBox.spec.ts`
- Edit: [HomeView.vue:3-13](apartment-review-vue/src/views/HomeView.vue#L3-L13), [App.vue:17-26](apartment-review-vue/src/App.vue#L17-L26)
- Edit their tests: `views/__tests__/HomeView.spec.ts`, `__tests__/App.spec.ts`

**Interfaces**

- `<SearchBox large>` on the home page. `<SearchBox :text="…">` in the top bar.
- Built on PrimeVue's `AutoComplete` inside a `<form role="search">`.
  - Rows through its `option` slot (`PlaceRow`), "See all places" through `footer`, "No reviews yet" through `empty`.
- It moves the visitor itself.
  - A row picked with a click or with Enter → the place page.
  - Enter, "Search" or "See all places" → the results page.
- It keeps its own loading and error state, so two boxes never share one.
- Three things PrimeVue does by itself that the box has to tame:
  - Enter over a highlighted row picks the row and also sends the form. The form must do nothing when a row was just picked.
  - Tab over a highlighted row picks it too. The box does not treat that as a pick.
  - A mouse resting on a row highlights it. `focusOnHover` goes off, so it never changes what Enter does.

- [ ] 🔲 **Step 1: Tests first — the box**
  - New file `components/__tests__/SearchBox.spec.ts`:
    - "shows matching places once three letters are typed"
    - "asks nothing for fewer than three letters"
    - "opens the place when a row is picked"
    - "opens the results page on Enter when no row is picked"
    - "opens the place, not the results page, on Enter over a highlighted row"
      - Fire the key, then the form's own send. The test browser never sends a form on a key press, so the key alone proves nothing.
    - "opens nothing when Tab is pressed over a highlighted row"
    - "never lets an older answer replace a newer one"
    - "says “No reviews yet for …” with “Write the first review” when nothing matches"
    - "says search is not working when the server cannot be reached"
  - Run: `cd apartment-review-vue && nvm use && npm test`
  - Expected: the 9 tests fail, the box does not exist yet.

- [ ] 🔲 **Step 2: Build `SearchBox.vue`**
  - Layout: screens 2 and 3.
  - Expected: the 9 tests pass.

- [ ] 🔲 **Step 3: Put it on the home page**
  - Tests first: "has the search box under the headline", "keeps “Review an apartment” as the second button".
  - Layout: screen 1, with the new sentence under the headline (decision 5).
  - Expected: both tests pass.

- [ ] 🔲 **Step 4: Put it in the top bar**
  - Tests first: "shows the small search box on every page but the home page", "keeps the searched text in the box on the results page".
  - On a phone the box takes its own row under the site name (screen 8).
  - Expected: both tests pass.

- [ ] 🔲 **Step 5: Checks**
  - Run: `cd apartment-review-vue && nvm use && npm test && npm run build`
  - Expected: all pass, build clean.

- [ ] 🔲 **Step 6: Look, with the keyboard only**
  - Open http://localhost:5273, at 1280 px and at 390 px wide.
  - Tab to the box, type `sample`, ↓, Enter. Expected: the place page.
  - Back, type `12 smith st newtown`, Enter. Expected: screen 5.

- [ ] 🔲 **Step 7: Commit**
  - Message: `add the search box to the home page and the top bar`
  - After the push, on https://apartment-review.pages.dev: the box answers, and a `/search?q=…` link opens directly.

---

## Found while planning, not in this plan

✅ = done since · 🔲 = still open.

- 🔲 **The live site has no reviews yet.**
  - Until the first ones are posted, every search there ends in "No reviews yet".
  - Worth having a few real reviews in before pointing people at search.
- ✅ **Each review's exact posting time is sent to anyone who asks.** Now in this plan: decision 7 and Task 0.
- 🔲 **The suburb has no column of its own.**
  - `city` holds "Melbourne" for a Fitzroy address; the suburb sits only inside the full address text.
  - This plan works from that text. A `suburb` column would give shorter lines ("Fitzroy VIC 3065") and suburb pages ([next-features-plan.md:175](next-features-plan.md#L175)).
- 🔲 **Places near an address that has no reviews.**
  - "None at number 12 yet. 3 reviewed places on the same street."
  - No use before there are reviews to show.
- 🔲 **Address look-ups through the site's own server, for when the site is busy.**
  - Before and after Task 4 they go straight from the visitor's browser to OpenStreetMap.
  - The limit is 1 a second for the whole site, 86,400 a day. After Task 4 a review costs 1 or 2.
  - 100 reviews started within one hour would put two look-ups in the same second about once in that hour.
  - The cure for that day: the site's server does the look-ups, one a second, in turn, and remembers the answers. A visitor waits a second or two at worst. OpenStreetMap's rules suggest exactly this.
  - Not proven: whether OpenStreetMap answers reliably from the server's internet address at DigitalOcean, which other customers may share. Try that before building on it.
- 🔲 **Search by issue or by words in a review** ("mould") — [roadmap.md:112-120](roadmap.md#L112-L120).
- 🔲 **Readable addresses in links, and pages Google can read without running the app** — [next-features-plan.md:180](next-features-plan.md#L180).
- 🔲 **Leftovers that nothing calls.**
  - `calculate_apartment_average_rating` averages a column that does not exist ([controllers/apartments.py:88-100](apartment-review-fastapi/controllers/apartments.py#L88-L100)).
  - `fetchApartments` and `createApartment` call routes that do not exist ([stores/apartment.ts:51-86](apartment-review-vue/src/stores/apartment.ts#L51-L86)).
  - The old `POST /apartment` route ([routers/apartments.py:26-32](apartment-review-fastapi/routers/apartments.py#L26-L32)).

---

*Legend:* 🟩 step done · ⬜ step open · ✅ done · 🔲 to do · 🔴 not started · 🔒 blocked · 🔵 ready. Update the progress block, the task badge and the bar every time a step flips.
