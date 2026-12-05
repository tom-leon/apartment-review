import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { flushPromises, mount, type VueWrapper } from "@vue/test-utils";
import { createPinia } from "pinia";
import PrimeVue from "primevue/config";
import HomeView from "../HomeView.vue";
import SearchBar from "@/components/SearchBar.vue";
import type { RecentApartment } from "@/stores/apartment";

// The test browser has no ResizeObserver, which the review box uses to follow its own height.
globalThis.ResizeObserver ??= class {
  observe() {}
} as unknown as typeof ResizeObserver;

function reviewed(uid: string, street: string): RecentApartment {
  return {
    uid,
    house_number: "12",
    street,
    city: "Melbourne",
    state: "Victoria",
    postcode: "3065",
    display_name: `12, ${street}, Fitzroy, Melbourne, Victoria, 3065, Australia`,
    review_count: 2,
    average_score: 72,
    latest_review_text: "Great light, but repairs took six weeks.",
    photo_url: null,
  };
}

/** Stand in for the API: Brunswick Street was recently reviewed; a search gets this answer. */
function searchAnswers(status: number, body: unknown) {
  const requested: string[] = [];
  vi.stubGlobal("fetch", async (url: string) => {
    requested.push(url);
    return url.includes("/apartments/search")
      ? new Response(JSON.stringify(body), { status })
      : new Response(JSON.stringify([reviewed("a1", "Brunswick Street")]), { status: 200 });
  });
  return requested;
}

async function mountHome() {
  const home = mount(HomeView, { global: { plugins: [createPinia(), PrimeVue] } });
  await flushPromises();
  return home;
}

async function send(home: VueWrapper, typed: string) {
  const bar = home.findComponent(SearchBar);
  await bar.find("input").setValue(typed);
  await bar.find("form").trigger("submit");
  await flushPromises();
}

const addresses = (home: VueWrapper) => home.findAll(".address").map((address) => address.text());

describe("searching from the home page", () => {
  // The test browser cannot scroll: this notes which part of the page was brought into view.
  let broughtIntoView: Element[] = [];

  beforeEach(() => {
    vi.stubEnv("VITE_API_URL", "https://api.example.com");
    broughtIntoView = [];
    Element.prototype.scrollIntoView = function () {
      broughtIntoView.push(this);
    };
    vi.stubGlobal("matchMedia", () => ({ matches: false }));
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.unstubAllEnvs();
  });

  it("shows the places a search finds in place of the recently reviewed ones", async () => {
    const requested = searchAnswers(200, [reviewed("a2", "Sample Street")]);
    const home = await mountHome();
    expect(addresses(home)).toEqual(["12 Brunswick Street"]);

    await send(home, "5/12 sample st");

    expect(requested[1]).toBe(
      "https://api.example.com/apartments/search?q=5%2F12%20sample%20st&limit=8",
    );
    expect(home.find("h2").text()).toBe("Results for “5/12 sample st”");
    expect(addresses(home)).toEqual(["12 Sample Street"]);
  });

  it("moves the page so the first place a search finds is in full view", async () => {
    searchAnswers(200, [reviewed("a2", "Sample Street"), reviewed("a3", "Other Street")]);
    const home = await mountHome();

    await send(home, "street");

    expect(broughtIntoView).toEqual([home.find(".cards li").element]);
  });

  it("says no reviewed places match when a search finds nothing", async () => {
    searchAnswers(200, []);
    const home = await mountHome();

    await send(home, "nowhere");

    expect(home.find("section").text()).toContain("No reviewed places match.");
    expect(addresses(home)).toEqual([]);
    expect(broughtIntoView).toEqual([]);
  });

  it("brings back the recently reviewed places when the search box is emptied", async () => {
    searchAnswers(200, [reviewed("a2", "Sample Street")]);
    const home = await mountHome();
    await send(home, "sample");

    await home.findComponent(SearchBar).find("input").setValue("");

    expect(home.find("h2").text()).toBe("Recently reviewed");
    expect(addresses(home)).toEqual(["12 Brunswick Street"]);
  });

  it("says search is not working when the server cannot answer", async () => {
    searchAnswers(503, { detail: "Search is unavailable right now" });
    const home = await mountHome();

    await send(home, "sample");

    expect(home.find(".p-message-error").text()).toContain("Search is not working right now");
    expect(addresses(home)).toEqual(["12 Brunswick Street"]);
    expect(broughtIntoView).toEqual([]);
  });

  it("says AI answers are coming soon when a question is asked, and searches for nothing", async () => {
    const requested = searchAnswers(200, []);
    const home = await mountHome();

    await home.find("[role=switch]").trigger("click");
    await send(home, "which place is quiet in Glebe?");

    expect(home.find(".p-message-info").text()).toContain("AI answers are coming soon.");
    expect(requested).toEqual(["https://api.example.com/apartments/recent?limit=4"]);
  });
});
