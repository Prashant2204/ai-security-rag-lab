// Run against Vite + FastAPI + the existing corpus. Live inference must stay disabled.
import assert from 'node:assert/strict';

const base = 'http://127.0.0.1:5173';
for (const [path, body, status, value] of [
  ['/', undefined, 200, undefined],
  ['/health', undefined, 200, 'ok'],
  ['/ready', undefined, 200, 'ready'],
  ['/api/v1/questions', { question: 'How can I restrict tool permissions?' }, 503, 'generation_not_enabled'],
  ['/api/v1/questions', { question: 'Hello', history: [] }, 503, 'generation_not_enabled'],
  ['/api/v1/questions', { question: 'Hello', history: {} }, 422, 'invalid_request'],
]) {
  const response = await fetch(base + path, {
    method: body === undefined ? 'GET' : 'POST',
    ...(body === undefined ? {} : { headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }),
    signal: AbortSignal.timeout(75000),
    redirect: 'error',
  });
  assert.equal(response.status, status, `${path}: unexpected HTTP status`);
  if (value) {
    const data = await response.json();
    assert.equal(data.status ?? data.error?.code, value, `${path}: unexpected response`);
    if (path === '/ready') assert.equal(data.generation_enabled, false, 'Checks require disabled inference');
    assert.equal(response.headers.get('cache-control'), 'no-store');
  } else {
    assert.match(await response.text(), /<div id="root"><\/div>/);
  }
  console.log(`${path}: ${status}, ${value ?? 'frontend HTML'}`);
}
