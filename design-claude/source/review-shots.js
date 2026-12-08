// Takes the review screenshots in site/review/ with headless Edge or Chrome, driven over the DevTools protocol.
// No packages are needed (Node 22 or later, for its built-in WebSocket and fetch).
//
//   node design-claude/source/review-shots.js [base URL [shot name ...]]      default base: http://localhost:8767/
//
// Serve site/ first, from a server that answers Range requests (the scroll shots seek the hero clip; python's
// http.server does not). Full-page shots are taken with reduced motion emulated, so every video stays on its
// poster, and with Save-Data reported, so the home page's hero and the Technology page's comparison stay unpinned
// (reduced motion alone no longer unpins them); each run then gives the same picture. The "scroll" shots are one
// screen each, with motion allowed, taken part-way down the pinned hero and the pinned comparison.
'use strict';
const fs = require('fs');
const os = require('os');
const path = require('path');
const { spawn } = require('child_process');

const base = (process.argv[2] || 'http://localhost:8767/').replace(/\/?$/, '/');
const outDir = path.join(__dirname, '..', '..', 'site', 'review');
const PORT = 9337;

// name, page, viewport width and height, and optionally: scroll (a one-screen shot at that scroll position, motion
// allowed unless reduce is set), before (script run in the page before the shot)
const SHOTS = [
  { name: 'home-ko-1440', page: 'ko/index.html', w: 1440, h: 900 },
  { name: 'home-en-1440', page: 'index.html', w: 1440, h: 900 },
  { name: 'home-ko-390', page: 'ko/index.html', w: 390, h: 844 },
  { name: 'home-en-390', page: 'index.html', w: 390, h: 844 },
  // The home hero pinned, its clip part-way: the pieces going in between the cells, then the runaway held back
  { name: 'home-ko-1440-hero-scroll', page: 'ko/index.html', w: 1440, h: 900, scroll: 760 },
  { name: 'home-ko-1440-hero-heat-scroll', page: 'ko/index.html', w: 1440, h: 900, scroll: 1950 },
  { name: 'technology-ko-1440', page: 'ko/technology.html', w: 1440, h: 900 },
  // Technology is a title block and the pinned comparison; this is the comparison at its last stage
  { name: 'technology-ko-1440-scene-scroll', page: 'ko/technology.html', w: 1440, h: 900, scroll: 1960 },
  { name: 'product-ko-1440', page: 'ko/product.html', w: 1440, h: 900 },
  { name: 'product-ko-390', page: 'ko/product.html', w: 390, h: 844 },
  { name: 'applications-ko-1440', page: 'ko/applications.html', w: 1440, h: 900 },
  { name: 'applications-en-1440', page: 'applications.html', w: 1440, h: 900 },
  { name: 'applications-ko-390', page: 'ko/applications.html', w: 390, h: 844 },
  // The five positions with the third one chosen: the large picture has changed to the pack
  { name: 'applications-ko-1440-stage', page: 'ko/applications.html', w: 1440, h: 900, scroll: 0, reduce: true, before: "(function () { var c = document.querySelector('.scope--stage'); scrollTo(0, c.getBoundingClientRect().top + scrollY - 110); c.querySelectorAll('.scope__steps > li')[2].click(); })()" },
  { name: 'resources-ko-1440', page: 'ko/resources.html', w: 1440, h: 900 },
  { name: 'company-ko-1440', page: 'ko/company.html', w: 1440, h: 900 },
  { name: 'contact-ko-1440', page: 'ko/contact.html', w: 1440, h: 900 },
  { name: 'contact-en-390', page: 'contact.html', w: 390, h: 844 },
  { name: 'datasheet-ko-900', page: 'ko/datasheet.html', w: 900, h: 1100 },
  { name: 'menu-ko-390', page: 'ko/index.html', w: 390, h: 844, scroll: 0, reduce: true, before: "document.querySelector('.nav-toggle').click()" },
];

