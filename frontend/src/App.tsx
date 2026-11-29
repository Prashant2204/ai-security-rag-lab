import { useEffect, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { ApiError, askQuestion, checkBackend, questionBody } from './api';
import type { Answer } from './api';
import { AnswerView } from './components/AnswerView';

const examples = [
  'How can I reduce prompt injection risks in a RAG application?',
  'What controls help prevent sensitive information disclosure in LLM applications?',
  'How should I restrict the permissions of an AI agent’s tools?',
];
type Exchange = { id: number; question: string; answer?: Answer; error?: string };
type Backend = { state: 'checking' | 'ready' | 'unavailable'; message: string; generationEnabled: boolean | null };
const errorMessage = (error: unknown) => error instanceof ApiError
  ? error.message : 'An unexpected error occurred. Please try again.';

export default function App() {
  const title = import.meta.env.VITE_APP_TITLE || 'AI Security & Trust Platform';
  const [question, setQuestion] = useState('');
  const [exchanges, setExchanges] = useState<Exchange[]>([]);
  const [pending, setPending] = useState(false);
  const [validation, setValidation] = useState('');
  const [backend, setBackend] = useState<Backend>({ state: 'checking', message: 'Checking local backend…', generationEnabled: null });
  const active = useRef<AbortController | null>(null);
  const probe = useRef<AbortController | null>(null);
  const nextId = useRef(0);
  const composer = useRef<HTMLTextAreaElement>(null);
  const latest = useRef<HTMLDivElement>(null);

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

  async function submit(value: string) {
    if (active.current || backend.state !== 'ready') return;
    try {
      questionBody(value);
    } catch (error) {
      setValidation(errorMessage(error));
      return;
    }
    probe.current?.abort();
    const controller = new AbortController();
    active.current = controller;
    const id = nextId.current++;
    setExchanges(previous => [...previous, { id, question: value }]);
    setQuestion('');
    setValidation('');
    setPending(true);
    try {
      const answer = await askQuestion(value, controller.signal);
      if (!controller.signal.aborted) {
        setExchanges(previous => previous.map(item => item.id === id ? { ...item, answer } : item));
      }
    } catch (error) {
      if (!controller.signal.aborted) {
        setExchanges(previous => previous.map(item => item.id === id ? { ...item, error: errorMessage(error) } : item));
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
        <span className="local-badge">Local development</span>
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
        <div className={`safety-note${backend.generationEnabled ? ' live' : ''}`}>
          {backend.generationEnabled === true ? (
            <><strong>Local live inference is enabled.</strong> Questions and selected source excerpts
              are sent to Groq. At least 65 seconds between attempts; 20 attempts per session.</>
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
                        <button className="text-button" disabled={pending || backend.state !== 'ready'} onClick={() => void submit(item.question)}>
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
            />
            {validation && <p id="question-error" className="validation" role="alert">{validation}</p>}
            <div className="composer-footer">
              <span>One question at a time · {Array.from(question).length.toLocaleString()} / 4,096 characters</span>
              <button className="send-button" type="submit" disabled={pending || backend.state !== 'ready' || !question.trim()}>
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
          Conversation history is displayed in this tab’s memory only and disappears on reload.
          Each question is sent independently; previous messages do not provide context to the backend yet.
        </p>
        <footer>Evidence supports your review; it does not guarantee correctness or compliance.</footer>
      </main>
    </div>
  );
}
