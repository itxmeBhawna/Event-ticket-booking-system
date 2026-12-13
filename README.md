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

## Screenshots

Add screenshots to `docs/screenshots/` and replace or populate these image paths before publishing:

![Encore events and search page](docs/screenshots/events-and-search.png)

![Simulated checkout modal](docs/screenshots/simulated-checkout.png)

![Printable ENCORE PASS](docs/screenshots/encore-pass.png)

![Administrator event studio](docs/screenshots/admin-event-studio.png)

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
