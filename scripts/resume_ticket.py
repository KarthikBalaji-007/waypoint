import sys
import os
import pprint

# Add parent directory to sys.path to import app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.agents.escalation import resume_from_escalation


def main():
    if len(sys.argv) < 3:
        print("Usage: python scripts/resume_ticket.py <ticket_id> <human decision text>")
        print('Example: python scripts/resume_ticket.py TK-ADMIN "Security team approved admin access"')
        sys.exit(1)

    ticket_id = sys.argv[1]
    # Join all remaining args so the user doesn't need quotes around multi-word decisions
    human_decision = " ".join(sys.argv[2:])

    print(f"=== Resuming escalated ticket: {ticket_id} ===")
    print(f"Human decision: {human_decision}")
    print()

    try:
        final_ticket = resume_from_escalation(ticket_id, human_decision)
        print("=== Final Ticket State After Resume ===")
        pprint.pprint(final_ticket)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
