import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import App from './App';
import { ApiError, askQuestion, checkBackend, parseAnswer, questionBody, safeSourceUrl } from './api';
import { AnswerView } from './components/AnswerView';

const citation = {
  passage_id: 'E1.P1', evidence_id: 'E1', excerpt: 'Limit tool permissions.',
  chunk_id: 'a'.repeat(64), source_id: 'synthetic-source', title: 'Synthetic security reference',
  edition: 'Test edition', url: 'https://example.org/security', document_sha256: 'b'.repeat(64),
  pdf_pages: [2], page_labels: { '2': 'ii' },
  source_spans: [{ pdf_page_number: 2, start: 0, end: 23, excerpt_start: 0, excerpt_end: 23 }],
};
const answer = { status: 'answered', claims: [{ text: 'Use least privilege.', citations: [citation] }], notice: null,
  generation: { usage: {}, budget: {}, provider_ms: 1 } };
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } });
let fetchMock: ReturnType<typeof vi.fn>;
beforeEach(() => {
  fetchMock = vi.fn(async (path: string) => json(path === '/health' ? { status: 'ok' } : path === '/ready' ? { status: 'ready', generation_enabled: false } : answer));
  vi.stubGlobal('fetch', fetchMock);
});
afterEach(() => { cleanup(); vi.restoreAllMocks(); vi.unstubAllGlobals(); vi.unstubAllEnvs(); vi.useRealTimers(); });
async function ready() {
  render(<App />);
  await screen.findByText('Local resources ready');
}
async function send(question = 'How do I secure tools?') {
  fireEvent.change(screen.getByLabelText('Your AI security question'), { target: { value: question } });
  fireEvent.click(screen.getByRole('button', { name: /Send question/ }));
}

