const STATUS_STYLES = {
  intaken: { bg: "#e2e8f0", color: "#475569", label: "Intaken" },
  planned: { bg: "#e0e7ff", color: "#4338ca", label: "Planned" },
  executing: { bg: "#dbeafe", color: "#1d4ed8", label: "Executing" },
  anomaly: { bg: "#fef3c7", color: "#b45309", label: "Anomaly" },
  escalated: { bg: "#fed7aa", color: "#c2410c", label: "Escalated" },
  frozen: { bg: "#e2e8f0", color: "#64748b", label: "Frozen" },
  closed: { bg: "#d1fae5", color: "#047857", label: "Closed" },
};

function StatusBadge({ status, large }) {
  const s = STATUS_STYLES[status] || {
    bg: "#e2e8f0",
    color: "#475569",
    label: status,
  };
  return (
    <span
      className={`status-badge ${large ? "status-badge-lg" : ""}`}
      style={{ backgroundColor: s.bg, color: s.color }}
    >
      {s.label}
    </span>
  );
}

export default StatusBadge;
