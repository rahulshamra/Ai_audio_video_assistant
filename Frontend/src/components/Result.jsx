// Strip markdown-style noise and normalize whitespace
function cleanText(text) {
  if (!text) return "";

  return text
    .replace(/\*\*(.*?)\*\*/g, "$1")
    .replace(/\*(.*?)\*/g, "$1")
    .replace(/__(.*?)__/g, "$1")
    .replace(/`{1,3}(.*?)`{1,3}/g, "$1")
    .replace(/^#{1,6}\s*/gm, "")
    .replace(/^[-*+]\s+/gm, "")
    .replace(/[*_#`~]/g, "")
    .replace(/\s{2,}/g, " ")
    .replace(/\n{2,}/g, "\n")
    .trim();
}

const icons = {
  action: (
    <svg viewBox="0 0 20 20" fill="none">
      <path d="M4 10.5l3.5 3.5L16 6" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  ),
  decision: (
    <svg viewBox="0 0 20 20" fill="none">
      <path d="M10 2v16M10 2l6 3-6 3" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  ),
  question: (
    <svg viewBox="0 0 20 20" fill="none">
      <path d="M7.5 7.5a2.5 2.5 0 015 .5c0 1.5-2 1.8-2 3.3M10.5 14h.01" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
      <circle cx="10" cy="10" r="8.3" stroke="currentColor" strokeWidth="1.4" />
    </svg>
  ),
};

function HighlightList({ items, type, emptyText }) {
  if (!items || items.length === 0) {
    return <p className="empty-note">{emptyText}</p>;
  }

  return (
    <div className="highlight-list">
      {items.map((item, index) => (
        <div key={index} className={`highlight-item highlight-${type}`}>
          <span className="highlight-icon">{icons[type]}</span>
          <span>{cleanText(item)}</span>
        </div>
      ))}
    </div>
  );
}

function Result({ result }) {
  return (
    <div className="result">
      <h2>{cleanText(result.title)}</h2>

      <div className="result-section">
        <p className="section-label">Summary</p>
        <div className="summary-highlight">
          <p>{cleanText(result.summary)}</p>
        </div>
      </div>

      <div className="result-section">
        <p className="section-label">Action items</p>
        <HighlightList
          items={result.action_items}
          type="action"
          emptyText="No action items found."
        />
      </div>

      <div className="result-section">
        <p className="section-label">Key decisions</p>
        <HighlightList
          items={result.key_decisions}
          type="decision"
          emptyText="No key decisions found."
        />
      </div>

      <div className="result-section">
        <p className="section-label">Open questions</p>
        <HighlightList
          items={result.open_questions}
          type="question"
          emptyText="No open questions found."
        />
      </div>
    </div>
  );
}

export default Result;