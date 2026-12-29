# apartment-review-vue

## Production stack

| Layer | Service | Plan |
|---|---|---|
| Frontend (this folder) | Cloudflare Pages | Free tier |
| API | DigitalOcean App Platform | `apps-s-1vcpu-0.5gb` — $5/mo |
| Database | Neon (managed Postgres) | Free tier — `aws-ap-southeast-1` |

Cloudflare Pages builds this folder directly (root directory `apartment-review-vue`, `npm run build`,
serving `dist/`). The API (`apartment-review-fastapi/`) is deployed to DigitalOcean from its `Dockerfile`
by GitHub Actions after its tests pass.

All three production services are defined as code in **`../infra/`** — a Pulumi (TypeScript)
program at the repo root that provisions the frontend, the backend and the database. See `infra/README.md` for the one-time GitHub authorizations, API tokens/secrets to
configure, and `pulumi up` / `pulumi destroy`.

**API base URL:** `src/stores/apartment.ts` builds every request from `VITE_API_URL`
(`.env.development` for `npm run dev`, Docker Compose and the Pulumi program set it for their
environments). The home page's "Recently reviewed" cards call `GET /apartments/recent`, which
the backend has. Still missing before real users: the store's older functions call
`GET`/`POST /api/apartments`, and the backend has no such routes yet.

**Google sign-in:** `VITE_GOOGLE_CLIENT_ID` is the client ID of the Google OAuth web client (not a
secret; `.env.development` holds the local one). `src/stores/auth.ts` calls the API's `/auth/me`,
`/auth/google` and `/auth/logout` with the login cookie; the header shows Google's button or
"Hi <first name>" + Sign out. Posting takes a sign-in only while `sign_in_to_post` is switched on
in the admin page: the API then answers 401 and the review modal asks for one. While it is off the
header shows no Google button; `/my-reviews` still has one, which is also how an admin signs in. The client's
authorised JavaScript origins must include the address the app is opened from
(`http://localhost:5173` locally; add the production address when it exists).

## Local stack (Docker Compose)

`docker-compose.yml` in this folder runs all three local services — Postgres, the FastAPI
backend (built from `../apartment-review-fastapi`), and this frontend. See `DOCKER_GUIDE.md` for
the actual port mapping (frontend on 5273, backend on 8100, Postgres on 5532 — not the container
-internal ports the guide used to say).

## Recommended IDE Setup

[VS Code](https://code.visualstudio.com/) + [Vue (Official)](https://marketplace.visualstudio.com/items?itemName=Vue.volar) (and disable Vetur).

## Recommended Browser Setup

- Chromium-based browsers (Chrome, Edge, Brave, etc.):
  - [Vue.js devtools](https://chromewebstore.google.com/detail/vuejs-devtools/nhdogjmejiglipccpnnnanhbledajbpd)
  - [Turn on Custom Object Formatter in Chrome DevTools](http://bit.ly/object-formatters)
- Firefox:
  - [Vue.js devtools](https://addons.mozilla.org/en-US/firefox/addon/vue-js-devtools/)
  - [Turn on Custom Object Formatter in Firefox DevTools](https://fxdx.dev/firefox-devtools-custom-object-formatters/)

## Type Support for `.vue` Imports in TS

TypeScript cannot handle type information for `.vue` imports by default, so we replace the `tsc` CLI with `vue-tsc` for type checking. In editors, we need [Volar](https://marketplace.visualstudio.com/items?itemName=Vue.volar) to make the TypeScript language service aware of `.vue` types.

## Customize configuration

See [Vite Configuration Reference](https://vite.dev/config/).

## Project Setup

```sh
npm install
```

### Compile and Hot-Reload for Development

```sh
npm run dev
```

### Type-Check, Compile and Minify for Production

```sh
npm run build
```
