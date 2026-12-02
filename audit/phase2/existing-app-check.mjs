import { chromium } from '../phase1/tooling/node_modules/playwright/index.mjs';
import fs from 'node:fs/promises';
const browser=await chromium.launch({headless:true,executablePath:'C:/Users/aayaa/AppData/Local/ms-playwright/chromium-1255/chrome-win64/chrome.exe'});
const page=await browser.newPage({viewport:{width:390,height:844}}), result=[];
for(const route of ['login','dashboard','chat','knowledge-graph','how-it-works']){
 await page.goto(`http://127.0.0.1:3000/${route}`,{waitUntil:'domcontentloaded'});
 result.push({route,heading:await page.locator('h1').first().textContent(),mainWidth:await page.locator('main').count()?await page.locator('main').evaluate(e=>e.getBoundingClientRect().width):null});
}
await fs.writeFile('audit/phase2/existing-app-check.json',JSON.stringify(result,null,2));await browser.close();console.log(result);