describe('chat interface', () => {
  it('shows examples, privacy and the independent-question limitation without generating', async () => {
    await ready();
    expect(screen.getByLabelText('Example questions')).toBeTruthy();
    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(screen.queryByRole('log')).toBeNull();
  });
  it('uses backend status to show live processing and refreshes after a restart', async () => {
    await ready();
    fetchMock.mockResolvedValueOnce(json({ status: 'ok' }))
      .mockResolvedValueOnce(json({ status: 'ready', generation_enabled: true }));
    fireEvent.click(screen.getByRole('button', { name: 'Check connection' }));
    await screen.findByText('Local live inference is enabled.');
    expect(screen.getByText(/are sent to Groq/)).toBeTruthy();
    expect(screen.queryByText('Live inference is disabled.')).toBeNull();
    expect(fetchMock).toHaveBeenCalledTimes(4);
  });
  it('shows provider cooldown and session exhaustion without automatic retry', async () => {
    await ready();
    fetchMock.mockResolvedValueOnce(new Response(JSON.stringify({ error: { code: 'generation_rate_limited' } }),
      { status: 429, headers: { 'Retry-After': '65' } }));
    await send();
    await screen.findByText(/Try again in at least 65 seconds/);
    expect(fetchMock).toHaveBeenCalledTimes(3);
    fetchMock.mockResolvedValueOnce(json({ error: { code: 'generation_session_exhausted' } }, 429));
    fireEvent.click(screen.getByRole('button', { name: 'Retry question' }));
    await screen.findByText(/20-attempt local session limit/);
    expect(fetchMock).toHaveBeenCalledTimes(4);
  });
  it('lets users edit an example before sending and clears memory', async () => {
    await ready();
    const examples = screen.getByLabelText('Example questions');
    expect(within(examples).getAllByRole('button')).toHaveLength(3);
    expect(screen.getByText(/Do not submit secrets/)).toBeTruthy();
    expect(screen.getByText(/previous messages do not provide context/)).toBeTruthy();
    expect(screen.getByText('Live inference is disabled.')).toBeTruthy();
    fireEvent.click(within(examples).getAllByRole('button')[0]);
    expect((screen.getByRole('textbox') as HTMLTextAreaElement).value).toContain('prompt injection');
    expect(fetchMock).toHaveBeenCalledTimes(2);
    fireEvent.click(screen.getByRole('button', { name: /Send question/ }));
    await screen.findByText('Use least privilege.');
    const post = fetchMock.mock.calls.find(call => call[0] === '/api/v1/questions');
    expect(JSON.parse(post![1].body)).toEqual({ question: 'How can I reduce prompt injection risks in a RAG application?' });
    fireEvent.click(screen.getByRole('button', { name: 'Clear conversation' }));
    expect(screen.queryByText('Use least privilege.')).toBeNull();
    expect(screen.getByLabelText('Example questions')).toBeTruthy();
  });
  it('sends only the current question and never includes prior history', async () => {
    await ready();
    await send('First question');
    await screen.findByText('Use least privilege.');
    await send('Second question');
    await waitFor(() => expect(screen.getAllByText('Use least privilege.')).toHaveLength(2));
    const posts = fetchMock.mock.calls.filter(call => call[0] === '/api/v1/questions');
    expect(posts.map(call => JSON.parse(call[1].body))).toEqual([{ question: 'First question' }, { question: 'Second question' }]);
    expect(screen.getByText('First question')).toBeTruthy();
    cleanup();
    render(<App />);
    expect(screen.queryByText('First question')).toBeNull();
  });
  it('disables duplicate sends and connection checks during a pending question', async () => {
    await ready();
    let resolve!: (response: Response) => void;
    fetchMock.mockImplementationOnce(() => new Promise<Response>(done => { resolve = done; }));
    await send();
    expect(screen.getByText(/Checking evidence and preparing/)).toBeTruthy();
    expect((screen.getByRole('textbox') as HTMLTextAreaElement).disabled).toBe(true);
    expect((screen.getByRole('button', { name: 'Check connection' }) as HTMLButtonElement).disabled).toBe(true);
    fireEvent.submit(screen.getByRole('textbox').closest('form')!);
    expect(fetchMock).toHaveBeenCalledTimes(3);
    resolve(json(answer));
    await screen.findByText('Use least privilege.');
  });
  it.each([
    ['partial', 'Some requested information is not supported by the supplied evidence.', 'Partial answer'],
    ['insufficient_evidence', 'The supplied evidence is insufficient to answer this question.', 'Insufficient evidence'],
  ])('displays %s responses accurately', async (status, notice, label) => {
    await ready();
    fetchMock.mockResolvedValueOnce(json({ ...answer, status, notice, claims: status === 'partial' ? answer.claims : [] }));
    await send();
    expect(await screen.findByText(label)).toBeTruthy();
    expect(screen.getByText(notice)).toBeTruthy();
    expect(screen.queryByText('Use least privilege.') !== null).toBe(status === 'partial');
  });
  it('shows disabled generation, retains the question and retries only on user action', async () => {
    await ready();
    fetchMock.mockResolvedValueOnce(json({ error: { code: 'generation_not_enabled' } }, 503));
    await send();
    expect(await screen.findByRole('alert')).toBeTruthy();
    expect(screen.getByText(/No generated answer is available/)).toBeTruthy();
    expect(screen.getByText('How do I secure tools?')).toBeTruthy();
    expect(fetchMock).toHaveBeenCalledTimes(3);
    fireEvent.click(screen.getByRole('button', { name: 'Retry question' }));
    await screen.findByText('Use least privilege.');
    expect(fetchMock).toHaveBeenCalledTimes(4);
  });
  it('handles unavailable backend resources and manual recovery', async () => {
    fetchMock.mockResolvedValueOnce(json({ status: 'ok' })).mockResolvedValueOnce(json({ error: { code: 'dependencies_unavailable' } }, 503));
    render(<App />);
    await screen.findByText(/Local backend resources are unavailable/);
    fireEvent.change(screen.getByRole('textbox'), { target: { value: 'Question' } });
    expect((screen.getByRole('button', { name: /Send question/ }) as HTMLButtonElement).disabled).toBe(true);
    fireEvent.click(screen.getByRole('button', { name: 'Check connection' }));
    await screen.findByText('Local resources ready');
  });
  it('rejects invalid local input before sending', async () => {
    await ready();
    await send('x'.repeat(4097));
    expect(await screen.findByRole('alert')).toBeTruthy();
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });
  it('renders malicious model, source and configured title content as text', async () => {
    vi.stubEnv('VITE_APP_TITLE', '<script>alert(1)</script>');
    await ready();
    const malicious = '<img src=x onerror=alert(1)>';
    fetchMock.mockResolvedValueOnce(json({ ...answer, claims: [{ text: malicious, citations: [{ ...citation, title: malicious, excerpt: malicious, url: 'javascript:alert(1)' }] }] }));
    await send();
    await screen.findByText('Evidence-based answer');
    expect(screen.getByRole('heading', { level: 1 }).textContent).toContain('<script>');
    expect(document.querySelector('script, img')).toBeNull();
    expect(screen.queryByRole('link')).toBeNull();
    expect(screen.getByText(/Source link unavailable/)).toBeTruthy();
  });
  it('provides expandable excerpts and safe clickable source links', () => {
    render(<AnswerView answer={parseAnswer(answer)} />);
    fireEvent.click(screen.getByText('Synthetic security reference', { exact: false }));
    expect(screen.getByText('Limit tool permissions.')).toBeTruthy();
    const link = screen.getByRole('link', { name: /Open original source/ });
    expect(link.getAttribute('href')).toBe(citation.url);
    expect(link.getAttribute('rel')).toBe('noopener noreferrer');
    expect(link.getAttribute('referrerpolicy')).toBe('no-referrer');
    expect(screen.getByText(/PDF p. 2/)).toBeTruthy();
  });
});

