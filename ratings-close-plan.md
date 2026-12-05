# Let a reviewer close the ratings they don't want to give

> [!NOTE]
> Parked on 2026-12-06: ideas kept for later.
> Nothing here is built, and none of the answers below are decided.

## Goal

- A reviewer can close any of the four ratings (Condition, Quietness, Location, Landlord) in the review modal.
- A closed rating is saved as "no rating", never as 0 or 100.
- A closed rating can be opened again before posting.

## Questions to settle before building (recommended answer first)

**1. What does closing look like?**

- **A (recommended): a small × at the end of each rating.** The closed rating stays in its place, greyed, and the × turns into a +.
- B: an on/off switch in front of each rating. Four switches are on screen for everyone, also for people who rate all four.
- C: leave it as it is. All four ratings are always sent.

```
A                                          B
                           100                                       100
Condition   ━━━━━━━━━━━━━━━━━●   ×         (on ) Condition  ━━━━━━━━━━━━●
Quietness   Not rated            +         (off) Quietness  ────────────
                        65                                         65
Location    ━━━━━━━━━━●──────    ×         (on ) Location   ━━━━━━━●────
                           100                                       100
Landlord    ━━━━━━━━━━━━━━━━━●   ×         (on ) Landlord   ━━━━━━━━━━━━●
```

- The words "Not rated" are a proposal. Leaving that space empty is the other choice.

**2. May a review be posted with nothing in it (all four closed and no words)?**

