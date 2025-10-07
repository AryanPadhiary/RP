# Hostel & Mess QR Access Platform

A FastAPI-powered web application that issues rotating QR codes to students and records entry events when kiosks scan them at the hostel entrance or dining hall.

## Features
- Student authentication with hashed passwords and JWT access tokens
- Short-lived QR token generation tied to each student session
- Scanner console secured via API keys for each location
- Access logs stored with student, location, timestamp, and status metadata
- Mobile-friendly student portal and camera-based scanner UI using browser APIs

## Getting Started

### 1. Create a virtual environment
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies
```powershell
pip install -r requirements.txt
```

### 3. Launch the server
```powershell
uvicorn app.main:app --reload
```
The application loads seed data automatically (two students and both kiosk locations) and creates `app/qr_access.db` if it does not exist.

### 4. Try it out
- Navigate to `http://127.0.0.1:8000/portal`
  - Sign in as `alice@example.edu` or `bob@example.edu` (password: `password123`)
  - A QR code appears and refreshes every ~25 seconds
- Open `http://127.0.0.1:8000/scanner`
  - Enter the kiosk API key (`hostel-kiosk-secret` or `mess-kiosk-secret`)
  - Start the camera and scan the student QR code (you can point your phone at your computer screen or open two browser windows)
  - The system validates the token, shows allow/deny feedback, and records the event in the database

### 5. View Logs via API
You can query the access logs with curl or your browser:
```powershell
curl "http://127.0.0.1:8000/logs?location_slug=hostel"
```

## Configuration
Environment variables can override the defaults in `app/config.py`:
- `SECRET_KEY` – JWT signing key (change this for production)
- `QR_TOKEN_EXPIRE_SECONDS` – life span for QR tokens (default 30)
- `SCANNER_API_KEY_HOSTEL` / `SCANNER_API_KEY_MESS` – kiosk API keys
- `DATABASE_URL` – SQLAlchemy connection string (defaults to SQLite)

## Next Steps
- Add role-based dashboards for wardens and mess managers
- Integrate email/SMS alerts for repeated denials or suspicious activity
- Deploy behind HTTPS with reverse proxy and hardware kiosks for scanners
