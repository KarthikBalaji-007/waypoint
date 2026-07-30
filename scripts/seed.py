import sys
import os

# Add parent directory to sys.path to import app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db import create_ticket, clear_tickets


def main():
    print("Clearing existing tickets from database...")
    clear_tickets()

    seed_data = [
        {
            "ticket_id": "TK-HAPPY",
            "title": "Password reset for new employee",
            "description": (
                "Employee locked out of account after password expiration. "
                "Standard reset requested, identity already verified by manager via email."
            ),
            "category": "Access Management",
        },
        {
            "ticket_id": "TK-DUPLICATE",
            "title": "VPN access request — second submission",
            "description": (
                "User is requesting VPN access, but a similar ticket was already "
                "submitted and is in progress. This appears to be a duplicate submission."
            ),
            "category": "Network Access",
        },
        {
            "ticket_id": "TK-ADMIN",
            "title": "Admin account access request",
            "description": (
                "User is requesting elevated admin privileges on the finance database. "
                "This requires security team sign-off before any action can be taken."
            ),
            "category": "Account Security",
        },
        {
            "ticket_id": "TK-WILDCARD",
            "title": "General access issue",
            "description": (
                "User reports trouble accessing a company system. "
                "Details to be clarified live during demo."
            ),
            "category": "General",
        },
    ]

    print("\nSeeding tickets into Waypoint SQLite database...")
    created_tickets = []
    for item in seed_data:
        ticket_id = create_ticket(
            title=item["title"],
            description=item["description"],
            category=item["category"],
            ticket_id=item["ticket_id"],
        )
        created_tickets.append((ticket_id, item["title"]))

    print("\n" + "=" * 60)
    print("WAYPOINT SEED TICKETS CREATED SUCCESSFULLY:")
    print("=" * 60)
    for ticket_id, title in created_tickets:
        print(f"  {ticket_id:<14} | {title}")
    print("=" * 60)


if __name__ == "__main__":
    main()
