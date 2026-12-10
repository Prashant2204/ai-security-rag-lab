import { useEffect, useState } from 'react';
import type { ReactNode } from 'react';
import AnalystChat from './AnalystChat';
import './analytics.css';

const cohorts = {
  local_operational: {
    label: 'Live operations',
    detail: 'A saved capture from local Advisor operations. Refresh reads the latest published snapshot.',
  },
  mock: {
    label: 'Mock replay',
    detail: 'Offline evaluation using a simulated provider. Any token usage reported here is fixture data.',
  },
  archived_live: {
    label: 'Historical evaluation',
    detail: 'Archived Advisor evaluation with recorded live provider calls. Judge calibration is a separate evaluation.',
  },
};
type Cohort = keyof typeof cohorts;
const cohortKeys = Object.keys(cohorts) as Cohort[];
type Distribution = { count: number; median: number | null; p95: number | null };
export type Snapshot = {
  summary: {
    http_records: number;
    worker_records: number;
    joined: number;
    http_without_worker: number;
    http_success_without_worker: number;
    worker_without_http: number;
    dispatches: number;
    cooldown_preflight: number;
    cooldown_admission: number;
    post_response_rejection: number;
    provider_status: Record<string, number>;
    http_errors: Record<string, number>;
    worker_errors: Record<string, number>;
    latency_ms: Record<string, Distribution>;
    estimated_tokens: Record<string, Distribution>;
    reported_tokens: Record<string, Distribution>;
  };
  window: { start: string; end: string } | null;
  replay_resources: {
    python_cpu_ms: Distribution;
    encoder_calls: Distribution;
    python_rss_mib: number | null;
    postgres_memory_mib: number | null;
    postgres_batch_cpu_ms: number | null;
  } | null;
};
type CohortResult = { status: 'available'; snapshot: Snapshot; revision: string } | { status: 'missing' | 'invalid' };
type Dashboard = { schema_version: 1; cohorts: Record<Cohort, CohortResult> };
const formatNumber = new Intl.NumberFormat(undefined, { maximumFractionDigits: 2 }).format;
const formatDate = new Intl.DateTimeFormat(undefined, {
  year: 'numeric', month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit', timeZoneName: 'short',
}).format;

const latencyMetrics = [
  ['HTTP end to end', 'http_ms'],
  ['Request intake', 'intake_ms'],
  ['Advisor worker', 'worker_ms'],
  ['Preflight', 'preflight_ms'],
  ['Preparation', 'preparation_ms'],
  ['Context selection', 'context_selection_ms'],
  ['Retrieval', 'retrieval_ms'],
  ['Evidence validation', 'evidence_validation_ms'],
  ['Evidence packing', 'packing_ms'],
  ['Provider call', 'provider_call_ms'],
  ['Verification', 'verification_ms'],
  ['Response validation', 'response_validation_ms'],
] as const;
const estimatedMetrics = [
  ['Estimated input', 'input_tokens'],
  ['Requested completion allowance', 'completion_allowance'],
] as const;
const reportedMetrics = [
  ['Prompt', 'prompt_tokens'], ['Completion', 'completion_tokens'], ['Total', 'total_tokens'],
  ['Reasoning', 'reasoning_tokens'], ['Cached', 'cached_tokens'],
] as const;
const securityMetrics = [
  ['Outbound privacy blocks', 'outbound_sensitive_data'],
  ['Outbound instruction blocks', 'outbound_suspicious_content'],
  ['Unapproved source transmission blocks', 'source_transmission_not_authorized'],
  ['Invalid evidence provenance', 'invalid_evidence_provenance'],
  ['Invalid citation rejections', 'invalid_citation'],
  ['Unsafe output rejections', 'unsafe_generation_output'],
] as const;

function metricValue(value: number | null, unit: string) {
  return value === null ? 'Unavailable' : [formatNumber(value), unit].filter(Boolean).join(' ');
}

function selectMetrics<T>(labels: readonly (readonly [string, string])[], values: Record<string, T>) {
  return labels.map(([label, key]) => [label, values[key]] as const);
}

function Panel({ title, description, children }: { title: string; description?: string; children: ReactNode }) {
  return <section className="analytics-panel" aria-label={title}>
    <h2>{title}</h2>
    {description && <p className="analytics-description">{description}</p>}
    {children}
  </section>;
}

function DistributionChart({ rows, unit }: { rows: readonly (readonly [string, Distribution])[]; unit: string }) {
  const scale = Math.max(1, ...rows.map(([, value]) => value.p95 ?? 0));
  return <ul className="chart-list">
    {rows.map(([label, value]) => <li key={label}>
      <div className="metric-row">
        <strong>{label}</strong>
        {value.count ? <span>p50 {metricValue(value.median, unit)} · p95 {metricValue(value.p95, unit)} · n={value.count}</span>
          : <span>Unavailable</span>}
      </div>
      {value.p95 !== null && value.median !== null && <div className="metric-track" aria-hidden="true">
        <span className="metric-p95" style={{ width: `${100 * value.p95 / scale}%` }} />
        <span className="metric-p50" style={{ width: `${100 * value.median / scale}%` }} />
      </div>}
    </li>)}
  </ul>;
}

