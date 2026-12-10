// full-page screenshot; animated SVG <img>s are swapped for <object>s and seeked to a telling moment
import { chromium } from '/workspace/gh-readme-work/node_modules/playwright-core/index.mjs';
const [url, out, theme] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const p = await b.newPage({ viewport: { width: 940, height: 1000 }, colorScheme: theme });
await p.goto(url, { waitUntil: 'networkidle', timeout: 120000 }).catch(() => {});
await p.waitForTimeout(1500);
await p.evaluate(async () => {
  const T = { 'ascii-hero': 9, 'ascii-avatar': 9, 'ascii-name-art': 9, 'ascii-snake': 7.5, skills: 4, 'frame-top': 3, 'frame-bottom': 3, divider: 3, 'header-light': 5, 'header-dark': 5, 'skills-light': 4, 'skills-dark': 4, 'ascii-name-light': 11, 'ascii-name-dark': 11, 'ascii-snake-light': 7.5, 'ascii-snake-dark': 7.5, 'frame-top-light': 4, 'frame-top-dark': 4, 'frame-bottom-light': 4, 'frame-bottom-dark': 4, 'divider-light': 3, 'divider-dark': 3, 'hud-light': 6, 'hud-dark': 6, 'vm-pipeline': 4, 'vm-track': 9, 'vm-numbers': 3, 'dyno-rig': 6, 'conductor-chat': 6.2, 'codesweep-blocks': 9.0, 'sierra-map-light': 2.6, 'sierra-map-dark': 2.6, 'snake-light': 2, 'snake-dark': 2, 'libretto-title': 3 };
  const imgs = [...document.querySelectorAll('img')].filter(i => /\.svg$/.test(i.currentSrc || i.src));
  await Promise.all(imgs.map(img => new Promise(res => {
    const r = img.getBoundingClientRect(); if (!r.width) return res();
    const o = document.createElement('object'); o.type = 'image/svg+xml'; o.data = img.currentSrc || img.src;
    o.style.width = r.width + 'px'; o.style.height = r.height + 'px'; o.style.display = 'inline-block'; o.style.verticalAlign = 'middle'; o.style.pointerEvents = 'none'; o.style.colorScheme = 'normal';
    const name = o.data.split('/').pop().replace('.svg', '');
    const t = T[name] ?? (name.startsWith('card-') ? 4 : 3);
    o.onload = () => { try { const s = o.contentDocument.documentElement; s.pauseAnimations(); s.setCurrentTime(t);
      o.contentDocument.getAnimations().forEach(a => { a.pause(); a.currentTime = t * 1000; }); } catch (e) {} res(); };
    o.onerror = res; setTimeout(res, 8000);
    const pic = img.closest('picture'); (pic || img).replaceWith(o);
  })));
});
await p.waitForTimeout(800);
await p.screenshot({ path: out, fullPage: true });
await b.close();
