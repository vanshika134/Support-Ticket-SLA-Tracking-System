
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.ticket import Ticket
from app.models.user import User
from app.routers.auth import get_current_user
from app.services.sla import get_sla_status

router = APIRouter(prefix="/api/tickets", tags=["SLA Tracking"])


@router.get("/{ticket_id}/sla")
def get_ticket_sla(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    if current_user.role == "Employee" and ticket.created_by_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    if current_user.role == "Support Agent" and ticket.assigned_to_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    return {
        "ticket_number": ticket.ticket_number,
        "priority": ticket.priority,
        "sla_due_at": ticket.sla_due_at,
        "sla_status": get_sla_status(ticket)
    }
