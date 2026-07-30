import { useState } from "react";
import { createTicket } from "../api";

function NewTicketForm({ onCreated }) {
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [category, setCategory] = useState("General");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!title.trim() || !description.trim()) return;
    setSubmitting(true);
    setError(null);
    try {
      const ticket = await createTicket(
        title.trim(),
        description.trim(),
        category,
      );
      setTitle("");
      setDescription("");
      setCategory("General");
      onCreated(ticket);
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <form className="new-ticket-form" onSubmit={handleSubmit}>
      <div className="form-row">
        <div className="form-group flex-2">
          <label htmlFor="ticket-title">Title</label>
          <input
            id="ticket-title"
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Brief summary of the issue"
            disabled={submitting}
          />
        </div>
        <div className="form-group flex-1">
          <label htmlFor="ticket-category">Category</label>
          <select
            id="ticket-category"
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            disabled={submitting}
          >
            <option value="General">General</option>
            <option value="Access Management">Access Management</option>
            <option value="Account Security">Account Security</option>
            <option value="Network Access">Network Access</option>
          </select>
        </div>
      </div>
      <div className="form-group">
        <label htmlFor="ticket-desc">Description</label>
        <textarea
          id="ticket-desc"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="Detailed description of the issue…"
          rows={2}
          disabled={submitting}
        />
      </div>
      <div className="form-actions">
        <button
          type="submit"
          className="btn btn-primary"
          disabled={submitting || !title.trim() || !description.trim()}
        >
          {submitting ? "Creating…" : "Submit Ticket"}
        </button>
        {error && <span className="error-text">{error}</span>}
      </div>
    </form>
  );
}

export default NewTicketForm;
