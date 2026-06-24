# Complaint & Ticket Resolution System

## Overview

The Complaint & Ticket Resolution System is a FastAPI-based backend application designed to manage customer complaints, support ticket assignments, resolution tracking, SLA monitoring, and role-based access control. The system allows customers to raise complaints, administrators to manage users and assign agents, and support agents to resolve assigned tickets efficiently.

---

## Features

### User & Agent Management

* User Registration
* User Login with JWT Authentication
* Default Admin Creation
* Support Agent Creation by Admin
* Get All Users
* Get All Agents
* Get All Customers
* User Statistics Dashboard

### Complaint Management

* Create Complaint
* View All Complaints
* View Complaint by ID
* Update Complaint
* Delete Complaint
* Complaint Priority Management
* Complaint Status Tracking

### Ticket Assignment

* Automatic Ticket Creation for Complaints
* Assign Ticket to Agent
* View Agent Assigned Tickets
* Prevent Reassignment of Closed Tickets
* Validate Agent Existence

### Resolution Tracking

* Add Resolution Notes
* Track Resolution Date and Resolver
* Automatic Status Update to Resolved
* Maintain Complete Ticket History

### SLA Monitoring

* Overdue Ticket Reports
* SLA Compliance Reports
* Priority-Based Resolution Deadlines

| Priority | Resolution Time |
| -------- | --------------- |
| Critical | Immediate       |
| High     | 24 Hours        |
| Medium   | 3 Days          |
| Low      | 7 Days          |

### Search, Filters & Pagination

* Filter by Status
* Filter by Priority
* Filter by Assigned Agent
* Pagination Support

### Security

* JWT Authentication
* Password Hashing
* Role-Based Authorization
* Protected APIs

### Production Features

* Logging
* CORS Configuration
* Environment Variables
* Alembic Database Migrations
* Pytest Unit Testing
* Docker Support
* Background Email Notifications

---

## Technology Stack

* Python 3.9+
* FastAPI
* SQLAlchemy ORM
* Pydantic
* SQLite / PostgreSQL
* JWT Authentication
* Alembic
* Pytest
* Docker

---

## Project Structure

```text
app/
│
├── main.py
│
├── db.py
│
├── models.py
│
├── schema/
│   └── schema.py
│
├── routes/
│   ├── auth.py
│   ├── complaint.py
│   ├── ticket.py
│   ├── resolution.py
│   └── report.py
│
├── services/
│   ├── auth_service.py
│   ├── complaint_service.py
│   ├── ticket_service.py
│   ├── resolution_service.py
│   └── report_service.py
│
├── utils/
│   ├── auth.py
│   ├── logger.py
│   └── email.py
│
└── tests/
    └── test_app.py
```

---

## Database Relationships

### User

Stores system users.

Roles:

* Admin
* Agent
* Customer

Relationship:

```text
One Customer → Many Complaints
One Agent → Many Tickets
```

### Complaint

Stores customer issues.

Fields:

* title
* description
* category
* priority
* status

Relationship:

```text
One Complaint → One Ticket
```

### Ticket

Stores support assignment details.

Fields:

* complaint_id
* agent_id
* assigned_at

Relationship:

```text
One Agent → Many Tickets
```

### Resolution

Stores ticket resolution information.

Fields:

* resolution_note
* resolved_by
* resolved_at

### Ticket History

Stores audit logs.

Tracks:

* Ticket Assignment
* Status Updates
* Resolution Activities
* Administrative Actions

---

## Authentication

JWT-based authentication is implemented.

### Register

```http
POST /auth/register
```

### Login

```http
POST /auth/login
```

### Current User

```http
GET /auth/me
```

---

## User APIs

### Get All Users

```http
GET /auth/users
```

### Get All Agents

```http
GET /auth/agents
```

### Get All Customers

```http
GET /auth/customers
```

### User Statistics

```http
GET /auth/statistics
```

---

## Complaint APIs

### Create Complaint

```http
POST /complaints
```

### Get All Complaints

```http
GET /complaints
```

### Get Complaint By ID

```http
GET /complaints/{id}
```

### Update Complaint

```http
PUT /complaints/{id}
```

### Delete Complaint

```http
DELETE /complaints/{id}
```

---

## Ticket APIs

### Assign Ticket

```http
POST /tickets/{ticket_id}/assign/{agent_id}
```

### Get Agent Tickets

```http
GET /agents/{agent_id}/tickets
```

### Search Tickets

```http
GET /tickets
```

Query Parameters:

```text
status
priority
assigned_to
page
limit
```

---

## Resolution APIs

### Add Resolution

```http
POST /tickets/{ticket_id}/resolution
```

### Ticket History

```http
GET /tickets/{ticket_id}/history
```

---

## Reports APIs

### Overdue Tickets

```http
GET /reports/overdue-tickets
```

### SLA Compliance

```http
GET /reports/sla-compliance
```

---

## Role-Based Access Control

### Admin

Permissions:

* Manage Users
* Create Agents
* Assign Tickets
* View Reports
* Full System Access

### Agent

Permissions:

* View Assigned Tickets
* Add Resolutions
* View Ticket History

### Customer

Permissions:

* Create Complaints
* View Own Complaints
* Update Own Complaints
* Delete Own Complaints

---

## Environment Variables

Create a `.env` file:

```env
DATABASE_URL=sqlite:///./complaint.db

SECRET_KEY=your_secret_key

ALGORITHM=HS256

ACCESS_TOKEN_EXPIRE_MINUTES=60

EMAIL_USERNAME=your_email@gmail.com

EMAIL_PASSWORD=your_app_password
```

---

## Alembic Migration Commands

Create Migration:

```bash
alembic revision --autogenerate -m "initial migration"
```

Apply Migration:

```bash
alembic upgrade head
```

Rollback Migration:

```bash
alembic downgrade -1
```

---

## Run Application

Install Dependencies:

```bash
pip install -r requirements.txt
```

Run Server:

```bash
uvicorn app.main:app --reload
```

Swagger Documentation:

```text
http://127.0.0.1:8000/docs
```

ReDoc Documentation:

```text
http://127.0.0.1:8000/redoc
```

---

## Run Unit Tests

```bash
pytest -v
```

---

## Docker Commands

Build Image:

```bash
docker build -t complaint-ticket-system .
```

Run Container:

```bash
docker run -p 8000:8000 complaint-ticket-system
```

---

## Deliverables

* FastAPI Backend Application
* JWT Authentication
* Role-Based Authorization
* Complaint Management
* Ticket Assignment
* Resolution Tracking
* SLA Monitoring
* Search & Pagination
* Logging
* Email Notifications
* Alembic Migrations
* Dockerfile
* Pytest Unit Tests
* Postman Collection
* ER Diagram
* Sample Database Dump


