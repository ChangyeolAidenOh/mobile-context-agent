def summarize_log(log_data: dict) -> str:
    time = log_data.get("time", "unknown")
    location = log_data.get("location", "unknown")
    battery = log_data.get("battery", "unknown")

    recent_apps = log_data.get("recent_apps", [])
    notifications = log_data.get("notifications", [])

    app_lines = []
    for app_event in recent_apps:
        app = app_event.get("app", "unknown_app")
        action = app_event.get("action", "unknown_action")
        timestamp = app_event.get("timestamp", "unknown_time")
        app_lines.append(f"{timestamp} - {app} ({action})")

    notif_lines = []
    for notif in notifications:
        app = notif.get("app", "unknown_app")
        content = notif.get("content", "")
        notif_lines.append(f"{app}: {content}")

    summary = f"""
Time: {time}
Location: {location}
Battery: {battery}

Recent App Usage:
{chr(10).join(app_lines) if app_lines else "None"}

Notifications:
{chr(10).join(notif_lines) if notif_lines else "None"}
""".strip()

    return summary