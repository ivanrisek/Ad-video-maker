// Artwork for the engraved cover plate (1700×3400, 1 px = 0.1 mm): cover-mask.png (everything) + cover-dot.png (cyan enamel dot).
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1700, height: 3400 } });
  const f = fs.readFileSync('public/fonts/archivo-latin-wdth-normal.woff2').toString('base64');
  const r = fs.readFileSync('public/brand/risek-technology-trim.png').toString('base64');
  await p.setContent(`<style>@font-face{font-family:A;src:url(data:font/woff2;base64,${f});font-weight:100 900;font-stretch:62% 125%}body{margin:0;background:#000;color:#fff;font-family:A;text-align:center}div,svg,img{position:absolute}div{left:0;width:1700px;line-height:1;transform:scaleY(1.32)}</style>
   <svg style="left:690px;top:785px" width="320" height="320" viewBox="0 0 32 32"><path d="M21.1 21.1A8.6 8.6 0 1 1 23.6 15M18.2 18.2l5 5" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/><circle cx="25.4" cy="25.4" r="2.3" fill="#fff"/></svg>
   <div style="top:1268px;font-size:246px;font-weight:700;font-stretch:78%">CNC<span id="d">.</span>Quote</div>
   <div style="top:1640px;font-size:96px;font-weight:620;font-stretch:96%;letter-spacing:.03em;line-height:1.3">Kalkulacije i ponude<br>za CNC obradu</div>
   <img id="r" src="data:image/png;base64,${r}" style="left:600px;top:2350px;width:560px;left:570px;height:236px">`);
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  await p.screenshot({ path: 'public/textures/engrave/cover-mask.png' });
  await p.addStyleTag({ content: 'svg,img{display:none}body{color:#000}#d{color:#fff}' }); await p.screenshot({ path: 'public/textures/engrave/cover-dot.png' });
  await b.close();
})();
