import { useState, useEffect, useCallback } from "react";
import TicketQueue from "./components/TicketQueue";
import TicketDetail from "./components/TicketDetail";
import NewTicketForm from "./components/NewTicketForm";
import { fetchTickets } from "./api";
import "./App.css";

function App() {
  const [tickets, setTickets] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [showForm, setShowForm] = useState(false);

  const loadTickets = useCallback(async () => {
    try {
      const data = await fetchTickets();
      setTickets(data);
    } catch {
      /* silently retry on next poll */
    }
  }, []);

  // Poll ticket list every 2 seconds
  useEffect(() => {
    loadTickets();
    const interval = setInterval(loadTickets, 2000);
    return () => clearInterval(interval);
  }, [loadTickets]);

  const handleTicketCreated = (ticket) => {
    setShowForm(false);
    setSelectedId(ticket.ticket_id);
    loadTickets();
  };

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-left">
          <h1 className="logo">
            <span className="logo-icon">◆</span> Waypoint
          </h1>
          <span className="header-subtitle">Agentic IT Support</span>
        </div>
        <button
          className="btn btn-primary"
          onClick={() => setShowForm(!showForm)}
        >
          {showForm ? "✕ Cancel" : "+ New Ticket"}
        </button>
      </header>

      {showForm && (
        <div className="form-banner">
          <NewTicketForm onCreated={handleTicketCreated} />
        </div>
      )}

      <main className="app-main">
        <aside className="panel-left">
          <div className="panel-header">
            <h2>Ticket Queue</h2>
            <span className="badge">{tickets.length}</span>
          </div>
          <TicketQueue
            tickets={tickets}
            selectedId={selectedId}
            onSelect={setSelectedId}
          />
        </aside>

        <section className="panel-right">
          {selectedId ? (
            <TicketDetail ticketId={selectedId} />
          ) : (
            <div className="empty-state">
              <div className="empty-icon">📋</div>
              <p>Select a ticket to view its live trace</p>
            </div>
          )}
        </section>
      </main>
    </div>
  );
}

export default App;
