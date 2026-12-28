import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { enableAutoUnmount, flushPromises, mount } from "@vue/test-utils";
import { createPinia } from "pinia";
import PrimeVue from "primevue/config";
import router from "@/router";
import { useFeatureStore } from "@/stores/features";
import SiteFooter from "../SiteFooter.vue";

enableAutoUnmount(afterEach);

/** The footer under whichever page the address opens, the way App.vue shows it. */
async function openSite(address: string) {
  // Never "/": the home page needs the review data.
  await router.push(address);
  const site = mount(
    {
      components: { SiteFooter },
      template: "<RouterView /><SiteFooter />",
      setup: () => void useFeatureStore().fetchFeatures(),
    },
    { global: { plugins: [createPinia(), PrimeVue, router] } },
  );
  await flushPromises();
  return site;
}

type OpenSite = Awaited<ReturnType<typeof openSite>>;

async function press(site: OpenSite, link: string) {
  await site
    .findAll("footer nav a")
    .find((found) => found.text() === link)!
    .trigger("click");
  await flushPromises();
}

describe("SiteFooter", () => {
  // The test browser cannot scroll, and the site scrolls to the top of every page it opens.
  let scrolledTo: unknown[] = [];

  beforeEach(() => {
    scrolledTo = [];
    vi.stubGlobal("scrollTo", (...where: unknown[]) => scrolledTo.push(where));
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("has links to About, Contact, Report a review, Terms and Privacy, in that order", async () => {
    const site = await openSite("/terms");

    expect(site.findAll("footer nav a").map((link) => link.text())).toEqual([
      "About",
      "Contact",
      "Report a review",
      "Terms",
      "Privacy",
    ]);
  });

  it("Report a review opens the Contact page with Report a review already picked", async () => {
    const site = await openSite("/terms");

    await press(site, "Report a review");

    expect(site.find("h1").text()).toBe("Contact");
    expect(site.find<HTMLInputElement>("input[name=about]:checked").element.value).toBe(
      "Report a review",
    );
  });

  it("each link opens its own page", async () => {
    const site = await openSite("/terms");

    for (const page of ["About", "Privacy", "Terms"]) {
      await press(site, page);

      expect(site.find("h1").text()).toBe(page);
    }
  });

  it("a page opened from the footer starts at its top", async () => {
    const site = await openSite("/terms");
    scrolledTo = [];

    await press(site, "Privacy");

    expect(scrolledTo).toEqual([[{ top: 0 }]]);
  });

  it("shows Shout us a coffee once the coffee switch is on", async () => {
    vi.stubGlobal("fetch", async () => new Response(JSON.stringify(["coffee"])));

    const site = await openSite("/terms");

    const coffee = site.findAll("footer a").find((link) => link.text() === "Shout us a coffee");
    expect(coffee?.attributes("href")).toMatch(/^https:\/\/buymeacoffee\.com\//);
  });

  it("shows no coffee link while the coffee switch is off", async () => {
    vi.stubGlobal("fetch", async () => new Response(JSON.stringify([])));

    const site = await openSite("/terms");

    expect(site.text()).not.toContain("Shout us a coffee");
  });

  it("says the addresses come from OpenStreetMap, with a link to its copyright page", async () => {
    const site = await openSite("/terms");

    expect(site.find("footer p").text()).toBe("Addresses from OpenStreetMap");
    expect(site.find("footer p a").attributes("href")).toBe(
      "https://www.openstreetmap.org/copyright",
    );
  });
});
