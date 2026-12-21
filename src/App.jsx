import { useState } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

function App() {
  const [file, setFile] = useState(null);
  const [uploadMessage, setUploadMessage] = useState("");
  const [uploadError, setUploadError] = useState(false);
  const [uploading, setUploading] = useState(false);

  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [sessionId, setSessionId] = useState(null);
  const [sending, setSending] = useState(false);

  async function handleUpload(e) {
    e.preventDefault();

    if (!file) {
      setUploadMessage("Please select a PDF first.");
      setUploadError(true);
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    setUploading(true);
    setUploadMessage("");
    setUploadError(false);

    try {
      const response = await fetch(`${API_URL}/upload`, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Upload failed.");
      }

      setUploadMessage(
        `${data.filename} uploaded successfully. ${data.chunks_created} chunks created.`
      );
      setFile(null);
      e.target.reset();
    } catch (error) {
      setUploadMessage(error.message);
      setUploadError(true);
    } finally {
      setUploading(false);
    }
  }

  async function handleChat(e) {
    e.preventDefault();

    if (!question.trim() || sending) return;

    const currentQuestion = question.trim();

    setMessages((previous) => [
      ...previous,
      { role: "user", content: currentQuestion },
    ]);

    setQuestion("");
    setSending(true);

    try {
      const response = await fetch(`${API_URL}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question: currentQuestion,
          ...(sessionId ? { session_id: sessionId } : {}),
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not get an answer.");
      }

      setSessionId(data.session_id);

      setMessages((previous) => [
        ...previous,
        { role: "assistant", content: data.answer },
      ]);
    } catch (error) {
      setMessages((previous) => [
        ...previous,
        { role: "assistant", content: `Error: ${error.message}` },
      ]);
    } finally {
      setSending(false);
    }
  }

  function startNewChat() {
    setMessages([]);
    setSessionId(null);
  }

  return (
    <div className="app">
      <header className="header">
        <h1>DocuMind</h1>
        <p>Upload documents, ask questions, and get answers powered by AI.</p>
      </header>

      <main className="main">
        <section className="upload-section">
          <form onSubmit={handleUpload}>
            <input
              type="file"
              accept=".pdf,application/pdf"
              onChange={(e) => setFile(e.target.files[0])}
            />

            <button type="submit" disabled={uploading}>
              {uploading ? "Uploading..." : "Upload document"}
            </button>
          </form>

          {uploadMessage && (
            <p className={`upload-message ${uploadError ? "error" : "success"}`}>
              {uploadMessage}
            </p>
          )}
        </section>

        <section className="chat-section">
          <div className="chat-header">
            <span>Chat with your documents</span>
            <button className="new-chat" onClick={startNewChat}>
              New chat
            </button>
          </div>

          <div className="messages">
            {messages.length === 0 && (
              <div className="empty-state">
                <p>Ask anything about your uploaded documents.</p>
              </div>
            )}

            {messages.map((message, index) => (
              <div key={index} className={`message ${message.role}`}>
                <p>{message.content}</p>
              </div>
            ))}

            {sending && (
              <div className="message assistant">
                <p>Thinking...</p>
              </div>
            )}
          </div>

          <form className="chat-input" onSubmit={handleChat}>
            <input
              type="text"
              placeholder="Type your question..."
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              disabled={sending}
            />

            <button type="submit" disabled={sending || !question.trim()}>
              Send
            </button>
          </form>
        </section>
      </main>
    </div>
  );
}

export default App;
