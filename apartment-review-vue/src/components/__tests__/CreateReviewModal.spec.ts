import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { flushPromises, mount } from "@vue/test-utils";
import { createPinia, setActivePinia } from "pinia";
import PrimeVue from "primevue/config";
import AutoComplete from "primevue/autocomplete";
import CreateReviewModal from "../CreateReviewModal.vue";
import { useAuthStore } from "@/stores/auth";

// The test browser has no ResizeObserver, which the review box uses to follow its own height.
globalThis.ResizeObserver ??= class {
  observe() {}
} as unknown as typeof ResizeObserver;

const tom = { uid: "u1", name: "Tom Leon", email: "tom@example.com" };

async function mountModal() {
  const modal = mount(CreateReviewModal, {
    props: { visible: true },
    global: { plugins: [PrimeVue], stubs: { teleport: true } },
  });
  await flushPromises(); // the dialog draws its content one tick after mounting
  return modal;
}

type Modal = Awaited<ReturnType<typeof mountModal>>;

function postButton(modal: Modal) {
  return modal.findAll("button").find((button) => button.text() === "Post review")!;
}

const place = {
  display_name: "12, Smith Street, Newtown, Sydney, 2042, Australia",
  address: { house_number: "12", road: "Smith Street", city: "Sydney" },
};

/** Pick an address from the search results, as a click on a suggestion does. */
async function pickAddress(modal: Modal) {
  await modal.findComponent(AutoComplete).setValue(place);
}

/** Stand in for the API: answer every request with this status, and record the paths. */
function apiAnswers(status: number, bodies: string[] = []) {
  const requested: string[] = [];
  vi.stubGlobal("fetch", async (url: string, init?: RequestInit) => {
    requested.push(url);
    bodies.push(init?.body as string);
    return new Response(JSON.stringify({ uid: "a1" }), { status });
  });
  return requested;
}

