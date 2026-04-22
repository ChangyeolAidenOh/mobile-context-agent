from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver

from state import AgentState
from tools import summarize_log
from agent_core import run_agent_core


def summarize_log_node(state: AgentState) -> AgentState:
    summary = summarize_log(state["log_data"])
    return {"log_summary": summary}


def planner_node(state: AgentState) -> AgentState:
    log_data = state["log_data"]

    time = log_data.get("time", "unknown")
    location = log_data.get("location", "unknown")
    battery = log_data.get("battery", "unknown")
    notifications = log_data.get("notifications", [])
    recent_apps = log_data.get("recent_apps", [])

    notification_text = " ".join(
        [n.get("content", "") for n in notifications]
    ).lower()

    context = {
        "time": time,
        "location": location,
        "battery": battery,
        "recent_app_count": len(recent_apps),
        "notification_count": len(notifications),
        "meeting_related": (
            "meeting" in notification_text
            or "agenda" in notification_text
            or "sync" in notification_text
        ),
    }

    priority = "general"
    suggested_actions = []

    if context["meeting_related"]:
        priority = "high"
        suggested_actions = [
            "review_gmail_agenda",
            "check_calendar_event"
        ]
    else:
        suggested_actions = ["review_recent_notifications"]

    plan = {
        "priority": priority,
        "suggested_actions": suggested_actions,
        "goal": "Help the user take the most useful next step."
    }

    return {
        "context": context,
        "plan": plan
    }


def classify_question_node(state: AgentState) -> AgentState:
    q = state["user_question"].lower()

    question_type = "general"

    if any(word in q for word in ["summarize", "summary", "in one sentence"]):
        question_type = "summary"
    elif any(word in q for word in ["should i", "what should", "do first", "which first"]):
        question_type = "clarification"
    elif any(word in q for word in ["open", "set", "remind", "send", "check now"]):
        question_type = "execution"
    elif any(word in q for word in ["what if", "instead", "replan", "change plan"]):
        question_type = "replan"

    return {"question_type": question_type}


def build_authoritative_state_node(state: AgentState) -> AgentState:
    authoritative_state = {
        "current_log_summary": state.get("log_summary", ""),
        "planner_context": state.get("context", {}),
        "planner_plan": state.get("plan", {}),
        "question_type": state.get("question_type", "general"),
        "latest_tool_results": state.get("tool_results", []),
        "source_priority": [
            "tool_results",
            "current_log_summary",
            "planner_context",
            "planner_plan",
            "conversation_history"
        ]
    }

    return {"authoritative_state": authoritative_state}


def agent_node(state: AgentState) -> AgentState:
    result = run_agent_core(
        log_data=state["log_data"],
        user_question=state["user_question"],
        chat_history=state.get("messages", []),
        context=state.get("context", {}),
        plan=state.get("plan", {}),
        question_type=state.get("question_type", "general"),
        authoritative_state=state.get("authoritative_state", {})
    )

    return {
        "raw_agent_output": result["raw_agent_output"],
        "structured_output": result["structured_output"],
        "messages": result["chat_history"],
        "tool_calls": result["tool_calls"],
        "tool_results": result["tool_results"],
    }


def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("summarize_log", summarize_log_node)
    graph.add_node("planner", planner_node)
    graph.add_node("classify_question", classify_question_node)
    graph.add_node("build_authoritative_state", build_authoritative_state_node)
    graph.add_node("agent", agent_node)

    graph.add_edge(START, "summarize_log")
    graph.add_edge("summarize_log", "planner")
    graph.add_edge("planner", "classify_question")
    graph.add_edge("classify_question", "build_authoritative_state")
    graph.add_edge("build_authoritative_state", "agent")
    graph.add_edge("agent", END)

    checkpointer = InMemorySaver()
    return graph.compile(checkpointer=checkpointer)