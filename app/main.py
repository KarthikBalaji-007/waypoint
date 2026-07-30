"""
Waypoint FastAPI backend — wraps existing DB and agent functionality as HTTP endpoints.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.db import list_tickets, get_ticket, create_ticket
from app.agents.graph import waypoint_graph
from app.agents.escalation import resume_from_escalation


# ---------------------------------------------------------------------------
# Request body schemas
# ---------------------------------------------------------------------------

class CreateTicketRequest(BaseModel):
    title: str
    description: str
    category: str


class ResolveTicketRequest(BaseModel):
    decision: str


# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown lifecycle hook."""
    print("Waypoint API starting up...")
    yield
    print("Waypoint API shutting down.")


app = FastAPI(
    title="Waypoint API",
    description="IT support ticket automation backend powered by LangGraph + Groq.",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS — allow all origins for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.get("/tickets", summary="List all tickets")
def get_all_tickets():
    """Return the full list of all tickets with decoded JSON fields."""
    return list_tickets()


@app.get("/tickets/{ticket_id}", summary="Get a single ticket")
def get_single_ticket(ticket_id: str):
    """Return a single ticket by ID, or 404 if not found."""
    ticket = get_ticket(ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail=f"Ticket '{ticket_id}' not found.")
    return ticket


@app.post("/tickets", summary="Create a ticket and run it through the agent graph")
def submit_ticket(body: CreateTicketRequest):
    """
    Create a new ticket and immediately run it through the Waypoint agent graph.
    Returns the final ticket state after the graph completes (status will reflect
    the outcome: closed, escalated, etc.).
    """
    ticket_id = create_ticket(
        title=body.title,
        description=body.description,
        category=body.category,
    )
    waypoint_graph.invoke({"ticket_id": ticket_id})
    return get_ticket(ticket_id)


@app.post("/tickets/{ticket_id}/resolve", summary="Resume an escalated ticket with a human decision")
def resolve_ticket(ticket_id: str, body: ResolveTicketRequest):
    """
    Provide a human decision for a ticket currently frozen in 'escalated' status.
    Re-enters the graph at executor_node to complete any remaining steps.
    Returns a 400 if the ticket is not in 'escalated' status.
    """
    try:
        final_ticket = resume_from_escalation(ticket_id, body.decision)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return final_ticket


@app.post("/tickets/{ticket_id}/run", summary="Run an intaken ticket through the agent graph")
def run_ticket_endpoint(ticket_id: str):
    """
    Run an existing ticket that is currently in 'intaken' status through the agent graph.
    Returns 404 if not found, or 400 if not in 'intaken' status.
    """
    ticket = get_ticket(ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail=f"Ticket '{ticket_id}' not found.")

    if ticket.get("status") != "intaken":
        raise HTTPException(
            status_code=400,
            detail=f"Ticket is not in a runnable state (current status: '{ticket.get('status')}').",
        )

    waypoint_graph.invoke({"ticket_id": ticket_id})
    return get_ticket(ticket_id)


# ---------------------------------------------------------------------------
# Dev entrypoint
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
