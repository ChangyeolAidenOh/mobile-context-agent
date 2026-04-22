import json
import uuid
import streamlit as st
from agent import run_agent


def render_tool_calls(tool_calls):
    if not tool_calls:
        st.write("No tool calls recorded.")
        return

    for call in tool_calls:
        st.write(f"• **{call['tool_name']}**")
        if call.get("args"):
            st.json(call["args"])


def render_tool_results(tool_results):
    if not tool_results:
        st.write("No tool results recorded.")
        return

    for result in tool_results:
        st.write(f"• **{result['tool_name']}** → {result['content']}")


st.set_page_config(page_title="LangGraph Mobile Context Agent", layout="wide")

st.title("LangGraph Mobile Context Agent")
st.write(
    "Upload a simulated mobile device log. "
    "The agent uses LangChain + Ollama tools, LangGraph workflow, "
    "planner context, and conversation history."
)

# Session state initialization
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "last_log_data" not in st.session_state:
    st.session_state.last_log_data = None

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

uploaded_file = st.file_uploader("Upload JSON log file", type=["json"])

if uploaded_file:
    log_data = json.load(uploaded_file)
    st.session_state.last_log_data = log_data

    st.subheader("Raw Device Log")
    st.json(log_data)

st.caption(f"Thread ID: {st.session_state.thread_id}")

question = st.text_input(
    "Question for the agent",
    value="What should the assistant do now?"
)

col1, col2 = st.columns([1, 1])

with col1:
    run_clicked = st.button("Run Agent")

with col2:
    clear_clicked = st.button("Clear Conversation")

if clear_clicked:
    st.session_state.chat_history = []
    st.session_state.thread_id = str(uuid.uuid4())
    st.rerun()

if run_clicked:
    if st.session_state.last_log_data is None:
        st.warning("Please upload a JSON log file first.")
    else:
        with st.spinner("Running LangGraph agent..."):
            result = run_agent(
                log_data=st.session_state.last_log_data,
                user_question=question,
                chat_history=st.session_state.chat_history,
                thread_id=st.session_state.thread_id,
            )

        st.session_state.chat_history = result["chat_history"]

        st.subheader("1. Log Summary")
        st.code(result["log_summary"])

        st.subheader("2. Planner Context")
        st.json(result["context"])

        st.subheader("3. Planner Plan")
        st.json(result["plan"])

        st.subheader("4. Question Type")
        st.write(result["question_type"])

        st.subheader("5. Authoritative State")
        st.json(result["authoritative_state"])

        st.subheader("6. Raw Agent Output")
        st.write(result["raw_agent_output"])

        structured = result["structured_output"]

        st.subheader("7. Structured Final Output")
        st.write(f"**Inferred Context**: {structured['inferred_context']}")

        st.write("**Key Signals**")
        for item in structured["key_signals"]:
            st.write(f"• {item}")

        st.write(f"**Likely User Need**: {structured['likely_user_need']}")
        st.write(f"**Final Recommendation**: {structured['final_recommendation']}")
        st.write(f"**Explanation**: {structured['explanation']}")

        st.subheader("8. Tool Calls")
        render_tool_calls(result["tool_calls"])

        st.subheader("9. Tool Results")
        render_tool_results(result["tool_results"])

if st.session_state.chat_history:
    st.subheader("10. Conversation History")
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.write(f"**User:** {msg['content']}")
        elif msg["role"] == "assistant":
            st.write(f"**Assistant:** {msg['content']}")