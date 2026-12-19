import { afterEach, describe, expect, it, vi } from "vitest";
import { flushPromises, mount } from "@vue/test-utils";
import PrimeVue from "primevue/config";
import RentalView from "../RentalView.vue";

const brunswick = {
  uid: "a1",
  house_number: "12",
  street: "Brunswick Street",
  suburb: "Fitzroy",
  city: "Melbourne",
  state: "Victoria",
  postcode: "3065",
  display_name: "12, Brunswick Street, Fitzroy, Melbourne, Victoria, 3065, Australia",
  slug: "12-brunswick-street-fitzroy-victoria-3065",
  review_count: 2,
  average_score: 61,
  latest_review_text: "Clean, but the road noise never stops.",
  photo_url: null,
  reviews: [
    {
      uid: "r1",
      content: "Clean, but the road noise never stops.",
      condition_rating: 80,
      quietness_rating: 35,
      location_rating: 90,
      landlord_rating: 60,
      posted_on: "2026-12-03",
    },
    {
      uid: "r2",
      content: "Mould in the bathroom every winter.",
      condition_rating: 45,
      quietness_rating: 70,
      location_rating: 85,
      landlord_rating: 20,
      posted_on: null,
    },
  ],
};

/** Stand in for the server: it answers every request with this status and rental. */
async function openPage(status: number, body: unknown = {}) {
  const requested: string[] = [];
  vi.stubGlobal("fetch", async (url: string) => {
    requested.push(url);
    return new Response(JSON.stringify(body), { status });
  });
  const page = mount(RentalView, {
    props: { slug: "12-brunswick-street-fitzroy-victoria-3065" },
    global: { plugins: [PrimeVue], stubs: { RouterLink: { template: "<a><slot /></a>" } } },
  });
  await flushPromises();
  return { page, requested };
}

describe("a rental's own page", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("shows the address, the suburb, the score and every review in full", async () => {
    const { page, requested } = await openPage(200, brunswick);

    expect(requested).toEqual(["/apartments/by-slug/12-brunswick-street-fitzroy-victoria-3065"]);
    expect(page.find("h1").text()).toBe("12 Brunswick Street");
    expect(page.find(".summary").text()).toBe("Fitzroy Victoria 306561 / 1002 reviews");
    expect(page.findAll(".review .words").map((words) => words.text())).toEqual([
      "Clean, but the road noise never stops.",
      "Mould in the bathroom every winter.",
    ]);
  });

  it("says the address in the browser tab", async () => {
    await openPage(200, brunswick);

    expect(document.title).toBe(
      "12 Brunswick Street, Fitzroy Victoria 3065 reviews – Dear Next Tenant",
    );
  });

  it("a hidden date stays hidden on the rental page", async () => {
    const { page } = await openPage(200, brunswick);

    const [shared, hidden] = page.findAll(".review");
    expect(shared.text()).toContain("Posted 3 Dec 2026");
    expect(hidden.text()).not.toContain("Posted");
  });

  it("code typed into a review shows as text", async () => {
    const typed = "<script>alert(1)</script><b>bold</b>";
    const { page } = await openPage(200, {
      ...brunswick,
      reviews: [{ ...brunswick.reviews[0], content: typed }],
    });

    expect(page.find(".review .words").text()).toBe(typed);
    expect(page.find(".review script").exists()).toBe(false);
    expect(page.find(".review b").exists()).toBe(false);
  });

  it("a rental that does not exist says so", async () => {
    const { page } = await openPage(404);

    expect(page.find("h1").text()).toBe("No reviews at this address");
    expect(page.find(".review").exists()).toBe(false);
  });

  it("says so when the reviews cannot be loaded", async () => {
    const { page } = await openPage(503);

    expect(page.text()).toContain("The reviews could not be loaded.");
  });
});
