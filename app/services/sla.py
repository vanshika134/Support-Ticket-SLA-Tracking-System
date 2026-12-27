
from datetime import datetime, timedelta, timezone

SLA_HOURS = {
    "Critical": 4,
    "High": 24,
    "Medium": 48,
    "Low": 72
}


def calculate_sla_due(priority, created_at=None):
    if created_at is None:
        created_at = datetime.now(timezone.utc)

    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)

    hours = SLA_HOURS.get(priority, 48)

    return created_at + timedelta(hours=hours)


def get_sla_status(ticket):
    if ticket.status in ("Resolved", "Closed"):
        return "Completed"

    if ticket.sla_due_at is None or ticket.created_at is None:
        return "Unknown"

    now = datetime.now(timezone.utc)
    due = ticket.sla_due_at

    if due.tzinfo is None:
        due = due.replace(tzinfo=timezone.utc)

    created = ticket.created_at
    if created.tzinfo is None:
        created = created.replace(tzinfo=timezone.utc)

    if now >= due:
        return "Overdue"

    total_seconds = (due - created).total_seconds()
    remaining_seconds = (due - now).total_seconds()

    if total_seconds > 0 and remaining_seconds <= total_seconds * 0.25:
        return "Due Soon"

    return "On Track"
