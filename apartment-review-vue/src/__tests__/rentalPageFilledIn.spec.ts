import { afterEach, describe, expect, it, vi } from "vitest";
import { filledIn, onRequest } from "../../functions/rental/[slug].js";

const brunswick = {
  house_number: "12",
  street: "Brunswick Street",
  suburb: "Fitzroy",
  city: "Melbourne",
  state: "Victoria",
  postcode: "3065",
  display_name: "12, Brunswick Street, Fitzroy, Melbourne, Victoria, 3065, Australia",
  review_count: 2,
  average_score: 61,
  reviews: [
    { content: "Clean, but the road noise never stops.", posted_on: "2026-12-03" },
    { content: "Mould in the bathroom every winter.", posted_on: null },
  ],
};

/** Open a rental's page as Google does, with the backend answering as given (null: it cannot be reached). */
async function openAsGoogle(backend: Response | null) {
  vi.stubGlobal("fetch", async () => {
    if (!backend) throw new Error("unreachable");
    return backend;
  });
  return onRequest({
    env: { BACKEND_URL: "https://backend.example" },
    params: { slug: "1-nowhere-road" },
    next: async () => new Response("<title>the site</title>", { status: 200 }),
  });
}

describe("a rental's page as Google and chat apps get it", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("says the address in the title and the review count and score in the summary", () => {
    const page = filledIn(brunswick);

    expect(page.title).toBe("12 Brunswick Street, Fitzroy Victoria 3065 reviews – Dear Next Tenant");
    expect(page.summary).toBe(
      "2 reviews of 12 Brunswick Street, Fitzroy Victoria 3065 from people who rented there. Average score 61 out of 100.",
    );
  });

  it("holds the address and every review's words", () => {
    const { body } = filledIn(brunswick);

    expect(body).toContain("<h1>12 Brunswick Street</h1>");
    expect(body).toContain("Fitzroy Victoria 3065 · 2 reviews");
    expect(body).toContain("Clean, but the road noise never stops.");
    expect(body).toContain("Mould in the bathroom every winter.");
  });

  it("a hidden date stays hidden on the rental page", () => {
    const { body } = filledIn(brunswick);

    expect(body.match(/Posted/g)).toHaveLength(1);
    expect(body).toContain("Posted 3 Dec 2026");
  });

  it("code typed into a review shows as text", () => {
    const typed = '<script>alert(1)</script><img src=x onerror="alert(2)">';
    const { body } = filledIn({ ...brunswick, reviews: [{ content: typed, posted_on: null }] });

    expect(body).not.toContain("<script");
    expect(body).not.toContain("<img");
    expect(body).toContain("&lt;script&gt;alert(1)&lt;/script&gt;");
  });

  it("a rental that does not exist says so", async () => {
    const page = await openAsGoogle(new Response("{}", { status: 404 }));

    expect(page.status).toBe(404);
  });

  it("the page still opens when reviews cannot be fetched", async () => {
    for (const backend of [null, new Response("{}", { status: 503 })]) {
      const page = await openAsGoogle(backend);

      expect(page.status).toBe(200);
      expect(await page.text()).toBe("<title>the site</title>");
    }
  });
});
