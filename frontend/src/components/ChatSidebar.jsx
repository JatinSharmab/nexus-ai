export default function ChatSidebar({
  sessions,
  activeSession,
  onSelect,
  onNewChat,
  onDelete,
  open,
}) {
  return (
    <aside className={`sidebar ${open ? "open" : ""}`}>
      <button className="new-chat-btn" onClick={onNewChat}>
        + New Chat
      </button>

      <div className="history-list">
        {sessions.length === 0 && (
          <p className="history-empty">No saved conversations yet.</p>
        )}
        {sessions.map((session) => (
          <div
            key={session.session_id}
            className={
              session.session_id === activeSession
                ? "history-row active"
                : "history-row"
            }
          >
            <button
              className="history-item"
              onClick={() => onSelect(session.session_id)}
              title={session.title}
            >
              {session.title || "New chat"}
            </button>
            <button
              className="delete-session"
              onClick={() => onDelete(session.session_id)}
              aria-label="Delete conversation"
            >
              ×
            </button>
          </div>
        ))}
      </div>
    </aside>
  );
}
