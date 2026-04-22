from typing import TypedDict, List, Dict, Any


class AgentState(TypedDict, total=False):
    log_data: Dict[str, Any]
    log_summary: str

    user_question: str

    # conversation
    messages: List[Dict[str, str]]

    # inferred state
    context: Dict[str, Any]
    plan: Dict[str, Any]
    question_type: str

    # authoritative reasoning source
    authoritative_state: Dict[str, Any]

    # reasoning
    raw_agent_output: str
    structured_output: Dict[str, Any]

    # tool trace
    tool_calls: List[Dict[str, Any]]
    tool_results: List[Dict[str, Any]]