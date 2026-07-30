import sys
import os
import bcrypt

# Add parent directory to sys.path to import app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db import (
    create_ticket,
    clear_tickets,
    create_employee,
    clear_employees,
)


def main():
    print("Clearing existing tickets and employees from database...")
    clear_tickets()
    clear_employees()

    # Create bcrypt hash for initial seed password "changeme123"
    seed_hash = bcrypt.hashpw("changeme123".encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    employees_seed = [
        {"email": "karthik67358@gmail.com", "name": "Karthik Balaji", "role": "user"},
        {"email": "januariyejun2006@gmail.com", "name": "Januari Yejun", "role": "user"},
        {"email": "lalitkishorelalitkishore250@gmail.com", "name": "Lalit Kishore", "role": "user"},
        {"email": "devin@company.com", "name": "Devin Vance", "role": "user"},
    ]

    print("\nSeeding real employees into Waypoint SQLite database...")
    for emp in employees_seed:
        create_employee(
            email=emp["email"],
            name=emp["name"],
            role=emp["role"],
            password_hash=seed_hash,
        )
        print(f"  Employee created: {emp['name']} <{emp['email']}> (role: {emp['role']})")

    seed_tickets = [
        {
            "ticket_id": "TK-HAPPY",
            "employee_email": "karthik67358@gmail.com",
            "title": "Password reset for new employee",
            "description": (
                "Employee locked out of account after password expiration. "
                "Standard reset requested, identity already verified by manager via email."
            ),
            "category": "Access Management",
        },
        {
            "ticket_id": "TK-DUPLICATE",
            "employee_email": "januariyejun2006@gmail.com",
            "title": "VPN access request — second submission",
            "description": (
                "User is requesting VPN access, but a similar ticket was already "
                "submitted and is in progress. This appears to be a duplicate submission."
            ),
            "category": "Network Access",
        },
        {
            "ticket_id": "TK-ADMIN",
            "employee_email": "lalitkishorelalitkishore250@gmail.com",
            "title": "Admin account access request",
            "description": (
                "User is requesting elevated admin privileges on the finance database. "
                "This requires security team sign-off before any action can be taken."
            ),
            "category": "Account Security",
        },
        {
            "ticket_id": "TK-WILDCARD",
            "employee_email": "karthik67358@gmail.com",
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
    for item in seed_tickets:
        ticket_id = create_ticket(
            title=item["title"],
            description=item["description"],
            category=item["category"],
            employee_email=item["employee_email"],
            ticket_id=item["ticket_id"],
        )
        created_tickets.append((ticket_id, item["employee_email"], item["title"]))

    print("\n" + "=" * 80)
    print("WAYPOINT SEED TICKETS & REAL EMPLOYEES CREATED SUCCESSFULLY:")
    print("=" * 80)
    for ticket_id, email, title in created_tickets:
        print(f"  {ticket_id:<12} | {email:<38} | {title}")
    print("=" * 80)


if __name__ == "__main__":
    main()
