# Encore frontend

Responsive React + Tailwind single-page app for the Event Ticket Booking System API.

## Run locally

```powershell
npm install
npm run dev
```

By default the app calls `http://localhost:8000`. Set `VITE_API_BASE_URL` in a
`frontend/.env` file to point at another API, for example:

```text
VITE_API_BASE_URL=http://localhost:8000
```

Set `FRONTEND_ORIGINS` in the backend environment to a comma-separated list of
allowed browser origins. The default allows Vite at `http://localhost:5173`.

## Build

```powershell
npm run build
```
