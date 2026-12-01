// Makes a 1200x630 share image for every blog post (public/og/blog/<slug>.jpg)
// and every journal article (public/og/articles/<slug>.jpg).
// Usage: PLAYWRIGHT_MODULE=/path/to/node_modules/playwright/index.mjs node production/seo/make-og-images.mjs [--all]
// Without --all, only posts that do not yet have an image are drawn.
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..');
const { chromium } = await import(process.env.PLAYWRIGHT_MODULE || 'playwright');
const outDir = path.join(root, 'public/og/blog');
const artDir = path.join(root, 'public/og/articles');
fs.mkdirSync(outDir, { recursive: true });
fs.mkdirSync(artDir, { recursive: true });
const all = process.argv.includes('--all');

const field = (src, key) => {
  const m = src.match(new RegExp(`^${key}:\\s*(.*)$`, 'm'));
  if (!m) return '';
  const v = m[1].trim();
  return v.startsWith('"') ? JSON.parse(v) : v;
};
const posts = fs.readdirSync(path.join(root, 'src/content/blog'))
  .filter((f) => f.endsWith('.md'))
  .map((f) => {
    const src = fs.readFileSync(path.join(root, 'src/content/blog', f), 'utf8').split('\n---')[0];
    return { slug: f.slice(0, -3), title: field(src, 'title'), category: field(src, 'category'), lang: field(src, 'lang') || 'en', kind: 'Research Insights Blog · Explainer', foot: '/blog', dir: outDir };
  })
  .concat(fs.readdirSync(path.join(root, 'src/content/articles')).filter((f) => f.endsWith('.md')).map((f) => {
    const src = fs.readFileSync(path.join(root, 'src/content/articles', f), 'utf8').split('\n---')[0];
    return { slug: f.slice(0, -3), title: field(src, 'title'), category: field(src, 'section'), lang: 'en', kind: 'Peer-reviewed research article', foot: '', dir: artDir };
  }))
  .filter((p) => all || !fs.existsSync(path.join(p.dir, `${p.slug}.jpg`)));

const emblem = 'data:image/png;base64,' + fs.readFileSync(path.join(root, 'public/images/emblem-white.png')).toString('base64');
const html = `<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Merriweather:wght@700;900&family=Noto+Sans:wght@400;600;700&family=Noto+Serif+Devanagari:wght@600;700&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0}
body{width:1200px;height:630px;background:#16335a;color:#fff;font-family:'Noto Sans',sans-serif;display:flex;flex-direction:column;overflow:hidden;position:relative}
body::before{content:'';position:absolute;inset:0;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='1200' height='630'%3E%3Cg fill='none' stroke='%23ffffff' stroke-opacity='0.06' stroke-width='1.5'%3E%3Cpath d='M-100 520C250 380 520 640 840 470S1150 300 1300 380'/%3E%3Cpath d='M-100 560C250 420 520 680 840 510S1150 340 1300 420'/%3E%3C/g%3E%3C/svg%3E")}
.top{display:flex;align-items:center;gap:18px;padding:44px 64px 0;position:relative}
.top img{height:64px}
.brand{border-left:1.5px solid rgba(255,255,255,.35);padding-left:18px}
.bn{font-weight:700;font-size:22px;letter-spacing:.06em;text-transform:uppercase}
.bs{font-size:17px;color:#b9c8dd;margin-top:3px}
.mid{flex:1;display:flex;flex-direction:column;justify-content:center;padding:0 64px;position:relative}
.cat{display:inline-block;align-self:flex-start;background:#34506f;border:1px solid rgba(255,255,255,.25);border-radius:999px;padding:7px 18px;font-size:19px;font-weight:600;letter-spacing:.04em}
h1{font-family:'Merriweather','Noto Serif Devanagari',serif;font-weight:900;line-height:1.2;margin-top:22px;display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden}
h1.hi{font-family:'Noto Serif Devanagari',serif;font-weight:700;line-height:1.35}
.bar{background:#fff;color:#0a1f44;display:flex;justify-content:space-between;align-items:center;padding:22px 64px;font-size:22px;position:relative}
.bar b{color:#16335a}
</style></head><body>
<div class="top"><img src="${emblem}" alt=""><div class="brand"><div class="bn">International Research Insights</div><div class="bs" id="kind"></div></div></div>
<div class="mid"><span class="cat" id="cat"></span><h1 id="t"></h1></div>
<div class="bar"><span><b>internationalresearchinsights.com</b><span id="foot"></span></span><span>ISSN (Online) 2839-7134</span></div>
</body></html>`;

const browser = await chromium.launch(process.env.CHROMIUM_PATH ? { executablePath: process.env.CHROMIUM_PATH } : {});
const page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
await page.setContent(html, { waitUntil: 'networkidle' });
await page.evaluate(() => document.fonts.ready);
for (const p of posts) {
  await page.evaluate(({ title, category, lang, kind, foot }) => {
    document.getElementById('kind').textContent = kind;
    document.getElementById('foot').textContent = foot;
    const t = document.getElementById('t');
    t.textContent = title;
    t.className = lang === 'hi' ? 'hi' : '';
    t.style.fontSize = (title.length > 110 ? 42 : title.length > 70 ? 48 : title.length > 50 ? 56 : 64) + 'px';
    document.getElementById('cat').textContent = category;
  }, { title: p.title, category: p.category, lang: p.lang, kind: p.kind, foot: p.foot });
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: path.join(p.dir, `${p.slug}.jpg`), type: 'jpeg', quality: 80 });
}
await browser.close();
console.log(`${posts.length} share images written to public/og`);
