// Passes /api/* on to the backend, so the browser talks to one site only and keeps
// sending the sign-in cookie. BACKEND_URL is set on the Pages project (infra/index.ts).
export function onRequest({ request, env }) {
  const url = new URL(request.url);
  const path = url.pathname.replace(/^\/api/, "");
  return fetch(new Request(env.BACKEND_URL + path + url.search, request));
}
