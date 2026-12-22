// Render one composition to a PNG sequence: argv scene dur fps outdir [w h]
//
// The scene may be an absolute path (a caller that knows where its page is) or a bare name (a HyperFrames composition
// inside the default directory). A page that defines window.setTime is seeked through it; a HyperFrames page is
// seeked through its timeline. Nothing here crashes on a missing file: it says which path it resolved to and exits
// with a code that names the reason.
import fs from "node:fs";
import {resolveScene} from "./scene-path.mjs";

const DEFAULT_DIR = "/downloads/mgraphics/projects/pilot_20s/build/hf/compositions";
const [scene, durS, fpsS, outdir, wS, hS] = process.argv.slice(2);
if (!scene || !durS || !fpsS || !outdir) {
  console.error("USAGE: node gates/frames.mjs <scene.html | absolute path> <dur> <fps> <outdir> [width height]");
  process.exit(64);
}
const {file, how} = resolveScene(scene, DEFAULT_DIR);
if (!fs.existsSync(file)) {
  console.error("SCENE NOT FOUND: " + file);
  console.error("  resolved from " + JSON.stringify(scene) + " (" + how + ")");
  console.error("  nothing was rendered");
  process.exit(66);
}
// the browser is loaded only once there is a page to render: a wrong path is answered without needing puppeteer,
// which is also what makes this branch testable on a machine that has no browser installed
const {launchWithRetry, puppeteer, CHROME} = await import("./puppeteer.mjs");
const dur = parseFloat(durS), fps = parseInt(fpsS, 10);
const width = parseInt(wS || "1080", 10), height = parseInt(hS || "1920", 10);
fs.mkdirSync(outdir, {recursive: true});
const b = await launchWithRetry({executablePath: CHROME, headless: "new",
  args: ["--no-sandbox","--disable-gpu","--hide-scrollbars","--font-render-hinting=none","--force-device-scale-factor=1"]});
const p = await b.newPage();
await p.setViewport({width, height, deviceScaleFactor: 1});
await p.goto("file://" + file, {waitUntil: "load"});
await p.evaluate(() => document.fonts.ready);
await new Promise(r => setTimeout(r, 600));
const seek = await p.evaluate(() => {
  if (typeof window.setTime === "function") return "setTime";
  const root = document.getElementById("root");
  if (root && (window.__timelines || {})[root.dataset.compositionId]) return "timeline";
  return "";
});
if (!seek) {
  console.error("PAGE CANNOT BE SEEKED: " + file);
  console.error("  it defines neither window.setTime nor a __timelines entry for #root, so there is no time to render");
  await b.close();
  process.exit(65);
}
const n = Math.round(dur * fps);
for (let i = 0; i < n; i++) {
  const t = i / fps;
  await p.evaluate((tt, how) => {
    if (how === "setTime") { window.setTime(tt); return; }
    const root = document.getElementById("root");
    window.__timelines[root.dataset.compositionId].seek(tt);
  }, t, seek);
  // optimizeForSpeed makes the PNG encoder spend its time on speed instead of on ratio. PNG is lossless either way,
  // so the pixels are the same pixels: the flag changes how many bytes they take to write, not what they are.
  await p.screenshot({path: `${outdir}/${String(i).padStart(4, "0")}.png`, type: "png", optimizeForSpeed: true});
}
console.log("frames " + n + " from " + file);
await b.close();
