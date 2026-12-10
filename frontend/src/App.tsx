import { useEffect, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { ApiError, askQuestion, checkBackend, conversationHistory, questionBody } from './api';
import type { Answer, HistoryTurn } from './api';
import { AnswerView } from './components/AnswerView';

const examples = [
  'How can I reduce prompt injection risks in a RAG application?',
  'What controls help prevent sensitive information disclosure in LLM applications?',
  'How should I restrict the permissions of an AI agent’s tools?',
];
type Exchange = { id: number; question: string; history: HistoryTurn[]; answer?: Answer; error?: string; retryOf?: number; resolved?: boolean };
type Backend = { state: 'checking' | 'ready' | 'unavailable'; message: string; generationEnabled: boolean | null };
const errorMessage = (error: unknown) => error instanceof ApiError
  ? error.message : 'An unexpected error occurred. Please try again.';

export default function App() {
  const title = import.meta.env.VITE_APP_TITLE || 'AI Security & Trust Platform';
  const [question, setQuestion] = useState('');
  const [exchanges, setExchanges] = useState<Exchange[]>([]);
  const [pending, setPending] = useState(false);
  const [validation, setValidation] = useState('');
  const [cooldownUntil, setCooldownUntil] = useState(0);
  const [now, setNow] = useState(Date.now);
  const [backend, setBackend] = useState<Backend>({ state: 'checking', message: 'Checking local backend…', generationEnabled: null });
  const active = useRef<AbortController | null>(null);
  const probe = useRef<AbortController | null>(null);
  const nextId = useRef(0);
  const composer = useRef<HTMLTextAreaElement>(null);
  const latest = useRef<HTMLDivElement>(null);
  const context = conversationHistory(exchanges);
  const cooldownSeconds = Math.max(0, Math.ceil((cooldownUntil - now) / 1000));

  async function refreshBackend() {
    probe.current?.abort();
    const controller = new AbortController();
    probe.current = controller;
    setBackend({ state: 'checking', message: 'Checking local backend…', generationEnabled: null });
    try {
      const generationEnabled = await checkBackend(controller.signal);
      if (!controller.signal.aborted) setBackend({ state: 'ready', message: 'Local resources ready', generationEnabled });
    } catch (error) {
      if (!controller.signal.aborted) setBackend({ state: 'unavailable', message: errorMessage(error), generationEnabled: null });
    }
  }

  useEffect(() => {
    void refreshBackend();
    return () => { probe.current?.abort(); active.current?.abort(); };
  }, []);
  useEffect(() => { latest.current?.scrollIntoView?.({ block: 'nearest' }); }, [exchanges, pending]);
  useEffect(() => {
    if (!pending && exchanges.length) composer.current?.focus();
  }, [pending, exchanges.length]);

  useEffect(() => {
    const current = Date.now();
    setNow(current);
    if (cooldownUntil <= current) return;
    const timer = setInterval(() => {
      const current = Date.now();
      setNow(current);
      if (current >= cooldownUntil) clearInterval(timer);
    }, 1000);
    return () => clearInterval(timer);
  }, [cooldownUntil]);

  async function submit(value: string, retryHistory?: HistoryTurn[], retryOf?: number) {
    if (active.current || backend.state !== 'ready' || Date.now() < cooldownUntil) return;
    const history = retryHistory ?? context.history;
    try {
      questionBody(value, history);
    } catch (error) {
      setValidation(errorMessage(error));
      return;
    }
    probe.current?.abort();
    const controller = new AbortController();
    active.current = controller;
    const id = nextId.current++;
    setExchanges(previous => [...previous, { id, question: value, history, ...(retryOf !== undefined ? { retryOf } : {}) }]);
    setQuestion('');
    setValidation('');
    setPending(true);
    try {
      const answer = await askQuestion(value, controller.signal, history);
      if (!controller.signal.aborted) {
        setExchanges(previous => previous.map(item => item.id === id ? { ...item, answer }
          : retryOf !== undefined && (item.id === retryOf || item.retryOf === retryOf) && item.error
            ? { ...item, resolved: true } : item));
      }
    } catch (error) {
      if (!controller.signal.aborted) {
        setExchanges(previous => previous.map(item => item.id === id ? { ...item, error: errorMessage(error) } : item));
        if (error instanceof ApiError && error.code === 'provider_rate_limited' && error.retryAfter !== undefined) {
          const receivedAt = Date.now();
          const deadline = receivedAt + error.retryAfter * 1000;
          setNow(receivedAt);
          setCooldownUntil(previous => Math.max(previous, deadline));
        }
        if (error instanceof ApiError && ['network_error', 'dependencies_unavailable'].includes(error.code)) {
          setBackend({ state: 'unavailable', message: error.message, generationEnabled: null });
        }
      }
    } finally {
      if (!controller.signal.aborted) {
        active.current = null;
        setPending(false);
      }
    }
  }

  function onSubmit(event: FormEvent) {
    event.preventDefault();
    void submit(question);
  }

  function chooseExample(example: string) {
    setQuestion(example);
    setValidation('');
    composer.current?.focus();
  }

  function clearConversation() {
    setExchanges([]);
    setValidation('');
    composer.current?.focus();
  }

  return (
    <div className="app-shell">
      <header className="site-header">
        <div className="brand">
          <span className="brand-mark" aria-hidden="true">S</span>
          <div>
            <p className="eyebrow">AI SECURITY ADVISOR</p>
            <h1>{title}</h1>
          </div>
        </div>
        <nav className="workspace-links" aria-label="Workspace">
          <a href="/analytics">Analytics</a>
          <span className="local-badge">Local development</span>
        </nav>
      </header>
      <main>
        <section className="status-bar" aria-label="Backend availability">
          <div role="status">
            <span className={`status-dot ${backend.state}`} aria-hidden="true" />
            {backend.message}
          </div>
          <button className="text-button" onClick={() => void refreshBackend()} disabled={pending || backend.state === 'checking'}>
            Check connection
          </button>
        </section>
        {cooldownSeconds > 0 && <p role="status" className="notice">
          Groq cooldown: {cooldownSeconds} seconds remaining. Sending and retry are paused.
        </p>}
        <div className={`safety-note${backend.generationEnabled ? ' live' : ''}`}>
          {backend.generationEnabled === true ? (
            <><strong>Local live inference is enabled.</strong> Questions, recent context and selected source excerpts
              are sent to Groq. One evidence-bound model call per turn; Groq request and token limits apply.</>
          ) : backend.generationEnabled === false ? (
            <><strong>Live inference is disabled.</strong> Enablement requires the explicit backend startup opt-in.</>
          ) : (
            <><strong>Inference status unavailable.</strong> Check the local backend connection before sending.</>
          )}
        </div>
        <section className="chat-panel" aria-label="Security advisor chat">
          <div className="chat-toolbar">
            <h2>Security workspace</h2>
            <button className="text-button" disabled={!exchanges.length || pending} onClick={clearConversation}>
              Clear conversation
            </button>
          </div>
          {exchanges.length === 0 ? (
            <div className="welcome">
              <p className="eyebrow">BUILD WITH EVIDENCE</p>
              <h2>Make your next AI security decision clearer.</h2>
              <p>
                Explore risks and controls for LLM applications, RAG systems and AI agents,
                with references to the source evidence.
              </p>
              <div className="examples" aria-label="Example questions">
                {examples.map(example => (
                  <button key={example} onClick={() => chooseExample(example)}>
                    {example}<span aria-hidden="true">↗</span>
                  </button>
                ))}
              </div>
              <p className="welcome-caption">Choose an example to edit it before sending.</p>
            </div>
          ) : (
            <div className="conversation" role="log" aria-label="Conversation" aria-live="polite" aria-relevant="additions text" aria-busy={pending}>
              {exchanges.map(item => (
                <article className="exchange" key={item.id}>
                  <div className="question">
                    <h3>You</h3>
                    <p className="prose-text">{item.question}</p>
                  </div>
                  <div className="response">
                    <h3>Security advisor</h3>
                    {item.answer ? (
                      <AnswerView answer={item.answer} />
                    ) : item.error ? (
                      <div className="error-message" role="alert">
                        <p>{item.error}</p>
                        <button className="text-button" disabled={pending || cooldownSeconds > 0 || backend.state !== 'ready'} onClick={() => void submit(item.question, item.history, item.retryOf ?? item.id)}>
                          Retry question
                        </button>
                      </div>
                    ) : (
                      <p className="loading" role="status">Checking evidence and preparing a response…</p>
                    )}
                  </div>
                </article>
              ))}
              <div ref={latest} />
            </div>
          )}
          <form className="composer" onSubmit={onSubmit}>
            <label htmlFor="question">Your AI security question</label>
            <textarea
              id="question"
              ref={composer}
              value={question}
              rows={3}
              disabled={pending}
              placeholder="Ask about a risk, control or implementation decision…"
              aria-describedby={`privacy-note context-note${validation ? ' question-error' : ''}`}
              aria-invalid={Boolean(validation)}
              onChange={event => { setQuestion(event.target.value); setValidation(''); }}
              onKeyDown={event => {
                if (event.key !== 'Enter' || event.shiftKey || event.nativeEvent.isComposing) return;
                event.preventDefault();
                if (question.trim()) event.currentTarget.form?.requestSubmit();
              }}
            />
            {validation && <p id="question-error" className="validation" role="alert">{validation}</p>}
            <div className="composer-footer">
              <span>One question at a time · {Array.from(question).length.toLocaleString()} / 8,192 characters</span>
              <button className="send-button" type="submit" disabled={pending || cooldownSeconds > 0 || backend.state !== 'ready' || !question.trim()}>
                {pending ? 'Waiting…' : 'Send question'} <span aria-hidden="true">↑</span>
              </button>
            </div>
            <p id="privacy-note" className="privacy">
              <strong>Protect your information.</strong> Do not submit secrets, credentials,
              personal data or confidential material.
            </p>
          </form>
        </section>
        <p id="context-note" className="context-note">
          Conversation stays in this tab’s memory and disappears on clear or reload. New follow-ups use up
          to ten recent successful exchanges. Limits: 8,192 characters per
          message and 12,000 context characters total. Older or oversized messages are omitted.
          Previous answers are untrusted context, not source evidence.
          {' '}Earlier questions included: {context.history.filter(turn => turn.role === 'user').length};
          {' '}earlier replies included: {context.history.filter(turn => turn.role === 'assistant').length}.
          {(context.omittedQuestions > 0 || context.omittedReplies > 0) && <span>
            {' '}Messages not included — questions: {context.omittedQuestions}; replies: {context.omittedReplies}.
            {' '}Restate any needed context or name the control you mean if its earlier reply is unavailable.
          </span>}
          {context.failureBoundary && <span>
            {' '}Failed input is excluded. Earlier successful exchanges remain as reference, but their application assumptions are unconfirmed.
            {' '}Use Retry question explicitly or restate the needed context; failed input is never replayed automatically.
          </span>}
        </p>
        <footer>Evidence supports your review; it does not guarantee correctness or compliance.</footer>
      </main>
    </div>
  );
}
