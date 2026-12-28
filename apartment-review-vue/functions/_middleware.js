// Runs before every page is sent, not for the built files (public/_routes.json).
const SITE = "https://nobsrent.com.au";
// The same site under other names. They send people on, so Google lists it under one.
const OTHER_NAMES = ["apartment-review.pages.dev", "www.nobsrent.com.au"];
// The pages in src/router/index.ts. Rentals answer for themselves: rental/[slug].js.
const PAGES = ["/", "/my-reviews", "/about", "/terms", "/privacy", "/contact"];

export async function onRequest({ request, next }) {
  const { hostname, pathname, search } = new URL(request.url);
  // Only pages move: a tab still open on the old address can go on calling the API there.
  if (pathname.startsWith("/api/")) return next();
  if (OTHER_NAMES.includes(hostname)) return Response.redirect(SITE + pathname + search, 301);

  const answer = await next();
  if (answer.status !== 200 || !answer.headers.get("Content-Type")?.startsWith("text/html")) return answer;

  // Cloudflare sends the site's one page file for any address, also for one without a page.
  const path = pathname.replace(/\/$/, "") || "/";
  const found = PAGES.includes(path) || /^\/rental\/[^/]+$/.test(path);
  const page = new Response(answer.body, { status: found ? 200 : 404, headers: answer.headers });
  // The address Google should list the page under, whatever is behind a "?" or a last "/".
  if (found) page.headers.set("Link", `<${SITE}${path}>; rel="canonical"`);
  return page;
}
