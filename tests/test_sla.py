
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from app.services.sla import calculate_sla_due, get_sla_status


def test_critical_sla_is_four_hours():
    created = datetime(2026, 12, 27, 10, 0, tzinfo=timezone.utc)

    due = calculate_sla_due("Critical", created)

    assert due == created + timedelta(hours=4)


def test_high_sla_is_24_hours():
    created = datetime(2026, 12, 27, 10, 0, tzinfo=timezone.utc)

    due = calculate_sla_due("High", created)

    assert due == created + timedelta(hours=24)


def test_medium_sla_is_48_hours():
    created = datetime(2026, 12, 27, 10, 0, tzinfo=timezone.utc)

    due = calculate_sla_due("Medium", created)

    assert due == created + timedelta(hours=48)


def test_low_sla_is_72_hours():
    created = datetime(2026, 12, 27, 10, 0, tzinfo=timezone.utc)

    due = calculate_sla_due("Low", created)

    assert due == created + timedelta(hours=72)


def test_resolved_ticket_is_completed():
    now = datetime.now(timezone.utc)

    ticket = SimpleNamespace(
        status="Resolved",
        created_at=now - timedelta(hours=1),
        sla_due_at=now + timedelta(hours=2)
    )

    assert get_sla_status(ticket) == "Completed"


def test_closed_ticket_is_completed():
    now = datetime.now(timezone.utc)

    ticket = SimpleNamespace(
        status="Closed",
        created_at=now - timedelta(hours=1),
        sla_due_at=now + timedelta(hours=2)
    )

    assert get_sla_status(ticket) == "Completed"


def test_overdue_ticket():
    now = datetime.now(timezone.utc)

    ticket = SimpleNamespace(
        status="Open",
        created_at=now - timedelta(hours=6),
        sla_due_at=now - timedelta(hours=2)
    )

    assert get_sla_status(ticket) == "Overdue"


def test_on_track_ticket():
    now = datetime.now(timezone.utc)

    ticket = SimpleNamespace(
        status="Open",
        created_at=now - timedelta(hours=1),
        sla_due_at=now + timedelta(hours=3)
    )

    assert get_sla_status(ticket) == "On Track"


def test_due_soon_ticket():
    now = datetime.now(timezone.utc)

    ticket = SimpleNamespace(
        status="Open",
        created_at=now - timedelta(hours=3),
        sla_due_at=now + timedelta(hours=1)
    )

    assert get_sla_status(ticket) == "Due Soon"
