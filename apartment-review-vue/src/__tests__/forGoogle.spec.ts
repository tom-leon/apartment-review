import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import router from "@/router";
import { onRequest } from "../../functions/_middleware.js";

/** Open an address the way Cloudflare does, which has the site's one page file for every address. */
function open(address: string, answer?: Response): Promise<Response> {
  const page = new Response("<html></html>", { headers: { "Content-Type": "text/html; charset=utf-8" } });
  return onRequest({ request: new Request(address), next: async () => answer ?? page });
}

describe("the site's one address", () => {
  it("the old address and www take you to the same page on nobsrent.com.au", async () => {
    for (const other of ["https://apartment-review.pages.dev", "https://www.nobsrent.com.au"]) {
      const answer = await open(`${other}/rental/12-smith-street?from=chat`);

      expect(answer.status).toBe(301);
      expect(answer.headers.get("Location")).toBe("https://nobsrent.com.au/rental/12-smith-street?from=chat");
    }
  });

  it("a page left open on the old address can still post its review", async () => {
    const saved = new Response("{}", { status: 201 });

    expect(await open("https://apartment-review.pages.dev/api/reviews", saved)).toBe(saved);
  });

  it("every page tells Google the one address it belongs under", async () => {
    const answer = await open("https://nobsrent.com.au/contact/?about=review");

    expect(answer.headers.get("Link")).toBe('<https://nobsrent.com.au/contact>; rel="canonical"');
  });
});

describe("addresses with and without a page", () => {
  const pages = router.getRoutes().filter((route) => route.name !== "not-found");

  it("every page of the site opens", async () => {
    expect(pages.length).toBeGreaterThan(5);
    for (const { path } of pages) {
      const answer = await open("https://nobsrent.com.au" + path.replace(":slug", "12-smith-street"));

      expect([path, answer.status]).toEqual([path, 200]);
    }
  });

  it("an address with no page says so, to Google and to the visitor", async () => {
    for (const address of ["/nope", "/rental", "/rental/12-smith-street/photos"]) {
      expect([address, (await open("https://nobsrent.com.au" + address)).status]).toEqual([address, 404]);

      await router.push(address);
      expect(router.currentRoute.value.name).toBe("not-found");
      expect(document.title).toBe("Page not found – NoBSRent");
    }
  });

  it("a rental nobody has reviewed keeps saying not found", async () => {
    const missing = new Response("", { status: 404, headers: { "Content-Type": "text/html" } });

    expect((await open("https://nobsrent.com.au/rental/1-nowhere-road", missing)).status).toBe(404);
  });

  it("the list of pages is sent as it is", async () => {
    const list = new Response("<urlset />", { headers: { "Content-Type": "application/xml" } });

    expect(await open("https://nobsrent.com.au/sitemap.xml", list)).toBe(list);
  });
});

describe("what Google may read", () => {
  it("may load the reviews, which every page asks the API for", () => {
    expect(readFileSync("public/robots.txt", "utf8")).not.toMatch(/^Disallow: \/api/m);
  });

  it("is told the site's name", () => {
    const [, facts] = readFileSync("index.html", "utf8").match(/<script type="application\/ld\+json">(.*?)<\/script>/s)!;

    expect(JSON.parse(facts)).toMatchObject({
      "@type": "WebSite",
      name: "NoBSRent",
      url: "https://nobsrent.com.au/",
    });
  });
});
