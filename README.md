# Enterprise Support Ticket & SLA Tracking System

A role-based web application built with **Python, FastAPI, and SQLite** to manage organizational support requests, assign tickets to support agents, track ticket progress, and monitor Service Level Agreements (SLAs).

The system provides separate dashboards and permissions for Administrators, Support Agents, and Employees.

## Features

### 1. Authentication & Authorization
- JWT-based authentication
- Secure password hashing
- Role-based access control (RBAC)
- Three user roles: Administrator, Support Agent, and Employee
- Account activation and deactivation

### 2. Ticket Management
- Create and view support tickets
- Automatically generated ticket IDs
- Ticket categories and priorities
- Assign and reassign tickets to support agents
- Search and filter tickets
- Role-based ticket visibility

### 3. Ticket Workflow

Tickets follow a structured workflow:

`Open → Assigned → In Progress → Resolved → Closed`

- Reopening supported where permitted
- Status transition validation
- Activity history for ticket updates

### 4. SLA Tracking

Each ticket receives an SLA deadline based on its priority.

| Priority | SLA Target |
|---|---:|
| Critical | 4 hours |
| High | 24 hours |
| Medium | 48 hours |
| Low | 72 hours |

SLA monitoring includes:
- On Track
- Due Soon
- Overdue
- Completed

### 5. Additional Features
- Ticket comments
- Ticket activity and audit history
- In-app notifications
- Role-specific dashboards
- User and role management
- Soft user deactivation

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API and web framework |
| SQLAlchemy | Database ORM |
| SQLite | Database |
| Pydantic | Data validation |
| JWT | Authentication |
| HTML5 & CSS3 | Frontend |
| JavaScript | Frontend interactions |
| Jinja2 | Template rendering |
| Pytest | Automated testing |

## Project Structure

```text
Support-Ticket-System/
│
├── app/
│   ├── models/
│   ├── routers/
│   ├── schemas/
│   ├── services/
│   ├── static/
│   ├── templates/
│   ├── database.py
│   └── main.py
│
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
├── seed_admin.py
├── seed_demo.py
└── README.md
```

## Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/vanshika134/Support-Ticket-SLA-Tracking-System.git
cd Support-Ticket-SLA-Tracking-System
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

Example configuration:

```env
SECRET_KEY=your_random_secret_key
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Use a strong random secret key. Never commit your actual `.env` file.

### 5. Initialize demo data

For a fresh database, run:

```bash
python seed_demo.py
```

This initializes demo users and sample tickets with different statuses and SLA conditions.

**Note:** Run the seed script only when initializing a fresh demo database. Avoid rerunning it against an existing database unless you intend to recreate demo data.

### 6. Start the application

```bash
uvicorn app.main:app --reload
```

Open the application:

- Web Application: http://127.0.0.1:8000/
- API Documentation: http://127.0.0.1:8000/docs

## User Roles

| Role | Permissions |
|---|---|
| Administrator | Manage users, roles, ticket assignments, and system-wide tickets |
| Support Agent | View assigned tickets, update ticket status, and add comments |
| Employee | Create tickets, view own tickets, and add comments |

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/login` | User login |
| GET | `/api/auth/me` | Get current user |
| POST | `/api/tickets` | Create ticket |
| GET | `/api/tickets` | List accessible tickets |
| GET | `/api/tickets/{id}` | Get ticket details |
| PATCH | `/api/tickets/{id}/assign` | Assign ticket |
| PATCH | `/api/tickets/{id}/status` | Update ticket status |
| POST | `/api/tickets/{id}/comments` | Add comment |
| GET | `/api/tickets/{id}/history` | View activity history |
| GET | `/api/dashboard/summary` | Get dashboard metrics |
| GET | `/api/tickets/{id}/sla` | Get SLA information |
| GET | `/api/users` | List users (Administrator) |

Refer to `/docs` for interactive API documentation.

## Security

- Passwords are hashed before storage.
- JWT tokens are used for authentication.
- Role-based access control protects restricted operations.
- Employees can access only their own tickets.
- Support Agents can access tickets assigned to them.
- Inactive accounts cannot authenticate.
- Environment secrets and local database files are excluded from Git.

## Testing

Run the automated test suite:

```bash
pytest -v
```

### Latest Verified Results

**23 passed, 0 failed**

The project has been tested for:

- Authentication and authorization
- Role-based access control
- Ticket creation and assignment
- Ticket status transitions
- SLA calculations and tracking
- Comments and activity history
- Dashboard metrics

Manual verification also covered Admin, Support Agent, and Employee workflows.

## Screenshots

Add screenshots of the following application pages to a `screenshots/` folder and link them here:

- Admin Dashboard
- Support Agent Dashboard
- Employee Dashboard
- Ticket Details and Activity History
- Administration Panel
- Ticket List and Filters

## Future Enhancements

- Email notifications
- Advanced SLA analytics and reporting
- Improved dashboard visualizations
- Deployment to a cloud hosting platform

## Author

**Vanshika Bansal**  
B.Tech Computer Science & Engineering  
Meerut Institute of Engineering & Technology

GitHub: [vanshika134](https://github.com/vanshika134)

---

*Built as a Python development internship project.*