# Hospital Management System (Flask)

Original HMS implementation per spec: Flask + Jinja2 + Bootstrap + SQLite (programmatically created). Admin/Doctor/Patient roles, availability, booking, treatments, and a small JSON API.

## Features
- Admin: dashboard stats, manage doctors/patients, view/search appointments, edit/blacklist.
- Doctor: upcoming appointments, status updates, 7‑day availability, diagnosis/prescription entry, patient history.
- Patient: register/login, profile edit, doctor search, book/reschedule/cancel, history + treatment details.
- API: list doctors with filters; appointments CRUD; double‑booking prevention.

## Architecture
- `server/app/__init__.py`: App factory, DB init, seeding, blueprints.
- `server/app/main.py`: CLI entry (`python -m server.app.main`).
- `server/app/models.py`: SQLAlchemy models (`user`, `department`, `doctor`, `patient`, `availability`, `appointment`, `treatment`).
- `server/app/views/`: Blueprints (`auth.py`, `admin.py`, `doctor.py`, `patient.py`, `api.py`).
- `server/templates/`: Jinja2 templates grouped by role + `base.html`, `home.html`, `login.html`, `register.html`.
- `server/static/`: `app.css` and assets.
- `instance/`: Runtime SQLite DB (`hms.db`) created automatically.

## Run Locally

### 1) Create and activate a virtualenv
```zsh
python3 -m venv .venv
source .venv/bin/activate
```

### 2) Install dependencies
```zsh
pip install -r server/requirements.txt
```

### 3) Start the app
```zsh
python -m server.app.main
```

### Default Accounts
- Admin: `admin@hms.local` / `admin123`
- Patients (samples): `pat.arjun@hms.local`, `pat.meera@hms.local`, etc. (password `patient123`)
- Doctors (seeded): password `doctor123` (admin can reset)

## API Endpoints
- `GET /api/doctors?specialization=&department=` — list doctors with filters.
- `GET /api/appointments` — list appointments (auth required).
- `POST /api/appointments` — create appointment (auth, JSON body: `patient_id`, `doctor_id`, `date`, `time`).
- `PUT /api/appointments/{id}` — update status.
- `DELETE /api/appointments/{id}` — delete.

## Notes
- DB path: `instance/hms.db` (auto‑created). Delete it to reset schema and re‑seed.
- Unique `(doctor_id, date, time)` prevents double booking.
- Frontend uses Bootstrap CDN; custom styles in `server/static/app.css`.

## Repo Hygiene
This repo excludes heavy/unnecessary files via `.gitignore`:
- `.venv/`, `instance/` (runtime DB), `__pycache__/`, `.DS_Store`, logs/caches.

## Zip for Submission (<10MB)
```zsh
zip -r hms-submission.zip . \
	-x ".venv/*" "instance/*" "**/__pycache__/*" \
		 ".git/*" "**/.DS_Store" "**/*.pyc" "Hospital Management.pdf"
```
