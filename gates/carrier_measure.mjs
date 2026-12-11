// Where a carrier element sits, at a named time, in its own scene.
// argv: compositions dir, JSON file of [{scene, selector, time}] -> [{x,y,w,h,opacity}]
import fs from "node:fs";
import path from "node:path";
import {createRequire} from "node:module";
const require = createRequire("/home/sandbox/.local/");
const puppeteer = require("puppeteer-core");

const dir = path.resolve(process.argv[2]);
const jobs = JSON.parse(fs.readFileSync(process.argv[3], "utf8"));
const browser = await puppeteer.launch({executablePath: "/usr/bin/google-chrome-stable", headless: "new",
  args: ["--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--font-render-hinting=none", "--force-device-scale-factor=1"]});
const gsapPath = path.join(dir, "..", "vendor", "gsap.min.js");
const serveGsap = async (page) => {
  // the compositions reference vendor/gsap.min.js relative to the build root, which a bare file:// load cannot resolve;
  // without this the page throws and every measurement is of frame 0
  await page.setRequestInterception(true);
  page.on("request", (req) => {
    if (req.url().endsWith("vendor/gsap.min.js")) {
      req.respond({status: 200, contentType: "application/javascript", body: fs.readFileSync(gsapPath)});
    } else req.continue();
  });
};
const page = await browser.newPage();
await serveGsap(page);
await page.setViewport({width: 1080, height: 1920, deviceScaleFactor: 1});
const out = [];
let loaded = "";
for (const j of jobs) {
  if (loaded !== j.scene) {
    await page.goto("file://" + path.join(dir, j.scene), {waitUntil: "load"});
    await page.evaluate(() => document.fonts.ready);
    loaded = j.scene;
  }
  const box = await page.evaluate((sel, t) => {
    const root = document.getElementById("root");
    const tl = (window.__timelines || {})[root.dataset.compositionId];
    if (tl) { try { tl.seek(t); } catch (e) {} }
    const el = document.querySelector(sel);
    if (!el) return null;
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    return {x: +r.x.toFixed(1), y: +r.y.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1),
            opacity: +cs.opacity};
  }, j.selector, j.time);
  out.push({...j, box});
}
await browser.close();
console.log(JSON.stringify(out));
