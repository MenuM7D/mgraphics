import fs from "node:fs";
import path from "node:path";
import {createRequire} from "node:module";
const require = createRequire("/home/sandbox/.local/");
const puppeteer = require("puppeteer-core");

const dir = path.resolve(process.argv[2]);
const samples = Number(process.argv[3] || 5);
const browser = await puppeteer.launch({executablePath: "/usr/bin/google-chrome-stable", headless: "new",
  args: ["--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--font-render-hinting=none"]});
const gsapPath = path.join(dir, "..", "vendor", "gsap.min.js");
// the compositions reference vendor/gsap.min.js relative to the build root; a bare file:// load cannot resolve it, and
// without it the page throws and every measurement is of frame 0
const serveGsap = async (page) => {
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
  await page.goto("file://" + path.join(dir, name), {waitUntil: "load"});
  await page.evaluate(() => document.fonts.ready);
  out[name] = await page.evaluate((samples) => {
    const root = document.getElementById("root");
    const dur = window.SCENE_DUR || 6;
    const tl = (window.__timelines || {})[root.dataset.compositionId];
    const ctx = document.createElement("canvas").getContext("2d");
    const frames = [];
    const times = [];
    for (let i = 0; i < samples; i++) times.push(+(dur * (0.08 + 0.92 * i / Math.max(1, samples - 1))).toFixed(3));
    for (const t of times) {
      if (tl) { try { tl.seek(t); } catch (e) {} }
      const rows = [];
      document.querySelectorAll("#root *").forEach(el => {
        if (el.children.length) return;
        const txt = (el.textContent || "").trim();
        if (txt.length < 2) return;
        const cs = getComputedStyle(el);
        if (cs.visibility === "hidden" || parseFloat(cs.opacity) < 0.05) return;
        const r = document.createRange();
        r.selectNodeContents(el);
        const rs = Array.from(r.getClientRects()).filter(b => b.width > 1 && b.height > 1);
        if (!rs.length) return;
        let x0 = Math.min(...rs.map(b => b.left)), y0 = Math.min(...rs.map(b => b.top));
        let x1 = Math.max(...rs.map(b => b.right)), y1 = Math.max(...rs.map(b => b.bottom));
        ctx.font = cs.fontStyle + " " + cs.fontWeight + " " + cs.fontSize + " " + cs.fontFamily;
        const mt = ctx.measureText(txt);
        if (isFinite(mt.actualBoundingBoxAscent)) {
          const ih = mt.actualBoundingBoxAscent + mt.actualBoundingBoxDescent;
          const baseline = y0 + (y1 - y0 - ih) / 2 + mt.actualBoundingBoxAscent;
          y0 = Math.max(y0, baseline - mt.actualBoundingBoxAscent);
          y1 = Math.min(y1, baseline + mt.actualBoundingBoxDescent);
          const iw = mt.actualBoundingBoxLeft + mt.actualBoundingBoxRight;
          if (iw > 0 && iw < (x1 - x0)) x1 = x0 + iw;
        }
        let clip = null;
        let p = el.parentElement, hops = 0;
        while (p && p.id !== "root" && hops < 6) {
          const ps = getComputedStyle(p);
          if (ps.overflow !== "visible" || ps.overflowX !== "visible" || ps.overflowY !== "visible") {
            const pr = p.getBoundingClientRect();
            const bx = parseFloat(ps.borderLeftWidth) || 0, by = parseFloat(ps.borderTopWidth) || 0;
            const left = pr.left + bx, top = pr.top + by;
            const right = pr.right - (parseFloat(ps.borderRightWidth) || 0);
            const bottom = pr.bottom - (parseFloat(ps.borderBottomWidth) || 0);
            const cut = {sel: p.id ? "#" + p.id : p.tagName.toLowerCase() + "." + (p.className || "").split(" ")[0],
                         top: Math.max(0, top - y0), bottom: Math.max(0, y1 - bottom),
                         left: Math.max(0, left - x0), right: Math.max(0, x1 - right)};
            if (!clip || Math.max(cut.top, cut.bottom, cut.left, cut.right) > Math.max(clip.top, clip.bottom, clip.left, clip.right)) clip = cut;
          }
          p = p.parentElement; hops++;
        }
        rows.push({sel: el.id ? "#" + el.id : el.tagName.toLowerCase() + "." + (el.className || "").split(" ")[0],
                   text: txt.slice(0, 26), size: cs.fontSize, lineHeight: cs.lineHeight,
                   x: x0, y: y0, w: x1 - x0, h: y1 - y0, clip: clip});
      });
      frames.push({t: t, boxes: rows});
    }
    return frames;
  }, samples);
}
await browser.close();
process.stdout.write(JSON.stringify(out));
