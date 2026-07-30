import os
import json
from typing import TypedDict
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END

from app.db import get_ticket, update_ticket, append_history
from app.tools import TOOL_REGISTRY
from app.agents.prompts import PLANNER_PROMPT, EXCEPTION_PROMPT

load_dotenv()

# Fallback plan used when LLM planning fails or returns invalid tool names
FALLBACK_PLAN = [
    {"description": "Verify identity", "tool": "verify_identity"},
    {"description": "Attempt resolution", "tool": "reset_password"},
    {"description": "Notify user", "tool": "notify_user"},
]


class TicketState(TypedDict):
    ticket_id: str


def get_llm():
    """Initialise and return the Groq LLM client, or None if key is missing."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return None
    return ChatGroq(
        model_name="llama-3.3-70b-versatile",
        temperature=0,
        api_key=api_key,
    )


# ---------------------------------------------------------------------------
# Nodes
# ---------------------------------------------------------------------------

def planner_node(state: TicketState) -> TicketState:
    """
    Planner agent node: asks the LLM to produce a tool-tagged JSON plan.
    Each plan step is {"description": str, "tool": str} where tool must be
    a key in TOOL_REGISTRY. Falls back to FALLBACK_PLAN on any failure.
    """
    ticket_id = state["ticket_id"]
    ticket = get_ticket(ticket_id)
    if not ticket:
        return state

    # Skip re-planning if a plan already exists (e.g. resumed ticket)
    existing_plan = ticket.get("plan")
    if existing_plan:
        update_ticket(ticket_id, status="planned")
        append_history(ticket_id, "planner_agent", "Plan already exists, skipping re-plan")
        return {"ticket_id": ticket_id}

    is_fallback = False
    plan_steps = []
    llm = get_llm()

    if llm:
        try:
            formatted_prompt = PLANNER_PROMPT.format(
                title=ticket.get("title", ""),
                description=ticket.get("description", ""),
                category=ticket.get("category", ""),
            )
            response = llm.invoke(formatted_prompt)
            raw_text = response.content.strip()

            # Strip markdown code fences if the model adds them despite instructions
            if raw_text.startswith("```"):
                raw_text = "\n".join(
                    line for line in raw_text.splitlines()
                    if not line.strip().startswith("```")
                ).strip()

            parsed = json.loads(raw_text)

            # Validate: must be a list of dicts each with description + valid tool
            if isinstance(parsed, list) and parsed:
                for step in parsed:
                    if (
                        isinstance(step, dict)
                        and "description" in step
                        and "tool" in step
                        and step["tool"] in TOOL_REGISTRY
                    ):
                        plan_steps.append(step)

        except Exception:
            plan_steps = []

    if not plan_steps:
        plan_steps = list(FALLBACK_PLAN)
        is_fallback = True

    history_action = (
        "LLM planning failed or produced invalid tools, used fallback plan"
        if is_fallback
        else f"Generated plan via LLM ({len(plan_steps)} steps)"
    )
    update_ticket(ticket_id, status="planned", plan=plan_steps, current_step=0)
    append_history(ticket_id, "planner_agent", history_action)

    return {"ticket_id": ticket_id}


def executor_node(state: TicketState) -> TicketState:
    """
    Executor agent node: reads plan[current_step]["tool"], calls the
    corresponding function from TOOL_REGISTRY, and logs the step description.
    """
    ticket_id = state["ticket_id"]
    ticket = get_ticket(ticket_id)
    if not ticket:
        return state

    plan = ticket.get("plan", [])
    current_step = ticket.get("current_step", 0)

    if current_step >= len(plan):
        # Guard: nothing left to execute
        update_ticket(ticket_id, status="closed")
        return {"ticket_id": ticket_id}

    step = plan[current_step]
    tool_name = step.get("tool", "")
    description = step.get("description", f"Step {current_step + 1}")

    tool_fn = TOOL_REGISTRY.get(tool_name)
    if not tool_fn:
        # Unknown tool — treat as anomaly
        append_history(ticket_id, "executor_agent", f"Unknown tool '{tool_name}' at step {current_step}, marking anomaly")
        update_ticket(ticket_id, status="anomaly")
        return {"ticket_id": ticket_id}

    tool_result = tool_fn(ticket_id)

    if tool_result["success"]:
        append_history(ticket_id, "executor_agent", f"Completed step: {description}")
        next_step = current_step + 1
        new_status = "closed" if next_step >= len(plan) else "executing"
        update_ticket(ticket_id, current_step=next_step, status=new_status)
    else:
        append_history(ticket_id, "executor_agent", f"Tool execution failed: {tool_result['message']}")
        update_ticket(ticket_id, status="anomaly")

    return {"ticket_id": ticket_id}


def exception_node(state: TicketState) -> TicketState:
    """
    Exception handling agent node: uses Groq LLM to reason whether to
    auto-resolve or escalate to a human. Defaults to ESCALATE if parsing fails.
    """
    ticket_id = state["ticket_id"]
    ticket = get_ticket(ticket_id)
    if not ticket:
        return state

    history = ticket.get("history", [])
    failure_reason = history[-1].get("action", "Unknown failure") if history else "Unknown failure"

    decision = "ESCALATE"
    reason = "Could not parse exception reasoning, defaulted to escalation"

    llm = get_llm()
    if llm:
        try:
            formatted_prompt = EXCEPTION_PROMPT.format(
                title=ticket.get("title", ""),
                description=ticket.get("description", ""),
                category=ticket.get("category", ""),
                failure_reason=failure_reason,
            )
            response = llm.invoke(formatted_prompt)
            raw_text = response.content.strip()

            # Parse two-line response: DECISION and REASON
            parsed_decision = None
            parsed_reason = None
            for line in raw_text.splitlines():
                line = line.strip()
                if line.upper().startswith("DECISION:"):
                    parsed_decision = line.split(":", 1)[1].strip().upper()
                elif line.upper().startswith("REASON:"):
                    parsed_reason = line.split(":", 1)[1].strip()

            if parsed_decision in ("RESOLVE", "ESCALATE") and parsed_reason:
                decision = parsed_decision
                reason = parsed_reason
            # else: keep safe defaults

        except Exception:
            pass  # keep defaults

    if decision == "RESOLVE":
        append_history(ticket_id, "exception_agent", f"Resolved automatically: {reason}")
        update_ticket(ticket_id, status="closed")
    else:
        append_history(ticket_id, "exception_agent", f"Escalating: {reason}")
        update_ticket(ticket_id, status="escalated")

    return {"ticket_id": ticket_id}


def escalation_node(state: TicketState) -> TicketState:
    """
    Escalation agent node: freezes ticket and prepares human escalation summary.
    """
    ticket_id = state["ticket_id"]
    ticket = get_ticket(ticket_id)
    if not ticket:
        return state

    update_ticket(
        ticket_id,
        escalation_summary="Escalated: requires human review of security/admin request.",
    )
    append_history(ticket_id, "escalation_agent", "Case frozen, awaiting human review")

    return {"ticket_id": ticket_id}


# ---------------------------------------------------------------------------
# Router functions for conditional edges
# ---------------------------------------------------------------------------

def route_entry(state: TicketState) -> str:
    """
    Conditional entry point router.

    - "intaken"  → planner  (brand-new ticket, needs a plan)
    - anything else (e.g. "executing") → executor  (resumed ticket, skip planner)

    When resume_from_escalation sets status="executing" and invokes the graph,
    this sends the ticket straight to executor_node at current_step, without
    touching the planner or re-attempting the step the human just resolved.
    """
    ticket = get_ticket(state["ticket_id"])
    if not ticket:
        return "planner"
    return "planner" if ticket.get("status") == "intaken" else "executor"


def route_after_executor(state: TicketState) -> str:
    """Routes after executor based on ticket status."""
    ticket = get_ticket(state["ticket_id"])
    if not ticket:
        return "end"
    status = ticket.get("status")
    if status == "anomaly":
        return "exception"
    elif status == "closed":
        return "end"
    else:
        return "executor"


def route_after_exception(state: TicketState) -> str:
    """Routes after exception node based on ticket status."""
    ticket = get_ticket(state["ticket_id"])
    if not ticket:
        return "end"
    status = ticket.get("status")
    if status == "escalated":
        return "escalation"
    elif status == "closed":
        return "end"
    else:
        return "end"


# ---------------------------------------------------------------------------
# Build and compile the LangGraph workflow
# ---------------------------------------------------------------------------

workflow = StateGraph(TicketState)

# Add nodes
workflow.add_node("planner", planner_node)
workflow.add_node("executor", executor_node)
workflow.add_node("exception", exception_node)
workflow.add_node("escalation", escalation_node)

# Conditional entry point — routes to planner (new ticket) or executor (resume)
# LangGraph's set_conditional_entry_point works exactly like add_conditional_edges
# but acts on the graph's START pseudo-node, so the very first step dispatches
# based on route_entry's return value rather than always entering at a fixed node.
workflow.set_conditional_entry_point(
    route_entry,
    {
        "planner": "planner",
        "executor": "executor",
    },
)

# planner always goes to executor next
workflow.add_edge("planner", "executor")

# executor loops or branches to exception/END
workflow.add_conditional_edges(
    "executor",
    route_after_executor,
    {
        "executor": "executor",
        "exception": "exception",
        "end": END,
    },
)

# exception branches to escalation or END
workflow.add_conditional_edges(
    "exception",
    route_after_exception,
    {
        "escalation": "escalation",
        "end": END,
    },
)

workflow.add_edge("escalation", END)

# Compile
waypoint_graph = workflow.compile()