function CountChart({ rows }: { rows: readonly (readonly [string, number])[] }) {
  const scale = Math.max(1, ...rows.map(([, count]) => count));
  return <ul className="chart-list">
    {rows.map(([label, count]) => <li key={label}>
      <div className="metric-row"><strong>{label}</strong><span>{formatNumber(count)}</span></div>
      <div className="metric-track" aria-hidden="true">
        <span className="metric-count" style={{ width: `${100 * count / scale}%` }} />
      </div>
    </li>)}
  </ul>;
}

function ChartKey() {
  return <p className="chart-key"><span className="key-p50">p50 · median</span><span className="key-p95">p95 · 95th percentile</span></p>;
}

function Metrics({ snapshot, cohort }: { snapshot: Snapshot; cohort: Cohort }) {
  const { summary, replay_resources: resources } = snapshot;
  const { http_ms: httpLatency } = summary.latency_ms;
  const { total_tokens: totalTokens } = summary.reported_tokens;
  const statuses = Object.entries(summary.provider_status).map(([code, count]) => [`HTTP ${code}`, count] as const);
  const httpErrors = Object.entries(summary.http_errors).sort((a, b) => b[1] - a[1]);
  const workerErrors = Object.entries(summary.worker_errors).sort((a, b) => b[1] - a[1]);
  const cards = [
    ['HTTP traces', formatNumber(summary.http_records), `${formatNumber(summary.joined)} joined to a worker`],
    ['End-to-end p95', metricValue(httpLatency.p95, 'ms'), `${formatNumber(httpLatency.count)} measured requests`],
    ['Dispatches', formatNumber(summary.dispatches), `${formatNumber(summary.joined)} joined worker traces`],
    ['Median reported tokens', metricValue(totalTokens.median, ''), `${formatNumber(totalTokens.count)} with reported totals`],
  ];
  return <>
    {!summary.http_records && <p className="analytics-description empty-capture">This capture contains no HTTP traces.</p>}
    <dl className="metric-cards">
      {cards.map(([label, value, sample]) => <div key={label}>
        <dt>{label}</dt><dd>{value}<small>{sample}</small></dd>
      </div>)}
    </dl>
    <div className="analytics-grid">
      <Panel title="Pipeline latency" description="HTTP measurements use all HTTP traces. Worker stages use matched traces and may overlap.">
        <ChartKey />
        <DistributionChart rows={selectMetrics(latencyMetrics, summary.latency_ms)} unit="ms" />
      </Panel>
      <Panel title="Token usage" description={cohort === 'mock'
        ? 'Reservations come from the request budget. Reported values, when present, come from the mock provider.'
        : 'Reservations come from the request budget. Usage observations come from provider responses.'}>
        <ChartKey />
        <h3>Estimated and reserved tokens</h3>
        <DistributionChart rows={selectMetrics(estimatedMetrics, summary.estimated_tokens)} unit="tokens" />
        <h3>Reported tokens</h3>
        <DistributionChart rows={selectMetrics(reportedMetrics, summary.reported_tokens)} unit="tokens" />
      </Panel>
      <Panel title="Reliability" description="Capture coverage, reported errors and provider outcomes for the selected cohort.">
        <CountChart rows={[
          ['HTTP traces without a worker trace', summary.http_without_worker],
          ['HTTP 200 without a worker trace', summary.http_success_without_worker],
          ['Worker traces without an HTTP trace', summary.worker_without_http],
          ['Cooldown at preflight', summary.cooldown_preflight],
          ['Cooldown at admission', summary.cooldown_admission],
          ['Rejected after provider HTTP 200', summary.post_response_rejection],
        ]} />
        <h3>Provider statuses</h3>
        {statuses.length ? <>
          <p className="analytics-description">{statuses.reduce((total, [, count]) => total + count, 0)} of {summary.dispatches} dispatches reported a status.</p>
          <CountChart rows={statuses} />
        </> : <p className="analytics-description">Unavailable · no provider statuses recorded.</p>}
        <details className="analytics-details">
          <summary>Recorded errors by layer</summary>
          <h3>HTTP · {summary.http_records} traces</h3>
          {httpErrors.length ? <CountChart rows={httpErrors} /> : <p className="analytics-description">No HTTP error codes recorded.</p>}
          <h3>Worker · {summary.joined} joined traces</h3>
          {workerErrors.length ? <CountChart rows={workerErrors} /> : <p className="analytics-description">No worker errors recorded.</p>}
        </details>
      </Panel>
      <Panel title="Security controls" description={`Recorded failure reasons across ${summary.joined} joined worker traces. These counts do not measure how often controls ran.`}>
        {summary.joined > 0
          ? <CountChart rows={securityMetrics.map(([label, key]) => [label, summary.worker_errors[key] ?? 0])} />
          : <p className="analytics-description">Unavailable · no joined worker traces.</p>}
      </Panel>
      <Panel title="Resource efficiency" description={resources ? 'Resource measurements from the Phase 11 warm mock replay.' : undefined}>
        {resources ? <>
          <div className="resource-charts">
            <DistributionChart rows={[[ 'Python CPU per request', resources.python_cpu_ms ]]} unit="ms" />
            <DistributionChart rows={[[ 'Encoder calls per request', resources.encoder_calls ]]} unit="calls" />
          </div>
          <dl className="resource-values">
            <div><dt>Python RSS after batch</dt><dd>{metricValue(resources.python_rss_mib, 'MiB')}</dd></div>
            <div><dt>PostgreSQL container memory after batch</dt><dd>{metricValue(resources.postgres_memory_mib, 'MiB')}</dd></div>
            <div><dt>PostgreSQL container CPU over batch</dt><dd>{metricValue(resources.postgres_batch_cpu_ms, 'ms')}</dd></div>
          </dl>
        </> : <p className="analytics-description">Unavailable for this capture.</p>}
      </Panel>
    </div>
  </>;
}

