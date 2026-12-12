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

export {puppeteer, CHROME};
