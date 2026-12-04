# Infra — Pulumi (TypeScript)

## Secrets

Decision: use Pulumi secrets, not a separate secret manager (Vault, GCP Secret Manager, 1Password
CLI, etc.) — those add real value at team/multi-service scale (rotation, audit logs, access
control), which doesn't apply to a one-person project with one secret. `neonProject.connectionUri`
is wrapped in `pulumi.secret()` and passed to the DigitalOcean app as `type: "SECRET"`
([index.ts](index.ts)), so the DB URL is encrypted in Pulumi state and injected straight into the
DO app — nobody hand-types it into the DO dashboard.

Lives at the repo root and provisions both apps:

- **Neon** — managed Postgres (`apartment-review` project + `apartment_review` database)
- **DigitalOcean App Platform** — the FastAPI backend, built straight from `apartment-review-fastapi`'s `Dockerfile`
- **Cloudflare Pages** — the Vue frontend, built from `apartment-review-vue`

All three providers are first-party/official in Pulumi's registry, so this is one `pulumi up`
with no Terraform-bridge hacks — except Neon, which ships as a dynamically-generated provider
(see step 2 below).

## One-time manual setup (can't be done from Pulumi)

1. **DigitalOcean ↔ GitHub.** DO's App Platform needs its GitHub App authorized on your account
   before it will let Pulumi deploy from a repo. In the DO control panel: Apps → Create App →
   GitHub → authorize, and grant it access to `apartment-review`. You can cancel out of
   the wizard once it's authorized — Pulumi will do the actual app creation.
2. **Cloudflare ↔ GitHub.** Same idea: Pages → Create a project → Connect to Git, authorize once,
   then cancel — Pulumi will create the actual project.
3. Get a **DigitalOcean API token** (API → Generate New Token, full read/write).
4. Get a **Cloudflare API token** (My Profile → API Tokens → Create Token, needs `Cloudflare
   Pages:Edit` and `Account Settings:Read`) and your **Cloudflare account ID** (right sidebar of
   any zone's Overview page, or Account Home URL).
5. Get a **Neon API key** (Neon console → Account settings → API keys) and your **Neon org ID**
   (Neon console → Settings, or `npx neonctl orgs list` after `npx neonctl auth`).

## Install

```bash
cd infra
npm install
# Neon has no plain npm package — this generates a local SDK from its Terraform provider
# and adds "@pulumi/neon" to package.json/node_modules for you:
pulumi package add terraform-provider kislerdm/neon
```

## Configure

```bash
# The stack's record lives on this laptop, not in Pulumi's online service.
# Without this, Pulumi finds no stack and offers to create a new one: cancel that.
pulumi login --local
pulumi stack select dev   # first time ever: pulumi stack init dev

pulumi config set cloudflareAccountId <your-cloudflare-account-id>
pulumi config set neonOrgId <your-neon-org-id>

pulumi config set --secret digitalocean:token <your-do-token>
pulumi config set --secret cloudflare:apiToken <your-cloudflare-token>
pulumi config set --secret neonApiKey <your-neon-api-key>
pulumi config set --secret sessionSecret "$(openssl rand -hex 32)"   # signs the sign-in cookie
```

Defaults for everything else (repo names, branch, region, instance size) live in
`Pulumi.dev.yaml` — override any of them with `pulumi config set <key> <value>` if needed.

## Deploy

```bash
pulumi preview   # see what it would create, no changes made
pulumi up        # actually create Neon project + DO app + Cloudflare Pages project
```

```bash
pulumi stack output backendUrl                              # DO app's live URL
pulumi stack output frontendUrl                              # Cloudflare Pages domain(s)
pulumi stack output databaseConnectionString --show-secrets  # Neon connection string
```

## How the two apps find each other

- **`VITE_API_URL`** is `/api` on Cloudflare Pages, so the browser only ever calls the
  frontend's own address. `apartment-review-vue/functions/api/[[path]].js` passes each call on
  to **`BACKEND_URL`** (the DigitalOcean app's live URL). One site, so the sign-in cookie is sent.
- **`GOOGLE_CLIENT_ID`**, **`SESSION_SECRET`** and **`SESSION_HTTPS_ONLY`** on the DigitalOcean
  app, and **`VITE_GOOGLE_CLIENT_ID`** on Pages, turn on Google sign-in. Set the secret once:
  `pulumi config set --secret sessionSecret "$(openssl rand -hex 32)"`.
- **`GOOGLE_MAPS_API_KEY`** on the DigitalOcean app turns on the street photos on the cards.
  Optional: `pulumi config set --secret googleMapsApiKey <key>`. Not set = no photos.
- **`CORS_ORIGINS`** is set on the DigitalOcean app to `https://apartment-review.pages.dev`,
  derived from the Pages project name rather than read off the Pages resource (which would be
  a cycle: the Pages build needs the backend URL, the backend needs the Pages origin). Preview
  deployments (`<hash>.apartment-review.pages.dev`) are not allowed; add them if you need them.

## Cost at this sizing

- DigitalOcean App Platform (`apps-s-1vcpu-0.5gb`): **$5/mo**
- Cloudflare Pages: **$0** (free tier, no commercial-use restriction)
- Neon (`aws-ap-southeast-2`, free tier): **$0** until you outgrow 0.5 GB storage / 100 CU-hours

**~$5/mo total** to start, growing only as Neon usage crosses the free tier.

## Tearing down

```bash
pulumi destroy
```

Deletes the DO app, the Cloudflare Pages project, and the Neon project (including the database —
back it up first if there's real data in it).
