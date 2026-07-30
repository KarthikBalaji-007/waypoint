"""
Mocked IT-support tool functions for Waypoint backend.
"""

from app.db import get_ticket


def verify_identity(ticket_id: str) -> dict:
    """
    Mocked tool: Verifies the identity of the user associated with the ticket.
    """
    return {
        "success": True,
        "message": "Identity verified successfully.",
    }


def reset_password(ticket_id: str) -> dict:
    """
    Mocked tool: Resets a user's password for the given ticket.
    """
    return {
        "success": True,
        "message": f"Password reset link generated and dispatched for ticket {ticket_id}.",
    }


def check_duplicate_ticket(ticket_id: str) -> dict:
    """
    Mocked tool: Checks if a ticket is a duplicate based on title keyword.
    Returns success=False (anomaly) ONLY if title contains 'duplicate' (case-insensitive).
    """
    ticket = get_ticket(ticket_id)
    if ticket and "duplicate" in ticket.get("title", "").lower():
        return {
            "success": False,
            "message": "Duplicate ticket detected — matches an existing open ticket.",
        }
    return {
        "success": True,
        "message": "No duplicate ticket found.",
    }


def request_security_signoff(ticket_id: str) -> dict:
    """
    Mocked tool: Requests security sign-off for actions requiring explicit human authorization.
    Always returns success=False requiring human intervention.
    """
    return {
        "success": False,
        "message": f"Action for ticket {ticket_id} requires human security approval before proceeding.",
    }


def grant_access(ticket_id: str) -> dict:
    """
    Mocked tool: Grants access to the requested system/resource.
    """
    return {
        "success": True,
        "message": "Access granted.",
    }


def notify_user(ticket_id: str) -> dict:
    """
    Mocked tool: Notifies the user of the ticket resolution.
    """
    return {
        "success": True,
        "message": "User notified of resolution.",
    }


# Registry mapping exact tool-name strings to their functions.
# Planner LLM must choose tool names from this exact set.
TOOL_REGISTRY = {
    "verify_identity": verify_identity,
    "reset_password": reset_password,
    "check_duplicate_ticket": check_duplicate_ticket,
    "security_signoff": request_security_signoff,
    "grant_access": grant_access,
    "notify_user": notify_user,
}
