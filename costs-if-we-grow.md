# Costs if the site grows

What each part costs, where its free amount ends, and the quickest way to cut the bill.
Written 2026-12-20. Check every price on the vendor's own page before acting.

## Today

- About $5 a month in total (the backend on DigitalOcean).
- Everything else sits inside a free amount.

## Do this now, it is free

- 🔲 Put a daily cap on the Google Maps key in the Google Cloud console.
- With a cap, photos stop showing past the limit and no charge appears.

## Where each free amount ends

| Part | Free amount | What one visitor uses | Roughly how many visitors that allows | Past the free amount |
|---|---|---|---|---|
| Street photos (Google) | 10,000 photos a month ⚠️ | 4 per home page view | About 80 home page views a day | About $7 per 1,000 photos ⚠️ |
| Address box (OpenStreetMap today) | No fixed number | 5 to 10 searches per review typed | Unknown | They can block the site |
| Address box (LocationIQ, if we switch) | 5,000 searches a day ✅ | 5 to 10 per review typed | 500 to 1,000 reviews typed a day | $100 a month for 25,000 a day ✅ |
| Cloudflare (pages and the `/api` pass-through) | 100,000 requests a day ⚠️ | About 3 per page view | About 30,000 page views a day | About $5 a month ⚠️ |
| Backend (DigitalOcean) | None, $5 a month | — | One small copy | Bigger or more copies, $12 to $50 a month ⚠️ |
| Database (Neon) | Free plan ⚠️ | — | Unknown until measured | About $20 a month and up ⚠️ |

✅ read on the vendor's page on 2026-12-20 · ⚠️ from memory, check before acting

## Ways to cut each bill, quickest first

### Street photos (the only part that can get expensive)

| Way | Saves | Catch | Size of the change |
|---|---|---|---|
| Daily cap on the key | Stops any surprise bill | Photos vanish past the cap | Minutes, in the console |
| Show fewer cards | In proportion: 2 cards is half | Emptier home page | One number: [HomeView.vue:49](apartment-review-vue/src/views/HomeView.vue#L49) |
| Load a photo only when a rental is opened | About 4 times fewer | Cards lose their photo | Small: [photos.py:7](apartment-review-fastapi/controllers/photos.py#L7) and the card |
| ⛔ Keep saved copies: do not use | Nearly all of it | Breaks Google's terms and can get the account banned for good; Google is our only photo source | — |
| ⛔ Reviewers' own photos, or a free street photo source: rejected | All of it | Tried: the free photos look bad, and reviewers will not upload their own | — |

### Address box

| Way | Saves | Catch | Size of the change |
|---|---|---|---|
| Search only after 3 letters and a longer typing pause | About half the searches | Slightly slower to suggest | A few lines: [CreateReviewModal.vue:278](apartment-review-vue/src/components/CreateReviewModal.vue#L278) |
| Send the search through our own Cloudflare function and remember answers for a day | Repeat searches cost nothing; hides the key | The free LocationIQ plan allows remembering for 48 hours at most | Small: one new function file |
| Search on Enter only | About 5 times fewer | Box feels slower | About 10 lines |

### Cloudflare

| Way | Saves | Catch | Size of the change |
|---|---|---|---|
| Let Cloudflare remember the home list for a minute | Most `/api` requests | A new review shows up to a minute late | Small: [routers/apartments.py:116](apartment-review-fastapi/routers/apartments.py#L116) sends a "keep for 60 seconds" line |

### Backend and database

| Way | Saves | Catch | Size of the change |
|---|---|---|---|
| The Cloudflare change above | Most of the load, so the $5 copy lasts longer | Same as above | Same |
| A bigger copy before a second copy | Simplest step up | — | One setting: [infra/index.ts:105](infra/index.ts#L105) |
| Before a second copy: move the picked-address counter into the database | Keeps the 20-a-day cap true | — | Small: [routers/apartments.py:42](apartment-review-fastapi/routers/apartments.py#L42) |

## Rough total at 25,000 to 100,000 visitors a day

| Photos | Total a month |
|---|---|
| Left as they are | About $20,000 ⚠️ |
| A photo loads only when a rental is opened | About $5,000 ⚠️ |
| Photos on fewer cards or only on the rental page, on top of that | Lower in proportion |
| Everything except photos | About $150 to $200, address box included |

## Not built yet, will add a cost

- AI answers (Gemini): capped by the decision of 5 questions a day per signed-in person.
