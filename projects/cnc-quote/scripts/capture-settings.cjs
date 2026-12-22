const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();
for(const [mob,vp,dsf,out,js] of [[0,{width:1920,height:1080},2,'public/textures/wt/page-postavke-full.png','src/walkthrough.json'],[1,{width:432,height:768},3,'public/textures/mob/tall-postavke.png','src/mobile.json']]){
 const c=await b.newContext({viewport:vp,deviceScaleFactor:dsf,colorScheme:'dark',locale:'hr-HR',timezoneId:'Europe/Zagreb'});const p=await c.newPage();
 await p.clock.install({time:new Date('2026-10-30T10:00:00Z')});await p.addInitScript(()=>localStorage.setItem('cnc.theme','"dark"'));
 await p.request.post('http://127.0.0.1:3500/api/login',{data:{email:'marko.horvat@primjer-metal.hr',password:'Demo-lozinka-2026'}});
 await p.goto('http://127.0.0.1:3500/#postavke',{waitUntil:'networkidle'});await p.waitForTimeout(1500);
 const r=await p.evaluate(()=>{const btn=[...document.querySelectorAll('button')].find(x=>/Spremi postavke/.test(x.innerText));let e=btn;while(e&&!/sticky|fixed/.test(getComputedStyle(e).position))e=e.parentElement;const cls=e&&e.className;if(e)e.style.visibility='hidden';
  const bx=e=>{const r=e.getBoundingClientRect();return{x:Math.round(r.x),y:Math.round(r.y+scrollY),w:Math.round(r.width),h:Math.round(r.height)}};
  const secs=[...document.querySelectorAll('.sec,details,section')].filter(x=>x.innerText);return{cls,company:bx(secs.find(x=>x.innerText.trim().startsWith('Podaci tvrtke'))),looks:[...document.querySelectorAll('.look-opt[data-look]')].map(bx)}});
 console.log(r);await p.waitForTimeout(300);await p.screenshot({path:out,fullPage:true});
 const j=JSON.parse(fs.readFileSync(js));Object.assign(j.pages.postavke,{company:r.company,looks:r.looks});fs.writeFileSync(js,JSON.stringify(j,null,1));}
await b.close()})()
