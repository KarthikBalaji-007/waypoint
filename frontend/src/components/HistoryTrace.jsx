const ACTOR_CONFIG = {
  planner_agent: { label: "Planner", color: "#6366f1", icon: "📐" },
  executor_agent: { label: "Executor", color: "#0ea5e9", icon: "⚡" },
  exception_agent: { label: "Exception", color: "#f59e0b", icon: "🔍" },
  escalation_agent: { label: "Escalation", color: "#ef4444", icon: "🚨" },
  human: { label: "Human", color: "#10b981", icon: "👤" },
};

function formatTimestamp(ts) {
  if (!ts) return "";
  try {
    const d = new Date(ts);
    return d.toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
    });
  } catch {
    return ts;
  }
}

function HistoryTrace({ history }) {
  if (!history || history.length === 0) {
    return <p className="trace-empty">No history yet</p>;
  }

  return (
    <div className="trace-log">
      {history.map((entry, i) => {
        const config = ACTOR_CONFIG[entry.actor] || {
          label: entry.actor,
          color: "#94a3b8",
          icon: "●",
        };
        return (
          <div key={i} className="trace-entry">
            <div className="trace-line" />
            <div
              className="trace-dot"
              style={{ backgroundColor: config.color }}
            >
              <span className="trace-icon">{config.icon}</span>
            </div>
            <div className="trace-content">
              <div className="trace-meta">
                <span
                  className="trace-actor"
                  style={{ color: config.color }}
                >
                  {config.label}
                </span>
                <span className="trace-time">
                  {formatTimestamp(entry.timestamp)}
                </span>
              </div>
              <p className="trace-action">{entry.action}</p>
            </div>
          </div>
        );
      })}
    </div>
  );
}

export default HistoryTrace;