describe("CreateReviewModal when posting takes a sign-in", () => {
  beforeEach(() => {
    setActivePinia(createPinia());
    vi.stubGlobal("google", {
      accounts: { id: { initialize: () => {}, renderButton: () => {} } },
    });
    apiAnswers(401);
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("asks a signed-out visitor to sign in and keeps what they typed", async () => {
    const modal = await mountModal();
    await pickAddress(modal);
    await modal.find("#review").setValue("Great light, slow repairs.");

    await postButton(modal).trigger("click");
    await flushPromises();

    expect(modal.emitted("submit")).toBeUndefined();
    expect(modal.find(".p-message-error").exists()).toBe(false);
    expect(modal.text()).toContain(
      "Sign in to post. Your name is never shown with your review.",
    );
    expect(modal.find(".google-button").exists()).toBe(true);
    expect((modal.find("#review").element as HTMLTextAreaElement).value).toBe(
      "Great light, slow repairs.",
    );
  });

  it("asks to sign in again when the sign-in has run out", async () => {
    useAuthStore().user = tom;
    const modal = await mountModal();
    await pickAddress(modal);

    await postButton(modal).trigger("click");
    await flushPromises();

    expect(modal.text()).toContain("Sign in to post.");
    expect(modal.find(".google-button").exists()).toBe(true);
  });

  it("posts on the next click once the visitor has signed in", async () => {
    const modal = await mountModal();
    await pickAddress(modal);
    await modal.find("#review").setValue("Great light, slow repairs.");
    await postButton(modal).trigger("click");
    await flushPromises();

    useAuthStore().user = tom;
    apiAnswers(201);
    await modal.vm.$nextTick();
    await postButton(modal).trigger("click");
    await flushPromises();

    expect(modal.text()).not.toContain("Sign in to post");
    expect(modal.emitted("submit")?.[0][0]).toMatchObject({
      reviewText: "Great light, slow repairs.",
    });
  });
});

describe("CreateReviewModal posting", () => {
  beforeEach(() => {
    setActivePinia(createPinia());
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("saves the review of the picked address, then closes", async () => {
    const requested = apiAnswers(201);
    const modal = await mountModal();
    await pickAddress(modal);
    await modal.find("#review").setValue("Great light, slow repairs.");

    await postButton(modal).trigger("click");
    await flushPromises();

    expect(requested).toEqual(["/apartments/from-osm", "/reviews"]);
    expect(modal.emitted("submit")).toHaveLength(1);
    expect(modal.emitted("update:visible")?.at(-1)).toEqual([false]);
  });

  it("says nothing about signing in when anyone can post", async () => {
    apiAnswers(201);
    const modal = await mountModal();
    await pickAddress(modal);

    await postButton(modal).trigger("click");
    await flushPromises();

    expect(modal.emitted("submit")).toHaveLength(1);
    expect(modal.text()).not.toContain("Sign in");
  });

  it("sends the unit number the reviewer typed", async () => {
    const bodies: string[] = [];
    apiAnswers(201, bodies);
    const modal = await mountModal();
    await pickAddress(modal);
    await modal.find("#unitNumber").setValue(" 12A ");

    await postButton(modal).trigger("click");
    await flushPromises();

    expect(JSON.parse(bodies[1]).unit_number).toBe("12A");
  });

  it("sends the choice to show the date when the box is ticked", async () => {
    const bodies: string[] = [];
    apiAnswers(201, bodies);
    const modal = await mountModal();
    await pickAddress(modal);
    await modal.find("#showPostDate").setValue(true);

    await postButton(modal).trigger("click");
    await flushPromises();

    expect(JSON.parse(bodies[1]).show_post_date).toBe(true);
  });

  it("shows how many characters are written only when the review is nearly at the 2000 allowed", async () => {
    const modal = await mountModal();
    await modal.find("#review").setValue("a".repeat(1799));
    expect(modal.find(".count").exists()).toBe(false);

    await modal.find("#review").setValue("a".repeat(1800));

    expect(modal.find(".count").text()).toBe("1800 / 2000");
  });

  it("a review longer than 2000 characters turns the count red and cannot be posted", async () => {
    const requested = apiAnswers(201);
    const modal = await mountModal();
    await pickAddress(modal);
    await modal.find("#review").setValue("a".repeat(2001));

    await postButton(modal).trigger("click");
    await flushPromises();

    expect(modal.find(".count").text()).toBe("2001 / 2000");
    expect(modal.find(".count").classes()).toContain("over");
    expect(postButton(modal).attributes("disabled")).toBeDefined();
    expect(requested).toEqual([]);
  });

  it("cheers the reviewer on when they choose to show the date", async () => {
    const modal = await mountModal();
    expect(modal.text()).not.toContain("Respect");

    await modal.find("#showPostDate").setValue(true);

    expect(modal.text()).toContain("Standing by your review. Respect 🫡");
  });

  it("keeps the date hidden when the box is left unticked", async () => {
    const bodies: string[] = [];
    apiAnswers(201, bodies);
    const modal = await mountModal();
    await pickAddress(modal);

    await postButton(modal).trigger("click");
    await flushPromises();

    expect(JSON.parse(bodies[1]).show_post_date).toBe(false);
  });

  it("starts with the box unticked again for the next review", async () => {
    apiAnswers(201);
    const modal = await mountModal();
    await pickAddress(modal);
    await modal.find("#showPostDate").setValue(true);
    await postButton(modal).trigger("click");
    await flushPromises();

    await modal.setProps({ visible: false });
    await modal.setProps({ visible: true });
    await flushPromises();

    expect((modal.find("#showPostDate").element as HTMLInputElement).checked).toBe(false);
  });

  it("asks for an address from the list when none was picked", async () => {
    const requested = apiAnswers(201);
    const modal = await mountModal();
    await modal.find("#review").setValue("Great light, slow repairs.");

    await postButton(modal).trigger("click");
    await flushPromises();

    expect(modal.find(".p-dialog-footer .p-message-error").text()).toContain(
      "Pick the address from the list.",
    );
    expect(requested).toEqual([]);
    expect(modal.emitted("submit")).toBeUndefined();
  });

  it("stays open with what was typed when the review cannot be saved", async () => {
    apiAnswers(503);
    const modal = await mountModal();
    await pickAddress(modal);
    await modal.find("#review").setValue("Great light, slow repairs.");

    await postButton(modal).trigger("click");
    await flushPromises();

    expect(modal.find(".p-message-error").text()).toContain(
      "Your review could not be saved.",
    );
    expect(modal.emitted("submit")).toBeUndefined();
    expect((modal.find("#review").element as HTMLTextAreaElement).value).toBe(
      "Great light, slow repairs.",
    );
  });
});
