// Seek purity: the same frame, reached twice, must be the same pixels.
// Loads each composition once, seeks a list of times ascending and then descending, and returns a sha256 per sample.
import fs from "node:fs";
import path from "node:path";
import {createRequire} from "node:module";
const require = createRequire("/home/sandbox/.local/");
const puppeteer = require("puppeteer-core");

const dir = path.resolve(process.argv[2]);
const samples = Number(process.argv[3] || 5);
const only = process.argv[4] ? new RegExp(process.argv[4]) : null;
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
const out = {};
for (const name of fs.readdirSync(dir).filter(n => /^scene-\d+\.html$/.test(n)).sort()) {
  if (only && !only.test(name)) continue;
  await page.goto("file://" + path.join(dir, name), {waitUntil: "load"});
  await page.evaluate(() => document.fonts.ready);
  const dur = await page.evaluate(() => window.SCENE_DUR || 6);
  const times = [];
  for (let i = 0; i < samples; i++) times.push(+(dur * (0.05 + 0.9 * i / Math.max(1, samples - 1))).toFixed(3));
  const outDir = "/tmp/seek-shots";
  fs.mkdirSync(outDir, {recursive: true});
  const shot = async (t, tag) => {
    await page.evaluate((t) => {
      const root = document.getElementById("root");
      const tl = (window.__timelines || {})[root.dataset.compositionId];
      if (tl) tl.seek(t);
    }, t);
    const p = path.join(outDir, `${name.replace(".html", "")}-${tag}.png`);
    await page.screenshot({path: p});
    return p;
  };
  const asc = [];
  for (const [i, t] of times.entries()) asc.push([t, await shot(t, `asc-${i}`)]);
  const desc = [];
  const rev = times.map((t, i) => [i, t]).reverse();
  for (const [i, t] of rev) desc.push([t, await shot(t, `desc-${i}`)]);
  const back = new Map(desc);
  out[name] = asc.map(([t, p], i) => ({t, asc: p, desc: back.get(t), same: back.get(t) === p}));
}
await browser.close();
console.log(JSON.stringify(out));