describe('API boundary', () => {
  it('preserves original input and enforces code-point and serialized UTF-8 limits', () => {
    expect(questionBody('  hello  ')).toBe('{"question":"  hello  "}');
    expect(() => questionBody('  ')).toThrow(ApiError);
    expect(() => questionBody('x'.repeat(4097))).toThrow(/token limit/);
    expect(() => questionBody('😀'.repeat(3000))).toThrow(/too large/);
    expect(() => questionBody('"'.repeat(4096))).toThrow(/too large/);
    expect(() => questionBody('x'.repeat(4096))).not.toThrow();
  });
  it.each(['javascript:alert(1)', 'data:text/html,bad', 'http://example.org', '//example.org', 'https://user:pass@example.org', 'garbage'])('blocks unsafe citation link %s', value => {
    expect(safeSourceUrl(value)).toBeNull();
  });
  it.each([
    {}, { ...answer, status: 'unknown' }, { ...answer, claims: [] },
    { ...answer, claims: [{ text: 'Unsafe shape', citations: [] }] },
    { ...answer, claims: [{ text: 'Bad source', citations: [{ ...citation, pdf_pages: '2' }] }] },
    { ...answer, claims: [{ text: 'Bad span', citations: [{ ...citation, source_spans: [{}] }] }] },
    { ...answer, status: 'insufficient_evidence', notice: 'The supplied evidence is insufficient to answer this question.' },
  ])('rejects malformed answer structure', data => { expect(() => parseAnswer(data)).toThrow(/unexpected response/); });
  it.each(['service_busy', 'generation_timeout', 'question_rejected', 'question_too_long', 'invalid_answer', 'generation_failed', 'request_timeout'])('maps %s to a controlled error', async code => {
    fetchMock.mockResolvedValueOnce(json({ error: { code } }, 503));
    await expect(askQuestion('Question', new AbortController().signal)).rejects.toMatchObject({ code });
  });
  it('does not echo unknown raw server errors', async () => {
    fetchMock.mockResolvedValueOnce(json({ error: { code: 'SECRET_VALUE' }, detail: 'sensitive detail' }, 500));
    await expect(askQuestion('Question', new AbortController().signal)).rejects.toThrow('The request failed. Please try again later.');
  });
  it('handles network failures and non-JSON responses', async () => {
    fetchMock.mockRejectedValueOnce(new Error('sensitive detail'));
    await expect(checkBackend(new AbortController().signal)).rejects.toThrow(/Cannot reach/);
    fetchMock.mockResolvedValueOnce(new Response('<html>proxy error</html>', { status: 502 }));
    await expect(askQuestion('Question', new AbortController().signal)).rejects.toThrow(/unexpected response/);
  });
  it('bounds question waiting and aborts the fetch without retrying', async () => {
    vi.useFakeTimers();
    fetchMock.mockImplementationOnce((_path: string, options: RequestInit) => new Promise((_resolve, reject) => {
      options.signal?.addEventListener('abort', () => reject(new DOMException('Aborted', 'AbortError')));
    }));
    const result = askQuestion('Question', new AbortController().signal);
    const assertion = expect(result).rejects.toMatchObject({ code: 'request_timeout' });
    await vi.advanceTimersByTimeAsync(70000);
    await assertion;
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });
});
