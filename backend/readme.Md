# Process Monitoring Agent + Django Backend

This document serves as a step-by-step guide (like a README) for setting up and running the Process Monitoring Agent with Django Backend and a frontend interface.

---

## Table of Contents

1. Project Overview
2. Requirements
3. Setup Backend (Django)
4. Setup Agent (Python/EXE)
5. Setup Frontend (HTML/JS)
6. Running the System
7. API Endpoints
8. Architecture Overview
9. Security Considerations
10. Bonus Features

---

## 1. Project Overview

This project monitors running processes on Windows machines and displays them in a web interface. It consists of three parts:

* **Agent (Python/EXE):** Collects process info (PID, PPID, CPU, Memory) and sends it to the backend.
* **Backend (Django + DRF + SQLite):** Stores snapshots of process data per host and exposes API endpoints.
* **Frontend (HTML/JS):** Displays interactive tree of processes with expand/collapse, search, and refresh functionality.

---

## 2. Requirements

* Windows machine for the agent
* Python 3.10+ for backend and agent
* Browser for frontend

**Python packages (backend):**

* Django
* Django REST Framework
* django-cors-headers
* python-dotenv

**Python packages (agent):**

* psutil
* requests
* pyinstaller (for EXE build)

---

## 3. Setup Backend (Django)

1. Navigate to backend folder:

```bash
cd backend
```

2. Create virtual environment and activate:

```bash
python -m venv .venv
# On Windows PowerShell:
. .venv\Scripts\Activate.ps1
```

3. Install requirements:

```bash
pip install -r requirements.txt
```

4. Copy environment variables and set keys:

```bash
copy .env.example .env
# Edit .env to set SECRET_KEY, API_KEY, and allowed hosts
```

5. Apply migrations:

```bash
python manage.py migrate
```

6. Run server:

```bash
python manage.py runserver 0.0.0.0:8001
```

> Backend API listens at `http://127.0.0.1:8001/`.

**Optional:** Disable trailing slashes for URLs:

```python
# in settings.py
APPEND_SLASH = False
```

And for routers:

```python
router = DefaultRouter(trailing_slash=False)
```

---

## 4. Setup Agent (Python/EXE)

1. Navigate to agent folder:

```bash
cd agent
```

2. Install required packages:

```bash
pip install psutil requests pyinstaller
```

3. Configure `config.json` based on `config.example.json` with backend URL and API\_KEY.
4. Build EXE:

```bash
pyinstaller --onefile --noconsole agent.py
```

5. Run the agent:

* Double-click `dist/agent.exe` to send a snapshot once.
* Or set `interval_seconds > 0` in `config.json` to continuously send data.

---

## 5. Setup Frontend (HTML/JS)

1. Navigate to frontend folder:

```bash
cd frontend
```

2. Start a local server:

```bash
python -m http.server 5500
```

3. Open browser at `http://127.0.0.1:5500`.

> Ensure backend `CORS_ALLOWED_ORIGINS` includes `http://127.0.0.1:5500`.

---

## 6. Running the System

1. Start backend server.
2. Start frontend server.
3. Run agent on Windows machine.
4. On frontend, select host and click Refresh to view the process tree.
5. Optional: enable auto-refresh.

---

## 7. API Endpoints

* **POST /api/v1/ingest** – agent sends process data (X-API-KEY required)
* **GET /api/v1/hosts** – list available hosts
* **GET /api/v1/latest?hostname=HOST** – latest snapshot per host
* **GET /api/v1/history?hostname=HOST\&limit=N** – recent snapshots

---

## 8. Architecture Overview

* **Agent:** uses `psutil` for process data, sends JSON to backend.
* **Backend:** normalizes data into `Host`, `Snapshot`, and `Process`. Bulk-inserts for performance.
* **Frontend:** builds process hierarchy client-side; interactive UI.

---

## 9. Security Considerations

* Keep `API_KEY` secret.
* Use HTTPS for production.
* Limit `ALLOWED_HOSTS`.
* Consider rate-limiting `/ingest` endpoint.

---

## 10. Bonus Features

* Auto-refresh toggle
* History endpoint → can visualize CPU/memory trends
* Search/filter by name or PID
* WebSockets for real-time updates (future enhancement)
