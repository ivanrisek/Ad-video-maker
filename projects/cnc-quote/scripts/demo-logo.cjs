// Invented logo for the fictional "Primjer Metal d.o.o." → public/brand/primjer-metal-logo.png, and (with a URL) upload it
// to a LOCAL demo instance through the app's own "Logo tvrtke" setting. node scripts/demo-logo.cjs [http://127.0.0.1:3500]
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 520, height: 160 }, deviceScaleFactor: 3 });
  const f = fs.readFileSync('public/fonts/archivo-latin-wdth-normal.woff2').toString('base64');
  const hex = (r) => Array.from({ length: 6 }, (_, i) => { const a = Math.PI / 6 + (i * Math.PI) / 3; return `${(60 + r * Math.cos(a)).toFixed(2)},${(60 + r * Math.sin(a)).toFixed(2)}`; }).join(' ');
  await p.setContent(`<style>@font-face{font-family:A;src:url(data:font/woff2;base64,${f});font-weight:100 900;font-stretch:62% 125%}body{margin:0}
    #l{display:inline-flex;align-items:center;gap:20px;padding:4px;font-family:A;color:#16324f}b{display:block;font-size:46px;line-height:.98;font-weight:830;font-stretch:88%;letter-spacing:.01em}i{display:block;margin-top:9px;font-style:normal;font-size:17.5px;font-weight:620;letter-spacing:.262em;color:#e0701a}</style>
    <div id="l"><svg width="116" height="116" viewBox="0 0 120 120"><polygon points="${hex(57)}" fill="#16324f"/><circle cx="60" cy="60" r="35" fill="none" stroke="#fff" stroke-width="7" stroke-dasharray="165 55" transform="rotate(-38 60 60)"/>
    <path d="M50 82 V40 H64 a13.5 13.5 0 0 1 0 27 H50" fill="none" stroke="#fff" stroke-width="9" stroke-linejoin="miter"/><path d="M80 24 L103 47" stroke="#e0701a" stroke-width="9"/></svg><div><b>PRIMJER<br>METAL</b><i>CNC OBRADA</i></div></div>`);
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(200);
  const png = await p.locator('#l').screenshot({ omitBackground: true, path: 'public/brand/primjer-metal-logo.png' });
  const url = process.argv[2];
  if (url) {
    if (!/^http:\/\/(127\.0\.0\.1|localhost):/.test(url)) throw new Error('local demo instance only');
    const r = p.request; await r.post(url + '/api/login', { data: { email: 'marko.horvat@primjer-metal.hr', password: 'Demo-lozinka-2026' } });
    const s = await (await r.get(url + '/api/settings')).json(); s.company = { ...s.company, logo: 'data:image/png;base64,' + png.toString('base64'), logoPos: 'left' };
    const o = await r.put(url + '/api/settings', { data: s, headers: { origin: url } }); console.log('logo', o.status(), o.ok() ? '' : (await o.text()).slice(0, 200));
  }
  await b.close();
})();
