// usage:
//  node render.mjs shot <url|file> <out.png> <w> <h> [t] [scale]
//  node render.mjs frames <file.svg> <outdir> <w> <h> <dur> <fps>
//  node render.mjs page <file.html> <out.png> <w> [t]
import { chromium } from "/workspace/gh-readme-work/node_modules/playwright-core/index.mjs";
import { mkdirSync } from "node:fs";
import path from "node:path";
const [mode, src, out, w, h, a5, a6] = process.argv.slice(2);
const url = src.startsWith("http") ? src : "file://" + path.resolve(src);
const browser = await chromium.launch({ executablePath: "/usr/bin/google-chrome", args: ["--no-sandbox", "--font-render-hinting=none"] });
const seek = async (page, t) => page.evaluate((t) => {
  const r = document.documentElement;
  if (r.pauseAnimations) { r.pauseAnimations(); r.setCurrentTime(t); }
  document.querySelectorAll("svg").forEach(s => { if (s.pauseAnimations) { s.pauseAnimations(); s.setCurrentTime(t); } });
  document.getAnimations().forEach(an => { an.pause(); an.currentTime = t * 1000; });
}, t);
if (mode === "shot") {
  const page = await browser.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: +(a6 || 1) });
  await page.goto(url); await page.waitForTimeout(300);
  await seek(page, +(a5 || 0)); await page.waitForTimeout(50);
  await page.screenshot({ path: out, omitBackground: true });
} else if (mode === "frames") {
  const [dur, fps] = [+a5, +a6]; mkdirSync(out, { recursive: true });
  const page = await browser.newPage({ viewport: { width: +w, height: +h } });
  await page.goto(url); await page.waitForTimeout(300);
  const n = Math.round(dur * fps);
  for (let i = 0; i < n; i++) { await seek(page, i / fps); await page.screenshot({ path: `${out}/f${String(i).padStart(4, "0")}.png` }); }
} else if (mode === "pageseek") {
  const page = await browser.newPage({ viewport: { width: +w, height: 900 }, deviceScaleFactor: 1 });
  await page.goto(url, { waitUntil: "networkidle", timeout: 90000 }).catch(() => {});
  await page.waitForTimeout(2500);
  await page.evaluate(async () => {
    const T = { "banner": 6, "ascii-transcoder": 8.5, "ascii-pal-s": 3, "ascii-index": 3.6, "ascii-contact-sheet": 16, "terminal": 12, "skills": 4, "snake-preview": 9, "status": 3, "divider": 4 };
    const imgs = [...document.querySelectorAll("img")].filter(i => /\.svg$/.test(i.getAttribute("src") || ""));
    await Promise.all(imgs.map(img => new Promise(res => {
      const r = img.getBoundingClientRect(); if (!r.width) return res();
      const o = document.createElement("object"); o.type = "image/svg+xml"; o.data = img.src;
      o.style.width = r.width + "px"; o.style.height = r.height + "px"; o.style.display = "inline-block"; o.style.verticalAlign = "middle";
      const name = img.src.split("/").pop().replace(".svg", "");
      const t = T[name] ?? (name.startsWith("card-") ? 7 : name.startsWith("h-") ? 4 : 5);
      o.onload = () => { try { const d = o.contentDocument; const s = d.documentElement; s.pauseAnimations && (s.pauseAnimations(), s.setCurrentTime(t));
        d.getAnimations().forEach(a => { a.pause(); a.currentTime = t * 1000; }); } catch (e) {} res(); };
      setTimeout(res, 4000); img.replaceWith(o);
    })));
  });
  await page.waitForTimeout(+(h || 3000));
  await page.screenshot({ path: out, fullPage: true });
} else if (mode === "page") {
  const page = await browser.newPage({ viewport: { width: +w, height: 900 }, deviceScaleFactor: 1 });
  await page.goto(url, { waitUntil: "networkidle", timeout: 60000 }).catch(() => {});
  await page.waitForTimeout(1500);
  // seek every embedded animated svg: they're <img>, can't seek; wait real time instead
  await page.waitForTimeout(+(h || 6000));
  await page.screenshot({ path: out, fullPage: true });
}
await browser.close();
