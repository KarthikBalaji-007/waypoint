"""
Real IT-support tool functions for Waypoint backend.
All tools interact with the SQLite database (employees and tickets tables)
and external services (Gmail SMTP for notifications).
"""

import os
import ssl
import smtplib
import secrets
import bcrypt
from datetime import datetime, timezone, timedelta
from email.message import EmailMessage
from dotenv import load_dotenv

from app.db import (
    get_ticket,
    get_employee,
    update_employee_password,
    update_employee_role,
    get_connection,
)

load_dotenv()


def verify_identity(ticket_id: str) -> dict:
    """
    Verifies the identity of the user associated with the ticket by querying the employees table.
    """
    ticket = get_ticket(ticket_id)
    if not ticket:
        return {"success": False, "message": f"Ticket '{ticket_id}' not found."}

    email = ticket.get("employee_email", "")
    employee = get_employee(email)
    if not employee:
        return {
            "success": False,
            "message": f"Identity verification failed: employee '{email}' not found in database.",
        }

    return {
        "success": True,
        "employee_name": employee.get("name"),
        "employee_email": email,
        "message": f"Identity verified for employee {employee.get('name')} ({email}).",
    }


def reset_password(ticket_id: str) -> dict:
    """
    Resets an employee's password in the database:
    - Look up employee by email in tickets row.
    - Generates a real random password via secrets.token_urlsafe(12).
    - Hashes password with bcrypt and updates employee's password_hash column in SQLite.
    - Returns plaintext password in result dict for downstream notification (never saved in plaintext).
    """
    ticket = get_ticket(ticket_id)
    if not ticket:
        return {"success": False, "message": f"Ticket '{ticket_id}' not found."}

    email = ticket.get("employee_email", "")
    employee = get_employee(email)
    if not employee:
        return {
            "success": False,
            "message": f"Password reset failed: employee '{email}' not found in database.",
        }

    # Generate random plaintext password
    new_password = secrets.token_urlsafe(12)

    # Hash with bcrypt
    hashed_pw = bcrypt.hashpw(new_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    # Overwrite password_hash column in database
    update_employee_password(email, hashed_pw)

    return {
        "success": True,
        "employee_email": email,
        "generated_password": new_password,
        "message": f"Password reset link and temporary password generated for {email}.",
    }


def check_duplicate_ticket(ticket_id: str) -> dict:
    """
    Checks if a ticket is a duplicate by querying the tickets table for an open ticket
    submitted by the same employee in the same category within the last 24 hours.
    """
    ticket = get_ticket(ticket_id)
    if not ticket:
        return {"success": False, "message": f"Ticket '{ticket_id}' not found."}

    category = ticket.get("category", "")
    email = ticket.get("employee_email", "").strip().lower()

    # Time window: 24 hours
    cutoff = (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT ticket_id FROM tickets
        WHERE category = ?
          AND LOWER(employee_email) = ?
          AND ticket_id != ?
          AND status != 'closed'
          AND created_at >= ?
        ORDER BY created_at DESC
        LIMIT 1
        """,
        (category, email, ticket_id, cutoff),
    )
    dup_row = cursor.fetchone()
    conn.close()

    if dup_row:
        dup_id = dup_row["ticket_id"]
        return {
            "success": False,
            "duplicate_ticket_id": dup_id,
            "message": f"Duplicate ticket detected — matches existing open ticket {dup_id}.",
        }

    return {
        "success": True,
        "message": "No duplicate ticket found in the last 24 hours.",
    }


def request_security_signoff(ticket_id: str) -> dict:
    """
    Requests security sign-off for actions requiring explicit human authorization.
    Always returns success=False requiring human intervention.
    """
    return {
        "success": False,
        "message": f"Action for ticket {ticket_id} requires human security approval before proceeding.",
    }


def grant_access(ticket_id: str) -> dict:
    """
    Grants access to the requested system/resource by updating the employee's role column in SQLite.
    """
    ticket = get_ticket(ticket_id)
    if not ticket:
        return {"success": False, "message": f"Ticket '{ticket_id}' not found."}

    email = ticket.get("employee_email", "")
    employee = get_employee(email)
    if not employee:
        return {
            "success": False,
            "message": f"Access grant failed: employee '{email}' not found in database.",
        }

    old_role = employee.get("role", "user")
    new_role = "admin"

    update_employee_role(email, new_role)

    return {
        "success": True,
        "old_role": old_role,
        "new_role": new_role,
        "message": f"Access granted: role for {email} updated from '{old_role}' to '{new_role}'.",
    }


def notify_user(ticket_id: str) -> dict:
    """
    Sends a real email notification to the employee using Gmail SMTP (Port 587 / 465).
    Attempts Port 587 STARTTLS first, falling back to Port 465 SSL.
    Handles network/ISP firewall port blocks gracefully.
    """
    ticket = get_ticket(ticket_id)
    if not ticket:
        return {"success": False, "message": f"Ticket '{ticket_id}' not found."}

    email = ticket.get("employee_email", "")
    if not email:
        return {"success": False, "message": f"No recipient email found for ticket '{ticket_id}'."}

    gmail_address = os.getenv("GMAIL_ADDRESS")
    gmail_app_password = os.getenv("GMAIL_APP_PASSWORD")

    if not gmail_address or not gmail_app_password:
        return {
            "success": False,
            "message": "Notification failed: GMAIL_ADDRESS or GMAIL_APP_PASSWORD is not configured in .env.",
        }

    subject = f"[Waypoint Support] Ticket {ticket_id} Update: {ticket.get('title')}"
    body = (
        f"Hello,\n\n"
        f"Your IT support ticket {ticket_id} ({ticket.get('title')}) has been updated.\n\n"
        f"Status: {ticket.get('status').upper()}\n"
        f"Category: {ticket.get('category')}\n"
        f"Description: {ticket.get('description')}\n\n"
        f"Resolution / Action Summary:\n"
    )

    history = ticket.get("history", [])
    if history:
        for entry in history[-3:]:
            body += f" - [{entry.get('actor')}] {entry.get('action')}\n"
    else:
        body += " - Ticket processed successfully.\n"

    body += "\nBest regards,\nWaypoint IT Support Automated System"

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = gmail_address
    msg["To"] = email
    msg.set_content(body)

    # Try Port 587 (STARTTLS) first, then Port 465 (SSL)
    last_error = None
    for port, is_ssl in [(587, False), (465, True)]:
        try:
            context = ssl.create_default_context()
            if is_ssl:
                with smtplib.SMTP_SSL("smtp.gmail.com", port, context=context, timeout=5) as server:
                    server.login(gmail_address, gmail_app_password)
                    server.send_message(msg)
            else:
                with smtplib.SMTP("smtp.gmail.com", port, timeout=5) as server:
                    server.ehlo()
                    server.starttls(context=context)
                    server.ehlo()
                    server.login(gmail_address, gmail_app_password)
                    server.send_message(msg)

            return {
                "success": True,
                "recipient": email,
                "message": f"Notification email successfully sent to {email} via Gmail SMTP (port {port}).",
            }
        except Exception as e:
            last_error = e
            continue

    return {
        "success": False,
        "recipient": email,
        "message": f"Failed to send email to {email} (outbound SMTP ports 587/465 timed out or blocked by network/ISP): {last_error}",
    }


# Registry mapping exact tool-name strings to their functions.
TOOL_REGISTRY = {
    "verify_identity": verify_identity,
    "reset_password": reset_password,
    "check_duplicate_ticket": check_duplicate_ticket,
    "security_signoff": request_security_signoff,
    "grant_access": grant_access,
    "notify_user": notify_user,
}
