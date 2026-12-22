// Label of the fictional spray can on the cover (wraps the body: 84 × 60 mm)
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1680, height: 1200 } });
  const f = fs.readFileSync('public/fonts/archivo-latin-wdth-normal.woff2').toString('base64');
  await p.setContent(`<style>@font-face{font-family:A;src:url(data:font/woff2;base64,${f});font-weight:100 900;font-stretch:62% 125%}body{margin:0;background:#1d37c4;color:#fff;font-family:A}div{position:absolute;white-space:nowrap;line-height:1}</style>
  <div style="left:0;top:0;width:1680px;height:150px;background:#eceef0"></div><div style="left:0;top:172px;width:1680px;height:14px;background:#46c6e0"></div>
  <div style="left:560px;top:300px;font-size:150px;font-weight:800;font-stretch:80%">KOBALT</div><div style="left:560px;top:450px;font-size:150px;font-weight:300;font-stretch:80%">PLAVA</div>
  <div style="left:564px;top:640px;font-size:52px;font-weight:600">Akrilni sprej za metal</div><div style="left:564px;top:720px;font-size:44px">150 ml</div>
  <div style="left:0;top:1080px;width:1680px;height:120px;background:#122487"></div>
  ${[60, 1240].map((x) => Array.from({ length: 11 }, (_, i) => `<div style="left:${x}px;top:${320 + i * 34}px;width:${250 + ((i * 97) % 110)}px;height:8px;background:#ffffff88"></div>`).join('')).join('')}`);
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(200); await p.screenshot({ path: 'public/textures/engrave/can-label.png' }); await b.close();
})();
