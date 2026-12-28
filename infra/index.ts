import * as pulumi from "@pulumi/pulumi";
import * as digitalocean from "@pulumi/digitalocean";
import * as cloudflare from "@pulumi/cloudflare";
// Neon has no first-party npm package; it's generated locally from its Terraform
// provider. Run this once before `pulumi up` (see README):
//   pulumi package add terraform-provider kislerdm/neon
// That command adds "@pulumi/neon" to package.json and node_modules for you.
import * as neon from "@pulumi/neon";

const cfg = new pulumi.Config();

// --- repo / branch locations -------------------------------------------------
const githubOwner = cfg.get("githubOwner") ?? "tom-leon";
const githubRepo = cfg.get("githubRepo") ?? "apartment-review";
const branch = cfg.get("branch") ?? "main";

// --- sizing / region -----------------------------------------------------------
// apps-s-1vcpu-0.5gb = $5/mo (cheapest real DO App Platform tier, Aug 2026 pricing).
const doInstanceSize = cfg.get("doInstanceSize") ?? "apps-s-1vcpu-0.5gb";
// syd (Sydney): App Platform supports it for Docker apps, checked 2026-11-20.
const doRegion = cfg.get("doRegion") ?? "syd";

// --- secrets -------------------------------------------------------------------
// Set these with:
//   pulumi config set --secret digitalocean:token <token>
//   pulumi config set --secret cloudflare:apiToken <token>
//   pulumi config set --secret neonApiKey <key>
//   pulumi config set --secret sessionSecret "$(openssl rand -hex 32)"
const cloudflareAccountId = cfg.require("cloudflareAccountId");
const neonApiKey = cfg.requireSecret("neonApiKey");
const neonOrgId = cfg.require("neonOrgId");
// Signs the sign-in cookie. Changing it signs everyone out.
const sessionSecret = cfg.requireSecret("sessionSecret");

// Client ID of the Google OAuth web client behind the "Sign in with Google" button.
// Not a secret: every visitor's browser receives it.
const googleClientId =
  cfg.get("googleClientId") ??
  "738679012222-d54g89koljqjr86imr0b72di7d3m0jha.apps.googleusercontent.com";

// Google Maps Platform key for the street photos on the cards. Unset = no photos.
//   pulumi config set --secret googleMapsApiKey <key>
const googleMapsApiKey = cfg.getSecret("googleMapsApiKey");

// =================================================================================
// 1. Neon — managed Postgres
// =================================================================================

const neonProvider = new neon.Provider("neon-provider", {
  apiKey: neonApiKey,
});

const neonProject = new neon.Project(
  "apartment-review-db",
  {
    name: "apartment-review",
    pgVersion: 16,
    regionId: "aws-ap-southeast-2", // Sydney — pairs with the DO app region above
    orgId: neonOrgId,
    historyRetentionSeconds: 21600, // 6 h, the free-plan maximum; the provider default (24 h) is rejected
  },
  { provider: neonProvider },
);

const neonDatabase = new neon.Database(
  "apartment-review-app-db",
  {
    projectId: neonProject.id,
    branchId: neonProject.defaultBranchId,
    name: "apartment_review",
    ownerName: "neondb_owner",
  },
  { provider: neonProvider },
);

// Full connection string, kept secret end-to-end.
const databaseUrl = pulumi.secret(neonProject.connectionUri);

// Cloudflare Pages serves production at https://<project name>.pages.dev. Deriving the
// origin from the name (instead of reading it off the Pages resource) avoids a cycle:
// the Pages build needs the backend's URL, and the backend needs the Pages origin.
const pagesProjectName = "apartment-review";
const frontendOrigin = `https://${pagesProjectName}.pages.dev`;
const siteDomain = "nobsrent.com.au";

// =================================================================================
// 2. DigitalOcean App Platform — FastAPI backend, built from the repo's Dockerfile
// =================================================================================

const backendApp = new digitalocean.App("apartment-review-backend", {
  spec: {
    name: "apartment-review-backend",
    region: doRegion,
    // The "api" record itself is set by hand in Cloudflare's DNS.
    domainNames: [{ name: `api.${siteDomain}`, type: "PRIMARY" }],
    services: [
      {
        name: "api",
        github: {
          repo: `${githubOwner}/${githubRepo}`,
          branch,
          deployOnPush: false,
        },
        sourceDir: "apartment-review-fastapi",
        dockerfilePath: "apartment-review-fastapi/Dockerfile",
        httpPort: 8000,
        instanceCount: 1,
        instanceSizeSlug: doInstanceSize,
        envs: [
          {
            key: "DATABASE_URL",
            value: databaseUrl,
            type: "SECRET",
          },
          {
            key: "CORS_ORIGINS",
            value: `${frontendOrigin},https://${siteDomain}`,
          },
          {
            key: "GOOGLE_CLIENT_ID",
            value: googleClientId,
          },
          {
            key: "SESSION_SECRET",
            value: sessionSecret,
            type: "SECRET",
          },
          {
            key: "SESSION_HTTPS_ONLY",
            value: "true",
          },
          ...(googleMapsApiKey
            ? [
                {
                  key: "GOOGLE_MAPS_API_KEY",
                  value: googleMapsApiKey,
                  type: "SECRET",
                },
              ]
            : []),
        ],
        healthCheck: {
          httpPath: "/",
          initialDelaySeconds: 10,
          periodSeconds: 10,
        },
      },
    ],
  },
});

// =================================================================================
// 3. Cloudflare Pages — Vue frontend, built from the repo directly
// =================================================================================

const frontendProject = new cloudflare.PagesProject("apartment-review-frontend", {
  accountId: cloudflareAccountId,
  name: pagesProjectName,
  productionBranch: branch,
  buildConfig: {
    buildCommand: "npm run build",
    destinationDir: "dist",
    rootDir: "apartment-review-vue",
    // Cloudflare's visitor counter, switched on in its dashboard. Without these two lines, pulumi would switch it off.
    webAnalyticsTag: "9d14c4606d6f4692b89d848f0308230b",
    webAnalyticsToken: "f6a04d018a5e45ef9361316623fb1dc6",
  },
  source: {
    type: "github",
    config: {
      owner: githubOwner,
      repoName: githubRepo,
      productionBranch: branch,
      deploymentsEnabled: true,
    },
  },
  deploymentConfigs: {
    production: {
      environmentVariables: {
        // The browser calls the backend directly. Both addresses end in the same domain,
        // so the sign-in cookie is sent. BACKEND_URL is for the functions/ files.
        VITE_API_URL: `https://api.${siteDomain}`,
        BACKEND_URL: backendApp.liveUrl,
        VITE_GOOGLE_CLIENT_ID: googleClientId,
      },
    },
  },
});

// =================================================================================
// Outputs
// =================================================================================

export const backendUrl = backendApp.liveUrl;
export const backendAppId = backendApp.id;
export const frontendUrl = frontendProject.domains;
export const databaseConnectionString = databaseUrl;
