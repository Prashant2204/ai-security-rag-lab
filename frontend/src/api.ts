/** Bounded memory-only context; policy and credentials stay on the server. */
export const clarificationQuestions = {
  architecture: 'What kind of AI application are you building: RAG, an agent, or a chatbot?',
  capabilities: 'Which tools or actions can it use, and which actions are forbidden?',
  data: 'What categories of data will it handle? Describe categories only, without sensitive values.',
  access: 'Who can access it, and which resources should each user be allowed to use?',
  reference: 'Which earlier control or boundary does your follow-up refer to?',
};
export type ClarificationCode = keyof typeof clarificationQuestions;
export type HistoryTurn = { role: 'user' | 'assistant'; text: string };
export interface Citation {
  passage_id: string;
  evidence_id: string;
  excerpt: string;
  chunk_id: string;
  source_id: string;
  title: string;
  edition: string;
  url: string;
  document_sha256: string;
  pdf_pages: number[];
  page_labels: Record<string, string | null>;
  source_spans: { pdf_page_number: number; start: number; end: number; excerpt_start: number; excerpt_end: number }[];
}
export interface Answer {
  status: 'answered' | 'partial' | 'insufficient_evidence' | 'needs_context';
  claims: { text: string; citations: Citation[] }[];
  clarifications: ClarificationCode[];
  notice: string | null;
}

const messages: Record<string, string> = {
  invalid_request: 'The request was not accepted. Check your question and try again.',
  request_body_too_large: 'The question and context are too large to send. Shorten the question or clear the conversation.',
  unsupported_media_type: 'The server could not accept this request format.',
  request_timeout: 'The request timed out. Work may still be finishing; wait before retrying.',
  service_busy: 'The backend is busy. Wait a moment, then try again.',
  dependencies_unavailable: 'Local backend resources are unavailable. Check backend setup and restart it.',
  generation_not_enabled: 'Live inference is disabled. No generated answer is available in this local build.',
  generation_rate_limited: 'Provider requests are paused by the local interval or Groq quota. Wait before manually retrying. If the pause persists, review the organization quota.',
  generation_session_exhausted: 'The 20-attempt local session limit has been reached. Stop testing and review usage before starting another session.',
  local_access_only: 'The backend accepts only approved local connections. Use the documented loopback address.',
  question_rejected: 'The question, context or retrieved evidence did not pass backend safety checks. Use nonsensitive questions or clear the conversation.',
  question_too_long: 'The question and context exceed a character or token limit. Shorten the question or clear the conversation.',
  invalid_answer: 'The answer failed backend verification. No answer was released.',
  generation_failed: 'Answer generation failed. Please try again later.',
  generation_timeout: 'Answer generation timed out. Wait before trying again.',
  internal_error: 'The backend encountered an error. Please try again later.',
  not_found: 'The API endpoint was not found. Check that the expected backend is running.',
  method_not_allowed: 'The backend did not accept this API request.',
  network_error: 'Cannot reach the backend. Check that the local server is running.',
  invalid_response: 'The backend returned an unexpected response. No answer was displayed.',
};
export class ApiError extends Error {
  constructor(public code: string, retryAfter?: number) {
    super((messages[code] ?? 'The request failed. Please try again later.')
      + (code === 'generation_rate_limited' && retryAfter !== undefined
        ? ` Try again in at least ${retryAfter} seconds.` : ''));
  }
}

export function questionBody(question: string, history: HistoryTurn[] = []): string {
  if (!question.trim()) throw new ApiError('invalid_request');
  if (Array.from(question).length > 4096) throw new ApiError('question_too_long');
  if (!Array.isArray(history) || history.length > 4 || history.some(turn =>
    !['user', 'assistant'].includes(turn.role) || !turn.text.trim() || Array.from(turn.text).length > 1500)
    || history.reduce((sum, turn) => sum + Array.from(turn.text).length, 0) > 3000) throw new ApiError('question_too_long');
  const body = JSON.stringify({ question, ...(history.length ? { history } : {}) });
  if (new TextEncoder().encode(body).length > 8192) throw new ApiError('request_body_too_large');
  return body;
}

export function conversationHistory(exchanges: { question: string; answer?: Answer; error?: string }[]): {
  history: HistoryTurn[]; omittedQuestions: number; omittedReplies: number; failureBoundary: boolean;
} {
  const history: HistoryTurn[] = [];
  let contextStart = exchanges.length;
  while (contextStart > 0 && exchanges[contextStart - 1].error === undefined) contextStart--;
  const completed = exchanges.slice(contextStart).filter(item => item.answer);
  // A failed correction must not disappear while obsolete earlier facts survive.
  // Only explicit retry may reuse that request's original context snapshot.
  // Retain recent user facts even when a long assistant reply cannot fit. Never
  // clip a turn or skip an oversized recent correction to revive older facts.
  for (const item of completed.slice(-2).reverse()) {
    const answer = item.answer!;
    const reply = [...answer.claims.map(claim => claim.text),
      ...answer.clarifications.map(code => clarificationQuestions[code]), ...(answer.notice ? [answer.notice] : [])].join('\n');
    const user: HistoryTurn = { role: 'user', text: item.question };
    if (Array.from(user.text).length > 1500
      || [user, ...history].reduce((sum, turn) => sum + Array.from(turn.text).length, 0) > 3000) break;
    const pair = [user];
    if (reply.trim() && Array.from(reply).length <= 1500
      && [user, ...history].reduce((sum, turn) => sum + Array.from(turn.text).length, 0) + Array.from(reply).length <= 3000) {
      pair.push({ role: 'assistant', text: reply });
    }
    history.unshift(...pair);
  }
  return {
    history,
    omittedQuestions: exchanges.filter(item => item.answer || item.error !== undefined).length
      - history.filter(turn => turn.role === 'user').length,
    omittedReplies: exchanges.filter(item => item.answer).length
      - history.filter(turn => turn.role === 'assistant').length,
    failureBoundary: contextStart > 0,
  };
}

