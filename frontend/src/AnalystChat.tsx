import { useEffect, useRef, useState } from 'react';
import type { FormEvent } from 'react';

const examples = [
  'What should I investigate first?',
  'Where is the latency?',
  'Why did requests fail?',
  'How many tokens did we use?',
  'What security controls blocked requests?',
  'How efficient was the replay?',
];

const statuses = {
  snapshot_missing: 'No snapshot published for this cohort.',
  snapshot_invalid: 'The snapshot failed local validation.',
  snapshot_changed: 'The snapshot changed. Refresh snapshots and ask again.',
  unsupported_question: 'Choose a question about this cohort’s latency, failures, tokens, security or resources.',
  no_measurements: 'There are no measured observations for this question in the selected capture.',
};
const fallbacks = {
  provider_timeout: 'AI explanation timed out. Showing the deterministic analysis.',
  provider_rate_limited: 'AI explanation was rate limited. Showing the deterministic analysis.',
  provider_failed: 'AI explanation was unavailable. Showing the deterministic analysis.',
  invalid_explanation: 'AI explanation failed validation. Showing the deterministic analysis.',
  budget_exceeded: 'AI explanation exceeded the budget. Showing the deterministic analysis.',
};
const number = new Intl.NumberFormat(undefined, { maximumFractionDigits: 2 }).format;
const date = new Intl.DateTimeFormat(undefined, {
  dateStyle: 'medium', timeStyle: 'short',
}).format;

type AnalystAnswer = {
  status: 'answered' | keyof typeof statuses;
  mode: 'deterministic' | 'mock_ai' | 'fallback';
  fallback_reason: keyof typeof fallbacks | null;
  cohort: string;
  revision: string;
  window: { start: string; end: string } | null;
  summary: string;
  facts: { key: string; label: string; unit: string; value: number | null; samples: number }[];
  steps: { title: string; action: string; evidence: string[] }[];
  comparison: { first: string; second: string; relation: 'higher' | 'lower' } | null;
};
type Turn = { question: string; answer?: AnalystAnswer; error?: string };

function FactValue({ fact }: { fact: AnalystAnswer['facts'][number] }) {
  return fact.value === null ? <>Unavailable</> : <>{number(fact.value)} {fact.unit} · n={number(fact.samples)}</>;
}

function Reply({ answer, label }: { answer: AnalystAnswer; label: string }) {
  if (answer.status !== 'answered') return <p role="status">{statuses[answer.status]}</p>;
  const first = answer.facts.find(fact => fact.key === answer.comparison?.first);
  const second = answer.facts.find(fact => fact.key === answer.comparison?.second);
  return <>
    <div className="analyst-reply-meta">
      <strong>{answer.mode === 'mock_ai' ? 'Mock AI prioritization' : 'Deterministic analysis'}</strong>
      <span>{label} · {answer.window
        ? `${date(new Date(answer.window.start))} to ${date(new Date(answer.window.end))}`
        : 'Capture window unavailable'}</span>
    </div>
    {answer.fallback_reason && <p role="status">{fallbacks[answer.fallback_reason]}</p>}
    <p>{answer.summary}</p>
    {answer.comparison && first && second && <p className="analyst-comparison">
      {first.label} (<FactValue fact={first} />) was {answer.comparison.relation} than {second.label} (<FactValue fact={second} />) in this capture.
    </p>}
    {answer.steps.length > 0 && <ol className="analyst-steps" aria-label="Investigation steps">
      {answer.steps.map(step => <li key={step.title}>
        <strong>{step.title}</strong>
        <p>{step.action}</p>
        <ul className="analyst-evidence" aria-label="Supporting metrics">
          {step.evidence.map(key => {
            const fact = answer.facts.find(item => item.key === key);
            return fact && <li key={key}>{fact.label} · <FactValue fact={fact} /></li>;
          })}
        </ul>
      </li>)}
    </ol>}
    <details className="analytics-details">
      <summary>Measured facts</summary>
      <dl className="analyst-facts">
        {answer.facts.map(fact => <div key={fact.key}>
          <dt>{fact.label}</dt><dd><FactValue fact={fact} /></dd>
        </div>)}
      </dl>
    </details>
  </>;
}

