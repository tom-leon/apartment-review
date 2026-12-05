import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { enableAutoUnmount, flushPromises, mount } from "@vue/test-utils";
import { createPinia } from "pinia";
import PrimeVue from "primevue/config";
import { createMemoryHistory, createRouter } from "vue-router";
import ContactView from "../ContactView.vue";
import { useAuthStore, type User } from "@/stores/auth";

enableAutoUnmount(afterEach);

const tom: User = { uid: "u1", name: "Tom Leon", email: "tom@example.com" };

async function openContact(address = "/contact", signedIn: User | null = tom) {
  const pinia = createPinia();
  const auth = useAuthStore(pinia);
  auth.user = signedIn;
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [{ path: "/contact", component: ContactView }],
  });
  router.push(address);
  await router.isReady();
  const contact = mount(ContactView, { global: { plugins: [pinia, PrimeVue, router] } });
  return { contact, router, auth };
}

type OpenContact = Awaited<ReturnType<typeof openContact>>["contact"];

/** Stand in for Formspree: answer every message with this status, and keep what was sent. */
function formspreeAnswers(status: number) {
  const sent: Record<string, FormDataEntryValue>[] = [];
  vi.stubGlobal("fetch", async (_url: string, init: RequestInit) => {
    sent.push(Object.fromEntries(init.body as FormData));
    return new Response("{}", { status });
  });
  return sent;
}

function picked(contact: OpenContact) {
  return contact.find<HTMLInputElement>("input[name=about]:checked").element.value;
}

async function send(contact: OpenContact) {
  await contact.find("form").trigger("submit");
  await flushPromises();
}

describe("ContactView", () => {
  beforeEach(() => {
    vi.stubGlobal("google", {
      accounts: { id: { initialize: () => {}, renderButton: () => {}, prompt: () => {} } },
    });
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("starts with A suggestion picked", async () => {
    const { contact } = await openContact();

    expect(picked(contact)).toBe("A suggestion");
  });

  it("starts with Report a review picked when opened from the Report a review link", async () => {
    const { contact } = await openContact("/contact?about=review");

    expect(picked(contact)).toBe("Report a review");
    expect(contact.find("label[for=message]").text()).toBe(
      "Which review, and what is wrong with it?",
    );
  });

  it("switches to Report a review when that link is pressed while the page is open, and keeps what was typed", async () => {
    const { contact, router } = await openContact();
    await contact.find("textarea").setValue("The review at 12 Smith St");

    await router.push("/contact?about=review");
    await flushPromises();

    expect(picked(contact)).toBe("Report a review");
    expect(contact.find("textarea").element.value).toBe("The review at 12 Smith St");
  });

  it("starts the email box with the signed-in visitor's email", async () => {
    const { contact } = await openContact();

    expect(contact.find<HTMLInputElement>("#email").element.value).toBe("tom@example.com");
  });

  it("sends what the message is about, the message and the email address", async () => {
    const sent = formspreeAnswers(200);
    const { contact } = await openContact();
    await contact.find("input[value='Something is broken']").setValue(true);
    await contact.find("textarea").setValue("The search finds nothing");

    await send(contact);

    expect(sent).toEqual([
      {
        subject: "Apartment reviews: Something is broken",
        message: "The search finds nothing",
        email: "tom@example.com",
      },
    ]);
  });

  it("leaves the email address out when the box was emptied", async () => {
    const sent = formspreeAnswers(200);
    const { contact } = await openContact();
    await contact.find("textarea").setValue("A map view would help");
    await contact.find("#email").setValue("");

    await send(contact);

    expect(sent[0]).not.toHaveProperty("email");
  });

  it("says thanks and empties the box once the message is sent", async () => {
    formspreeAnswers(200);
    const { contact } = await openContact();
    await contact.find("textarea").setValue("A map view would help");

    await send(contact);

    expect(contact.text()).toContain("Thanks. Your message has been sent.");
    expect(contact.find("textarea").element.value).toBe("");
  });

  it("asks for a message when the box is empty, and sends nothing", async () => {
    const sent = formspreeAnswers(200);
    const { contact } = await openContact();

    await send(contact);

    expect(contact.text()).toContain("Write a message first.");
    expect(sent).toEqual([]);
  });

  it("asks a visitor who is not signed in to sign in, and sends nothing", async () => {
    const sent = formspreeAnswers(200);
    const { contact } = await openContact("/contact", null);
    await contact.find("textarea").setValue("A map view would help");

    await send(contact);

    expect(contact.text()).toContain("Sign in to send.");
    expect(contact.find(".google-button").exists()).toBe(true);
    expect(sent).toEqual([]);
  });

  it("keeps what was typed while the visitor signs in", async () => {
    formspreeAnswers(200);
    const { contact, auth } = await openContact("/contact", null);
    await contact.find("textarea").setValue("A map view would help");
    await send(contact);

    auth.user = tom;
    await flushPromises();

    expect(contact.find("textarea").element.value).toBe("A map view would help");
    expect(contact.text()).not.toContain("Sign in to send.");
  });

  it("keeps what was typed and says so when the message could not be sent", async () => {
    formspreeAnswers(422);
    const { contact } = await openContact();
    await contact.find("textarea").setValue("A map view would help");

    await send(contact);

    expect(contact.text()).toContain("Your message could not be sent. Please try again.");
    expect(contact.find("textarea").element.value).toBe("A map view would help");
  });

  it("keeps what was typed and says so when the internet is down", async () => {
    vi.stubGlobal("fetch", async () => {
      throw new TypeError("Failed to fetch");
    });
    const { contact } = await openContact();
    await contact.find("textarea").setValue("A map view would help");

    await send(contact);

    expect(contact.text()).toContain("Your message could not be sent. Please try again.");
    expect(contact.find("textarea").element.value).toBe("A map view would help");
  });
});
