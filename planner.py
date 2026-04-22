import json
import requests
from tools import summarize_log

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:7b-instruct"


PLANNER_PROMPT = """
You are a mobile assistant planning agent.

Your job is to analyze device logs and decide what actions the assistant should take.

Available tools:
- open_gmail
- open_calendar
- set_reminder

Planning principles:

1. If a meeting agenda or attachment is mentioned → open_gmail
2. If a meeting or event is starting soon → open_calendar
3. If an event is within 15 minutes → also consider set_reminder
4. Prefer actions that help the user prepare immediately.
5. Multiple actions are allowed and often preferred.

Return JSON ONLY.

Output format:
{
  "inferred_context": "string",
  "rationale": ["reason 1", "reason 2"],
  "actions": [
    {"tool": "open_gmail", "args": {}},
    {"tool": "open_calendar", "args": {}},
    {"tool": "set_reminder", "args": {"reminder_time": "HH:MM", "note": "string"}}
  ]
}

Example:

Device Log Summary:
User opened Calendar and Gmail. Notification says meeting agenda attached and meeting starts in 10 minutes.

Output:

{
  "inferred_context": "User is preparing for an upcoming meeting.",
  "rationale": [
    "Meeting agenda was attached in Gmail",
    "Meeting starts soon according to calendar notification"
  ],
  "actions": [
    {"tool": "open_gmail", "args": {}},
    {"tool": "open_calendar", "args": {}},
    {"tool": "set_reminder", "args": {"reminder_time": "09:55", "note": "Prepare for meeting"}}
  ]
}
"""

def choose_actions(log_data: dict) -> dict:
    log_summary = summarize_log(log_data)

    full_prompt = f"""
{PLANNER_PROMPT}

Device Log Summary:
{log_summary}
""".strip()

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "prompt": full_prompt,
            "stream": False
        },
        timeout=120
    )

    response.raise_for_status()
    raw_text = response.json()["response"].strip()

    # Try direct JSON parse first
    try:
        parsed = json.loads(raw_text)
        return parsed
    except json.JSONDecodeError:
        pass

    # Fallback: extract JSON object from noisy model output
    start = raw_text.find("{")
    end = raw_text.rfind("}")

    if start != -1 and end != -1 and end > start:
        json_text = raw_text[start:end + 1]
        try:
            parsed = json.loads(json_text)
            return parsed
        except json.JSONDecodeError:
            pass

    # Final fallback
    return {
        "inferred_context": "Unable to reliably parse planner output.",
        "rationale": ["Planner output was not valid JSON."],
        "actions": []
    }