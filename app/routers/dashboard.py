
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.ticket import Ticket
from app.models.user import User
from app.routers.auth import get_current_user
from app.services.sla import get_sla_status

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/summary")
def dashboard_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Ticket)

    if current_user.role == "Employee":
        query = query.filter(
            Ticket.created_by_id == current_user.id
        )

    elif current_user.role == "Support Agent":
        query = query.filter(
            Ticket.assigned_to_id == current_user.id
        )

    tickets = query.all()

    summary = {
        "total_tickets": len(tickets),
        "open": 0,
        "assigned": 0,
        "in_progress": 0,
        "resolved": 0,
        "closed": 0,
        "reopened": 0,
        "overdue": 0,
        "due_soon": 0,
        "on_track": 0
    }

    for ticket in tickets:
        status = ticket.status.lower().replace(" ", "_")

        if status in summary:
            summary[status] += 1

        sla_status = get_sla_status(ticket).lower().replace(" ", "_")

        if sla_status in summary:
            summary[sla_status] += 1

    return {
        "role": current_user.role,
        "summary": summary
    }
