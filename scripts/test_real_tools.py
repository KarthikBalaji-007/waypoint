import sys
import os
import pprint

# Add parent directory to sys.path to import app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db import (
    get_ticket,
    get_employee,
    create_ticket,
)
from app.tools import (
    reset_password,
    grant_access,
    check_duplicate_ticket,
    notify_user,
)
from scripts.seed import main as seed_main


def main():
    print("=== SEEDING FRESH DATABASE STATE ===")
    seed_main()
    print()

    print("=" * 80)
    print("TEST 1: reset_password('TK-HAPPY')")
    print("=" * 80)
    ticket_happy = get_ticket("TK-HAPPY")
    emp_email = ticket_happy["employee_email"]
    emp_before = get_employee(emp_email)
    print(f"EMPLOYEE BEFORE RESET: {emp_email}")
    print(f"  Name: {emp_before['name']}")
    print(f"  Role: {emp_before['role']}")
    print(f"  Password Hash: {emp_before['password_hash'][:25]}...")

    res_pw = reset_password("TK-HAPPY")
    print("\nRESULT FROM reset_password():")
    pprint.pprint(res_pw)

    emp_after = get_employee(emp_email)
    print(f"\nEMPLOYEE AFTER RESET: {emp_email}")
    print(f"  Password Hash: {emp_after['password_hash'][:25]}...")
    print(f"  Hash Changed: {emp_before['password_hash'] != emp_after['password_hash']}")

    print("\n" + "=" * 80)
    print("TEST 2: grant_access('TK-ADMIN')")
    print("=" * 80)
    ticket_admin = get_ticket("TK-ADMIN")
    admin_emp_email = ticket_admin["employee_email"]
    admin_emp_before = get_employee(admin_emp_email)
    print(f"EMPLOYEE BEFORE GRANT ACCESS: {admin_emp_email}")
    print(f"  Role: {admin_emp_before['role']}")

    res_grant = grant_access("TK-ADMIN")
    print("\nRESULT FROM grant_access():")
    pprint.pprint(res_grant)

    admin_emp_after = get_employee(admin_emp_email)
    print(f"\nEMPLOYEE AFTER GRANT ACCESS: {admin_emp_email}")
    print(f"  Role: {admin_emp_after['role']}")

    print("\n" + "=" * 80)
    print("TEST 3: check_duplicate_ticket('TK-DUPLICATE')")
    print("=" * 80)
    # First check without any existing prior open ticket
    print("Checking duplicate ticket when no open duplicate exists:")
    res_dup1 = check_duplicate_ticket("TK-DUPLICATE")
    pprint.pprint(res_dup1)

    # Insert a prior ticket in the same category for januariyejun2006@gmail.com
    print("\nInserting prior open ticket TK-PREV-VPN for januariyejun2006@gmail.com...")
    create_ticket(
        ticket_id="TK-PREV-VPN",
        title="VPN access request — first submission",
        description="First VPN access request.",
        category="Network Access",
        employee_email="januariyejun2006@gmail.com",
    )
    print("Checking duplicate ticket after inserting prior open ticket:")
    res_dup2 = check_duplicate_ticket("TK-DUPLICATE")
    pprint.pprint(res_dup2)

    print("\n" + "=" * 80)
    print("TEST 4: notify_user('TK-HAPPY') via Gmail SMTP (SSL 465)")
    print("=" * 80)
    res_notify = notify_user("TK-HAPPY")
    print("RESULT FROM notify_user():")
    pprint.pprint(res_notify)
    print("=" * 80)


if __name__ == "__main__":
    main()
