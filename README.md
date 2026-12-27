# Enterprise Support Ticket & SLA Tracking System

A web-based support ticket management platform built with Python and FastAPI. It helps organizations manage employee support requests, assign tickets to support agents, track ticket progress, and monitor Service Level Agreements (SLAs).

## Features

### Authentication and Authorization
- JWT-based authentication
- Secure password hashing
- Role-based access control
- Administrator, Support Agent, and Employee roles
- Account activation and deactivation

### Ticket Management
- Create and view support tickets
- Automatically generated ticket numbers
- Ticket categories and priorities
- Assign and reassign tickets to support agents
- Search and filter tickets
- Role-based ticket visibility

### Ticket Workflow
- Open
- Assigned
- In Progress
- Resolved
- Closed
- Reopened

### SLA Tracking

| Priority | SLA Target |
|---|---:|
| Critical | 4 hours |
| High | 24 hours |
| Medium | 48 hours |
| Low | 72 hours |

SLA statuses:
- On Track
- Due Soon
- Overdue
- Completed

### Additional Features
- Ticket comments
- Ticket activity and audit history
- In-app notifications
- Role-specific dashboards
- User management
- Soft user deactivation

## Technology Stack

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- JWT Authentication
- HTML5
- CSS3
- JavaScript
- Jinja2
- Pytest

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

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/vanshika134/Support-Ticket-SLA-Tracking-System.git
cd Support-Ticket-SLA-Tracking-System
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

Configure a strong random secret key:

```env
SECRET_KEY=your_random_secret_key
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Never commit your actual `.env` file.

### 5. Initialize demo data

For a fresh database, run:

```bash
python seed_demo.py
```

This creates demo users and sample tickets, including tickets with different statuses and SLA conditions.

Do not rerun the seed script against an existing database unless you intend to reset or recreate its demo data.

### 6. Start the application

```bash
uvicorn app.main:app --reload
```

Open the following URLs:

- Application: http://127.0.0.1:8000/
- API documentation: http://127.0.0.1:8000/docs

## Running Tests

Run the automated test suite:

```bash
pytest -v
```

Latest verified result:

**23 passed, 0 failed.**

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/login` | User login |
| GET | `/api/auth/me` | Current user |
| POST | `/api/tickets` | Create ticket |
| GET | `/api/tickets` | List tickets |
| GET | `/api/tickets/{id}` | Ticket details |
| PATCH | `/api/tickets/{id}/assign` | Assign ticket |
| PATCH | `/api/tickets/{id}/status` | Update ticket status |
| POST | `/api/tickets/{id}/comments` | Add comment |
| GET | `/api/tickets/{id}/history` | View audit history |
| GET | `/api/dashboard/summary` | Dashboard metrics |
| GET | `/api/tickets/{id}/sla` | SLA information |
| GET | `/api/users` | List users (Admin) |

## Security

- Passwords are hashed before storage.
- JWT tokens are used for authentication.
- Role-based access control protects restricted operations.
- Employees can access only their own tickets.
- Support Agents can access tickets assigned to them.
- Inactive accounts cannot authenticate.
- Environment secrets and local database files are excluded from Git.

## Testing and Verification

The project has been tested for:

- Authentication and authorization
- Role-based permissions
- Ticket creation and assignment
- Ticket status transitions
- Employee ticket closure
- Comments and activity history
- SLA calculations and tracking
- Dashboard metrics

## Automated Test Results

The project currently passes all 23 automated tests.

- Authentication and authorization
- Role-based access control
- Ticket assignment and workflow
- SLA calculations
- Dashboard metrics

## Author

Vanshika Bansal  
B.Tech CSE, Meerut Institute of Engineering & Technology