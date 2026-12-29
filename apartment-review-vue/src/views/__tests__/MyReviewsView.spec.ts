import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { flushPromises, mount } from "@vue/test-utils";
import { createPinia, setActivePinia } from "pinia";
import PrimeVue from "primevue/config";
import MyReviewsView from "../MyReviewsView.vue";
import { useAuthStore } from "@/stores/auth";

// The test browser has no ResizeObserver, which the review box uses to follow its own height.
globalThis.ResizeObserver ??= class {
  observe() {}
} as unknown as typeof ResizeObserver;

const tom = { uid: "u1", name: "Tom Leon", email: "tom@example.com" };

const toms = [
  {
    uid: "r1",
    address: "12, Brunswick Street, Fitzroy, Melbourne, Victoria, 3065, Australia",
    content: "Clean, but the road noise never stops.",
    condition_rating: 80,
    quietness_rating: 35,
    location_rating: 90,
    landlord_rating: 60,
    posted_on: "2026-12-03",
  },
  {
    uid: "r2",
    address: "88, Park Road, Glebe, Sydney, New South Wales, 2037, Australia",
    content: "Mould in the bathroom every winter.",
    condition_rating: 45,
    quietness_rating: 70,
    location_rating: 85,
    landlord_rating: 20,
    posted_on: null,
  },
];

/** Stand in for the server: it keeps these reviews (null: nobody is signed in), and an edit or a delete changes them. */
function serverKeeps(reviews: typeof toms | null) {
  const kept = structuredClone(reviews);
  const requests: { url: string; method: string; body?: unknown }[] = [];
  vi.stubGlobal("fetch", async (url: string, init?: RequestInit) => {
    const method = init?.method ?? "GET";
    requests.push({ url, method, body: init?.body && JSON.parse(init.body as string) });
    if (!kept) return new Response("{}", { status: 401 });
    const at = kept.findIndex((review) => url.endsWith(`/reviews/${review.uid}`));
    if (method === "DELETE") kept.splice(at, 1);
    if (method === "PUT") Object.assign(kept[at], JSON.parse(init!.body as string));
    return new Response(method === "DELETE" ? null : JSON.stringify(at < 0 ? kept : kept[at]), {
      status: method === "DELETE" ? 204 : 200,
    });
  });
  return requests;
}

async function openPage() {
  const page = mount(MyReviewsView, { global: { plugins: [PrimeVue], stubs: { teleport: true } } });
  await flushPromises();
  return page;
}

type Page = Awaited<ReturnType<typeof openPage>>;

/** Click the button with these words; the one in the open modal when there is one, else the first on the page. */
async function press(page: Page, label: string) {
  const buttons = page.findAll("button").filter((button) => button.text() === label);
  await (buttons.find((button) => button.element.closest(".p-dialog")) ?? buttons[0]).trigger("click");
  await flushPromises();
}

