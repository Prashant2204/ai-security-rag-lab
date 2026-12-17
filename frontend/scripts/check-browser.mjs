// Real Chrome against Vite and the synthetic FastAPI fixture. No live provider.
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { randomUUID } from 'node:crypto';
import { access, constants, mkdtemp, rm } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { createServer } from 'node:net';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { setTimeout as delay } from 'node:timers/promises';
import { fileURLToPath } from 'node:url';

const frontend = fileURLToPath(new URL('../', import.meta.url));
const backend = fileURLToPath(new URL('../../backend/', import.meta.url));
const python = join(backend, '.venv', 'bin', 'python');

try {
  await access(python, constants.X_OK);
} catch {
  console.error('Browser smoke needs backend/.venv/bin/python. Follow “Install the pinned dependencies” in README.md.');
  process.exit(1);
}

const require = createRequire(import.meta.url);
let playwrightPath;
try {
  playwrightPath = require.resolve(process.env.PLAYWRIGHT_MODULE || 'playwright');
} catch (error) {
  if (error.code !== 'MODULE_NOT_FOUND') throw error;
  console.error('Browser smoke needs Playwright. Follow “Synthetic browser smoke” in docs/TECHNICAL_REFERENCE.md.');
  process.exit(1);
}
const { chromium } = require(playwrightPath);
const runId = randomUUID();
const children = [];

async function availablePort(port) {
  const server = createServer();
  await new Promise((resolve, reject) => {
    server.on('error', reject);
    server.listen(port, '127.0.0.1', resolve);
  });
  const bound = server.address().port;
  await new Promise(resolve => server.close(resolve));
  return bound;
}

// Load the real project proxy rules and retarget them only in this test process.
const smokeVite = `
  import { createServer, loadConfigFromFile } from 'vite';
  const { config } = await loadConfigFromFile({ command: 'serve', mode: 'development' });
  const [port, target, cacheDir] = process.argv.slice(1);
  const proxy = Object.fromEntries(Object.entries(config.server.proxy)
    .map(([path, rule]) => [path, { ...rule, target }]));
  proxy['/__browser_smoke'] = { target };
  const server = await createServer({ ...config, configFile: false, cacheDir,
    server: { ...config.server, proxy, host: '127.0.0.1', port: Number(port), strictPort: true } });
  await server.listen();
  server.printUrls();
  process.once('SIGTERM', async () => { await server.close(); process.exit(0); });
`;

function start(command, args, cwd, env) {
  const child = spawn(command, args, { cwd, env, stdio: 'inherit' });
  const stopped = new Promise(resolve => {
    child.once('exit', resolve);
    child.once('error', resolve);
  });
  children.push({ child, stopped });
}

async function waitFor(url, check, timeoutMs = 30_000) {
  const deadline = performance.now() + timeoutMs;
  while (performance.now() < deadline) {
    try {
      const response = await fetch(url, { signal: AbortSignal.timeout(1000), redirect: 'error' });
      if (response.ok && await check(response)) return;
    } catch {
      // The service may still be starting.
    }
    await delay(200);
  }
  throw new Error(`Local smoke service was not ready at ${url}`);
}

const browserPort = await availablePort(4173);
const backendPort = await availablePort(0);
const base = `http://127.0.0.1:${browserPort}`;
const backendBase = `http://127.0.0.1:${backendPort}`;
const directory = await mkdtemp(join(tmpdir(), 'rag-browser-smoke-'));
const env = { ...process.env, PYTHONPATH: '.', HF_HUB_OFFLINE: '1', LOCAL_LIVE_INFERENCE_ENABLED: 'false',
  LANGCHAIN_TRACING_V2: 'false', LANGSMITH_TRACING: 'false' };