// Only explicit HTTPS source links become anchors. Other text is still safely readable.
export function safeSourceUrl(value: string): string | null {
  try {
    const url = new URL(value);
    return url.protocol === 'https:' && !url.username && !url.password ? url.href : null;
  } catch { return null; }
}
const record = (value: unknown): value is Record<string, unknown> =>
  typeof value === 'object' && value !== null && !Array.isArray(value);
const text = (value: unknown): value is string => typeof value === 'string' && value.length > 0;
const integer = (value: unknown): value is number => Number.isSafeInteger(value);
const page = (value: unknown): value is number => integer(value) && value >= 1 && value <= 200;
function isCitation(value: unknown): value is Citation {
  if (!record(value)) return false;
  return ['passage_id', 'evidence_id', 'excerpt', 'chunk_id', 'source_id', 'title', 'edition', 'url', 'document_sha256'].every(key => text(value[key]))
    && Array.isArray(value.pdf_pages) && value.pdf_pages.length > 0 && value.pdf_pages.every(page)
    && record(value.page_labels) && Object.values(value.page_labels).every(label => label === null || typeof label === 'string')
    && Array.isArray(value.source_spans) && value.source_spans.length > 0 && value.source_spans.every(span =>
      record(span) && page(span.pdf_page_number) && integer(span.start) && span.start >= 0
      && integer(span.end) && span.end > span.start && integer(span.excerpt_start) && span.excerpt_start >= 0
      && integer(span.excerpt_end) && span.excerpt_end > span.excerpt_start);
}
export function parseAnswer(value: unknown): Answer {
  if (!record(value) || !Array.isArray(value.claims) || !Array.isArray(value.clarifications)
    || value.clarifications.length > 3 || new Set(value.clarifications).size !== value.clarifications.length
    || !value.clarifications.every(code => typeof code === 'string' && Object.hasOwn(clarificationQuestions, code))) {
    throw new ApiError('invalid_response');
  }
  if (value.status !== 'needs_context' && value.clarifications.length) throw new ApiError('invalid_response');
  const notices = {
    partial: 'Some requested information is not supported by the supplied evidence.',
    insufficient_evidence: 'The supplied evidence is insufficient to answer this question.',
  };
  switch (value.status) {
    case 'needs_context':
      if (value.notice !== null || value.clarifications.length === 0) throw new ApiError('invalid_response');
      break;
    case 'answered':
      if (value.notice !== null || value.claims.length === 0) throw new ApiError('invalid_response');
      break;
    case 'partial':
      if (value.notice !== notices.partial || value.claims.length === 0) throw new ApiError('invalid_response');
      break;
    case 'insufficient_evidence':
      if (value.notice !== notices.insufficient_evidence || value.claims.length !== 0) throw new ApiError('invalid_response');
      break;
    default:
      throw new ApiError('invalid_response');
  }
  if (!value.claims.every(claim => record(claim) && text(claim.text) && Array.isArray(claim.citations)
    && claim.citations.length > 0 && claim.citations.every(isCitation))) throw new ApiError('invalid_response');
  // Generation metrics are intentionally not shown. Only validated display fields are returned.
  return { status: value.status as Answer['status'], notice: value.notice as string | null,
    claims: value.claims as Answer['claims'], clarifications: value.clarifications as ClarificationCode[] };
}
async function request(path: string, timeout: number, signal: AbortSignal, body?: string): Promise<unknown> {
  const controller = new AbortController();
  const abort = () => controller.abort();
  signal.addEventListener('abort', abort, { once: true });
  if (signal.aborted) controller.abort();
  let timedOut = false;
  const timer = setTimeout(() => { timedOut = true; controller.abort(); }, timeout);
  try {
    const response = await fetch(path, {
      method: body === undefined ? 'GET' : 'POST', signal: controller.signal,
      cache: 'no-store', credentials: 'omit', redirect: 'error',
      ...(body === undefined ? {} : { headers: { 'Content-Type': 'application/json' }, body }),
    });
    let data: unknown;
    try { data = await response.json(); } catch { throw new ApiError('invalid_response'); }
    if (!response.ok) {
      const code = record(data) && record(data.error) && typeof data.error.code === 'string' ? data.error.code : '';
      const header = response.headers.get('retry-after');
      const retryAfter = header !== null && /^[0-9]{1,5}$/.test(header) && Number(header) <= 86400
        ? Number(header) : undefined;
      throw new ApiError(Object.hasOwn(messages, code) ? code : 'unknown_error', retryAfter);
    }
    return data;
  } catch (error) {
    if (signal.aborted) throw error;
    if (timedOut) throw new ApiError('request_timeout');
    throw error instanceof ApiError ? error : new ApiError('network_error');
  } finally {
    clearTimeout(timer);
    signal.removeEventListener('abort', abort);
  }
}
export async function checkBackend(signal: AbortSignal): Promise<boolean> {
  const health = await request('/health', 5000, signal);
  if (!record(health) || health.status !== 'ok') throw new ApiError('invalid_response');
  const ready = await request('/ready', 15000, signal);
  if (!record(ready) || ready.status !== 'ready' || typeof ready.generation_enabled !== 'boolean') {
    throw new ApiError('invalid_response');
  }
  return ready.generation_enabled;
}
export async function askQuestion(question: string, signal: AbortSignal, history: HistoryTurn[] = []): Promise<Answer> {
  return parseAnswer(await request('/api/v1/questions', 70000, signal, questionBody(question, history)));
}
