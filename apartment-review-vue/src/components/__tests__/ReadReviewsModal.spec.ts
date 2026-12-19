import { afterEach, describe, expect, it, vi } from "vitest";
import { flushPromises, mount } from "@vue/test-utils";
import PrimeVue from "primevue/config";
import ReadReviewsModal from "../ReadReviewsModal.vue";
import type { RecentApartment } from "@/stores/apartment";

const brunswick: RecentApartment = {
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
};

const reviews = [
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
];

/** Open the modal on the apartment, as a click on its card does; the server answers with this status. */
async function openModal(status = 200) {
  vi.stubGlobal("fetch", async () => new Response(JSON.stringify(reviews), { status }));
  const modal = mount(ReadReviewsModal, {
    props: { apartment: null },
    global: { plugins: [PrimeVue], stubs: { teleport: true } },
  });
  await modal.setProps({ apartment: brunswick });
  await flushPromises();
  return modal;
}

describe("ReadReviewsModal", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("shows the address and every review of the apartment with its four scores", async () => {
    const modal = await openModal();

    expect(modal.find(".p-dialog-title").text()).toBe("12 Brunswick Street");
    expect(modal.find(".summary").text()).toBe("Fitzroy Victoria 306561 / 1002 reviews");
    expect(modal.findAll(".words").map((words) => words.text())).toEqual([
      "Clean, but the road noise never stops.",
      "Mould in the bathroom every winter.",
    ]);
    expect(modal.findAll(".scores").map((scores) => scores.text())).toEqual([
      "Condition80Quietness35Location90Landlord60",
      "Condition45Quietness70Location85Landlord20",
    ]);
  });

  it("shows the day a review was posted only when its writer shared it", async () => {
    const modal = await openModal();

    expect(modal.findAll(".review").map((review) => review.find("small").exists())).toEqual([
      true,
      false,
    ]);
    expect(modal.find("small").text()).toBe("Posted 3 Dec 2026");
  });

  it("says so when the reviews cannot be loaded", async () => {
    const modal = await openModal(503);

    expect(modal.find(".p-message-error").text()).toBe("The reviews could not be loaded.");
    expect(modal.find(".review").exists()).toBe(false);
  });
});