- **No (recommended).** "Post review" shows one line, wording to be agreed, such as "Rate something or write a few words."
- Yes: do nothing. The place then counts one more review that has no score and no words.
- Today a review with ratings and no words can already be posted ([CreateReviewModal.vue:204](apartment-review-vue/src/components/CreateReviewModal.vue#L204) has no check). That stays.

**3. A rating that is opened again: which score does it show?**

- **100, the start score (recommended, no extra code).**
- The score it had before it was closed (a few more lines to remember it).

## Progress

![](https://img.shields.io/badge/PROGRESS-0%2F2_TASKS_DONE-d73a49?style=for-the-badge) ![](https://img.shields.io/badge/STEPS-0%2F13-d73a49?style=for-the-badge) ![](https://img.shields.io/badge/QUESTIONS-0%2F3_ANSWERED-8b949e?style=for-the-badge)

```
TASKS   ⬜⬜   0 / 2
STEPS   ⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜   0 / 13
```

| # | Task | Status | Steps |
|---|---|---|---|
| 1 | Close and open a rating in the review modal | ![](https://img.shields.io/badge/BLOCKED-8b949e?style=flat-square) | ⬜⬜⬜⬜⬜⬜⬜ 0/7 |
| 2 | A review with nothing in it, and a place with no ratings | ![](https://img.shields.io/badge/BLOCKED-8b949e?style=flat-square) | ⬜⬜⬜⬜⬜⬜ 0/6 |

**Milestones**

- None yet.

**🔒 Parked 2026-12-06. To pick it up: answer the 3 questions above.**

- Task 1 waits on questions 1 and 3.
- Task 2 waits on question 2.

## Architecture

- Only the review modal and the function that sends a review change.
- The server, the database, the cards and the read-reviews modal already handle a missing rating. No change there.
- In the modal a closed rating is `null`. It is sent as `null`.
- The four ratings are four copies of the same seven lines today. They become one rating drawn four times, so the × is written once.

**Tech stack:** Vue 3, PrimeVue 4.5.4 (Slider, InputNumber, Button), Vitest.

**Spec:** the three questions above and the Review focus table below.

## Why

**Before**

- Every review carries all four ratings.
- A reviewer who has nothing to say about the landlord still posts a landlord score: whatever the bar shows, 100 if untouched.

**After**

- The reviewer closes the ratings they have no view on.
- The place's score is worked out from the ratings people chose to give.

## What's true today (checked 2026-12-06)

| Area | Fact | Evidence |
|---|---|---|
| Server | A review may leave any rating out | [schemas.py:68](apartment-review-fastapi/schemas.py#L68) `Optional[int] = Field(default=None, ge=0, le=100)` |
| Database | Each rating column may be empty | [a52abc977036_create_tables.py:104](apartment-review-fastapi/migrations/versions/a52abc977036_create_tables.py#L104) `nullable=True` |
| Place score | Ratings nobody gave are skipped | [apartments.py:104](apartment-review-fastapi/controllers/apartments.py#L104), tested at [test_recent_apartments.py:205](apartment-review-fastapi/tests/test_recent_apartments.py#L205) |
| Place score | A place with no rating at all has no score | tested at [test_recent_apartments.py:220](apartment-review-fastapi/tests/test_recent_apartments.py#L220) |
| Card | Shows no score when the place has none | [ApartmentCard.vue:31](apartment-review-vue/src/components/ApartmentCard.vue#L31) |
| Read-reviews modal | Leaves out a rating the review does not have | [ReadReviewsModal.vue:20](apartment-review-vue/src/components/ReadReviewsModal.vue#L20) |
| Review modal | Always sends four numbers | [CreateReviewModal.vue:215](apartment-review-vue/src/components/CreateReviewModal.vue#L215), [review.ts:54](apartment-review-vue/src/stores/review.ts#L54) |
| Review modal | The four ratings are copy-pasted blocks | [CreateReviewModal.vue:48](apartment-review-vue/src/components/CreateReviewModal.vue#L48) |
| Tests | Leaving a rating out is tested for an edit, not for a new review | [test_review_endpoints.py:356](apartment-review-fastapi/tests/test_review_endpoints.py#L356) |

**Changed since:**

- 2026-12-06: scores start at 100 and the handle is round (pushed, `ec365f2`).
- 2026-12-06: the bar jumps in 5s and a typed score can be any number (built, not committed). This plan builds on top of it.

## Design

```
reviewer clicks × on Quietness
        │
        ▼
modal: quietness = null ──► the rating is drawn greyed, × becomes +
        │
        ▼ Post review
site sends  quietness_rating: null
        │
        ▼
server saves "no rating" ──► place score skips it ──► read-reviews modal leaves it out
```

**Terms, once**

- Closed rating: a rating the reviewer chose not to give.
- `null`: how the code writes "no value".

**Options considered**

| Option | For | Against |
|---|---|---|
| A: × at the end of each rating | Quiet; nothing new on screen until used; same icon as the modal's own × | Needs a + to bring a rating back |
| B: switch in front of each rating | One click on and off in the same spot | Four switches on screen for everyone |
| All four start closed, the reviewer opens what they rate | No rating is ever posted untouched | Not what was asked; more clicks for people who rate all four |
| Leave as is | No work | A reviewer cannot skip a rating |

**Recommendation**

- A, with a closed rating opening again at 100, and an empty review refused.

**Decisions you can still flip**

1. Closing a rating counts as "started writing".
   - The home button then says "Keep writing your review" ([HomeView.vue:7](apartment-review-vue/src/views/HomeView.vue#L7)).
   - Flip: closing alone does not count.
2. After a review is posted, the next one starts with all four ratings open at 100.
   - Flip: remember which ones the reviewer closed last time.

## Global constraints

- No change to the server's code or the database.
- No new library.
- A closed rating is never sent as a number.
- One word for it everywhere: "close", "closed".
- Nothing is committed until a yes.

## Review focus

| # | If this happens… | …then it must | Pinned by | Task |
|---|---|---|---|---|
| 1 | Reviewer closes Quietness and posts | The review is saved with no quietness rating; the other three as set | Test: "a closed rating is left out of the review that is posted" | 1 |
| 2 | Reviewer closes a rating, then opens it again | The bar is back at 100 and is sent as a number | Test: "a rating opened again is posted" | 1 |
| 3 | Reviewer closes a rating and closes the modal | The home button says "Keep writing your review" | Test: "offers to keep writing after the modal is closed with a rating closed" | 1 |
| 4 | A review is posted, the modal is opened again | All four ratings are open at 100 | Test: "starts with all four ratings open for the next review" | 1 |
| 5 | All four closed, no words, "Post review" | Nothing is sent; one line says why (if question 2 = No) | Test: "a review with nothing in it is not posted" | 2 |
| 6 | A new review arrives with ratings left out | The server saves it | Test: `test_a_review_can_leave_ratings_out` | 2 |
| 7 | A review with no ratings is read in the read-reviews modal | The words are shown; no empty gap where the ratings would be | Looked at on the local site | 2 |

## How to run this plan

- 🔒 Task 1: blocked until questions 1 and 3 are answered.
- 🔒 Task 2: blocked until question 2 is answered.
- Task 1 first: it is the part asked for, and it works on its own.
- Frontend commands run from `apartment-review-vue/` on Node 22 (`nvm use`).
- Backend commands run from `apartment-review-fastapi/`.

## 🔒 Task 1: Close and open a rating in the review modal

![](https://img.shields.io/badge/TASK_1-BLOCKED-8b949e?style=for-the-badge) ⬜⬜⬜⬜⬜⬜⬜ **0/7** · blocked until questions 1 and 3 are answered

> [!WARNING]
> The look of the × and the closed rating is question 1. Do not build before it is answered.

**Files**

- Modify: `apartment-review-vue/src/components/CreateReviewModal.vue`
- Modify: `apartment-review-vue/src/stores/review.ts`
- Modify: `apartment-review-vue/src/components/__tests__/CreateReviewModal.spec.ts`
- Modify: `apartment-review-vue/src/views/__tests__/HomeView.spec.ts`

**Interfaces**

- `NewReview`: each of the four ratings becomes `number | null` ([review.ts:13](apartment-review-vue/src/stores/review.ts#L13)).
- `postReview` sends `null` for a closed rating ([review.ts:54](apartment-review-vue/src/stores/review.ts#L54)).

- [ ] 🔲 **Step 1: Write the four tests of Review focus rows 1 to 4**
  - Three in `CreateReviewModal.spec.ts`, row 3 in `HomeView.spec.ts`.

- [ ] 🔲 **Step 2: See them fail**
  - Run: `cd apartment-review-vue && nvm use && npm test`
  - Expected: 4 failed, 104 passed.

- [ ] 🔲 **Step 3: Let a rating be `null`**
  - In `NewReview` and in the modal's own state.

- [ ] 🔲 **Step 4: Draw the four ratings from one list, with the × and the +**
  - One rating written once, drawn four times.
  - × sets the rating to `null`; + sets it back to 100.
  - Both are icon buttons with a spoken name ("Close Condition rating", "Rate Condition").

- [ ] 🔲 **Step 5: See everything pass**
  - Run: `cd apartment-review-vue && npm test && npm run type-check`
  - Expected: 108 passed, type check clean.

- [ ] 🔲 **Step 6: Look at it on the local site**
  - At 1280 and 360 px wide: one rating closed, all four closed, Tab to the × and Enter.

- [ ] 🔲 **Step 7: Commit and push, only on a yes**
  - Message: `let a reviewer close the ratings they do not want to give`

## 🔒 Task 2: A review with nothing in it, and a place with no ratings

![](https://img.shields.io/badge/TASK_2-BLOCKED-8b949e?style=for-the-badge) ⬜⬜⬜⬜⬜⬜ **0/6** · blocked until question 2 is answered

**Files**

- Modify: `apartment-review-vue/src/components/CreateReviewModal.vue`
- Modify: `apartment-review-vue/src/components/__tests__/CreateReviewModal.spec.ts`
- Modify: `apartment-review-fastapi/tests/test_review_endpoints.py`

**Interfaces**

- None.

- [ ] 🔲 **Step 1: Write the test of Review focus row 5**
  - Skip steps 1 and 2 if question 2 = Yes.

- [ ] 🔲 **Step 2: Refuse a review with nothing in it**
  - One check in `submitReview`, next to the address check ([CreateReviewModal.vue:209](apartment-review-vue/src/components/CreateReviewModal.vue#L209)).

- [ ] 🔲 **Step 3: Write the server test of Review focus row 6**
  - Run: `cd apartment-review-fastapi && uv run pytest tests/test_review_endpoints.py`
  - Expected: passes with no change to the server's code. It only pins what the server already does.

- [ ] 🔲 **Step 4: Look at a review with no ratings in the read-reviews modal**
  - Change the layout only if there is an empty gap.

- [ ] 🔲 **Step 5: Run every check**
  - Run: `cd apartment-review-vue && npm test && npm run type-check && npm run build`
  - Run: `cd apartment-review-fastapi && uv run black --check . && uv run flake8 . && uv run pytest`
  - Expected: all green.

- [ ] 🔲 **Step 6: Commit and push, only on a yes**
  - Message: `refuse a review with no rating and no words`

## Found while planning, not in this plan

🔲 still open

- **A bar nobody touched posts 100.**
  - Who: any reviewer who neither moves nor closes a rating.
  - What happens: that rating is saved as 100 and lifts the place's score.
  - How likely: unknown; no real visitors' reviews to measure yet.
  - Smallest change if wanted: start all four closed (the third row of "Options considered").

---

✅ done · 🟡 in progress · 🔴 not started · 🔒 blocked · 🔵 ready · steps: ✅ done / 🔲 to do · bars: 🟩 done / ⬜ open
