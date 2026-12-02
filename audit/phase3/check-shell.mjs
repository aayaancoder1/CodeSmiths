import { chromium } from '../phase1/tooling/node_modules/playwright/index.mjs';
const browser = await chromium.launch({headless:true, executablePath:'C:/Users/aayaa/AppData/Local/ms-playwright/chromium-1255/chrome-win64/chrome.exe'});
for (const width of [1440,390,320]) {
  const page = await browser.newPage({viewport:{width,height:900}});
  await page.goto('http://127.0.0.1:3002/login');
  await page.screenshot({path:`audit/phase3/screenshots/responsive/entry-${width}.png`,fullPage:true});
  console.log(JSON.stringify({screen:'entry',width,title:await page.title(),overflow:await page.evaluate(()=>document.documentElement.scrollWidth > innerWidth)}));
  await page.getByRole('link',{name:'Explore the demo'}).click();
  await page.waitForTimeout(300);
  if (width < 1024) { await page.getByRole('button',{name:'Open navigation'}).click(); await page.waitForTimeout(250); }
  await page.screenshot({path:`audit/phase3/screenshots/responsive/shell-${width}.png`,fullPage:true});
  console.log(JSON.stringify({screen:'shell',width,path:new URL(page.url()).pathname,overflow:await page.evaluate(()=>document.documentElement.scrollWidth > innerWidth), navVisible: await page.getByRole('navigation',{name:'Primary'}).isVisible()}));
  if (width < 1024) { await page.keyboard.press('Escape'); console.log(JSON.stringify({screen:'navigation-dismiss',width,closed:!(await page.getByRole('navigation',{name:'Primary'}).isVisible()),focusedMenu:await page.getByRole('button',{name:'Open navigation'}).evaluate(el=>document.activeElement===el)})); await page.screenshot({path:`audit/phase3/screenshots/responsive/overview-${width}.png`,fullPage:true}); }
  await page.close();
}
await browser.close();


