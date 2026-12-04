import { chromium } from '../phase1/tooling/node_modules/playwright/index.mjs';
import assert from 'node:assert/strict';
const browser=await chromium.launch({headless:true,executablePath:'C:/Users/aayaa/AppData/Local/ms-playwright/chromium-1255/chrome-win64/chrome.exe'});
const page=await browser.newPage({viewport:{width:1440,height:1000}});
let messages=[], requests=[], fail=true;
await page.route('**/api/backend/**',async route=>{
 const req=route.request(),path=new URL(req.url()).pathname.replace('/api/backend',''); let body={};
 if(path==='/auth/login') body={access_token:'test-token'};
 else if(path==='/auth/me') body={user_id:'u1',workspace_name:'Test workspace',email:'test@example.com'};
 else if(path==='/documents'||path==='/jobs/status') body=[];
 else if(path==='/api/conversations' && req.method()==='GET') body=[];
 else if(path==='/api/conversations' && req.method()==='POST') body={id:'c1',title:'Recovery owner'};
 else if(path==='/api/conversations/c1/messages' && req.method()==='POST') {
  requests.push(req.postDataJSON());
  if(fail){fail=false;return route.fulfill({status:503,json:{detail:'Model unavailable'}});}
  messages=[{id:'m1',sequence:1,role:'user',content:'Who owns recovery?'},{id:'m2',sequence:2,role:'assistant',status:'answered',content:'Operations owns recovery.',telemetry:{retrieval_ms:7,source_count:1,vector_count:1,graph_count:0,graph_status:'available',model:'synthetic-test',model_ms:12},citations:[{document_title:'Incident guide',chunk_id:'k1',document_id:'d1',quote:'Operations owns recovery.',excerpt:'Operations owns recovery. Escalate to the lead.',start_offset:0,end_offset:49}]}]; body=messages;
 } else if(path==='/api/conversations/c1/messages') body=messages;
 else if(path==='/api/conversations/c1' && req.method()==='DELETE') return route.fulfill({status:204});
 else return route.fulfill({status:404,json:{detail:'Not found'}});
 return route.fulfill({json:body});
});
await page.goto('http://127.0.0.1:43179/login');
await page.getByLabel('Email',{exact:true}).fill('test@example.com');await page.getByLabel('Password',{exact:true}).fill('long test password');await page.getByRole('button',{name:'Sign in',exact:true}).click();
await page.getByRole('heading',{name:'Documents',exact:true}).waitFor();await page.getByRole('link',{name:'Ask knowledge',exact:true}).first().click();
await page.getByLabel('Ask a question',{exact:true}).fill('Who owns recovery?');await page.getByRole('button',{name:'Send question'}).click();await page.getByRole('button',{name:'Retry question'}).click();
await page.getByText('Operations owns recovery.',{exact:true}).waitFor();assert.equal(requests[0].request_id,requests[1].request_id);
await page.getByText('Execution details',{exact:true}).click();await page.getByText('7 ms',{exact:true}).waitFor();
await page.getByRole('button',{name:'1 Incident guide'}).click();await page.getByRole('heading',{name:'Incident guide',exact:true}).waitFor();
for (const theme of ['light','dark']) { await page.getByRole('button',{name:'Close evidence inspector'}).click(); await page.getByLabel('Theme preference').selectOption(theme); for (const width of [1440,768,390,320]) { await page.setViewportSize({width,height:1000}); await page.getByRole('button',{name:'1 Incident guide'}).click(); await page.waitForTimeout(250); assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1),false); await page.screenshot({path:'audit/phase4/screenshots/ask-'+theme+'-'+width+'.png',fullPage:true}); await page.keyboard.press('Escape'); assert.equal(await page.getByRole('button',{name:'1 Incident guide'}).evaluate(el=>document.activeElement===el),true); } await page.getByRole('button',{name:'1 Incident guide'}).click(); }
await page.getByRole('button',{name:'Close evidence inspector'}).click();await page.getByRole('button',{name:'Delete inquiry',exact:true}).click();await page.getByRole('button',{name:'Delete inquiry',exact:true}).click();await page.getByRole('heading',{name:'Start with your sources'}).waitFor();
console.log('PASS mocked conversation contracts: server create, failed send, idempotent retry, grounded citation inspector, confirmed delete.');await browser.close();

