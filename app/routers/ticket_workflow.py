
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.ticket import Ticket
from app.models.comment import Comment
from app.models.ticket_event import TicketEvent
from app.models.notification import Notification

from app.schemas.comment import CommentCreate
from app.schemas.ticket_workflow import TicketStatusUpdate

from app.routers.auth import get_current_user
from app.services.permissions import require_admin


router = APIRouter(prefix="/api/tickets", tags=["Ticket Workflow"])


def check_ticket_access(ticket, user):
    if user.role == "Administrator":
        return

    if user.role == "Employee" and ticket.created_by_id == user.id:
        return

    if user.role == "Support Agent" and ticket.assigned_to_id == user.id:
        return

    raise HTTPException(
        status_code=403,
        detail="You do not have access to this ticket"
    )


def add_event(db, ticket, actor, event_type, old_value, new_value):
    event = TicketEvent(
        ticket_id=ticket.id,
        actor_id=actor.id,
        event_type=event_type,
        old_value=old_value,
        new_value=new_value
    )
    db.add(event)


def notify_user(db, user_id, ticket_id, message):
    notification = Notification(
        user_id=user_id,
        ticket_id=ticket_id,
        message=message
    )
    db.add(notification)


@router.patch("/{ticket_id}/status")
def update_ticket_status(
    ticket_id: int,
    update: TicketStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    check_ticket_access(ticket, current_user)

    old_status = ticket.status
    new_status = update.status

    allowed = False

    if current_user.role == "Support Agent":
        allowed = (
            (old_status == "Assigned" and new_status == "In Progress")
            or (old_status == "In Progress" and new_status == "Resolved")
            or (old_status == "Reopened" and new_status == "In Progress")
        )

    elif current_user.role == "Employee":
        allowed = (
            (old_status == "Resolved" and new_status == "Closed")
            or (old_status == "Resolved" and new_status == "Reopened")
        )

    elif current_user.role == "Administrator":
        allowed = (
            (old_status == "Resolved" and new_status == "Closed")
            or (old_status == "Resolved" and new_status == "Reopened")
        )

    if not allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status transition: {old_status} to {new_status}"
        )

    ticket.status = new_status

    add_event(
        db, ticket, current_user,
        "STATUS_CHANGED", old_status, new_status
    )

    recipient_ids = set()

    if ticket.created_by_id != current_user.id:
        recipient_ids.add(ticket.created_by_id)

    if ticket.assigned_to_id and ticket.assigned_to_id != current_user.id:
        recipient_ids.add(ticket.assigned_to_id)

    for recipient_id in recipient_ids:
        notify_user(
            db,
            recipient_id,
            ticket.id,
            f"Ticket {ticket.ticket_number} status changed to {new_status}"
        )

    db.commit()
    db.refresh(ticket)

    return {
        "message": "Ticket status updated successfully",
        "ticket_id": ticket.id,
        "old_status": old_status,
        "new_status": ticket.status,
        "status": ticket.status

    }


@router.post("/{ticket_id}/comments", status_code=201)
def add_comment(
    ticket_id: int,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    check_ticket_access(ticket, current_user)

    if ticket.status == "Closed":
        raise HTTPException(
            status_code=400,
            detail="Cannot comment on a closed ticket"
        )

    comment = Comment(
        ticket_id=ticket.id,
        user_id=current_user.id,
        content=comment_data.content
    )

    db.add(comment)

    add_event(
        db, ticket, current_user,
        "COMMENT_ADDED", None, "Comment added"
    )

    recipient_ids = set()

    if ticket.created_by_id != current_user.id:
        recipient_ids.add(ticket.created_by_id)

    if ticket.assigned_to_id and ticket.assigned_to_id != current_user.id:
        recipient_ids.add(ticket.assigned_to_id)

    for recipient_id in recipient_ids:
        notify_user(
            db,
            recipient_id,
            ticket.id,
            f"New comment on ticket {ticket.ticket_number}"
        )

    db.commit()
    db.refresh(comment)

    return comment


@router.get("/{ticket_id}/comments")
def get_comments(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    check_ticket_access(ticket, current_user)

    return db.query(Comment).filter(
        Comment.ticket_id == ticket_id
    ).order_by(Comment.created_at.asc()).all()


@router.get("/{ticket_id}/history")
def get_ticket_history(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    check_ticket_access(ticket, current_user)

    return db.query(TicketEvent).filter(
        TicketEvent.ticket_id == ticket_id
    ).order_by(TicketEvent.created_at.asc()).all()


@router.get("/notifications/me")
def get_my_notifications(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return db.query(Notification).filter(
        Notification.user_id == current_user.id
    ).order_by(Notification.created_at.desc()).all()


@router.patch("/notifications/{notification_id}/read")
def mark_notification_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    notification = db.query(Notification).filter(
        Notification.id == notification_id,
        Notification.user_id == current_user.id
    ).first()

    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")

    notification.is_read = True
    db.commit()

    return {"message": "Notification marked as read"}
