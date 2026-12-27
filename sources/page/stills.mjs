/* The ten stills, photographed from the page itself. node stills.mjs PAGE.html OUTDIR   (Playwright; PLAYWRIGHT = its index.mjs). Then run build.py again. */
const { chromium } = await import(process.env.PLAYWRIGHT || 'playwright'); import fs from 'fs'; import path from 'path';
const [,, file, out] = process.argv; fs.mkdirSync(out, { recursive: true }); const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
for (const [kind, w, h, W, H] of [['wide', 1280, 720, 1920, 1080], ['phone', 390, 844, 780, 1688]]) for (const v of ['home', 'about', 'projects', 'roadmap', 'get']) {
  const c = await b.newContext({ viewport: { width: w, height: h } }), p = await c.newPage(); await p.addInitScript(() => { self.SCENE_DEV = {}; }); await p.goto('file://' + path.resolve(file) + '#' + v); await p.waitForFunction(() => self.ok && self.ok(), null, { timeout: 120000 });
  fs.writeFileSync(`${out}/${v}-${kind}.png`, Buffer.from((await p.evaluate(([W, H]) => self.pose(30, null, 0, W, H), [W, H])).split(',')[1], 'base64')); await c.close(); }
await b.close();
