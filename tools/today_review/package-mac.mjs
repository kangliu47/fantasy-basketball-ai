import { cp, mkdir, readFile, writeFile } from "node:fs/promises";
import { join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const tools = fileURLToPath(new URL(".", import.meta.url));
const dist = resolve(tools, "../../frontend/dist/fantasy-workspace/browser");
const { buildId } = JSON.parse(
  await readFile(join(dist, "build-info.json"), "utf8"),
);
const bundle = resolve(process.argv[2] ?? "Fantasy Basketball Review.app");
const contents = join(bundle, "Contents");
const resources = join(contents, "Resources");
const binary = join(contents, "MacOS");
const bundleId = "local.fantasy-basketball-ai.today-review";
const url = "http://127.0.0.1:8794";
const shellQuote = (argument) => "'" + argument.replaceAll("'", "'\\''") + "'";

await mkdir(bundle);
await mkdir(resources, { recursive: true });
await mkdir(binary);
await cp(dist, join(resources, "browser"), { recursive: true });
for (const name of ["server.mjs", "fixture.mjs"]) {
  await cp(join(tools, name), join(resources, name));
}
await writeFile(
  join(contents, "Info.plist"),
  `<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "https://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleIdentifier</key><string>${bundleId}</string>
  <key>CFBundleName</key><string>Fantasy Basketball Review</string>
  <key>CFBundleDisplayName</key><string>Fantasy Basketball Review</string>
  <key>CFBundleExecutable</key><string>FantasyBasketballReview</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleVersion</key><string>1</string>
  <key>LSUIElement</key><true/>
</dict></plist>
`,
);
await writeFile(
  join(binary, "FantasyBasketballReview"),
  `#!/bin/sh
set -eu
resources="$(dirname "$0")/../Resources"
node=${shellQuote(process.execPath)}
url=${shellQuote(url)}
identity=${shellQuote(`fantasy-today-review ${buildId}`)}
if [ ! -x "$node" ]; then
  node='/Applications/ChatGPT.app/Contents/Resources/node'
fi

review_ready() {
  [ "$(/usr/bin/curl --noproxy '*' --fail --silent --max-time 1 "$url/__today_review/version")" = "$identity" ]
}

if ! review_ready; then
  /usr/bin/nohup "$node" "$resources/server.mjs" </dev/null >/dev/null 2>&1 &
  for attempt in 1 2 3 4 5 6 7 8 9 10; do
    review_ready && break
    /bin/sleep 0.3
  done
fi
if review_ready; then
  exec /usr/bin/open "$url/"
fi
/usr/bin/osascript -e 'display alert "Fantasy Basketball Review could not start" message "The review runtime is unavailable or port 8794 is already in use."' >/dev/null
exit 1
`,
  { mode: 0o755 },
);
console.log(bundle);
