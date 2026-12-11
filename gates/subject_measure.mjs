// Which real assets are on screen in each beat's page, at the beat's midpoint, and how much of the frame they cover.
import fs from "node:fs";
import path from "node:path";
import {createRequire} from "node:module";
const require = createRequire("/home/sandbox/.local/");
const puppeteer = require("puppeteer-core");

const dir = path.resolve(process.argv[2]);
const browser = await puppeteer.launch({executablePath: "/usr/bin/google-chrome-stable", headless: "new",
  args: ["--no-sandbox", "--disable-gpu", "--hide-scrollbars"]});
const page = await browser.newPage();
await page.setViewport({width: 1080, height: 1920, deviceScaleFactor: 1});
const out = {};
for (const name of fs.readdirSync(dir).filter(n => /^scene-\d+\.html$/.test(n)).sort()) {
  await page.goto("file://" + path.join(dir, name), {waitUntil: "load"});
  await page.evaluate(() => document.fonts.ready);
  out[name] = await page.evaluate(() => {
    const root = document.getElementById("root");
    const dur = window.SCENE_DUR || 6;
    const tl = (window.__timelines || {})[root.dataset.compositionId];
    if (tl) { try { tl.seek(dur * 0.5); } catch (e) {} }
    const rows = [];
    document.querySelectorAll("#root img, #root video, #root [style*='background-image']").forEach(el => {
      const cs = getComputedStyle(el);
      if (cs.visibility === "hidden" || parseFloat(cs.opacity) < 0.05) return;
      const r = el.getBoundingClientRect();
      if (r.width < 40 || r.height < 40) return;
      const src = el.currentSrc || el.src || (cs.backgroundImage.match(/url\("?([^")]+)"?\)/) || [])[1] || "";
      rows.push({src: src, cover: (r.width * r.height) / (1080 * 1920),
                 x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height)});
    });
    return rows;
  });
}
await browser.close();
process.stdout.write(JSON.stringify(out));
