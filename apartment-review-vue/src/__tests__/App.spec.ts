import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { flushPromises, mount } from "@vue/test-utils";
import { createPinia } from "pinia";
import { createMemoryHistory, createRouter } from "vue-router";
import PrimeVue from "primevue/config";
import App from "../App.vue";
import SiteFooter from "@/components/SiteFooter.vue";

const tom = { uid: "u1", name: "Tom Leon", email: "tom@example.com" };

/** Stand in for the API: /auth/me and the switched-on features answer as given, everything else is an empty list. */
function apiAnswers(me: { status: number; body: unknown }, features: string[] = []) {
  const requests: { url: string; method: string }[] = [];
  vi.stubGlobal("fetch", async (url: string, init?: RequestInit) => {
    requests.push({ url, method: init?.method ?? "GET" });
    if (init?.method === "DELETE") return new Response(null, { status: 204 });
    if (url.endsWith("/auth/me")) return new Response(JSON.stringify(me.body), me);
    if (url.endsWith("/auth/logout")) return new Response(null, { status: 204 });
    if (url.endsWith("/features")) return new Response(JSON.stringify(features));
    return new Response("[]", { status: 200 });
  });
  return requests;
}

async function mountApp(address = "/") {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: "/", component: { template: "<div />" } },
      { path: "/my-reviews", component: { template: "<div />" } },
    ],
  });
  await router.push(address);
  // jsdom cannot paint, so the sky is left out here; NightSky.spec.ts covers it.
  // The footer's links lead to pages this small site does not have; SiteFooter.spec.ts covers them.
  const app = mount(App, {
    global: {
      plugins: [createPinia(), PrimeVue, router],
      stubs: { NightSky: true, SiteFooter: true, teleport: true },
    },
  });
  await flushPromises();
  return app;
}

type MountedApp = Awaited<ReturnType<typeof mountApp>>;

function button(app: MountedApp, label: string) {
  return app.findAll("button").find((button) => button.text() === label)!;
}

/** Open the menu under the greeting and click one of its choices. */
async function choose(app: MountedApp, choice: string) {
  await button(app, "G’day Tom").trigger("click");
  const item = app.findAll(".p-menu-item-link").find((link) => link.text() === choice)!;
  await item.trigger("click");
  await flushPromises();
}

describe("App header", () => {
  let googleIsSetUp = false;
  let quickSignInOffers = 0;

  beforeEach(() => {
    googleIsSetUp = false;
    quickSignInOffers = 0;
    vi.stubEnv("VITE_API_URL", "https://api.example.com");
    vi.stubGlobal("google", {
      accounts: {
        id: {
          initialize: () => (googleIsSetUp = true),
          renderButton: () => {},
          // Google shows its card only after it has been set up, which the button does.
          prompt: () => googleIsSetUp && quickSignInOffers++,
        },
      },
    });
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.unstubAllEnvs();
  });

  it("on any other page, the site name in the top corner takes you back to the home page", async () => {
    apiAnswers({ status: 200, body: tom });
    const app = await mountApp("/my-reviews");

    const home = app.find("header .home");
    expect(home.text()).toBe("NoBSRent");
    await home.trigger("click");
    await flushPromises();

    expect(app.vm.$route.path).toBe("/");
  });

  it("the home page shows no link to itself", async () => {
    apiAnswers({ status: 200, body: tom });

    const app = await mountApp();

    expect(app.find("header .home").exists()).toBe(false);
  });

  it("greets the signed-in user by first name", async () => {
    const requests = apiAnswers({ status: 200, body: tom }, ["sign_in_to_post"]);

    const app = await mountApp();

    expect(requests).toContainEqual({ url: "https://api.example.com/auth/me", method: "GET" });
    expect(app.find("header").text()).toContain("G’day Tom");
    expect(app.find(".google-button").exists()).toBe(false);
    expect(quickSignInOffers).toBe(0);
  });

  it("shows the Google button when nobody is signed in and posting takes a sign-in", async () => {
    apiAnswers({ status: 401, body: { detail: "Sign in first" } }, ["sign_in_to_post"]);

    const app = await mountApp();

    expect(app.find(".google-button").exists()).toBe(true);
    expect(app.find("header").text()).not.toContain("G’day ");
  });

  it("shows no Google button while anyone can post", async () => {
    apiAnswers({ status: 401, body: { detail: "Sign in first" } });

    const app = await mountApp();

    expect(app.find(".google-button").exists()).toBe(false);
  });

  it("offers Google's quick sign-in card when nobody is signed in and posting takes a sign-in", async () => {
    apiAnswers({ status: 401, body: { detail: "Sign in first" } }, ["sign_in_to_post"]);

    await mountApp();

    expect(quickSignInOffers).toBe(1);
  });

  it("does not offer Google's quick sign-in card while anyone can post", async () => {
    apiAnswers({ status: 401, body: { detail: "Sign in first" } });

    await mountApp();

    expect(quickSignInOffers).toBe(0);
  });

  it("signing out tells the server and brings the Google button back", async () => {
    const requests = apiAnswers({ status: 200, body: tom }, ["sign_in_to_post"]);
    const app = await mountApp();

    await choose(app, "Sign out");

    expect(requests).toContainEqual({
      url: "https://api.example.com/auth/logout",
      method: "POST",
    });
    expect(app.find(".google-button").exists()).toBe(true);
  });

  it("clicking the greeting opens a menu of what the user can do", async () => {
    apiAnswers({ status: 200, body: tom });
    const app = await mountApp();

    await button(app, "G’day Tom").trigger("click");

    expect(app.findAll(".p-menu-item-link").map((link) => link.text())).toEqual([
      "My reviews",
      "Delete my account",
      "Sign out",
    ]);
  });

  it("choosing My reviews opens the My reviews page", async () => {
    apiAnswers({ status: 200, body: tom });
    const app = await mountApp();

    await choose(app, "My reviews");

    expect(app.vm.$route.path).toBe("/my-reviews");
  });

  it("choosing Delete my account asks first and deletes nothing yet", async () => {
    const requests = apiAnswers({ status: 200, body: tom });
    const app = await mountApp();

    await choose(app, "Delete my account");

    expect(app.text()).toContain("Delete your account and all your reviews?");
    expect(requests.map((request) => request.method)).not.toContain("DELETE");
  });

  it("saying yes deletes the account and brings the Google button back", async () => {
    const requests = apiAnswers({ status: 200, body: tom }, ["sign_in_to_post"]);
    const app = await mountApp();
    await choose(app, "Delete my account");

    await button(app, "Delete").trigger("click");
    await flushPromises();

    expect(requests).toContainEqual({
      url: "https://api.example.com/auth/me",
      method: "DELETE",
    });
    expect(app.find(".google-button").exists()).toBe(true);
    expect(app.vm.$route.path).toBe("/");
  });

  it("saying no keeps the account", async () => {
    const requests = apiAnswers({ status: 200, body: tom });
    const app = await mountApp();
    await choose(app, "Delete my account");

    await button(app, "Cancel").trigger("click");
    await flushPromises();

    expect(requests.map((request) => request.method)).not.toContain("DELETE");
    expect(app.find("header").text()).toContain("G’day Tom");
  });

  it("shows the footer under the page", async () => {
    apiAnswers({ status: 401, body: { detail: "Sign in first" } });

    const app = await mountApp();

    expect(app.findComponent(SiteFooter).exists()).toBe(true);
  });
});
