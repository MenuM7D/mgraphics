// Warm the browser before any gate is measured.
//
// On a cold runner the very first launch in a step can lose its race with the container starting up, and that one
// failure used to take the whole coverage run with it. This opens and closes one browser - with the same retry every
// measurer uses - so the gates start against a browser that has already booted once in this step.
import {launchWithRetry} from "./puppeteer.mjs";

const browser = await launchWithRetry({args: ["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"]});
await browser.close();
console.log("chrome: warm-up ok");
