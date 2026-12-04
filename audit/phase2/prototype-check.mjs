import { chromium } from '../phase1/tooling/node_modules/playwright/index.mjs';
import fs from 'node:fs/promises';
import path from 'node:path';
const root=path.resolve('audit/phase2'), url='file:///'+path.join(root,'prototypes/index.html').replaceAll('\\','/');
await fs.mkdir(path.join(root,'screenshots'),{recursive:true});
const browser=await chromium.launch({headless:true,executablePath:'C:/Users/aayaa/AppData/Local/ms-playwright/chromium-1255/chrome-win64/chrome.exe'});
const observations=[];
for(const direction of ['ledger','atlas','journal'])for(const [size,width,height] of [['desktop',1440,900],['laptop',1280,800],['tablet',768,1024],['mobile',390,844],['small',320,700]]){
 const context=await browser.newContext({viewport:{width,height},hasTouch:width<=768,isMobile:width<=768});const page=await context.newPage();await page.goto(url);await page.locator('#direction').selectOption(direction);
 for(const screen of ['overview','ask','documents','graph','onboarding','welcome']){await page.evaluate(s=>{location.hash=s},screen);await page.reload();await page.screenshot({path:path.join(root,'screenshots',`${direction}-${size}-${screen}.png`),fullPage:true});observations.push({direction,size,screen,overflow:await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),heading:await page.locator('h1').innerText()});}
 if(width<=768){await page.locator('#menu').click();observations.push({direction,size,test:'menu',open:await page.locator('#sidebar').evaluate(e=>e.classList.contains('open'))});await page.locator('[data-screen=documents]').click();observations.push({direction,size,test:'navigation',heading:await page.locator('h1').innerText()});}
 await context.close();
}
await browser.close();await fs.writeFile(path.join(root,'prototype-check.json'),JSON.stringify(observations,null,2));console.log(`${observations.length} observations`);

