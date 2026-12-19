// Answers /sitemap.xml: the list of pages Google is asked to read. The home page, About,
// and one line per reviewed rental, whose page addresses come from the backend.
// BACKEND_URL is set on the Pages project (infra/index.ts).
export async function onRequest({ request, env }) {
  const backend = await fetch(env.BACKEND_URL + "/apartments/slugs");
  // No list at all is better than a list without the rentals: Google asks again later.
  if (!backend.ok) return new Response("The list is unavailable right now", { status: 503 });

  const site = new URL(request.url).origin;
  const pages = ["/", "/about", ...(await backend.json()).map((slug) => `/rental/${slug}`)];
  const lines = pages.map((page) => `  <url><loc>${site}${page}</loc></url>`);
  return new Response(
    `<?xml version="1.0" encoding="UTF-8"?>\n` +
      `<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${lines.join("\n")}\n</urlset>\n`,
    { headers: { "Content-Type": "application/xml" } },
  );
}
