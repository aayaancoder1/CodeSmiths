import { chromium } from '../phase1/tooling/node_modules/playwright/index.mjs';
import assert from 'node:assert/strict';
const browser = await chromium.launch({headless:true,executablePath:'C:/Users/aayaa/AppData/Local/ms-playwright/chromium-1255/chrome-win64/chrome.exe'});
const page = await browser.newPage({viewport:{width:1440,height:1000}});
const requests=[];
await page.route('**/api/backend/**', async route=>{
 const req=route.request(); const path=new URL(req.url()).pathname.replace('/api/backend',''); requests.push({path,auth:req.headers().authorization});
 let body={};
 if(path==='/auth/login') body={access_token:'test-token',expires_at:'2099-01-01T00:00:00Z'};
 else if(path==='/auth/me') body={user_id:'test-user',email:'test@example.com',workspace_id:'test-workspace',workspace_name:'Test workspace'};
 else if(path==='/documents') body=[{id:'doc-1',title:'Incident guide',current_version:1,updated_at:'2026-12-03T00:00:00Z'}];
 else if(path==='/jobs/status') body=[{id:'job-1',document_id:'doc-1',job_type:'document_index',status:'pending',created_at:'2026-12-03T00:00:00Z'}];
 else if(path==='/api/search') body=[{document_id:'doc-1',document_title:'Incident guide',chunk_id:'chunk-1',text:'The recovery owner is Operations.',start_offset:0,end_offset:33}];
 else if(path==='/documents/upload') body={document_id:'doc-1',indexing_job_id:'job-1',indexing_status:'pending',title:'Evidence.txt'};
 else if(path==='/auth/logout') return route.fulfill({status:204});
 else return route.fulfill({status:404,json:{detail:'Not found'}});
 return route.fulfill({json:body});
});
await page.goto('http://127.0.0.1:43179/login');
for (const theme of ['light','dark']) { await page.evaluate(t=>{document.documentElement.dataset.theme=t;document.documentElement.classList.toggle('dark',t==='dark');},theme); for(const width of [1440,768,390,320]) {await page.setViewportSize({width,height:1000});assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1),false);await page.screenshot({path:'audit/phase4/screenshots/login-'+theme+'-'+width+'.png',fullPage:true});}} await page.setViewportSize({width:1440,height:1000}); await page.getByLabel('Email',{exact:true}).fill('test@example.com');
await page.getByLabel('Password',{exact:true}).fill('test password long');
await page.getByRole('button',{name:'Sign in',exact:true}).click();
await page.getByRole('button',{name:'Incident guide'}).waitFor();
assert.equal(requests.find(r=>r.path==='/auth/me').auth,'Bearer test-token');
await page.getByLabel('Upload document',{exact:true}).setInputFiles({name:'Evidence.txt',mimeType:'text/plain',buffer:Buffer.from('Evidence fixture')});
await page.getByRole('status').filter({hasText:'Indexing is pending'}).waitFor();
await page.getByLabel('Search source passages',{exact:true}).fill('recovery');
await page.getByRole('button',{name:'Search',exact:true}).click();
await page.getByText('The recovery owner is Operations.').waitFor();
for (const theme of ['light','dark']) {await page.getByLabel('Theme preference').selectOption(theme);for(const width of [1440,768,390,320]) {await page.setViewportSize({width,height:1000});assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1),false);await page.screenshot({path:'audit/phase4/screenshots/documents-'+theme+'-'+width+'.png',fullPage:true});}}
await page.getByLabel('Theme preference').selectOption('dark');
await page.setViewportSize({width:390,height:900});
await page.screenshot({path:'audit/phase4/screenshots/workspace-documents-dark-mobile.png',fullPage:true});
assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1),false);
await page.getByRole('button',{name:'Sign out',exact:true}).click();
await page.getByRole('button',{name:'Explore sample library',exact:true}).first().waitFor();
assert.equal(await page.getByText('The recovery owner is Operations.').count(),0);
console.log('PASS: mocked API contract — sign-in bearer, upload pending, source passages, mobile overflow, logout clears workspace content. Not a live backend E2E.');
await browser.close();


