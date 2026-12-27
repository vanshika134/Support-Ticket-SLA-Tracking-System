from getpass import getpass
from datetime import datetime, timedelta, timezone

from app.database import Base, engine, SessionLocal
from app.models.user import User
from app.models.ticket import Ticket
from app.models.comment import Comment
from app.models.ticket_event import TicketEvent
from app.models.notification import Notification
from app.services.security import hash_password
from app.services.sla import calculate_sla_due


# Create all database tables
Base.metadata.create_all(bind=engine)

db = SessionLocal()


def get_or_create_user(name, email, role, password):
    user = db.query(User).filter(User.email == email).first()

    if user:
        return user

    user = User(
        name=name,
        email=email,
        role=role,
        hashed_password=hash_password(password),
        is_active=True
    )

    db.add(user)
    db.flush()
    return user


try:
    # Keep the existing administrator if already created.
    admin = db.query(User).filter(
        User.email == "test123@gmail.com"
    ).first()

    if admin is None:
        admin_password = getpass(
            "Create Admin password (minimum 8 characters): "
        )

        if len(admin_password) < 8:
            raise ValueError("Admin password must be at least 8 characters.")

        admin = get_or_create_user(
            "Vanshika",
            "test123@gmail.com",
            "Administrator",
            admin_password
        )

    agent1 = get_or_create_user(
        "Support Agent One",
        "agent1@example.com",
        "Support Agent",
        "AgentDemo@123"
    )

    agent2 = get_or_create_user(
        "Support Agent Two",
        "agent2@example.com",
        "Support Agent",
        "AgentDemo@123"
    )

    employee1 = get_or_create_user(
        "Employee One",
        "employee1@example.com",
        "Employee",
        "EmployeeDemo@123"
    )

    employee2 = get_or_create_user(
        "Employee Two",
        "employee2@example.com",
        "Employee",
        "EmployeeDemo@123"
    )

    db.flush()

    # Avoid adding duplicate sample tickets.
    if db.query(Ticket).filter(
        Ticket.ticket_number.like("DEMO-%")
    ).first():
        print("Demo tickets already exist. No duplicate tickets added.")

    else:
        now = datetime.now(timezone.utc)

        sample_tickets = [
            {
                "number": "DEMO-1001",
                "title": "Laptop not starting",
                "description": "Employee laptop is not powering on.",
                "category": "Hardware",
                "priority": "Critical",
                "status": "Open",
                "creator": employee1,
                "agent": None,
                "created": now - timedelta(hours=6),
                "due": now - timedelta(hours=2)
            },
            {
                "number": "DEMO-1002",
                "title": "Email application issue",
                "description": "Unable to access the company email application.",
                "category": "Software",
                "priority": "High",
                "status": "Assigned",
                "creator": employee2,
                "agent": agent1,
                "created": now - timedelta(hours=4),
                "due": now + timedelta(hours=20)
            },
            {
                "number": "DEMO-1003",
                "title": "Office network issue",
                "description": "Network connection is unstable.",
                "category": "Network",
                "priority": "Medium",
                "status": "In Progress",
                "creator": employee1,
                "agent": agent2,
                "created": now - timedelta(hours=12),
                "due": now + timedelta(hours=36)
            },
            {
                "number": "DEMO-1004",
                "title": "Account access request",
                "description": "Employee needs access to an internal account.",
                "category": "Account Access",
                "priority": "Low",
                "status": "Resolved",
                "creator": employee2,
                "agent": agent1,
                "created": now - timedelta(hours=10),
                "due": now + timedelta(hours=62)
            },
            {
                "number": "DEMO-1005",
                "title": "Software installation request",
                "description": "Request to install approved office software.",
                "category": "Software",
                "priority": "Low",
                "status": "Open",
                "creator": employee1,
                "agent": None,
                "created": now - timedelta(hours=2),
                "due": now + timedelta(hours=70)
            }
        ]

        for item in sample_tickets:
            ticket = Ticket(
                ticket_number=item["number"],
                title=item["title"],
                description=item["description"],
                category=item["category"],
                priority=item["priority"],
                status=item["status"],
                created_by_id=item["creator"].id,
                assigned_to_id=(
                    item["agent"].id if item["agent"] else None
                ),
                created_at=item["created"],
                sla_due_at=item["due"]
            )

            db.add(ticket)
            db.flush()

            db.add(TicketEvent(
                ticket_id=ticket.id,
                actor_id=admin.id,
                event_type="TICKET_CREATED",
                old_value=None,
                new_value=ticket.status
            ))

        db.commit()

    print("Demo users and sample data are ready.")

    print("Administrator: test123@gmail.com")
    print("Agent 1: agent1@example.com")
    print("Agent 2: agent2@example.com")
    print("Employee 1: employee1@example.com")
    print("Employee 2: employee2@example.com")

    print("Demo passwords are set in seed_demo.py.")

except Exception:
    db.rollback()
    raise

finally:
    db.close()
