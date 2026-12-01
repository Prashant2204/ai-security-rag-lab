import { clarificationQuestions, safeSourceUrl } from '../api';
import type { Answer } from '../api';

export function AnswerView({ answer }: { answer: Answer }) {
  return (
    <div className="answer-content">
      <p className={`answer-label ${answer.status}`}>
        {answer.status === 'conversation' ? 'Assistant' : answer.status === 'needs_context' ? 'Application context needed' : answer.status === 'answered' ? 'Evidence-based answer' : answer.status === 'partial' ? 'Partial answer' : 'Insufficient evidence'}
      </p>
      {answer.conversation && <p className="prose-text">{answer.conversation}</p>}
      {answer.evidence_limited && <p className="notice">A limited set of source passages was selected to fit this turn’s budget. Coverage may be incomplete.</p>}
      {answer.notice && <p className="notice">{answer.notice}</p>}
      {answer.clarifications.length > 0 && <ul aria-label="Clarifying questions">
        {answer.clarifications.map(code => <li key={code}>{clarificationQuestions[code]}</li>)}
      </ul>}
      {answer.claims.map((claim, index) => (
        <div className="claim" key={index}>
          <p className="prose-text">{claim.text}</p>
          <div className="citations" aria-label={`Sources for claim ${index + 1}`}>
            {claim.citations.map((citation, citationIndex) => {
              const url = safeSourceUrl(citation.url);
              return (
                <details className="citation" key={`${citation.passage_id}-${citationIndex}`}>
                  <summary>{citation.title} <span>· {citation.edition} · PDF p. {citation.pdf_pages.join(', ')}</span></summary>
                  <div className="citation-detail">
                    <p className="prose-text excerpt">{citation.excerpt}</p>
                    <p className="citation-id">Passage {citation.passage_id} · {citation.source_id}</p>
                    {url ? <a href={url} target="_blank" rel="noopener noreferrer" referrerPolicy="no-referrer">Open original source ↗</a>
                      : <p>Source link unavailable: invalid or unsafe URL.</p>}
                  </div>
                </details>
              );
            })}
          </div>
        </div>
      ))}
    </div>
  );
}
