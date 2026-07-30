"""
Human escalation resolution for Waypoint.
Provides resume_from_escalation — an external human action that records a decision,
marks the escalated step as resolved, increments current_step, and re-enters the
graph at executor_node (via the conditional entry point) to continue processing.
"""

from app.db import get_ticket, update_ticket, append_history


def resume_from_escalation(ticket_id: str, human_decision: str) -> dict:
    """
    Resume a ticket that is currently frozen in 'escalated' status.

    The human provides their decision text. This function:
      1. Validates the ticket exists and is 'escalated'.
      2. Records resolution_notes and appends a 'human' history entry.
      3. Logs the escalated step as resolved by the human.
      4. Increments current_step (that step is done — no tool re-call needed).
      5a. If no steps remain → sets status='closed' directly, returns final state.
      5b. Otherwise → sets status='executing', re-invokes waypoint_graph.
          The conditional entry point (route_entry) sees status != 'intaken'
          and routes straight to executor_node, skipping the planner entirely.

    Args:
        ticket_id: The ticket to resume.
        human_decision: Free-text approval notes from the human reviewer.

    Returns:
        The final ticket state dict after processing completes.

    Raises:
        ValueError: If the ticket doesn't exist or is not in 'escalated' status.
    """
    # Deferred import to avoid circular dependency (graph.py imports app.db, not escalation.py)
    from app.agents.graph import waypoint_graph

    ticket = get_ticket(ticket_id)
    if not ticket:
        raise ValueError(f"Ticket '{ticket_id}' not found.")

    if ticket.get("status") != "escalated":
        raise ValueError(
            f"Ticket '{ticket_id}' is not awaiting escalation "
            f"(current status: '{ticket.get('status')}')."
        )

    plan = ticket.get("plan", [])
    current_step = ticket.get("current_step", 0)
    step_description = (
        plan[current_step].get("description", f"Step {current_step + 1}")
        if current_step < len(plan) and isinstance(plan[current_step], dict)
        else f"Step {current_step + 1}"
    )

    # Record the human decision
    update_ticket(ticket_id, resolution_notes=human_decision)
    append_history(ticket_id, "human", f"Human resolved: {human_decision}")
    append_history(
        ticket_id,
        "escalation_agent",
        f"Step {current_step} ('{step_description}') marked resolved via human approval",
    )

    # Advance past the step the human just resolved
    next_step = current_step + 1

    if next_step >= len(plan):
        # All steps are done — close directly without re-entering the graph
        update_ticket(ticket_id, current_step=next_step, status="closed")
        return get_ticket(ticket_id)

    # More steps remain — re-enter the graph at executor_node
    # route_entry will see status="executing" (not "intaken") → goes to executor
    update_ticket(ticket_id, current_step=next_step, status="executing")
    waypoint_graph.invoke({"ticket_id": ticket_id})

    return get_ticket(ticket_id)
