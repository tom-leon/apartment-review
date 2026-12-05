import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { flushPromises, mount } from "@vue/test-utils";
import { createPinia } from "pinia";
import PrimeVue from "primevue/config";
import Slider from "primevue/slider";
import HomeView from "../HomeView.vue";
import CreateReviewModal from "@/components/CreateReviewModal.vue";
import ReadReviewsModal from "@/components/ReadReviewsModal.vue";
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
    display_name: `12, ${street}, Melbourne, Victoria, 3065, Australia`,
    review_count: 2,
    average_score: 72,
    latest_review_text: "Great light, but repairs took six weeks.",
    photo_url: null,
  };
}

/** Stand in for the API: answer every request with this status and JSON body. */
function apiAnswers(status: number, body: unknown) {
  const requested: string[] = [];
  vi.stubGlobal("fetch", async (url: string) => {
    requested.push(url);
    return new Response(JSON.stringify(body), { status });
  });
  return requested;
}

async function mountHome() {
  const home = mount(HomeView, { global: { plugins: [createPinia(), PrimeVue] } });
  await flushPromises();
  return home;
}

describe("HomeView", () => {
  beforeEach(() => {
    vi.stubEnv("VITE_API_URL", "https://api.example.com");
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.unstubAllEnvs();
  });

  it("shows a card for each recently reviewed apartment, in the order the server gives", async () => {
    const requested = apiAnswers(200, [
      reviewed("a1", "Brunswick Street"),
      reviewed("a2", "Glebe Point Road"),
    ]);

    const home = await mountHome();

    expect(requested).toEqual(["https://api.example.com/apartments/recent?limit=4"]);
    expect(home.find("h2").text()).toBe("Recently reviewed");
    expect(home.findAll(".address").map((address) => address.text())).toEqual([
      "12 Brunswick Street",
      "12 Glebe Point Road",
    ]);
  });

  it("opens an apartment’s reviews when its card is clicked", async () => {
    apiAnswers(200, [reviewed("a1", "Brunswick Street")]);
    const home = await mountHome();
    apiAnswers(200, []); // the apartment's reviews, asked for as the modal opens

    await home.find(".address button").trigger("click");

    expect(home.findComponent(ReadReviewsModal).props("apartment")).toEqual(
      reviewed("a1", "Brunswick Street"),
    );
  });

  it("has no “Recently reviewed” section when nothing has been reviewed", async () => {
    apiAnswers(200, []);

    const home = await mountHome();

    expect(home.find("h2").exists()).toBe(false);
  });

  it("says so when the recent reviews cannot be loaded", async () => {
    apiAnswers(503, { detail: "Reviews are unavailable right now" });

    const home = await mountHome();

    expect(home.find(".p-message-error").text()).toContain("could not be loaded");
    expect(home.find("h2").exists()).toBe(false);
  });

  it("thanks the reviewer once their review is posted", async () => {
    apiAnswers(200, []);
    const home = await mountHome();
    expect(home.find(".p-message-success").exists()).toBe(false);

    await home.findComponent(CreateReviewModal).vm.$emit("submit");
    await flushPromises();

    expect(home.find(".p-message-success").text()).toContain(
      "Thanks. Your review is live.",
    );
  });

  it("offers to keep writing after the popup is closed with words in it", async () => {
    apiAnswers(200, []);
    const home = mount(HomeView, {
      global: { plugins: [createPinia(), PrimeVue], stubs: { teleport: true } },
    });
    await flushPromises();
    expect(home.find("button").text()).toBe("Review an apartment");

    await home.find("button").trigger("click");
    await flushPromises();
    await home.find("#review").setValue("Great light, slow repairs.");
    await home.findComponent(CreateReviewModal).setValue(false, "visible");
    await flushPromises();

    expect(home.find("button").text()).toBe("Keep writing your review");
  });

  it("offers to keep writing after the popup is closed with a score moved", async () => {
    apiAnswers(200, []);
    const home = mount(HomeView, {
      global: { plugins: [createPinia(), PrimeVue], stubs: { teleport: true } },
    });
    await flushPromises();

    await home.find("button").trigger("click");
    await flushPromises();
    await home.findComponent(Slider).vm.$emit("update:modelValue", 80);
    await home.findComponent(CreateReviewModal).setValue(false, "visible");
    await flushPromises();

    expect(home.find("button").text()).toBe("Keep writing your review");
  });

  it("loads the cards again once a review is posted, so the new one shows", async () => {
    const requested = apiAnswers(200, []);
    const home = await mountHome();

    await home.findComponent(CreateReviewModal).vm.$emit("submit");
    await flushPromises();

    expect(requested).toEqual([
      "https://api.example.com/apartments/recent?limit=4",
      "https://api.example.com/apartments/recent?limit=4",
    ]);
  });
});