function browser() {
  const found = [process.env.BROWSER, 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
    'C:/Program Files/Google/Chrome/Application/chrome.exe', '/usr/bin/google-chrome', '/usr/bin/chromium',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'].find(p => p && fs.existsSync(p));
  if (!found) throw new Error('no Edge or Chrome found; set BROWSER to the path of one');
  return found;
}
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const only = process.argv.slice(3);
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'review-shots-'));
  // msImplicitSignin off: Edge otherwise signs a new profile in with the Windows account, turns sync on and opens a
  // dialog page about it. That page can still open, so the tab to drive is the blank one, by its address.
  const proc = spawn(browser(), ['--headless=new', `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`, '--hide-scrollbars',
    '--no-first-run', '--disable-sync', '--disable-features=msImplicitSignin', '--autoplay-policy=no-user-gesture-required', 'about:blank'], { stdio: 'ignore' });
  // On Windows Edge hands over to a second process, so ending `proc` leaves the browser running. It is closed over
  // the protocol instead, also when a shot fails.
  let closeBrowser = async () => {};
  try {
    let target;
    for (let i = 0; i < 60 && !target; i += 1) {
      await sleep(250);
      try { target = (await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json()).find(t => t.type === 'page' && t.url === 'about:blank'); } catch (e) { /* not up yet */ }
    }
    if (!target) throw new Error('the browser did not open its DevTools port');
    const ws = new WebSocket(target.webSocketDebuggerUrl);
    await new Promise((res, rej) => { ws.onopen = res; ws.onerror = () => rej(new Error('DevTools socket failed')); });
    let id = 0;
    const pending = new Map();
    ws.onmessage = e => {
      const m = JSON.parse(e.data);
      const p = m.id && pending.get(m.id);
      if (!p) return;
      pending.delete(m.id);
      if (m.error) p.rej(new Error(m.error.message)); else p.res(m.result);
    };
    const send = (method, params = {}) => new Promise((res, rej) => { id += 1; pending.set(id, { res, rej }); ws.send(JSON.stringify({ id, method, params })); });
    closeBrowser = () => Promise.race([send('Browser.close').catch(() => {}), sleep(3000)]);
    const run = async expression => {
      const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
      if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception ? r.exceptionDetails.exception.description : r.exceptionDetails.text);
      return r.result.value;
    };

    // What a still shot's page reads as navigator.connection: Save-Data on, which is what keeps the home page's hero
    // and the Technology page's comparison unpinned now that reduced motion does not.
    const SAVE_DATA = "Object.defineProperty(Navigator.prototype, 'connection', { configurable: true, get: function () { return { saveData: true }; } });";
    let saver = null;
    await send('Page.enable');

    fs.mkdirSync(outDir, { recursive: true });
    for (const shot of SHOTS) {
      if (only.length && !only.includes(shot.name)) continue;
      const one = shot.scroll !== undefined;
      const still = !one || !!shot.reduce;   // a shot that must hold still: posters, nothing pinned
      await send('Emulation.setDeviceMetricsOverride', { width: shot.w, height: shot.h, deviceScaleFactor: 1, mobile: shot.w < 600 });
      await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: still ? 'reduce' : 'no-preference' }] });
      if (still && !saver) saver = (await send('Page.addScriptToEvaluateOnNewDocument', { source: SAVE_DATA })).identifier;
      if (!still && saver) { await send('Page.removeScriptToEvaluateOnNewDocument', { identifier: saver }); saver = null; }
      await send('Page.navigate', { url: base + shot.page });
      for (let i = 0; i < 80 && await run('document.readyState') !== 'complete'; i += 1) await sleep(125);
      // Load the lazy images now and wait until every image is decoded (a loaded but undecoded image is captured as
      // an empty box), walk the page once for anything that waits to come on screen, then wait for the fonts.
      await run(`(async () => {
        document.querySelectorAll('img[loading="lazy"]').forEach(i => { i.loading = 'eager'; });
        await Promise.all([...document.images].map(i => Promise.race([i.decode().catch(() => 0), new Promise(r => setTimeout(r, 5000))])));
        for (let y = 0; y < document.documentElement.scrollHeight; y += innerHeight) { scrollTo(0, y); await new Promise(r => setTimeout(r, 90)); }
        await document.fonts.ready;
        scrollTo(0, ${one ? shot.scroll : 0});
        await new Promise(r => setTimeout(r, ${one ? 2200 : 400}));
      })()`);
      if (shot.before) { await run(shot.before); await sleep(500); }
      const params = { format: 'webp', quality: 84 };
      if (!one) {
        const { cssContentSize } = await send('Page.getLayoutMetrics');
        params.clip = { x: 0, y: 0, width: shot.w, height: Math.ceil(cssContentSize.height), scale: 1 };
        params.captureBeyondViewport = true;
      }
      const { data } = await send('Page.captureScreenshot', params);
      const file = path.join(outDir, shot.name + '.webp');
      fs.writeFileSync(file, Buffer.from(data, 'base64'));
      console.log(shot.name + '.webp', params.clip ? `${shot.w} x ${params.clip.height}` : `${shot.w} x ${shot.h}`, Math.round(fs.statSync(file).size / 1024) + ' KB');
    }
  } finally {
    await closeBrowser();
    proc.kill();
    await sleep(800);
    // The browser can keep the profile locked for a moment after it is told to stop; a leftover temp folder is harmless.
    try { fs.rmSync(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 300 }); } catch (e) { /* left in the temp folder */ }
  }
})().catch(e => { console.error(e.message); process.exitCode = 1; });
