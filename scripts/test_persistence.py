import sys
import os

# Add parent directory to sys.path to import app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db import create_ticket, update_ticket, append_history, get_ticket


def main():
    print("--- 1. Creating a new ticket ---")
    ticket_id = create_ticket(
        title="Password reset for new employee",
        description="Employee locked out of account after password expiration.",
        category="Access Management",
    )
    print(f"Created ticket ID: {ticket_id}")

    print("\n--- 2. Updating ticket status and plan ---")
    sample_plan = ["Verify identity", "Reset password", "Notify user"]
    update_ticket(ticket_id, status="planned", plan=sample_plan)

    print("\n--- 3. Appending history logs ---")
    append_history(ticket_id, actor="intake_agent", action="Intaken ticket and initialized data structure")
    append_history(ticket_id, actor="planner_agent", action="Generated 3-step execution plan")

    print("\n--- 4. Fetching current ticket state ---")
    ticket = get_ticket(ticket_id)
    import pprint
    pprint.pprint(ticket)

    print("\n" + "=" * 70)
    print("PERSISTENCE TEST STEP 1 COMPLETE")
    print(f"Please perform the following steps:")
    print(f"  (a) Note the ticket_id: {ticket_id}")
    print(f"  (b) Close/exit this script.")
    print(f"  (c) Run the verification script:")
    print(f"      python scripts/read_ticket.py {ticket_id}")
    print("This will prove data persisted to disk across separate program runs.")
    print("=" * 70)


if __name__ == "__main__":
    main()
