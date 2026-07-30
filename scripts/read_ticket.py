import sys
import os
import pprint

# Add parent directory to sys.path to import app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db import get_ticket


def main():
    if len(sys.argv) < 2:
        print("Usage: python scripts/read_ticket.py <ticket_id>")
        sys.exit(1)

    ticket_id = sys.argv[1]
    ticket = get_ticket(ticket_id)

    if ticket is None:
        print(f"Error: Ticket '{ticket_id}' not found in database.")
        sys.exit(1)

    print(f"--- Ticket Details for {ticket_id} ---")
    pprint.pprint(ticket)


if __name__ == "__main__":
    main()
