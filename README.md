# Event Ticket Booking System

Modular monolith backend for event ticket booking.

## Phase 0

Phase 0 provides application configuration, database lifecycle, and a pytest harness.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and adjust `DATABASE_URL` if needed.

## Run

```powershell
uvicorn app.main:app --reload
```

## Test

```powershell
pytest
```

## Authentication

Public registration is available at `POST /api/auth/register` and assigns the `user`
role. Login is available at `POST /api/auth/login` and returns a 30-minute HS256
JWT access token by default.

## Events

Event management and search are available at `/api/events`. Create, update,
delete, and seat operations require an authenticated administrator.

## Bookings

Authenticated users can book tickets, list their bookings at
`/api/bookings/me`, and cancel confirmed bookings before the event starts.
