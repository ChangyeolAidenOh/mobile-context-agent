def open_calendar():
    return {
        "tool": "open_calendar",
        "status": "success",
        "action_type": "app_launch",
        "message": "Calendar app opened successfully."
    }


def open_gmail():
    return {
        "tool": "open_gmail",
        "status": "success",
        "action_type": "app_launch",
        "message": "Gmail app opened successfully."
    }


def set_reminder(reminder_time: str, note: str):
    return {
        "tool": "set_reminder",
        "status": "success",
        "action_type": "assistant_action",
        "message": f"Reminder set for {reminder_time}: {note}"
    }