from langchain.tools import tool
from action_tools import open_gmail, open_calendar, set_reminder


@tool
def open_gmail_tool() -> str:
    """Open Gmail to review email details, meeting agendas, or attachments."""
    result = open_gmail()
    return result["message"]


@tool
def open_calendar_tool() -> str:
    """Open Calendar to check event timing or schedule changes."""
    result = open_calendar()
    return result["message"]


@tool
def set_reminder_tool(reminder_time: str, note: str) -> str:
    """Set a reminder with a time and a note."""
    result = set_reminder(reminder_time, note)
    return result["message"]