import { afterEach, describe, expect, it, vi } from "vitest";
import { onRequest } from "../../functions/sitemap.xml.js";

/** Ask for the list as Google does, with the backend answering as given. */
async function listForGoogle(status: number, slugs: string[] = []) {
  const asked: string[] = [];
  vi.stubGlobal("fetch", async (url: string) => {
    asked.push(url);
    return new Response(JSON.stringify(slugs), { status });
  });
  const response = await onRequest({
    request: new Request("https://example.com/sitemap.xml"),
    env: { BACKEND_URL: "https://backend.example" },
  });
  return { response, asked };
}

describe("the list of pages for Google", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("holds the home page, About and one line per reviewed rental", async () => {
    const { response, asked } = await listForGoogle(200, ["12-smith-street", "88-park-road"]);

    expect(asked).toEqual(["https://backend.example/apartments/slugs"]);
    expect(response.headers.get("Content-Type")).toBe("application/xml");
    const lines = (await response.text()).match(/<loc>[^<]+<\/loc>/g);
    expect(lines).toEqual([
      "<loc>https://example.com/</loc>",
      "<loc>https://example.com/about</loc>",
      "<loc>https://example.com/rental/12-smith-street</loc>",
      "<loc>https://example.com/rental/88-park-road</loc>",
    ]);
  });

  it("carries no dates", async () => {
    const { response } = await listForGoogle(200, ["12-smith-street"]);

    expect(await response.text()).not.toContain("lastmod");
  });

  it("says try later when the rentals cannot be fetched, never a list without them", async () => {
    const { response } = await listForGoogle(503);

    expect(response.status).toBe(503);
  });
});
