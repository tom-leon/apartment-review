# Apartment Review

Rate the landlord, location, condition and quietness of a place you've rented, so the next tenant knows what it's really like.

**Live: [apartment-review.pages.dev](https://apartment-review.pages.dev)**

A solo project, built and run end to end: a Vue 3 + TypeScript frontend, a FastAPI + Postgres backend, about 250 automated tests, a pipeline that tests and deploys every push, and hosting defined as code.

![Home page: a night sky, the headline "Tell the next tenant what it's really like", a "Review an apartment" button, a search bar and three recently reviewed apartments with street photos and scores](docs/screenshot-home.png)

| Reading an apartment's reviews | Writing a review |
|---|---|
| ![The modal for one apartment: four rating bars beside the review text](docs/screenshot-read-reviews.png) | ![The "Review an apartment" modal: address, optional unit number, four rating bars and a text box](docs/screenshot-write-review.png) |

## What works today

Everything below is on the live site.

- **Browse.** The home page lists recently reviewed apartments: a street photo, a score out of 100 and the newest review.
- **Search** by street, suburb or postcode. "rd" finds "Road", and "5/12 Smith St" finds number 12.
- **Read.** Click an apartment to see each review in full with its four ratings.
- **A page per rental.** Every reviewed rental has its own address, such as `/rental/12-smith-street-fitzroy-victoria-3065`, with all its reviews. The address on a card links to it.
- **Post.** Sign in with Google, look up the address, set four ratings from 0 to 100 and write. One review per person per apartment.
- **Change your mind.** "My reviews" lists what you wrote and lets you edit or delete each one. "Delete my account" removes the account and every review with it.
- **Site pages.** About, Terms, Privacy, Contact and "Report a review".
- **Admin page** for the site owner: hide, edit or delete a review, make a user an admin, flip a feature switch. All of it happens in the list itself, with no edit screens.

## Protecting the person who writes

A tenant who fears being identified by their landlord won't write an honest review.
So these rules are enforced by the server, and each one has a test.

| Rule | Where it lives |
|---|---|
| A review never says who wrote it | `ReviewResponse` in [schemas.py](apartment-review-fastapi/schemas.py) lists every field a visitor gets; the writer is not one of them |
| The unit number is saved but never sent to a visitor | `unit_number` in [models/review.py](apartment-review-fastapi/models/review.py) |
| The post date stays hidden unless the writer ticks "Share the date I posted this review". Even then a visitor gets the day, never the time | `posted_on` in [models/review.py](apartment-review-fastapi/models/review.py) |
| No passwords are stored. Google confirms who you are; the server checks Google's token and keeps a signed session cookie that scripts on the page cannot read | [controllers/auth.py](apartment-review-fastapi/controllers/auth.py), [main.py](apartment-review-fastapi/main.py) |

The tests are in [test_review_endpoints.py](apartment-review-fastapi/tests/test_review_endpoints.py) and [test_auth.py](apartment-review-fastapi/tests/test_auth.py), with names like `test_the_unit_number_is_never_sent_back`.

## How it runs

```
Browser
  │
  ▼
Cloudflare Pages                      serves the built Vue app
  │  /api/*                           a small function forwards these calls
  ▼
DigitalOcean App Platform, Sydney     FastAPI in a Docker container
  │
  ▼
Neon, Sydney                          managed Postgres
```

The browser also talks to OpenStreetMap (address look-up) and Google (sign-in button, Street View photos).

## Engineering choices

| Choice | Why | Code |
|---|---|---|
| **One site for the browser** | The frontend and the backend are on different hosts. A Cloudflare Pages function forwards `/api/*` to the backend, so the sign-in cookie stays a same-site cookie instead of a cross-site one that browsers block. | [`functions/api/[[path]].js`](apartment-review-vue/functions/api/%5B%5Bpath%5D%5D.js) |
| **Migrations ship with the code** | The container runs `alembic upgrade head` before it serves, so a failed migration stops the new version from starting. A test builds a database from the migrations alone and fails CI when a model changed without one. | [Dockerfile](apartment-review-fastapi/Dockerfile), [test_migrations.py](apartment-review-fastapi/tests/test_migrations.py) |
| **Failures are values** | An expected failure is returned, not thrown: logic functions return `Success` or `Failure` (the `returns` library). Each route turns the result into an HTTP answer with a `match`, and one table maps every failure to its status code. | [controllers/reviews.py](apartment-review-fastapi/controllers/reviews.py), [routers/reviews.py](apartment-review-fastapi/routers/reviews.py) |
| **Hosting is code** | One Pulumi program creates the database, the backend app and the frontend project. It hands the database address from Neon to DigitalOcean as a secret, so nobody types it into a dashboard. | [infra/index.ts](infra/index.ts) |
| **Tested and deployed by CI** | A push or pull request that touches the backend runs its formatter check, lint, tests and Docker build; one that touches the frontend runs its tests, type check and build. The backend deploys only after its tests pass. Cloudflare Pages builds and publishes the frontend from `main`. Dependabot opens update pull requests weekly. | [backend.yml](.github/workflows/backend.yml), [frontend.yml](.github/workflows/frontend.yml), [dependabot.yml](.github/dependabot.yml) |
| **Feature switches** | A feature goes live without a deploy: a `feature_flag` table, read by `GET /features` and flipped with one click in the admin page. | [routers/features.py](apartment-review-fastapi/routers/features.py), [admin.py](apartment-review-fastapi/admin.py) |
| **Settings fail safe** | With no session secret set, the server makes a random one at each start: sign-ins stop surviving a restart, but a cookie can never be forged with a known default. Neon puts an idle database to sleep, so every pooled connection is checked before use. | [config.py](apartment-review-fastapi/config.py), [database.py](apartment-review-fastapi/database.py) |
| **Tests named for people** | Every test name says what a person sees: `test_a_posted_review_does_not_say_who_wrote_it`, "saying no keeps the account". A failing test reads as a broken promise, not as a status code. | [backend tests](apartment-review-fastapi/tests), [App.spec.ts](apartment-review-vue/src/__tests__/App.spec.ts) |
| **A cheap animated background** | The still stars are painted once on their own canvas; only the falling stars are repainted, and nothing falls for a visitor whose device asks for less motion. Sharpness is capped at 2x, so a phone with a 3x screen paints under half the pixels it otherwise would. | [NightSky.vue](apartment-review-vue/src/components/NightSky.vue) |

## Stack

| | |
|---|---|
| Frontend | Vue 3, TypeScript, Vite, PrimeVue 4, Pinia, vue-router, Vitest |
| Backend | Python 3.10, FastAPI, SQLModel, Alembic, Postgres (psycopg 3), SQLAdmin, pytest, black, flake8, uv |
| Hosting | Cloudflare Pages, DigitalOcean App Platform, Neon Postgres, all created by Pulumi (TypeScript) |
| Pipeline | GitHub Actions, Docker, Dependabot |

## Tests

161 backend tests and 138 frontend tests. No database server is needed: a backend test that needs a database gets a fresh in-memory one.

```bash
cd apartment-review-fastapi && uv run pytest
cd apartment-review-vue && npm test
```

## Run it locally

Needs Docker, or Node 22 and Python 3.10 with [uv](https://docs.astral.sh/uv/).

```bash
# everything: Postgres, API on :8100, frontend on :5273
cd apartment-review-vue && docker compose up

# sample reviewers, apartments and reviews for that database
cd apartment-review-fastapi && \
  DATABASE_URL=postgresql://tom:123@localhost:5532/apartment_review uv run python seed.py

# frontend only
cd apartment-review-vue && npm ci && npm run dev

# backend only (reads DATABASE_URL, defaults to a local Postgres)
cd apartment-review-fastapi && uv sync && uv run uvicorn main:app --reload
```

Street photos need a Google Maps key in `GOOGLE_MAPS_API_KEY`. Without one the cards show a stand-in picture.

## Not built yet

- **AI answers.** The AI switch in the search bar changes how the bar looks; asking a question answers "AI answers are coming soon."
- **Checking reviews before they go public.** A review is public the moment it is posted. Screening for spam, abuse, defamation and leaked personal details is planned, and the `status` column it needs is already there.
- **A page and a link of its own for each apartment.** Reviews open in a modal on the home page today.
- **A custom domain.**

The order and the reasoning are in [roadmap.md](roadmap.md). Its "Where things stand" table dates from 8 November, before the site went live.

## Repo layout

```
apartment-review-vue/        Vue app, the /api forwarder (functions/), the local stack file
apartment-review-fastapi/    FastAPI app: routers/, controllers/, models/, migrations/, tests/
infra/                       Pulumi program for the three hosted services
.github/                     CI workflows and Dependabot settings
```

## More docs

- [VISION.md](VISION.md): the product thinking (anonymity, defamation, right of reply)
- [ci-cd-plan.md](ci-cd-plan.md): how the pipeline was built, step by step
- [COMMANDS.md](COMMANDS.md): every CLI command used here
- [infra/README.md](infra/README.md): setting up the hosting from scratch
