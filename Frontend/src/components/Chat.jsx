import { useState } from "react";
import { askQuestion } from "../services/api";

function Chat() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleAsk = async (e) => {
    e.preventDefault();
    if (!question.trim()) return;

    const userQuestion = question;
    setMessages((prev) => [...prev, { type: "user", text: userQuestion }]);
    setQuestion("");
    setLoading(true);

    try {
      const data = await askQuestion(userQuestion);
      setMessages((prev) => [...prev, { type: "ai", text: data.answer }]);
    } catch (error) {
      setMessages((prev) => [...prev, { type: "ai", text: error.message }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat">
      <div className="chat-header">
        <h2>Ask about this video</h2>
        <p>Ask anything related to the processed video.</p>
      </div>

      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="chat-empty">Ask your first question about the video.</div>
        )}

        {messages.map((message, index) => (
          <div key={index} className={`message ${message.type}`}>
            <strong>{message.type === "user" ? "You" : "AI"}</strong>
            <p>{message.text}</p>
          </div>
        ))}

        {loading && (
          <div className="message ai">
            <strong>AI</strong>
            <p>Thinking…</p>
          </div>
        )}
      </div>

      <form className="chat-form" onSubmit={handleAsk}>
        <input
          type="text"
          placeholder="Ask something about the video..."
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          disabled={loading}
        />
        <button type="submit" disabled={loading || !question.trim()}>
          {loading ? "…" : "Ask"}
        </button>
      </form>
    </div>
  );
}

export default Chat;