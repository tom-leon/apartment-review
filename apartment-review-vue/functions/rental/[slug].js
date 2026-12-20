// Fills a rental's page in before it is sent, for readers that do not run the site's
// code: Google, and the link previews of chat apps. They get the address in the title
// and the reviews in the page; a browser then starts the site, which draws the same
// page over it. BACKEND_URL is set on the Pages project (infra/index.ts).
export async function onRequest({ env, params, next }) {
  const page = await next();
  let backend;
  try {
    backend = await fetch(`${env.BACKEND_URL}/apartments/by-slug/${encodeURIComponent(params.slug)}`);
  } catch {
    // The backend cannot be reached: the page still opens, unfilled.
    return page;
  }
  // No reviewed rental here: a real "not found", so Google drops the address.
  if (backend.status === 404) return new Response(page.body, { status: 404, headers: page.headers });
  if (!backend.ok) return page;

  const { title, summary, body } = filledIn(await backend.json());
  // Text and attribute values are made safe by the rewriter itself; `body` by asText below.
  return new HTMLRewriter()
    .on("title", { element: (element) => element.setInnerContent(title) })
    .on('meta[name="description"]', { element: (element) => element.setAttribute("content", summary) })
    .on('meta[property="og:title"]', { element: (element) => element.setAttribute("content", title) })
    .on('meta[property="og:description"]', { element: (element) => element.setAttribute("content", summary) })
    .on("#app", { element: (element) => element.setInnerContent(body, { html: true }) })
    .transform(page);
}

/** Whatever a reviewer typed, as plain text: nothing in it can act as part of the page. */
export function asText(typed) {
  return String(typed)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

/** "2026-12-03" → "3 Dec 2026", as the site shows it. */
function day(postedOn) {
  return new Date(postedOn).toLocaleDateString("en-AU", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  });
}

/** The words for a rental's page, from what GET /apartments/by-slug/<slug> answers. */
export function filledIn(rental) {
  // The same two lines as streetAddress and suburbOf in src/stores/apartment.ts.
  const street = rental.street ? [rental.house_number, rental.street].filter(Boolean).join(" ") : rental.display_name;
  const suburb = rental.street ? [rental.suburb ?? rental.city, rental.state, rental.postcode].filter(Boolean).join(" ") : "";
  const address = [street, suburb].filter(Boolean).join(", ");
  const count = `${rental.review_count} ${rental.review_count === 1 ? "review" : "reviews"}`;
  const score = rental.average_score === null ? "" : ` Average score ${rental.average_score} out of 100.`;

  const reviews = rental.reviews.map(
    (review) =>
      `<article><p>${asText(review.content ?? "")}</p>` +
      (review.posted_on ? `<small>Posted ${day(review.posted_on)}</small>` : "") +
      `</article>`,
  );
  return {
    title: `${address} reviews – Dear Next Tenant`,
    summary: `${count} of ${address} from people who rented there.${score}`,
    body: `<main><h1>${asText(street)}</h1><p>${asText([suburb, count].filter(Boolean).join(" · "))}</p>${reviews.join("")}</main>`,
  };
}