export default function AnalystChat({ cohort, label, revision }: {
  cohort: string; label: string; revision: string | null;
}) {
  const [question, setQuestion] = useState('');
  const [turns, setTurns] = useState<Turn[]>([]);
  const [busy, setBusy] = useState(false);
  const request = useRef<AbortController | null>(null);
  const input = useRef<HTMLInputElement | null>(null);

  useEffect(() => () => request.current?.abort(), []);

  async function submit(event: FormEvent) {
    event.preventDefault();
    const text = question.trim();
    if (!text || !revision || request.current) return;
    const controller = new AbortController();
    request.current = controller;
    setBusy(true);
    setQuestion('');
    setTurns(previous => [...previous.slice(-11), { question: text }]);
    let response: Turn;
    try {
      const reply = await fetch('/api/v1/analytics/analyst', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ cohort, revision, question: text }), cache: 'no-store',
        signal: AbortSignal.any([controller.signal, AbortSignal.timeout(20000)]),
      });
      if (reply.ok) {
        const answer = await reply.json() as AnalystAnswer;
        if (answer.cohort !== cohort || answer.revision !== revision
            || (answer.status !== 'answered' && !Object.hasOwn(statuses, answer.status))) throw new Error();
        response = { question: text, answer };
      } else {
        response = { question: text, error: reply.status === 503
          ? 'The Analyst is busy. Try again when the current request finishes.'
          : reply.status === 504 ? 'Snapshot analysis timed out.' : 'The Analyst could not accept this question.' };
      }
    } catch {
      response = { question: text, error: 'The Analyst could not complete this request.' };
    }
    if (!controller.signal.aborted) {
      setTurns(previous => [...previous.slice(0, -1), response]);
      request.current = null;
      setBusy(false);
      input.current?.focus();
    }
  }

  return <section id="performance-analyst" className="analytics-panel analyst-panel" aria-label="Performance Analyst">
    <div className="analyst-heading">
      <div>
        <h2>Performance Analyst</h2>
        <p className="analytics-description">Ask about the selected capture. Questions are interpreted locally.</p>
      </div>
      <button type="button" className="text-button" disabled={!turns.length || busy} onClick={() => {
        setTurns([]);
        setQuestion('');
        input.current?.focus();
      }}>Clear Analyst chat</button>
    </div>
    {revision ? <>
      {turns.length > 0 && <div role="log" aria-label="Analyst conversation" aria-busy={busy} className="analyst-log">
        {turns.map((turn, index) => <article key={index} className="analyst-turn">
          <p className="analyst-question">{turn.question}</p>
          {turn.answer ? <Reply answer={turn.answer} label={label} />
            : <p role={turn.error ? 'alert' : 'status'}>{turn.error ?? 'Reading the selected capture…'}</p>}
        </article>)}
      </div>}
      <div className="analyst-prompts" role="group" aria-label="Analyst question examples">
        {examples.map(example => <button type="button" key={example} disabled={busy} onClick={() => {
          setQuestion(example);
          input.current?.focus();
        }}>{example}</button>)}
      </div>
      <form className="analyst-composer" onSubmit={submit}>
        <label htmlFor="analyst-question">Ask the Performance Analyst</label>
        <div>
          <input id="analyst-question" ref={input} value={question} maxLength={512} disabled={busy}
            onChange={event => setQuestion(event.target.value)} />
          <button type="submit" className="send-button" disabled={busy || !question.trim()}>Ask Analyst</button>
        </div>
      </form>
    </> : <p className="analytics-description">Analyst chat requires an available snapshot for this cohort.</p>}
  </section>;
}