delete env.GROQ_API_KEY;
let browser;
try {
  start(python, ['-B', 'tests/browser_smoke_server.py', directory, runId, String(backendPort)], backend, env);
  start(process.execPath, ['--input-type=module', '-e', smokeVite, String(browserPort), backendBase,
    join(directory, 'vite-cache')], frontend, env);
  await waitFor(base + '/__browser_smoke', async response => (await response.json()).run_id === runId);
  await waitFor(base, async response => (await response.text()).includes('<div id="root"></div>'));
  for (const [path, expected] of [
    ['/health', { status: 'ok' }],
    ['/ready', { status: 'ready', generation_enabled: false }],
  ]) {
    const response = await fetch(base + path, { signal: AbortSignal.timeout(1000), redirect: 'error' });
    assert.equal(response.status, 200, `${path}: unexpected HTTP status`);
    assert.deepEqual(await response.json(), expected, `${path}: unexpected response`);
    console.log(`${path}: HTTP 200 ${JSON.stringify(expected)}`);
  }

  browser = await chromium.launch({ channel: 'chrome', args: ['--disable-background-networking'] });
  const context = await browser.newContext({ serviceWorkers: 'block' });
  const external = [];
  let heldQuestion;
  await context.route('**/*', async route => {
    const url = new URL(route.request().url());
    if (url.origin === base) {
      if (heldQuestion && url.pathname === '/api/v1/questions' && route.request().method() === 'POST') {
        await heldQuestion;
      }
      return route.continue();
    }
    external.push(url.origin);
    return route.abort();
  });
  await context.routeWebSocket(/.*/, ws => {
    if (new URL(ws.url()).origin === base.replace('http:', 'ws:')) return ws.connectToServer();
    external.push(new URL(ws.url()).origin);
    return ws.close();
  });
  const page = await context.newPage();
  page.setDefaultTimeout(5000);
  const requests = [];
  page.on('request', request => {
    if (request.method() === 'POST') requests.push(new URL(request.url()).pathname);
  });
  const analyst = page.getByRole('region', { name: 'Performance Analyst' });
  await page.goto(base + '/analytics');
  await page.getByRole('button', { name: /Live operations No snapshot/ }).click();
  await page.getByText('No snapshot published for this cohort.').waitFor();
  await analyst.getByText('Analyst chat requires an available snapshot for this cohort.').waitFor();
  await page.getByRole('link', { name: '← Advisor' }).click();
  await page.getByText('Live inference is disabled.', { exact: true }).waitFor();
  const advisorInput = page.getByLabel('Your AI security question');
  await advisorInput.press('Enter');
  assert.equal(await advisorInput.inputValue(), '');
  const firstLine = 'Which security controls should I apply?';
  await advisorInput.fill(firstLine);
  await advisorInput.press('Shift+Enter');
  assert.equal(await advisorInput.inputValue(), `${firstLine}\n`);
  assert.deepEqual(requests, []);
  await page.keyboard.insertText('The assistant is read-only.');

  let releaseQuestion;
  heldQuestion = new Promise(resolve => { releaseQuestion = resolve; });
  try {
    await advisorInput.press('Enter');
    await page.getByText('Checking evidence and preparing a response…').waitFor();
    assert.equal(await advisorInput.isDisabled(), true);
    await page.keyboard.press('Enter');
  } finally {
    releaseQuestion();
    heldQuestion = undefined;
  }
  const citation = page.locator('.citation').first();
  const excerpt = citation.locator('.excerpt');
  await citation.locator('summary').waitFor();
  assert.equal(await excerpt.isVisible(), false);
  await citation.locator('summary').click();
  await excerpt.waitFor();
  assert.match(await citation.locator('summary').innerText(), /Synthetic RAG demo.*PDF p\./);
  assert.equal(await excerpt.innerText(), await page.locator('.claim > .prose-text').first().innerText());
  await advisorInput.fill('How can I verify least privilege?');
  await page.getByRole('button', { name: /Send question/ }).click();
  await page.locator('.citation').nth(1).waitFor();
  await waitFor(base + '/api/v1/analytics', async response => {
    const live = (await response.json()).cohorts.local_operational;
    return live.status === 'available' && live.snapshot.summary.joined === 2;
  }, 5000);
  await page.getByRole('button', { name: 'Clear conversation' }).click();
  await page.getByRole('log', { name: 'Conversation' }).waitFor({ state: 'detached' });

  await page.getByRole('link', { name: 'Analytics' }).click();
  await page.waitForURL(base + '/analytics');
  await page.getByRole('button', { name: /Mock replay Snapshot available/ }).click();
  const chart = page.getByRole('region', { name: 'Pipeline latency' });
  await chart.waitFor();
  const httpRow = chart.getByRole('listitem').filter({ hasText: 'HTTP end to end' });
  assert.match(await httpRow.innerText(), /p50 30 ms · p95 42 ms · n=2/);
  assert.equal(await httpRow.locator('.metric-p95').evaluate(bar => bar.style.width), '100%');
  assert.ok(await httpRow.locator('.metric-p50').evaluate(bar => Math.abs(parseFloat(bar.style.width) - 100 * 30 / 42) < 0.001));
  await page.getByRole('region', { name: 'Resource efficiency' }).getByText('Unavailable for this capture.').waitFor();
  const askAnalyst = async question => {
    await analyst.getByLabel('Ask the Performance Analyst').fill(question);
    await analyst.getByRole('button', { name: 'Ask Analyst' }).click();
  };
  await askAnalyst('What should I investigate first?');
  await analyst.getByText('Mock AI prioritization', { exact: true }).waitFor();
  const firstStep = analyst.getByRole('list', { name: 'Investigation steps' }).locator(':scope > li').first();
  assert.match(await firstStep.innerText(), /Audit rate admission and cooldown/);
  await analyst.getByText('Provider call p95 (29 ms · n=2) was higher than Retrieval p95 (8 ms · n=2) in this capture.').waitFor();
  const expectedP95 = process.argv.includes('--negative-control') ? 99 : 42;
  assert.match(await analyst.getByText(/HTTP end-to-end p95 ·/).first().innerText(),
    new RegExp(`HTTP end-to-end p95 · ${expectedP95} ms · n=2`));
  await analyst.getByRole('button', { name: 'Clear Analyst chat' }).click();
  await analyst.getByRole('log').waitFor({ state: 'detached' });
  await askAnalyst('How many tokens did we use?');
  await analyst.getByText('Deterministic analysis', { exact: true }).waitFor();
  await analyst.getByText('Measured facts', { exact: true }).click();
  assert.equal(await analyst.getByText('Median reported total', { exact: true }).locator('..').locator('dd').innerText(), 'Unavailable');

  await page.getByRole('button', { name: /Historical evaluation/ }).click();
  await analyst.getByRole('log').waitFor({ state: 'detached' });
  await askAnalyst('What should I investigate first?');
  await analyst.getByText('Mock AI prioritization', { exact: true }).waitFor();
  assert.match(await firstStep.innerText(), /Replay post-response verification/);
  await page.getByRole('button', { name: /Live operations Snapshot available/ }).click();
  await page.getByRole('button', { name: 'Refresh snapshots' }).click();
  await page.getByText('2 joined to a worker', { exact: true }).waitFor();
  await page.getByText(/Capture window ·/).waitFor();
  await page.getByRole('button', { name: /Mock replay/ }).click();
  await page.setViewportSize({ width: 390, height: 844 });
  await chart.waitFor();
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), true);
  await page.getByRole('link', { name: '← Advisor' }).click();
  await page.getByRole('heading', { name: 'Security workspace' }).waitFor();
  assert.deepEqual(requests, [...Array(2).fill('/api/v1/questions'), ...Array(3).fill('/api/v1/analytics/analyst')]);
  assert.deepEqual(external, [], 'Browser attempted a non-loopback request');

  const timings = [];
  for (let index = 0; index < 30; index++) {
    const started = performance.now();
    const response = await fetch(base + '/api/v1/analytics', { cache: 'no-store', signal: AbortSignal.timeout(3000) });
    assert.equal(response.headers.get('cache-control'), 'no-store');
    assert.equal((await response.json()).cohorts.mock.status, 'available');
    timings.push(performance.now() - started);
  }
  const p95 = timings.sort((a, b) => a - b)[Math.ceil(0.95 * timings.length) - 1];
  assert.ok(p95 <= 100, `Dashboard read p95 ${p95.toFixed(2)} ms exceeds 100 ms`);
  console.log(`Advisor, dashboard and Analyst browser smoke passed. Zero external page requests. Snapshot read p95 ${p95.toFixed(2)} ms (n=${timings.length}).`);
} finally {
  try {
    await browser?.close();
  } finally {
    for (const { child } of children) child.kill();
    await Promise.all(children.map(({ stopped }) => stopped));
    await rm(directory, { recursive: true, force: true });
  }
}
