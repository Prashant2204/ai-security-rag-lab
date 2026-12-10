import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, expect, test, vi } from 'vitest';
import Analytics from './Analytics';
import type { Snapshot } from './Analytics';

const missing = { count: 0, median: null, p95: null };
const latency = { count: 2, median: 30, p95: 42 };
const snapshot = {
  summary: {
    http_records: 2, worker_records: 1, joined: 1, http_without_worker: 1,
    http_success_without_worker: 0, worker_without_http: 0, dispatches: 1,
    cooldown_preflight: 0, cooldown_admission: 0, post_response_rejection: 0,
    provider_status: { '200': 1 }, http_errors: { invalid_request: 1 },
    worker_errors: { outbound_sensitive_data: 1 },
    latency_ms: {
      http_ms: latency, intake_ms: missing, worker_ms: missing, provider_call_ms: missing,
      preflight_ms: missing, preparation_ms: missing, context_selection_ms: missing,
      retrieval_ms: missing, evidence_validation_ms: missing, packing_ms: missing,
      verification_ms: missing, response_validation_ms: missing,
    },
    estimated_tokens: { input_tokens: latency, completion_allowance: latency },
    reported_tokens: {
      prompt_tokens: missing, completion_tokens: missing, total_tokens: missing,
      reasoning_tokens: missing, cached_tokens: missing,
    },
  },
  window: null,
  replay_resources: null,
} satisfies Snapshot;

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

test('shows only the active cohort, marks missing observations and plots measured zero as zero', async () => {
  const data = {
    schema_version: 1,
    cohorts: {
      local_operational: { status: 'missing' },
      mock: { status: 'available', snapshot, revision: 'a'.repeat(64) },
      archived_live: { status: 'invalid' },
    },
  };
  vi.stubGlobal('fetch', vi.fn(async () => ({ ok: true, json: async () => data })));
  render(<Analytics />);
  const pipeline = await screen.findByRole('region', { name: 'Pipeline latency' });
  expect(within(pipeline).getByText('p50 30 ms · p95 42 ms · n=2')).toBeTruthy();
  expect(pipeline.querySelector('.metric-p95')?.getAttribute('style')).toBe('width: 100%;');
  const tokens = screen.getByRole('region', { name: 'Token usage' });
  expect(within(tokens).getAllByText('Unavailable')).toHaveLength(5);
  expect(screen.getByText('Unavailable for this capture.')).toBeTruthy();
  const security = screen.getByRole('region', { name: 'Security controls' });
  expect(within(security).getByText('Outbound privacy blocks').parentElement?.textContent).toBe('Outbound privacy blocks1');
  expect(within(security).getByText('Unsafe output rejections').parentElement?.textContent).toBe('Unsafe output rejections0');

  fireEvent.click(screen.getByRole('button', { name: /Live operations/ }));
  expect(screen.getByText('No snapshot published for this cohort.')).toBeTruthy();
  expect(screen.queryByRole('region', { name: 'Pipeline latency' })).toBeNull();
  fireEvent.click(screen.getByRole('button', { name: /Historical evaluation/ }));
  expect(screen.getByText('The snapshot failed local validation.')).toBeTruthy();
});

test('refresh recovers from a backend connection failure', async () => {
  const fetchSnapshot = vi.fn()
    .mockRejectedValueOnce(new Error('private backend detail'))
    .mockResolvedValueOnce({ ok: true, json: async () => ({
      schema_version: 1,
      cohorts: {
        local_operational: { status: 'available', snapshot, revision: 'b'.repeat(64) },
        mock: { status: 'missing' }, archived_live: { status: 'missing' },
      },
    }) });
  vi.stubGlobal('fetch', fetchSnapshot);
  render(<Analytics />);
  expect((await screen.findByRole('alert')).textContent).toMatch(/Check the local backend/);
  expect(screen.queryByText('private backend detail')).toBeNull();
  fireEvent.click(screen.getByRole('button', { name: 'Refresh snapshots' }));
  expect(await screen.findByRole('region', { name: 'Pipeline latency' })).toBeTruthy();
  expect(fetchSnapshot).toHaveBeenCalledTimes(2);
});
