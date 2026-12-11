// Every visible box in a scene at a named time, with its font size. The grid gate needs real boxes, not CSS text.
// argv: compositions dir, JSON file of [{scene, time}] -> [{scene, time, boxes:[{sel, x, y, w, h, font, opacity}]}]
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
const page = await browser.newPage();
await page.setRequestInterception(true);
page.on("request", (req) => {
  if (req.url().endsWith("vendor/gsap.min.js")) {
    req.respond({status: 200, contentType: "application/javascript", body: fs.readFileSync(gsapPath)});
  } else req.continue();
});
await page.setViewport({width: 1080, height: 1920, deviceScaleFactor: 1});
const out = [];
let loaded = "";
for (const j of jobs) {
  if (loaded !== j.scene) {
    await page.goto("file://" + path.join(dir, j.scene), {waitUntil: "load"});
    await page.evaluate(() => document.fonts.ready);
    loaded = j.scene;
  }
  const boxes = await page.evaluate((t) => {
    const root = document.getElementById("root");
    const tl = (window.__timelines || {})[root.dataset.compositionId];
    if (tl) { try { tl.seek(t); } catch (e) {} }
    const res = [];
    for (const el of root.querySelectorAll("*")) {
      const r = el.getBoundingClientRect();
      const cs = getComputedStyle(el);
      if (r.width < 1 || r.height < 1) continue;
      if (+cs.opacity < 0.05 || cs.visibility === "hidden") continue;
      if (el.tagName === "IMG") continue;
      const sel = el.id ? "#" + el.id : el.tagName.toLowerCase() + (el.className && typeof el.className === "string"
        ? "." + el.className.trim().split(/\s+/).filter(c => c !== "clip" && c !== "beat").join(".") : "");
      res.push({sel, x: +r.x.toFixed(1), y: +r.y.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1),
                font: parseFloat(cs.fontSize), leaf: el.children.length === 0,
                text: el.children.length === 0 ? (el.textContent || "").trim().slice(0, 24) : ""});
    }
    return res;
  }, j.time);
  out.push({scene: j.scene, time: j.time, boxes});
}
await browser.close();
console.log(JSON.stringify(out));
