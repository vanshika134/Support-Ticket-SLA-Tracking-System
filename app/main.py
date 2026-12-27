from fastapi.responses import RedirectResponse
from fastapi import Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import FastAPI, Depends, HTTPException
from datetime import date, datetime, time, timedelta
from sqlalchemy.orm import Session
import uuid
from app.database import engine, get_db, Base
from app.models.ticket import Ticket
from app.models.user import User
from app.models.comment import Comment
from app.models.ticket_event import TicketEvent
from app.models.notification import Notification

from app.schemas.ticket import TicketCreate

from app.routers.auth import router as auth_router, get_current_user
from app.routers.admin import router as admin_router
from app.routers.ticket_workflow import router as workflow_router
from app.routers.sla import router as sla_router
from app.routers.dashboard import router as dashboard_router

from app.services.permissions import require_admin
from app.services.sla import calculate_sla_due



# Create database tables
Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Enterprise Support Ticket System",
    description="A ticket management and SLA tracking platform",
    version="1.0.0"
)
# Frontend configuration
app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)

templates = Jinja2Templates(directory="app/templates")


@app.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html"
    )


@app.get("/dashboard")
def dashboard_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html"
    )


@app.get("/tickets")
def tickets_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="tickets.html"
    )


@app.get("/tickets/new")
def create_ticket_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="create_ticket.html"
    )


@app.get("/tickets/{ticket_id}")
def ticket_detail_page(request: Request, ticket_id: int):
    return templates.TemplateResponse(
        request=request,
        name="ticket_detail.html",
        context={"ticket_id": ticket_id}
    )


@app.get("/admin")
def admin_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="admin.html"
    )


@app.get("/notifications")
def notifications_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="notifications.html"
    )

# Register routers
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(workflow_router)
app.include_router(sla_router)
app.include_router(dashboard_router)


@app.get("/")
def home():
    return RedirectResponse(url="/login", status_code=303)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "project": "Enterprise Support Ticket System"
    }


# CREATE TICKET
@app.post("/api/tickets", status_code=201)
def create_ticket(
    ticket: TicketCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_ticket = Ticket(
        ticket_number=f"TMP-{uuid.uuid4().hex[:16]}",
        title=ticket.title,
        description=ticket.description,
        category=ticket.category,
        priority=ticket.priority,
        status="Open",
        created_by_id=current_user.id,
        sla_due_at=calculate_sla_due(ticket.priority)
    )

    try:
        db.add(new_ticket)
        db.flush()

        # Generate a ticket number using its unique database ID
        new_ticket.ticket_number = f"TCK-{1000 + new_ticket.id}"

        db.add(TicketEvent(
            ticket_id=new_ticket.id,
            actor_id=current_user.id,
            event_type="TICKET_CREATED",
            old_value=None,
            new_value=new_ticket.status
        ))

        db.commit()
        db.refresh(new_ticket)

        return new_ticket

    except Exception:
        db.rollback()
        raise



# GET ALL ACCESSIBLE TICKETS WITH SEARCH AND FILTERS
@app.get("/api/tickets")
def get_tickets(
    ticket_number: str = None,
    title: str = None,
    status: str = None,
    priority: str = None,
    category: str = None,
    start_date: date = None,
    end_date: date = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Ticket)

    # Role-based access
    if current_user.role == "Employee":
        query = query.filter(
            Ticket.created_by_id == current_user.id
        )

    elif current_user.role == "Support Agent":
        query = query.filter(
            Ticket.assigned_to_id == current_user.id
        )

    # Search by ticket number
    if ticket_number:
        query = query.filter(
            Ticket.ticket_number.ilike(f"%{ticket_number}%")
        )

    # Search by title
    if title:
        query = query.filter(
            Ticket.title.ilike(f"%{title}%")
        )

    # Filter by status
    if status:
        query = query.filter(Ticket.status == status)

    # Filter by priority
    if priority:
        query = query.filter(Ticket.priority == priority)

    # Filter by category
    if category:
        query = query.filter(Ticket.category == category)

    # Filter by date range
    if start_date:
        start_datetime = datetime.combine(
            start_date, time.min
        )
        query = query.filter(
            Ticket.created_at >= start_datetime
        )

    if end_date:
        next_day = end_date + timedelta(days=1)
        end_datetime = datetime.combine(
            next_day, time.min
        )
        query = query.filter(
            Ticket.created_at < end_datetime
        )

    return query.order_by(Ticket.id.desc()).all()

# GET SINGLE TICKET
@app.get("/api/tickets/{ticket_id}")
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    if current_user.role == "Employee":
        if ticket.created_by_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="You cannot access another employee's ticket"
            )

    elif current_user.role == "Support Agent":
        if ticket.assigned_to_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="This ticket is not assigned to you"
            )

    return ticket


# ASSIGN / REASSIGN TICKET (ADMIN ONLY)
@app.patch("/api/tickets/{ticket_id}/assign")
def assign_ticket(
    ticket_id: int,
    agent_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    if ticket.status == "Closed":
        raise HTTPException(
            status_code=400,
            detail="Closed tickets cannot be reassigned"
        )

    agent = db.query(User).filter(
        User.id == agent_id,
        User.role == "Support Agent",
        User.is_active == True
    ).first()

    if agent is None:
        raise HTTPException(
            status_code=404,
            detail="Active Support Agent not found"
        )

    old_agent_id = ticket.assigned_to_id
    ticket.assigned_to_id = agent.id

    if ticket.status == "Open":
        ticket.status = "Assigned"

    # Record assignment / reassignment in audit history
    db.add(TicketEvent(
        ticket_id=ticket.id,
        actor_id=admin.id,
        event_type="TICKET_ASSIGNED",
        old_value=str(old_agent_id) if old_agent_id else None,
        new_value=str(agent.id)
    ))

    db.commit()
    db.refresh(ticket)

    return {
        "message": "Ticket assigned successfully",
        "ticket_id": ticket.id,
        "previous_agent_id": old_agent_id,
        "assigned_agent_id": agent.id,
        "status": ticket.status
    }
