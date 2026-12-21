import { chromium } from 'playwright';
import { randomBytes } from 'node:crypto';
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';

const base = 'https://codesmiths.test:18443';
const files = [
  '01-incident-review.txt', '02-service-ownership.txt',
  '03-runbook-rb12.txt', '04-follow-up.txt',
];
const browser = await chromium.launch({ headless: true });
const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
const page = await context.newPage();
page.setDefaultTimeout(120000);
const result = { uploaded: [], searches: [], graph: null, answer: null, isolation: null };

async function register(label) {
  await page.goto(`${base}/login`);
  await page.getByRole('button', { name: 'Create an account' }).click();
  await page.getByLabel('Workspace name').fill(`Northstar ${label} ${Date.now()}`);
  await page.getByLabel('Email', { exact: true }).fill(`northstar-${label}-${Date.now()}@example.com`);
  await page.getByLabel('Password', { exact: true }).fill(randomBytes(24).toString('base64url'));
  await page.getByRole('button', { name: 'Create workspace' }).click();
  await page.getByRole('heading', { name: 'Your workspace is ready' }).waitFor();
}

try {
  assert.equal((await page.request.get(`${base}/api/backend/ready`)).status(), 200);
  await register('owner');
  await page.goto(`${base}/documents`);
  for (const name of files) {
    const [response] = await Promise.all([
      page.waitForResponse(item => item.url().includes('/documents/upload')),
      page.getByLabel('Upload document', { exact: true }).setInputFiles({
        name, mimeType: 'text/plain', buffer: readFileSync(`/demo/${name}`),
      }),
    ]);
    assert.equal(response.status(), 201, `${name}: ${await response.text()}`);
    const uploaded = await response.json();
    await page.getByRole('row').filter({ hasText: name })
      .getByRole('cell', { name: 'completed', exact: true }).waitFor();
    result.uploaded.push({ name, document_id: uploaded.document_id });
  }

  for (const query of ['Atlas Checkout Meridian Ledger', 'Runbook RB-12 rollback']) {
    const response = await page.request.post(`${base}/api/search`, {
      headers: { Origin: base }, data: { query },
    });
    assert.equal(response.status(), 200, await response.text());
    const hits = await response.json();
    assert.ok(hits.length > 0, `No source results for ${query}`);
    result.searches.push({ query, sources: [...new Set(hits.map(hit => hit.document_id))].length });
  }

  const graphResponse = await page.request.get(`${base}/api/graph?query=Meridian%20Ledger`);
  assert.equal(graphResponse.status(), 200, await graphResponse.text());
  const graph = await graphResponse.json();
  assert.ok(graph.nodes.length > 0 && graph.edges.length > 0, 'Expected extracted relationships');
  result.graph = { nodes: graph.nodes.length, edges: graph.edges.length };
  await page.goto(`${base}/knowledge-graph`);
  await page.getByRole('heading', { name: 'Knowledge graph', exact: true }).waitFor();

  if (process.env.DEMO_VERIFY_ANSWER === '1') {
    await page.goto(`${base}/chat`);
    await page.getByLabel('Ask a question', { exact: true }).fill('When did INC-274 affect customers, and what action ended the incident?');
    await page.getByRole('button', { name: 'Send question' }).click();
    const answer = page.locator('.ask-answer-text');
    await answer.waitFor();
    const text = await answer.innerText();
    assert.match(text, /09:42|10:18|rollback/i);
    const citation = page.locator('.ask-answer .ask-source').first();
    await citation.waitFor();
    await citation.click();
    const quote = await page.getByRole('dialog', { name: 'Source inspector' }).locator('blockquote').innerText();
    assert.ok(quote.length > 0);
    result.answer = { text, citation: await citation.innerText(), inspected_quote: quote };
  }

  const logout = await page.request.post(`${base}/api/backend/auth/logout`, { headers: { Origin: base } });
  assert.equal(logout.status(), 204);
  await register('outsider');
  const outsiderSearch = await page.request.post(`${base}/api/search`, {
    headers: { Origin: base }, data: { query: 'INC-274 Meridian Ledger' },
  });
  assert.equal(outsiderSearch.status(), 200);
  const outsiderHits = await outsiderSearch.json();
  assert.equal(outsiderHits.length, 0);
  const outsiderGraph = await page.request.get(`${base}/api/graph?query=Meridian%20Ledger`);
  assert.equal(outsiderGraph.status(), 200);
  const isolatedGraph = await outsiderGraph.json();
  assert.deepEqual(isolatedGraph, { nodes: [], edges: [] });
  result.isolation = { search_hits: outsiderHits.length, graph_nodes: isolatedGraph.nodes.length, graph_edges: isolatedGraph.edges.length };
  console.log(JSON.stringify(result));
} finally {
  await browser.close();
}
