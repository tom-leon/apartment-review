import { describe, expect, it } from "vitest";
// @ts-expect-error: a Cloudflare file in plain JavaScript, outside the site's own code
import { onThisSite } from "../../functions/api/[[path]].js";

const backend = "https://backend.example";

describe("the admin page's links", () => {
  it("a link to another admin list keeps you on the site you signed in on", () => {
    expect(onThisSite("http://backend.example/admin/review/list?page=2", backend)).toBe("/api/admin/review/list?page=2");
  });

  it("a link to somewhere else is left alone", () => {
    expect(onThisSite("https://example.com/page", backend)).toBe("https://example.com/page");
    expect(onThisSite("#", backend)).toBe("#");
  });
});
