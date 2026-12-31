import airportsHandler from "../api/airports.js";
import cheapestDatesHandler from "../api/cheapest-dates.js";

const REDIRECTS = new Map([
  ["/tirumala-darshan-package-from-ambur", "/tirumala-darshan-tickets"],
  ["/tirumala-darshan-booking", "/tirumala-darshan-tickets"],
  ["/tirupati-from-chennai-bengaluru-vellore", "/tirumala-darshan-tickets"],
  ["/waitlist-tirumala", "/tirumala-darshan-tickets"],
  ["/jain-tirth-yatra-packages", "/holiday-packages"],
  ["/jain-pilgrimage-india-for-nri", "/holiday-packages"],
  ["/dubai-budget-from-chennai", "/dubai-tour-package-from-chennai"],
  ["/thailand-30-day-visa-free", "/visa-free-countries-indian-passport"],
  ["/rti-drafts", "/visa-help"],
  ["/read/feed.xml", "/read"],
]);
const REAL_HOSTS = new Set(["sjtravel.in", "www.sjtravel.in"]);

async function callApi(handler, request, env) {
  if (request.method !== "GET" && request.method !== "HEAD") {
    return new Response("Method not allowed", { status: 405, headers: { Allow: "GET, HEAD" } });
  }
  const headers = new Headers();
  let status = 200, body = "";
  const res = {
    setHeader(k, v) { headers.set(k, v); return res; },
    status(n) { status = n; return res; },
    json(v) { body = JSON.stringify(v); return res; },
  };
  const prev = globalThis.process;
  globalThis.process = { env };
  try { await handler({ url: request.url, method: request.method }, res); }
  finally { globalThis.process = prev; }
  return new Response(request.method === "HEAD" ? null : body, { status, headers });
}

function addHeaders(response, url) {
  const headers = new Headers(response.headers);
  headers.set("X-Content-Type-Options", "nosniff");
  headers.set("X-Frame-Options", "SAMEORIGIN");
  headers.set("Referrer-Policy", "strict-origin-when-cross-origin");
  headers.set("Permissions-Policy", "camera=(), microphone=(), geolocation=()");
  headers.set("Strict-Transport-Security", "max-age=63072000; includeSubDomains");
  if (!REAL_HOSTS.has(url.hostname.toLowerCase())) headers.set("X-Robots-Tag", "noindex");
  return new Response(response.body, { status: response.status, statusText: response.statusText, headers });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.hostname === "sjtravel.in") {
      url.hostname = "www.sjtravel.in";
      return Response.redirect(url.toString(), 308);
    }
    const dest = REDIRECTS.get(url.pathname);
    if (dest) { url.pathname = dest; return Response.redirect(url.toString(), 308); }
    if (url.pathname === "/api/airports") return addHeaders(await callApi(airportsHandler, request, env), url);
    if (url.pathname === "/api/cheapest-dates") return addHeaders(await callApi(cheapestDatesHandler, request, env), url);
    if (url.pathname.startsWith("/api/")) return addHeaders(new Response("Not found", { status: 404 }), url);
    const asset = await env.ASSETS.fetch(request);
    if (url.pathname.startsWith("/downloads/")) {
      const headers = new Headers(asset.headers);
      const name = url.pathname.split("/").pop() || "download";
      if (name.endsWith(".pdf")) headers.set("Content-Type", "application/pdf");
      if (name.endsWith(".docx")) headers.set("Content-Type", "application/vnd.openxmlformats-officedocument.wordprocessingml.document");
      if (asset.ok) headers.set("Content-Disposition", `attachment; filename="${name}"`);
      return addHeaders(new Response(asset.body, { status: asset.status, statusText: asset.statusText, headers }), url);
    }
    return addHeaders(asset, url);
  },
};
