import os
import sqlite3
import json
import uuid
from datetime import datetime, timezone

# Resolve database and schema file paths relative to project root
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "waypoint.db")
SCHEMA_PATH = os.path.join(DATA_DIR, "schema.sql")


def get_connection():
    """Connect to SQLite database and ensure tables exist."""
    os.makedirs(DATA_DIR, exist_ok=True)
    db_exists = os.path.exists(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    if not db_exists:
        init_db(conn)

    return conn


def init_db(conn: sqlite3.Connection):
    """Execute schema.sql to initialize database tables."""
    if os.path.exists(SCHEMA_PATH):
        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            schema_sql = f.read()
        conn.executescript(schema_sql)
        conn.commit()


def create_ticket(title: str, description: str, category: str, ticket_id: str | None = None) -> str:
    """
    Create a new ticket with default initial state.
    Returns ticket_id (uses provided ticket_id if supplied, otherwise generates random ID).
    """
    if not ticket_id:
        ticket_id = f"TK-{str(uuid.uuid4())[:8].upper()}"
    now = datetime.now(timezone.utc).isoformat()

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO tickets (
            ticket_id, title, description, category, status,
            plan, current_step, history, escalation_summary,
            resolution_notes, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            ticket_id,
            title,
            description,
            category,
            "intaken",
            json.dumps([]),
            0,
            json.dumps([]),
            None,
            None,
            now,
            now,
        ),
    )
    conn.commit()
    conn.close()
    return ticket_id


def get_ticket(ticket_id: str) -> dict | None:
    """
    Retrieve a ticket by ID. Decodes JSON fields (plan, history) into Python lists/dicts.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tickets WHERE ticket_id = ?", (ticket_id,))
    row = cursor.fetchone()
    conn.close()

    if row is None:
        return None

    ticket = dict(row)
    # Decode JSON fields
    try:
        ticket["plan"] = json.loads(ticket["plan"]) if ticket["plan"] else []
    except json.JSONDecodeError:
        ticket["plan"] = []

    try:
        ticket["history"] = json.loads(ticket["history"]) if ticket["history"] else []
    except json.JSONDecodeError:
        ticket["history"] = []

    return ticket


def update_ticket(ticket_id: str, **fields) -> dict | None:
    """
    Update given fields for a ticket. Automatically serializes plan/history to JSON
    and updates updated_at timestamp.
    """
    if not fields:
        return get_ticket(ticket_id)

    # Encode complex data types to JSON if present
    if "plan" in fields and not isinstance(fields["plan"], str):
        fields["plan"] = json.dumps(fields["plan"])

    if "history" in fields and not isinstance(fields["history"], str):
        fields["history"] = json.dumps(fields["history"])

    # Always update updated_at timestamp
    fields["updated_at"] = datetime.now(timezone.utc).isoformat()

    set_clauses = [f"{key} = ?" for key in fields.keys()]
    values = list(fields.values())
    values.append(ticket_id)

    sql = f"UPDATE tickets SET {', '.join(set_clauses)} WHERE ticket_id = ?"

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(sql, values)
    conn.commit()
    conn.close()

    return get_ticket(ticket_id)


def append_history(ticket_id: str, actor: str, action: str) -> dict | None:
    """
    Append a log entry to a ticket's history list with a UTC timestamp.
    """
    ticket = get_ticket(ticket_id)
    if not ticket:
        return None

    history = ticket.get("history", [])
    new_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "actor": actor,
        "action": action,
    }
    history.append(new_entry)

    return update_ticket(ticket_id, history=history)


def list_tickets() -> list[dict]:
    """
    Retrieve all tickets from database with decoded JSON fields.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT ticket_id FROM tickets ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()

    tickets = []
    for row in rows:
        ticket = get_ticket(row["ticket_id"])
        if ticket:
            tickets.append(ticket)
    return tickets


def clear_tickets() -> None:
    """
    Delete all rows from the tickets table.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tickets")
    conn.commit()
    conn.close()

