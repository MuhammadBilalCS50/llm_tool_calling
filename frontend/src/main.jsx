import React, { useState } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";

const API_URL = "http://127.0.0.1:8000/chat";

function App() {
  const [message, setMessage] = useState("Multiply 6 and 7");
  const [answer, setAnswer] = useState("");
  const [toolCalls, setToolCalls] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function sendMessage(event) {
    event.preventDefault();
    setLoading(true);
    setError("");
    setAnswer("");
    setToolCalls([]);

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message }),
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || "Request failed");
      }

      setAnswer(data.answer);
      setToolCalls(data.tool_calls || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="page">
      <section className="card">
        <h1>LLM Local Python Tools</h1>
        <p className="subtitle">
          Ask an arithmetic question. The LLM chooses a local Python function, runs it, and then writes the final answer.
        </p>

        <form onSubmit={sendMessage} className="form">
          <textarea
            value={message}
            onChange={(event) => setMessage(event.target.value)}
            placeholder="Example: Add 15 and 27"
            rows={4}
          />
          <button type="submit" disabled={loading || !message.trim()}>
            {loading ? "Thinking..." : "Ask LLM"}
          </button>
        </form>

        {error && <div className="error">{error}</div>}

        {answer && (
          <div className="result">
            <h2>Final Answer</h2>
            <p>{answer}</p>
          </div>
        )}

        {toolCalls.length > 0 && (
          <div className="result">
            <h2>Tool Calls</h2>
            {toolCalls.map((call, index) => (
              <pre key={index}>{JSON.stringify(call, null, 2)}</pre>
            ))}
          </div>
        )}
      </section>
    </main>
  );
}

createRoot(document.getElementById("root")).render(<App />);
