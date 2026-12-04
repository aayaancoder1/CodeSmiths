import { chromium } from './tooling/node_modules/playwright/index.mjs';
import AxeBuilder from './tooling/node_modules/@axe-core/playwright/dist/index.mjs';
import fs from 'node:fs/promises';

const browser = await chromium.launch({ headless: true, executablePath: 'C:/Users/aayaa/AppData/Local/ms-playwright/chromium-1255/chrome-win64/chrome.exe' });
const out = [];
for (const [name, width, height, mobile] of [['desktop',1440,900,false],['tablet',820,1180,true],['mobile',390,844,true]]) {
  const context = await browser.newContext({ viewport: {width,height}, isMobile: mobile, hasTouch: mobile });
  const page = await context.newPage();
  for (const route of ['/login','/dashboard','/chat','/knowledge-graph','/how-it-works']) {
    await page.goto('http://127.0.0.1:3000' + route, {waitUntil:'domcontentloaded'});
    await page.waitForTimeout(700);
    const a = await new AxeBuilder({page}).analyze();
    const focusOrder=[];
    for(let i=0;i<8;i++) { await page.keyboard.press('Tab'); focusOrder.push(await page.evaluate(()=>{const e=document.activeElement;return e?.getAttribute('aria-label')||e?.textContent?.trim().slice(0,45)||e?.id||e?.tagName})); }
    out.push({name,route,violations:a.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.length})), clipped:await page.evaluate(()=>Array.from(document.querySelectorAll('main *')).filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.left>=innerWidth}).length), mainWidth:await page.locator('main').count() ? await page.locator('main').evaluate(e=>Math.round(e.getBoundingClientRect().width)) : null,focusOrder});
  }
  if(mobile){
    await page.goto('http://127.0.0.1:3000/knowledge-graph');
    const target=page.locator('.cursor-grab').first();
    const before=await target.getAttribute('class');
    await target.tap();
    out.push({name,test:'touch-graph',before,after:await target.getAttribute('class')});
    await page.getByRole('link',{name:/AI Brain Chat/i}).tap();
    out.push({name,test:'touch-navigation',url:page.url()});
  }
  await context.close();
}
await browser.close();
await fs.writeFile('audit/phase1/evidence/interaction-audit.json',JSON.stringify(out,null,2));
console.log('interaction audit saved');

