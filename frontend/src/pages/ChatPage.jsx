import { useCallback, useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import ChatSidebar from "../components/ChatSidebar";
import {
  getHistory,
  getSessions,
  resetHistory,
  sendMessage,
} from "../api/chatApi";
import "../styles/chat.css";

const WELCOME =
  "Hello, I am NexusAI. Ask a question about your knowledge-base PDFs and I will answer with source citations.";

export default function ChatPage() {
  const [messages, setMessages] = useState([
    { sender: "NexusAI", text: WELCOME, sources: [] },
  ]);
  const [sessions, setSessions] = useState([]);
  const [sessionId, setSessionId] = useState(null);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const chatBoxRef = useRef(null);

  const loadSessions = useCallback(async () => {
    try {
      const data = await getSessions();
      setSessions(data);
    } catch {
      setError("Could not load conversation history.");
    }
  }, []);

  useEffect(() => {
    loadSessions();
  }, [loadSessions]);

  useEffect(() => {
    if (chatBoxRef.current) {
      chatBoxRef.current.scrollTop = chatBoxRef.current.scrollHeight;
    }
  }, [messages, loading]);

  const handleSend = async () => {
    if (!input.trim() || loading) return;
    const text = input.trim();
    setInput("");
    setError("");
    setMessages((prev) => [...prev, { sender: "You", text }]);
    setLoading(true);

    try {
      const data = await sendMessage(text, sessionId);
      setSessionId(data.session_id);
      setMessages((prev) => [
        ...prev,
        {
          sender: "NexusAI",
          text: data.reply,
          sources: data.sources || [],
        },
      ]);
      await loadSessions();
    } catch (err) {
      const detail = err.response?.data?.detail;
      setMessages((prev) => [
        ...prev,
        {
          sender: "NexusAI",
          text:
            typeof detail === "string"
              ? detail
              : "Sorry, something went wrong while generating a reply.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      handleSend();
    }
  };

  const newChat = () => {
    setSessionId(null);
    setMessages([{ sender: "NexusAI", text: WELCOME, sources: [] }]);
    setSidebarOpen(false);
  };

  const loadChat = async (id) => {
    setError("");
    try {
      const session = await getHistory(id);
      const restored = (session.messages || []).map((item) => ({
        sender: item.role === "user" ? "You" : "NexusAI",
        text: item.content,
        sources: item.sources || [],
      }));
      setSessionId(id);
      setMessages(
        restored.length
          ? restored
          : [{ sender: "NexusAI", text: WELCOME, sources: [] }]
      );
      setSidebarOpen(false);
    } catch {
      setError("Could not open that conversation.");
    }
  };

  const deleteChat = async (id) => {
    try {
      await resetHistory(id);
      if (sessionId === id) newChat();
      await loadSessions();
    } catch {
      setError("Could not delete that conversation.");
    }
  };

  return (
    <div className="app-layout">
      <video className="background-video" autoPlay loop muted playsInline>
        <source src="/background1.mp4" type="video/mp4" />
      </video>

      <button
        className="sidebar-toggle"
        type="button"
        onClick={() => setSidebarOpen((open) => !open)}
      >
        {sidebarOpen ? "Close history" : "History"}
      </button>

      <ChatSidebar
        sessions={sessions}
        activeSession={sessionId}
        onSelect={loadChat}
        onNewChat={newChat}
        onDelete={deleteChat}
        open={sidebarOpen}
      />

      <div className="chat-panel">
        {error && <div className="chat-banner">{error}</div>}
        <div className="chat-box" ref={chatBoxRef}>
          {messages.map((msg, index) => (
            <div
              key={`${msg.sender}-${index}`}
              className={`chat-message ${msg.sender === "You" ? "user" : "bot"}`}
            >
              {msg.sender === "NexusAI" ? (
                <ReactMarkdown>{msg.text}</ReactMarkdown>
              ) : (
                msg.text
              )}
              {msg.sender === "NexusAI" && msg.sources?.length > 0 && (
                <div className="citations">
                  <p>Sources</p>
                  {msg.sources.map((source, sourceIndex) => (
                    <div key={`${source.source}-${sourceIndex}`} className="citation">
                      <strong>
                        {source.source}
                        {source.page ? ` · p.${source.page}` : ""}
                      </strong>
                      <span>{source.snippet}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))}
          {loading && <div className="chat-message bot">NexusAI is thinking…</div>}
        </div>

        <div className="input-box">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask about plans, billing, SIM, roaming…"
            disabled={loading}
          />
          <button type="button" onClick={handleSend} disabled={loading}>
            <svg
              xmlns="http://www.w3.org/2000/svg"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
              strokeWidth={2}
              className="send-icon"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M4.5 19.5l15-7.5-15-7.5v6l10 1.5-10 1.5v6z"
              />
            </svg>
          </button>
        </div>
      </div>
    </div>
  );
}
