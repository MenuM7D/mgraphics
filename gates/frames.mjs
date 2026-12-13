// Render one composition to a PNG sequence: argv scene dur fps outdir [w h]
import fs from "node:fs"; import path from "node:path"; import {launchWithRetry, puppeteer, CHROME} from "./puppeteer.mjs";
const [scene, durS, fpsS, outdir] = process.argv.slice(2);
const dir = "/downloads/mgraphics/projects/pilot_20s/build/hf/compositions";
const dur = parseFloat(durS), fps = parseInt(fpsS, 10);
fs.mkdirSync(outdir, {recursive: true});
const b = await launchWithRetry({executablePath: CHROME, headless: "new",
  args: ["--no-sandbox","--disable-gpu","--hide-scrollbars","--font-render-hinting=none","--force-device-scale-factor=1"]});
const p = await b.newPage();
await p.setViewport({width: 1080, height: 1920, deviceScaleFactor: 1});
await p.goto("file://" + path.join(dir, scene), {waitUntil: "load"});
await p.evaluate(() => document.fonts.ready);
await new Promise(r => setTimeout(r, 600));
const n = Math.round(dur * fps);
for (let i = 0; i < n; i++) {
  const t = i / fps;
  await p.evaluate((tt) => { const root = document.getElementById("root");
    const tl = (window.__timelines || {})[root.dataset.compositionId]; tl.seek(tt); }, t);
  await p.screenshot({path: path.join(outdir, String(i).padStart(4, "0") + ".png")});
}
console.log("frames " + n);
await b.close();
