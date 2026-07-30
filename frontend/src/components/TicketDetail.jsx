import { useState, useEffect, useCallback } from "react";
import { fetchTicket, resolveTicket, runTicket } from "../api";
import StatusBadge from "./StatusBadge";
import HistoryTrace from "./HistoryTrace";

function TicketDetail({ ticketId }) {
  const [ticket, setTicket] = useState(null);
  const [decision, setDecision] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState(null);

  const loadTicket = useCallback(async () => {
    try {
      const data = await fetchTicket(ticketId);
      setTicket(data);
    } catch {
      /* silently retry */
    }
  }, [ticketId]);

  // Poll selected ticket every 2 seconds
  useEffect(() => {
    loadTicket();
    const interval = setInterval(loadTicket, 2000);
    return () => clearInterval(interval);
  }, [loadTicket]);

  const handleResolve = async (e) => {
    e.preventDefault();
    if (!decision.trim()) return;
    setSubmitting(true);
    setError(null);
    try {
      const updated = await resolveTicket(ticketId, decision.trim());
      setTicket(updated);
      setDecision("");
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  const handleRun = async () => {
    setRunning(true);
    setError(null);
    try {
      const updated = await runTicket(ticketId);
      setTicket(updated);
    } catch (err) {
      setError(err.message);
    } finally {
      setRunning(false);
    }
  };

  if (!ticket) {
    return <div className="detail-loading">Loading ticket…</div>;
  }

  return (
    <div className="ticket-detail">
      <div className="detail-header">
        <div>
          <span className="detail-id">{ticket.ticket_id}</span>
          <StatusBadge status={ticket.status} large />
          {ticket.status === "intaken" && (
            <button
              className="btn btn-primary btn-run"
              onClick={handleRun}
              disabled={running}
            >
              {running ? "Running…" : "▶ Run Ticket"}
            </button>
          )}
        </div>
        <span className="detail-category">{ticket.category}</span>
      </div>

      <h2 className="detail-title">{ticket.title}</h2>
      <p className="detail-description">{ticket.description}</p>

      {ticket.plan && ticket.plan.length > 0 && (
        <div className="detail-plan">
          <h3>Execution Plan</h3>
          <ol className="plan-list">
            {ticket.plan.map((step, i) => {
              const desc =
                typeof step === "object" ? step.description : step;
              const tool = typeof step === "object" ? step.tool : null;
              const isDone = i < ticket.current_step;
              const isCurrent = i === ticket.current_step;
              return (
                <li
                  key={i}
                  className={`plan-step ${isDone ? "done" : ""} ${isCurrent ? "current" : ""}`}
                >
                  <span className="step-marker">
                    {isDone ? "✓" : isCurrent ? "▸" : "○"}
                  </span>
                  <span className="step-text">{desc}</span>
                  {tool && <code className="step-tool">{tool}</code>}
                </li>
              );
            })}
          </ol>
        </div>
      )}

      {ticket.status === "escalated" && (
        <div className="escalation-box">
          <h3>⚠ Escalation — Human Decision Required</h3>
          {ticket.escalation_summary && (
            <p className="escalation-summary">{ticket.escalation_summary}</p>
          )}
          <form onSubmit={handleResolve} className="resolve-form">
            <textarea
              value={decision}
              onChange={(e) => setDecision(e.target.value)}
              placeholder="Enter your decision or approval notes…"
              rows={3}
              disabled={submitting}
            />
            <button
              type="submit"
              className="btn btn-resolve"
              disabled={submitting || !decision.trim()}
            >
              {submitting ? "Submitting…" : "Submit Decision"}
            </button>
          </form>
          {error && <p className="error-text">{error}</p>}
        </div>
      )}

      {ticket.resolution_notes && (
        <div className="resolution-box">
          <h3>Resolution Notes</h3>
          <p>{ticket.resolution_notes}</p>
        </div>
      )}

      <div className="detail-trace">
        <h3>Live Trace</h3>
        <HistoryTrace history={ticket.history || []} />
      </div>
    </div>
  );
}

export default TicketDetail;