describe("MyReviewsView", () => {
  beforeEach(() => {
    setActivePinia(createPinia());
    vi.stubGlobal("google", { accounts: { id: { initialize: () => {}, renderButton: () => {} } } });
    useAuthStore().user = tom;
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("shows each of your reviews in full under its address", async () => {
    serverKeeps(toms);

    const page = await openPage();

    expect(page.findAll("h2").map((address) => address.text())).toEqual([
      "12, Brunswick Street, Fitzroy, Melbourne, Victoria, 3065, Australia",
      "88, Park Road, Glebe, Sydney, New South Wales, 2037, Australia",
    ]);
    expect(page.findAll(".words").map((words) => words.text())).toEqual([
      "Clean, but the road noise never stops.",
      "Mould in the bathroom every winter.",
    ]);
    expect(page.findAll(".scores").map((scores) => scores.text())).toEqual([
      "Condition80Quietness35Location90Landlord60",
      "Condition45Quietness70Location85Landlord20",
    ]);
  });

  it("asks you to sign in when nobody is signed in", async () => {
    useAuthStore().user = null;
    serverKeeps(null);

    const page = await openPage();

    expect(page.text()).toContain("Sign in to see your reviews.");
    expect(page.find(".google-button").exists()).toBe(true);
  });

  it("shows your reviews as soon as you sign in", async () => {
    useAuthStore().user = null;
    serverKeeps(null);
    const page = await openPage();

    serverKeeps(toms);
    useAuthStore().user = tom;
    await flushPromises();

    expect(page.findAll(".words")).toHaveLength(2);
    expect(page.text()).not.toContain("Sign in to see your reviews.");
  });

  it("tells you when you have not reviewed a place yet", async () => {
    serverKeeps([]);

    const page = await openPage();

    expect(page.text()).toContain("You haven’t reviewed a place yet.");
  });

  it("says so when your reviews cannot be loaded", async () => {
    vi.stubGlobal("fetch", async () => new Response("{}", { status: 503 }));

    const page = await openPage();

    expect(page.find(".p-message-error").text()).toBe("Your reviews could not be loaded.");
  });

  it("Delete asks first and deletes nothing yet", async () => {
    const requests = serverKeeps(toms);
    const page = await openPage();

    await press(page, "Delete");

    expect(page.find(".p-dialog-title").text()).toBe("Delete this review?");
    expect(requests.some((request) => request.method === "DELETE")).toBe(false);
    expect(page.findAll(".words")).toHaveLength(2);
  });

  it("saying yes to Delete takes that review off the page", async () => {
    const requests = serverKeeps(toms);
    const page = await openPage();

    await press(page, "Delete");
    await press(page, "Delete");

    expect(requests).toContainEqual({ url: "/reviews/r1", method: "DELETE", body: undefined });
    expect(page.findAll(".words").map((words) => words.text())).toEqual([
      "Mould in the bathroom every winter.",
    ]);
    expect(page.find(".p-dialog").exists()).toBe(false);
  });

  it("Edit opens the review with its words and scores already filled in", async () => {
    serverKeeps(toms);
    const page = await openPage();

    await press(page, "Edit");

    expect(page.find(".p-dialog-title").text()).toBe("Edit your review");
    expect(page.find(".p-dialog").text()).toContain(
      "12, Brunswick Street, Fitzroy, Melbourne, Victoria, 3065, Australia",
    );
    expect(page.find<HTMLTextAreaElement>("#review").element.value).toBe(
      "Clean, but the road noise never stops.",
    );
    // Condition, Quietness, Location, Landlord: the order they have in the form.
    expect(
      page.findAll<HTMLInputElement>(".p-inputnumber-input").map((score) => score.element.value),
    ).toEqual(["80", "35", "90", "60"]);
  });

  it("an edit cannot change the address, the unit number or the choice to share the date", async () => {
    serverKeeps(toms);
    const page = await openPage();

    await press(page, "Edit");

    expect(page.find("#address").exists()).toBe(false);
    expect(page.find("#unitNumber").exists()).toBe(false);
    expect(page.find("#showPostDate").exists()).toBe(false);
  });

  it("saving an edit shows the new words on the page", async () => {
    const requests = serverKeeps(toms);
    const page = await openPage();
    await press(page, "Edit");
    await page.find("#review").setValue("Clean and quiet since the new windows.");

    await press(page, "Save changes");

    expect(requests).toContainEqual({
      url: "/reviews/r1",
      method: "PUT",
      body: {
        content: "Clean and quiet since the new windows.",
        condition_rating: 80,
        quietness_rating: 35,
        location_rating: 90,
        landlord_rating: 60,
      },
    });
    expect(page.findAll(".words").map((words) => words.text())).toEqual([
      "Clean and quiet since the new windows.",
      "Mould in the bathroom every winter.",
    ]);
    expect(page.find(".p-dialog").exists()).toBe(false);
  });
});
