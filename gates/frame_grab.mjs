// One frame of one scene at a named time, as a PNG. The cheap way to prove a change did not move a pixel:
// grab the same frames before and after, then diff.
// argv: compositions dir, scene file, comma-separated times, output dir
import fs from "node:fs";
import path from "node:path";
import {createRequire} from "node:module";
const require = createRequire("/home/sandbox/.local/");
const puppeteer = require("puppeteer-core");

const dir = path.resolve(process.argv[2]);
const scene = process.argv[3];
const times = process.argv[4].split(",").map(Number);
const outDir = process.argv[5];
fs.mkdirSync(outDir, {recursive: true});
const browser = await puppeteer.launch({executablePath: "/usr/bin/google-chrome-stable", headless: "new",
  args: ["--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--font-render-hinting=none", "--force-device-scale-factor=1"]});
const gsapPath = path.join(dir, "..", "vendor", "gsap.min.js");
const page = await browser.newPage();
// the composition references vendor/gsap.min.js relative to the build root, which a bare file:// load cannot resolve
await page.setRequestInterception(true);
page.on("request", (req) => {
  if (req.url().endsWith("vendor/gsap.min.js")) {
    req.respond({status: 200, contentType: "application/javascript", body: fs.readFileSync(gsapPath)});
  } else req.continue();
});
await page.setViewport({width: 1080, height: 1920, deviceScaleFactor: 1});
await page.goto("file://" + path.join(dir, scene), {waitUntil: "load"});
await page.evaluate(() => document.fonts.ready);
const written = [];
for (const t of times) {
  await page.evaluate((tt) => {
    const root = document.getElementById("root");
    const tl = (window.__timelines || {})[root.dataset.compositionId];
    if (tl) { try { tl.seek(tt); } catch (e) {} }
    return new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  }, t);
  const name = scene.replace(/\.html$/, "") + "-t" + t.toFixed(2) + ".png";
  await page.screenshot({path: path.join(outDir, name), type: "png"});
  written.push(name);
}
await browser.close();
console.log(JSON.stringify({written, dir: outDir}));
