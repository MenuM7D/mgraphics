// Where puppeteer and a browser are, for every measurer in this directory.
//
// The measurers are ES modules, so they import. They used to require() puppeteer-core through a hard-coded prefix,
// which is two bugs in one line: require() of an ES module fails on any node old enough to refuse it, and a single
// prefix only holds on the machine it was written on. Here the module is resolved from a list of places and imported
// by its resolved path, and the browser is the first of the usual names that exists.
import {createRequire} from "node:module";
import {pathToFileURL} from "node:url";
import fs from "node:fs";
import path from "node:path";

const bases = [import.meta.url];
if (process.env.MG_NODE_PREFIX) bases.push(pathToFileURL(path.join(process.env.MG_NODE_PREFIX, "noop.js")).href);
bases.push(pathToFileURL("/home/sandbox/.local/noop.js").href);

const tried = [];
let puppeteer = null;
for (const base of bases) {
  try {
    const resolved = createRequire(base).resolve("puppeteer-core");
    const mod = await import(pathToFileURL(resolved).href);
    puppeteer = mod.default ?? mod;
    tried.push(resolved);
    break;
  } catch (e) {
    tried.push(String((e && e.message) || e).split("\n")[0]);
  }
}
if (!puppeteer) throw new Error("no puppeteer-core. Tried: " + tried.join(" | "));

const chromeNames = [process.env.MG_CHROME, "/usr/bin/google-chrome-stable", "/usr/bin/google-chrome",
  "/usr/bin/chromium", "/usr/bin/chromium-browser"].filter(Boolean);
let CHROME = null;
for (const c of chromeNames) if (fs.existsSync(c)) { CHROME = c; break; }
if (!CHROME) throw new Error("no chrome. Tried: " + chromeNames.join(", "));

// Launching the browser is the one thing that fails on a cold runner: the first boot in a step can lose its race with
// the container's own start-up, and every measurer in this directory boots its own. The retry lives here, once, so no
// measurer can be the one that forgot it.
//
// MG_CHROME_FAIL_ATTEMPTS is a diagnostic, default 0: it makes the first N launches fail on purpose so the retry can be
// proved instead of assumed. Nothing sets it in a real run.
const BACKOFF_MS = [1000, 3000, 7000];

function clearStuckChrome() {
  // A half-started browser leaves its temporary profile behind, and the next attempt can trip over it. Only those
  // directories are removed: killing processes by name is not safe here, because the command line of the step that
  // runs this can contain the browser's own name and the step would kill itself.
  try {
    const {execSync} = createRequire(import.meta.url)("node:child_process");
    execSync("rm -rf /tmp/puppeteer_dev_chrome_profile-* 2>/dev/null || true", {stdio: "ignore"});
  } catch (e) { /* cleanup is best effort: the retry still runs */ }
}

export async function launchWithRetry(options = {}) {
  const failFirst = Number(process.env.MG_CHROME_FAIL_ATTEMPTS || 0);
  let last = null;
  for (let attempt = 1; attempt <= 3; attempt++) {
    if (attempt > 1) clearStuckChrome();
    try {
      if (attempt <= failFirst) throw new Error("simulated launch failure (MG_CHROME_FAIL_ATTEMPTS=" + failFirst + ")");
      const browser = await puppeteer.launch({executablePath: CHROME, headless: "new", ...options});
      if (attempt > 1) console.error("chrome: started on attempt " + attempt);
      return browser;
    } catch (e) {
      last = e;
      console.error("chrome: attempt " + attempt + " of 3 failed: " + String((e && e.message) || e).split("\n")[0]);
      if (attempt < 3) await new Promise(r => setTimeout(r, BACKOFF_MS[attempt - 1]));
    }
  }
  throw new Error("chrome did not start after 3 attempts: " + String((last && last.message) || last).split("\n")[0]);
}

export {puppeteer, CHROME};
