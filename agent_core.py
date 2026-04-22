from langchain.agents import create_agent
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from prompts import SYSTEM_PROMPT
from lc_tools import open_gmail_tool, open_calendar_tool, set_reminder_tool
from schemas import FinalAgentOutput

MODEL_NAME = "qwen2.5:7b-instruct"


def extract_tool_trace(returned_messages):
    tool_calls = []
    tool_results = []

    for msg in returned_messages:
        msg_tool_calls = getattr(msg, "tool_calls", None)
        if msg_tool_calls:
            for call in msg_tool_calls:
                tool_calls.append({
                    "tool_name": call.get("name", "unknown_tool"),
                    "args": call.get("args", {})
                })

        if msg.__class__.__name__ == "ToolMessage":
            tool_results.append({
                "tool_name": getattr(msg, "name", "unknown_tool"),
                "content": getattr(msg, "content", "")
            })

    return tool_calls, tool_results


def build_history_messages(chat_history):
    messages = []

    if not chat_history:
        return messages

    # 최근 대화만 일부 유지
    recent_history = chat_history[-4:]

    for msg in recent_history:
        role = msg.get("role")
        content = msg.get("content", "")

        if role == "user":
            messages.append(HumanMessage(content=content))
        elif role == "assistant":
            messages.append(AIMessage(content=content))
        elif role == "system":
            messages.append(SystemMessage(content=content))

    return messages


def run_agent_core(
    log_data: dict,
    user_question: str,
    chat_history: list | None = None,
    context: dict | None = None,
    plan: dict | None = None,
    question_type: str = "general",
    authoritative_state: dict | None = None
) -> dict:
    llm = ChatOllama(model=MODEL_NAME, temperature=0)
    tools = [open_gmail_tool, open_calendar_tool, set_reminder_tool]

    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
    )

    messages = build_history_messages(chat_history or [])

    authoritative_state = authoritative_state or {}
    plan = plan or {}
    context = context or {}

    current_message = HumanMessage(
        content=f"""
Current Device Log:
{log_data}

User Question:
{user_question}

Question Type:
{question_type}

Authoritative State:
{authoritative_state}

Planner Context:
{context}

Planner Plan:
{plan}

Important reasoning rule:
Use these sources in priority order:
1. tool_results
2. current device log
3. planner context and plan
4. recent conversation history

If the question is a clarification question, explain the current plan clearly.
If the question is an execution question, use tools when appropriate.
If the question is a summary question, summarize concisely.
""".strip()
    )

    messages.append(current_message)

    agent_result = agent.invoke({"messages": messages})
    returned_messages = agent_result.get("messages", [])

    final_text = ""
    if returned_messages:
        final_msg = returned_messages[-1]
        final_text = getattr(final_msg, "content", str(final_msg))
    else:
        final_text = "No response generated."

    tool_calls, tool_results = extract_tool_trace(returned_messages)

    structured_llm = llm.with_structured_output(FinalAgentOutput)
    structured = structured_llm.invoke(
        f"""
Summarize the following assistant result into structured output.

Assistant Result:
{final_text}
""".strip()
    )

    updated_history = []
    if chat_history:
        updated_history.extend(chat_history)

    updated_history.append({
        "role": "user",
        "content": user_question
    })
    updated_history.append({
        "role": "assistant",
        "content": final_text
    })

    return {
        "raw_agent_output": final_text,
        "structured_output": structured.model_dump(),
        "chat_history": updated_history,
        "tool_calls": tool_calls,
        "tool_results": tool_results,
    }