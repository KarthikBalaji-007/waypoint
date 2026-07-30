import StatusBadge from "./StatusBadge";

function TicketQueue({ tickets, selectedId, onSelect }) {
  if (tickets.length === 0) {
    return <div className="queue-empty">No tickets yet</div>;
  }

  return (
    <div className="ticket-queue">
      {tickets.map((t) => (
        <div
          key={t.ticket_id}
          className={`ticket-card ${selectedId === t.ticket_id ? "selected" : ""}`}
          onClick={() => onSelect(t.ticket_id)}
        >
          <div className="ticket-card-top">
            <span className="ticket-id">{t.ticket_id}</span>
            <StatusBadge status={t.status} />
          </div>
          <div className="ticket-card-title">{t.title}</div>
          <div className="ticket-card-category">{t.category}</div>
        </div>
      ))}
    </div>
  );
}

export default TicketQueue;
