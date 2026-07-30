import sys
import os
import pprint

# Add parent directory to sys.path to import app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.agents.graph import waypoint_graph
from app.db import get_ticket


def main():
    if len(sys.argv) < 2:
        print("Usage: python scripts/run_graph.py <ticket_id>")
        sys.exit(1)

    ticket_id = sys.argv[1]
    ticket = get_ticket(ticket_id)
    if not ticket:
        print(f"Error: Ticket '{ticket_id}' not found in database.")
        sys.exit(1)

    print(f"=== Starting Waypoint Graph for Ticket: {ticket_id} ({ticket.get('title')}) ===")
    
    # Invoke the compiled LangGraph workflow
    waypoint_graph.invoke({"ticket_id": ticket_id})

    # Fetch and print final ticket state
    final_ticket = get_ticket(ticket_id)
    print("\n=== Final Ticket State ===")
    pprint.pprint(final_ticket)


if __name__ == "__main__":
    main()