export default function Analytics() {
  const [dashboard, setDashboard] = useState<Dashboard | null>(null);
  const [requested, setRequested] = useState<Cohort | null>(null);
  const [revision, setRevision] = useState(0);
  const [state, setState] = useState<'loading' | 'ready' | 'error'>('loading');

  useEffect(() => {
    const controller = new AbortController();
    const signal = AbortSignal.any([controller.signal, AbortSignal.timeout(5000)]);
    async function read() {
      try {
        const response = await fetch('/api/v1/analytics', { cache: 'no-store', signal });
        if (!response.ok) throw new Error();
        const data = await response.json() as Dashboard;
        if (data.schema_version !== 1 || !cohortKeys.every(key =>
          ['available', 'missing', 'invalid'].includes(data.cohorts?.[key]?.status))) throw new Error();
        if (!controller.signal.aborted) {
          setDashboard(data);
          setState('ready');
        }
      } catch {
        if (!controller.signal.aborted) {
          setDashboard(null);
          setState('error');
        }
      }
    }
    void read();
    return () => controller.abort();
  }, [revision]);

  const active = requested ?? cohortKeys.find(key => dashboard?.cohorts[key].status === 'available') ?? 'local_operational';
  const current = dashboard?.cohorts[active];
  const window = current?.status === 'available' ? current.snapshot.window : null;
  const snapshotRevision = current?.status === 'available' ? current.revision : null;

  return <div className="app-shell analytics-shell">
    <header className="site-header">
      <nav className="workspace-links" aria-label="Workspace">
        <a href="/">← Advisor</a>
        {state === 'ready' && <a href="#performance-analyst">Performance Analyst</a>}
      </nav>
      <span className="local-badge">Local development</span>
    </header>
    <main>
      <div className="analytics-heading">
        <div><h1>Advisor analytics</h1><p>Performance, reliability and security across recorded Advisor requests.</p></div>
        <button className="refresh-snapshot" disabled={state === 'loading'} onClick={() => {
          setState('loading');
          setRevision(previous => previous + 1);
        }}>Refresh snapshots</button>
      </div>
      <div className="cohort-picker" role="group" aria-label="Data cohort">
        {cohortKeys.map(key => <button key={key} aria-pressed={key === active} onClick={() => setRequested(key)}>
          {cohorts[key].label}
          <small>{dashboard?.cohorts[key].status === 'available' ? 'Snapshot available'
            : dashboard?.cohorts[key].status === 'invalid' ? 'Snapshot invalid'
              : dashboard ? 'No snapshot' : 'Status unavailable'}</small>
        </button>)}
      </div>
      <div className="cohort-description">
        <p>{cohorts[active].detail}</p>
        {current?.status === 'available' && <p>{window
          ? <>Capture window · <time dateTime={window.start}>{formatDate(new Date(window.start))}</time> to <time dateTime={window.end}>{formatDate(new Date(window.end))}</time></>
          : 'Capture window unavailable.'}</p>}
      </div>
      {state === 'loading' ? <p role="status" className="snapshot-message">Reading local snapshots…</p>
        : state === 'error' ? <p role="alert" className="snapshot-message">Analytics unavailable. Check the local backend connection.</p>
          : current?.status === 'available' ? <Metrics snapshot={current.snapshot} cohort={active} />
            : <p role="status" className="snapshot-message">
              {current?.status === 'invalid' ? 'The snapshot failed local validation.' : 'No snapshot published for this cohort.'}
            </p>}
      {state === 'ready' && <AnalystChat key={`${active}:${snapshotRevision}`} cohort={active}
        label={cohorts[active].label} revision={snapshotRevision} />}
    </main>
  </div>;
}
