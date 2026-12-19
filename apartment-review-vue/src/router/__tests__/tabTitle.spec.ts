import { describe, expect, it } from "vitest";
import router from "../index";

describe("the words in the browser tab", () => {
  it("the home page says the site name and what the site is", async () => {
    await router.push("/");
    expect(document.title).toBe(
      "Dear Next Tenant – honest rental reviews in Australia",
    );
  });

  it("the About page says About in the tab", async () => {
    await router.push("/about");
    expect(document.title).toBe("About – Dear Next Tenant");
  });

  it("every other page says its own name in the tab", async () => {
    const names = {
      "/my-reviews": "My reviews",
      "/terms": "Terms",
      "/privacy": "Privacy",
      "/contact": "Contact",
    };
    for (const [address, name] of Object.entries(names)) {
      await router.push(address);
      expect(document.title).toBe(`${name} – Dear Next Tenant`);
    }
  });
});
