# Encore — Event Ticket Booking System

Encore is an event discovery and ticket booking application with a modular FastAPI backend and a responsive React + Tailwind single-page frontend.

## Overview

### Backend

The backend is a FastAPI modular monolith using SQLAlchemy for persistence. Shared configuration, errors, and database infrastructure live under `app/core/` and `app/infrastructure/`. The `app/modules/` packages separate authentication, events, and bookings into focused models, schemas, repositories, services, and routers.

The API supports account registration and login, current-user lookup, event discovery and search, booking and cancellation, and administrator event and seat management. OpenAPI documentation is available at `/docs` while the backend is running. SQLite is the default database; `DATABASE_URL` can be set for another configured SQLAlchemy database.

### Frontend

The `frontend/` directory contains the React + Tailwind SPA. Users can discover and filter upcoming events, book tickets through a simulated checkout (no real payment is processed), and view or print their digital `ENCORE PASS` from My bookings. Admin users can create, edit, and delete events and add seats.

The frontend reads `VITE_API_BASE_URL` (defaults to `http://localhost:8000`). The backend allows the Vite origin by default; configure deployed frontend origins with the comma-separated `FRONTEND_ORIGINS` backend setting.

## Setup and run

### Backend

From the repository root, in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

By default, the API is served at `http://localhost:8000` and its interactive docs are at `http://localhost:8000/docs`. Update `.env` to configure the database, JWT settings, or `FRONTEND_ORIGINS`.

### Frontend

In a second terminal:

```powershell
Set-Location frontend
npm install
npm run dev
```

Vite serves the app at `http://localhost:5173`. To use another API, create `frontend/.env` with:

```text
VITE_API_BASE_URL=http://localhost:8000
```

The public registration flow creates regular users. Administrator access must be provisioned through the application's administrative process; it cannot be self-selected at registration.

To promote a registered local SQLite user to `ADMIN` for testing the Event Studio, run from the repository root:

```powershell
python -c "import sqlite3; c=sqlite3.connect('event_ticket_booking.db'); c.execute(\"UPDATE users SET role='ADMIN' WHERE username='<your-username>'\"); c.commit()"
```

Then sign out and sign back in so the refreshed JWT reflects the `ADMIN` role.

## Screenshots


<img width="1877" height="917" alt="Screenshot 2026-12-13 203458" src="https://github.com/user-attachments/assets/bec2d959-9158-4227-97a7-1526ee38393a" />


<img width="1870" height="912" alt="Screenshot 2026-12-13 203742" src="https://github.com/user-attachments/assets/9edcf314-8585-42c0-be0c-8e5b17ee3d21" />


<img width="1837" height="907" alt="Screenshot 2026-12-13 203917" src="https://github.com/user-attachments/assets/47920229-c529-4f6e-8385-64effc4bb0ed" />


<img width="1900" height="920" alt="Screenshot 2026-12-13 204020" src="https://github.com/user-attachments/assets/5497a87f-d97b-44fa-bcd6-c3421e810bb3" />


## Tests

Run the backend test suite from the repository root:

```powershell
python -m pytest -q
```

Build the frontend production bundle:

```powershell
Set-Location frontend
npm run build
```

See [TEST_REPORT.md](TEST_REPORT.md) for the latest commands and results, verified coverage, and manual end-to-end testing notes.

## My AI Usage

### Tools and workflow

The development workflow used GitHub Copilot in VS Code and Gemini as AI assistance. The developer directed the architecture and feature scope, set expectations for code style, readability, and modular/object-oriented structure, and retained control of implementation decisions. Pre-implementation review plans were used before changes; implementation summaries and manual verification followed for developer review and approval.

### Reflection

AI assistance sped up implementation and reduced repetitive setup and boilerplate work. It did not replace engineering judgment: generated changes still required human verification, careful checking of API contracts and edge cases, and review of the final behavior. The developer remains responsible for the final decisions and the code included in the project.
