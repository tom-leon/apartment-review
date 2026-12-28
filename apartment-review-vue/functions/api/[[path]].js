// Passes /api/* on to the backend, so the browser talks to one site only and keeps
// sending the sign-in cookie. BACKEND_URL is set on the Pages project (infra/index.ts).
export async function onRequest({ request, env }) {
  const url = new URL(request.url);
  const path = url.pathname.replace(/^\/api/, "");
  const response = await fetch(new Request(env.BACKEND_URL + path + url.search, request));
  if (!path.startsWith("/admin") || !response.headers.get("content-type")?.startsWith("text/html")) return response;

  // The admin page writes the backend's own address into its links and styles, where the
  // sign-in cookie is not sent: point them back at this site.
  const keepHere = (attribute) => ({
    element: (element) => element.setAttribute(attribute, onThisSite(element.getAttribute(attribute), env.BACKEND_URL)),
  });
  return new HTMLRewriter().on("[href]", keepHere("href")).on("[src]", keepHere("src")).transform(response);
}

/** "http://<backend>/admin/user/list" → "/api/admin/user/list"; any other address stays as it is. */
export function onThisSite(address, backendUrl) {
  const [, host, path] = address.match(/^https?:\/\/([^/]+)(\/.*)$/) ?? [];
  return host === new URL(backendUrl).host ? `/api${path}` : address;
}
