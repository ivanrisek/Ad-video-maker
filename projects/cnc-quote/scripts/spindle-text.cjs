// Maker's mark for the spindle on the cover (50 × 30 mm band, 20 px/mm)
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1200, height: 600 } });
  const f = fs.readFileSync('public/fonts/archivo-latin-wdth-normal.woff2').toString('base64');
  await p.setContent(`<style>@font-face{font-family:A;src:url(data:font/woff2;base64,${f});font-weight:100 900;font-stretch:62% 125%}body{margin:0;background:#000;color:#fff;font-family:A}div{position:absolute;left:0;width:1200px;text-align:center;top:250px;font-size:82px;line-height:1;font-weight:640;font-stretch:116%;letter-spacing:.09em;text-indent:.09em;white-space:nowrap;transform:scaleY(1.32)}</style><div>RISEK TECHNOLOGY</div>`);
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(200);
  console.log(await p.evaluate(() => { const r = document.createRange(); r.selectNodeContents(document.querySelector('div')); return r.getBoundingClientRect().width; }));
  await p.screenshot({ path: 'public/textures/engrave/spindle-text.png' }); await b.close();
})();
