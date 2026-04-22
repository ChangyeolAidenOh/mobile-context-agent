from workflow import build_graph

graph = build_graph()


def run_agent(
    log_data: dict,
    user_question: str,
    chat_history: list | None = None,
    thread_id: str = "default-thread"
):
    initial_state = {
        "log_data": log_data,
        "user_question": user_question,
        "messages": chat_history or [],
    }

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    result = graph.invoke(initial_state, config=config)

    return {
        "log_summary": result.get("log_summary", ""),
        "context": result.get("context", {}),
        "plan": result.get("plan", {}),
        "question_type": result.get("question_type", "general"),
        "authoritative_state": result.get("authoritative_state", {}),
        "raw_agent_output": result.get("raw_agent_output", ""),
        "structured_output": result.get("structured_output", {}),
        "chat_history": result.get("messages", []),
        "tool_calls": result.get("tool_calls", []),
        "tool_results": result.get("tool_results", []),
    }