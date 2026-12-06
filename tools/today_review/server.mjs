import { createHash } from "node:crypto";
import { readFile } from "node:fs/promises";
import { createServer } from "node:http";
import { extname, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { responseFor } from "./fixture.mjs";

const loopback = "127.0.0.1";
const port = 8794;
const browser = fileURLToPath(new URL("./browser/", import.meta.url));
const { buildId } = JSON.parse(
  await readFile(resolve(browser, "build-info.json"), "utf8"),
);
const origin = `http://${loopback}:${port}`;
const identity = `fantasy-today-review ${buildId}`;
const types = {
  ".css": "text/css",
  ".js": "text/javascript",
  ".json": "application/json",
  ".svg": "image/svg+xml",
  ".txt": "text/plain",
};
const scriptPath = "/__today_review/shell.js";
const shellScript = `
  const app = document.querySelector('app-root');
  function disableExternalLinks() {
    for (const link of app.querySelectorAll('a[href]')) {
      if (link.origin === location.origin) continue;
      link.removeAttribute('href');
      link.removeAttribute('target');
      link.textContent = link.textContent.trim() + ' (disabled in demo)';
    }
  }
  new MutationObserver(disableExternalLinks).observe(app, {
    subtree: true, childList: true, attributes: true, attributeFilter: ['href'],
  });
  disableExternalLinks();
`;
const compiledIndex = await readFile(resolve(browser, "index.html"), "utf8");
// Angular emits an inline helper for its compiled stylesheet. Allow only the
// exact inline scripts packaged in the build.
const scriptHashes = Array.from(
  compiledIndex.matchAll(/<script>([\s\S]*?)<\/script>/g),
  ([, code]) => `'sha256-${createHash("sha256").update(code).digest("base64")}'`,
);
const policy = [
  "default-src 'self'",
  ["script-src 'self'", ...scriptHashes].join(" "),
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data:",
  "base-uri 'self'",
  "object-src 'none'",
  "form-action 'none'",
  "frame-ancestors 'none'",
  "sandbox allow-scripts allow-same-origin",
].join("; ");
const index = compiledIndex.replace(
  "<app-root>",
  `<aside class="showcase-banner" aria-label="Demo status" style="margin:0;border-radius:0;padding-block:5px;text-align:center">
    <strong>Synthetic review demo</strong> · Fictional league data and simulated connection
  </aside><script defer src="${scriptPath}"></script><app-root>`,
);

function readDemoState(url) {
  const mode = url.searchParams.get("mode");
  const asOf = Number(url.searchParams.get("at"));
  return {
    mode: mode === "stale" || mode === "empty" ? mode : "ready",
    asOf:
      Number.isSafeInteger(asOf) && asOf > 0 && asOf <= Date.now()
        ? asOf
        : null,
  };
}

function send(response, status, type, payload = "") {
  response.writeHead(status, { "Content-Type": type });
  response.end(payload);
}

let idle;
const server = createServer(async (request, response) => {
  response.setHeader("Cache-Control", "no-store");
  response.setHeader("Referrer-Policy", "same-origin");
  response.setHeader("X-Content-Type-Options", "nosniff");
  response.setHeader("Content-Security-Policy", policy);
  if (
    request.headers.host !== `${loopback}:${port}` ||
    !request.url?.startsWith("/")
  ) {
    return send(
      response,
      400,
      "text/plain",
      "Open the review launcher on this Mac.",
    );
  }
  const url = URL.parse(request.url, origin);
  if (url?.origin !== origin)
    return send(response, 400, "text/plain", "Invalid review URL.");
  if (request.method !== "GET") {
    response.setHeader("Allow", "GET");
    return send(
      response,
      405,
      "application/json",
      JSON.stringify({ detail: "The review demo is read-only." }),
    );
  }
  resetIdleTimer();
  if (url.pathname === "/__today_review/version") {
    return send(response, 200, "text/plain", identity);
  }
  if (url.pathname === scriptPath)
    return send(response, 200, "text/javascript", shellScript);
  if (url.pathname.startsWith("/api/")) {
    const parent = URL.parse(request.headers.referer ?? "");
    const { mode, asOf } = readDemoState(
      parent?.origin === origin ? parent : url,
    );
    const fixture = responseFor(
      url.pathname,
      url.searchParams,
      mode,
      asOf ?? Date.now(),
    );
    return fixture === undefined
      ? send(
          response,
          404,
          "application/json",
          JSON.stringify({ detail: "Outside the review demo." }),
        )
      : send(response, 200, "application/json", JSON.stringify(fixture));
  }
  if (url.pathname === "/" || url.pathname === "/index.html") {
    if (!readDemoState(url).asOf) {
      // Keep all fixture responses for this page on the same observation timestamp.
      url.searchParams.set("at", Date.now());
      response.writeHead(302, { Location: url.pathname + url.search });
      return response.end();
    }
    return send(response, 200, "text/html; charset=utf-8", index);
  }
  const file = resolve(browser, "." + url.pathname);
  const type = types[extname(file)];
  if (type && file.startsWith(resolve(browser) + sep)) {
    try {
      return send(response, 200, type, await readFile(file));
    } catch (error) {
      if (error.code !== "ENOENT" && error.code !== "EISDIR") {
        return send(
          response,
          500,
          "text/plain",
          "Could not read the review build.",
        );
      }
    }
  }
  return send(response, 404, "text/plain", "Review file unavailable.");
});

function resetIdleTimer() {
  clearTimeout(idle);
  idle = setTimeout(() => server.close(), 60 * 60 * 1000).unref();
}

server.listen(port, loopback, resetIdleTimer);
