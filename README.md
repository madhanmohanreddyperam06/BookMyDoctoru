# BookMyDoctor

## Doctor Appointment Booking Platform

![React](https://img.shields.io/badge/React-19-61DAFB?style=flat-square&logo=react)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python)
![Flask](https://img.shields.io/badge/Flask-3.0+-000000?style=flat-square&logo=flask)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14+-4169E1?style=flat-square&logo=postgresql)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0+-D71F00?style=flat-square&logo=sqlalchemy)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

A comprehensive hospital appointment management system supporting Admin, Doctor, and Patient workflows with strict Online/Offline mode separation. BookMyDoctor connects patients with qualified medical professionals for seamless healthcare experiences.

## Features

[Architecture](#architecture) · [Workflows & Charts](#workflows--charts) · [Tech Stack](#tech-stack) · [Database](#database-schema) · [API](#api-reference) · [Setup](#installation) · [Deployment](#deployment)

### Role Capabilities

| Area | Admin | Doctor | Patient |
| :--- | :--- | :--- | :--- |
| **Dashboard** | Appointment stats & revenue | Today's & weekly schedule | Upcoming visits & summary |
| **Doctors & Specialities** | Create, activate, deactivate | Update own profile & fee | Search & filter directory |
| **Shifts & Slots** | Schedule shifts, generate tokens | View weekly schedule | View 7-day slot availability |
| **Appointments** | Monitor recent bookings | Update visit status | Book tokens & cancel (`> 2h`) |
| **Video Consultations** | View room metadata | Start, link & end sessions | Join online video rooms |
| **Prescriptions** | — | Issue diagnosis & medicines | View history & receipts |

### Consultation Modes

| Mode | Delivery | Video Room Access | Completion Rule |
| :--- | :--- | :--- | :--- |
| `online` | Telemedicine video call | Window: `-30 min` to `+2 hr` of start | Doctor ends session → `completed` & `paid` |
| `offline` | In-clinic visit | Blocked (`400` on video actions) | Doctor updates appointment status |

<details>
<summary>View Role-by-Role Workflows</summary>

- **Admin**: Tracks daily/weekly/monthly appointments and paid revenue; onboards doctors with specialities and consultation modes; manages medical specialities; schedules `morning`, `evening`, and `night` shifts with auto-generated 15-minute token slots (`Token #01`+).
- **Doctor**: Reviews read-only weekly shift schedules and booked tokens; updates appointment states (`confirmed`, `completed`, `cancelled`, `no_show`); writes prescriptions (diagnosis, symptoms, notes, follow-up date); manages online consultation rooms and custom video links.
- **Patient**: Registers with country-code phone formatting (`+91` default), DOB, gender, and blood group; filters doctors by mode, speciality, or search keyword; books token slots; cancels appointments (`> 2 hours` before start); reviews prescriptions and medical history.

</details>

---

## Architecture

BookMyDoctor pairs a **React + Vite** client (`localhost:5173`) with a **Flask** REST + SocketIO backend (`localhost:5000`) backed by **PostgreSQL** and automatic **SQLite** fallback.

```mermaid
flowchart LR
    FE["React 19 + Vite (:5173)\nAxios · React Router"] -->|/api proxy| API["Flask App Factory (:5000)\nCORS · LoginManager · Limiter · SocketIO"]
    API --> BP["Blueprints\n/api · /admin · /video · /"]
    BP --> DB[("PostgreSQL 14+\n(SQLite fallback)")]
```

### Application Modules

| Layer | Module | Path | Responsibility |
| :--- | :--- | :--- | :--- |
| **Frontend** | SPA Router & Auth | [`frontend/src/App.jsx`](frontend/src/App.jsx) | Role-guarded pages (`/`, `/login`, `/register`, `/*/dashboard`) |
| **Frontend** | API Client | [`frontend/src/lib/api.js`](frontend/src/lib/api.js) | Credentialed Axios wrapper with `401` redirect handling |
| **Backend** | App Factory | [`app/__init__.py`](app/__init__.py) | Extensions, CORS, auto-seeding, blueprint registration |
| **Backend** | Unified API | [`app/routes/api.py`](app/routes/api.py) | `37` REST endpoints across Auth, Public, Patient, Doctor, Admin, Video |
| **Backend** | Role & Video Blueprints | [`app/routes/admin.py`](app/routes/admin.py), [`app/routes/video.py`](app/routes/video.py) | Admin toggles and time-gated consultation room endpoints |
| **Backend** | System Health | [`app/routes/main.py`](app/routes/main.py) | Service index (`/`) and database health check (`/health`) |

---

## Workflows & Charts

### Slot & Appointment Lifecycle

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Available: Shift Created (15-min Slots)
    Available --> Locked: lock_slot() [10-min TTL]
    Locked --> Available: Expired / unlock_slot()
    Locked --> Confirmed: book_slot()
    Available --> Confirmed: book_slot()
    Confirmed --> Completed: Completed / Prescription Saved
    Confirmed --> Cancelled: Cancelled (> 2h) - Slot Released
    Confirmed --> NoShow: Marked no_show
```

### Status & Enum Classifications

| Category | Field | Allowed Values | Rules |
| :--- | :--- | :--- | :--- |
| **User Roles** | `User.role` | `admin`, `doctor`, `patient` | 1:1 profile link (`Admin`, `Doctor`, `Patient`) |
| **Shift Types** | `Shift.shift_type` | `morning`, `evening`, `night` | Unique on `(doctor_id, date, start_time, consultation_mode)` |
| **Slot Locks** | `Slot.is_locked` | `true`, `false` | `10`-minute transactional hold (`locked_until`) |
| **Appointments** | `Appointment.status` | `confirmed`, `completed`, `cancelled`, `no_show` | Cancellation allowed `> 7,200s` (`2h`) before start |
| **Payments** | `Appointment.payment_status` | `pending`, `paid`, `refunded` | Paid bookings become `refunded` on cancellation |
| **Medicines** | `Medicine.dosage_form` | `tablet`, `capsule`, `syrup`, `injection`, `ointment`, `drops`, `inhaler`, `other` | Searchable by name, generic, or brand |

### Platform Distribution

```mermaid
pie showData
    title API Endpoints by Domain (/api/* - 37 Total)
    "Patient" : 10
    "Admin" : 10
    "Doctor" : 6
    "Auth" : 5
    "Public" : 3
    "Video" : 3
```

```mermaid
xychart-beta
    title "Seeded Doctor Consultation Fees (INR)"
    x-axis ["Gen Med", "Cardiology", "Pediatrics", "Orthopedics", "Dermatology"]
    y-axis "Fee (INR)" 0 --> 900
    bar [500, 800, 600, 700, 650]
```

---

## Tech Stack

### Backend ([`requirements.txt`](requirements.txt))

| Category | Packages | Purpose |
| :--- | :--- | :--- |
| **Web & Real-Time** | `Flask 2.3.3`, `Werkzeug 2.3.7`, `Flask-SocketIO 5.3.6`, `gunicorn 21.2.0` | App server, WebSockets, production WSGI |
| **Database & ORM** | `Flask-SQLAlchemy 3.0.5`, `SQLAlchemy 1.4.46`, `Flask-Migrate 4.0.5`, `psycopg2-binary 2.9.11` | Models, Alembic migrations, PostgreSQL driver |
| **Auth & Security** | `Flask-Login 0.6.3`, `Flask-Bcrypt 1.0.1`, `Flask-WTF 1.1.1`, `Flask-Limiter 3.5.0`, `Flask-CORS 4.0.0`, `cryptography >=41.0.0` | Sessions, password hashing, CSRF, rate limits, CORS |
| **Utilities** | `python-dotenv 1.0.0`, `email-validator 2.1.0` | Environment loading and email validation |

### Frontend ([`frontend/package.json`](frontend/package.json))

| Category | Packages | Purpose |
| :--- | :--- | :--- |
| **Core & Routing** | `react ^19.2.8`, `react-dom ^19.2.8`, `react-router-dom ^7.18.4` | UI rendering and role-protected routes |
| **API & Motion** | `axios ^1.20.0`, `framer-motion ^14.2.0`, `lucide-react ^1.57.0` | Credentialed HTTP requests, animations, icons |
| **Styling & Tooling** | `tailwindcss ^4.3.3`, `vite ^8.3.0`, `oxlint ^1.81.0` | Utility CSS, HMR dev proxy, linting |

---

## Database Schema

```mermaid
erDiagram
    USERS ||--o| ADMINS : has
    USERS ||--o| DOCTORS : has
    USERS ||--o| PATIENTS : has
    SPECIALITIES ||--o{ DOCTORS : groups
    DOCTORS ||--o{ SHIFTS : works
    SHIFTS ||--o{ SLOTS : contains
    SLOTS ||--o| APPOINTMENTS : books
    DOCTORS ||--o{ APPOINTMENTS : attends
    PATIENTS ||--o{ APPOINTMENTS : schedules
    APPOINTMENTS ||--o| PRESCRIPTIONS : generates
    PRESCRIPTIONS ||--o{ PRESCRIPTION_ITEMS : includes
    MEDICINES ||--o{ PRESCRIPTION_ITEMS : prescribes
```

### Table Groups

| Domain | Tables | Key Indexes & Constraints |
| :--- | :--- | :--- |
| **Identity** | `users`, `admins`, `doctors`, `patients` | Unique `users.email`; 1:1 `user_id` FK per profile |
| **Scheduling** | `shifts`, `slots` | `unique_shift_time`, `unique_shift_token`, `idx_slot_availability` |
| **Clinical** | `appointments`, `prescriptions`, `prescription_items` | 1:1 `slot_id` and `appointment_id` FKs; date & status indexes |
| **Catalogs** | `specialities`, `medicines` | Unique `specialities.name`; indexed `medicines.name` |

<details>
<summary>View All 11 Model Definitions</summary>

| Table | Model | Key Columns |
| :--- | :--- | :--- |
| `users` | [`app/models/user.py`](app/models/user.py) | `id`, `email`, `password_hash`, `role`, `is_active` |
| `admins` | [`app/models/admin.py`](app/models/admin.py) | `id`, `user_id`, `first_name`, `last_name`, `phone` |
| `doctors` | [`app/models/doctor.py`](app/models/doctor.py) | `id`, `user_id`, `speciality_id`, `consultation_mode`, `consultation_fee`, `experience_years`, `qualifications`, `is_active` |
| `patients` | [`app/models/patient.py`](app/models/patient.py) | `id`, `user_id`, `first_name`, `last_name`, `phone`, `date_of_birth`, `gender`, `blood_group`, `allergies`, `medical_history` |
| `specialities` | [`app/models/speciality.py`](app/models/speciality.py) | `id`, `name`, `description`, `is_active` |
| `shifts` | [`app/models/shift.py`](app/models/shift.py) | `id`, `doctor_id`, `date`, `start_time`, `end_time`, `shift_type`, `consultation_mode`, `max_patients`, `is_active` |
| `slots` | [`app/models/slot.py`](app/models/slot.py) | `id`, `shift_id`, `token_number`, `start_time`, `end_time`, `duration_minutes`, `is_booked`, `is_locked`, `locked_until` |
| `appointments` | [`app/models/appointment.py`](app/models/appointment.py) | `id`, `slot_id`, `doctor_id`, `patient_id`, `date`, `start_time`, `end_time`, `consultation_mode`, `status`, `consultation_fee`, `payment_status`, `video_link` |
| `prescriptions` | [`app/models/prescription.py`](app/models/prescription.py) | `id`, `appointment_id`, `doctor_id`, `patient_id`, `diagnosis`, `symptoms`, `notes`, `follow_up_instructions`, `follow_up_date` |
| `prescription_items` | [`app/models/prescription.py`](app/models/prescription.py) | `id`, `prescription_id`, `medicine_id`, `dosage`, `frequency`, `duration`, `instructions` |
| `medicines` | [`app/models/medicine.py`](app/models/medicine.py) | `id`, `name`, `generic_name`, `brand_name`, `dosage_form`, `strength`, `is_active` |

</details>

---

## API Reference

All endpoints return JSON and use cookie-based `Flask-Login` sessions (`401` unauthenticated, `403` role mismatch).

<details>
<summary>Auth &amp; Public Endpoints (8)</summary>

| Method | Endpoint | Access | Purpose |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/auth/me` | Public | Current session user status |
| `POST` | `/api/auth/login` | Public | Email/password login (`remember` optional) |
| `POST` | `/api/auth/register` | Public | Patient signup with `country_code` formatting |
| `POST` / `GET` | `/api/auth/logout` | Authenticated | Clear active session |
| `GET` / `PUT` | `/api/auth/profile` | Authenticated | Read or update role profile |
| `GET` | `/api/public/stats` | Public | Landing page platform metrics |
| `GET` | `/api/public/specialities` | Public | Active specialities with doctor counts |
| `GET` | `/api/public/featured-doctors` | Public | Up to 6 active featured doctors |

</details>

<details>
<summary>Patient Endpoints (10)</summary>

| Method | Endpoint | Access | Purpose |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/patient/dashboard` | `patient` | Upcoming/past appointments and prescription count |
| `GET` | `/api/patient/doctors` | Public | Filter doctors (`mode`, `speciality_id`, `search`) |
| `GET` | `/api/patient/doctors/<id>` | Public | Doctor details and 7-day shift list |
| `GET` | `/api/patient/shifts/<id>/slots` | Public | Ordered token slots with live availability |
| `POST` | `/api/patient/book` | `patient` | Book token (`doctor_id`, `shift_id`, `slot_id`) |
| `GET` | `/api/patient/appointments` | `patient` | List appointments (`status` filter supported) |
| `GET` | `/api/patient/appointments/<id>` | `patient` | Appointment detail with linked prescription |
| `POST` | `/api/patient/appointments/<id>/cancel` | `patient` | Cancel booking (`> 2h` cutoff) and release slot |
| `GET` | `/api/patient/medical-history` | `patient` | Chronological prescription list |
| `GET` | `/api/patient/prescriptions/<id>` | `patient` / `doctor` | Full prescription receipt |

</details>

<details>
<summary>Doctor Endpoints (6)</summary>

| Method | Endpoint | Access | Purpose |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/doctor/dashboard` | `doctor` | Today's schedule, upcoming visits, weekly shift count |
| `GET` | `/api/doctor/schedule` | `doctor` | 7-day shift & token slot grid (`start_date` param) |
| `GET` | `/api/doctor/appointments` | `doctor` | Doctor appointments (`status` filter supported) |
| `POST` | `/api/doctor/appointments/<id>/status` | `doctor` | Set `confirmed`, `completed`, `cancelled`, or `no_show` |
| `GET` / `POST` | `/api/doctor/appointments/<id>/prescription` | `doctor` | View or save prescription (auto-completes visit) |
| `POST` | `/api/doctor/appointments/<id>/video-link` | `doctor` | Attach custom video URL (`online` mode only) |

</details>

<details>
<summary>Admin Endpoints (15)</summary>

| Method | Endpoint | Access | Purpose |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/admin/dashboard` | `admin` | Today/week/month stats, paid revenue, recent visits |
| `GET` | `/api/admin/doctors` | `admin` | Full doctor directory with account emails |
| `POST` | `/api/admin/doctors/add` | `admin` | Create doctor user and clinical profile |
| `POST` | `/api/admin/doctors/<id>/toggle` | `admin` | Toggle doctor active flag |
| `GET` | `/api/admin/specialities` | `admin` | List specialities with active doctor counts |
| `POST` | `/api/admin/specialities/add` | `admin` | Create speciality |
| `POST` | `/api/admin/specialities/<id>/toggle` | `admin` | Toggle speciality active flag |
| `GET` | `/api/admin/shifts` | `admin` | List latest 50 shifts and slot booking counts |
| `POST` | `/api/admin/shifts/add` | `admin` | Create shift and auto-generate 15-min token slots |
| `POST` | `/api/admin/shifts/<id>/cancel` | `admin` | Deactivate shift |
| `POST` | `/admin/doctors/<id>/activate` · `/deactivate` | `admin` | Explicit doctor status endpoints |
| `POST` | `/admin/specialities/<id>/activate` · `/deactivate` | `admin` | Explicit speciality status endpoints |
| `POST` | `/admin/shifts/<id>/cancel` | `admin` | Explicit shift cancellation endpoint |

</details>

<details>
<summary>Video Consultation &amp; Health Endpoints (7)</summary>

| Method | Endpoint | Access | Purpose |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/video/consultation/<id>` | Doctor / Patient / Admin | Fetch room authorization and participant info |
| `POST` | `/api/video/consultation/<id>/start` | Authenticated | Generate `telemed_room_<id>_<ts>` room ID |
| `POST` | `/api/video/consultation/<id>/end` | Assigned `doctor` | End session and mark `completed` / `paid` |
| `POST` | `/video/consultation/<id>/start` | Assigned `doctor` / `patient` | Time-gated join (`-30m` to `+2h`, `online`, `confirmed`) |
| `POST` | `/video/consultation/<id>/end` | Assigned `doctor` | End consultation and settle status |
| `GET` | `/` | Public | API metadata and route prefixes |
| `GET` | `/health` | Public | Database connectivity probe (`200` / `503`) |

</details>

---

## Installation

### Prerequisites

| Tool | Version | Purpose |
| :--- | :--- | :--- |
| **Python** | `3.10+` | Flask backend & SocketIO server |
| **PostgreSQL** | `14+` | Primary DB (optional locally via SQLite fallback) |
| **Node.js & npm** | `18+` | React + Vite frontend |

### Quick Start

1. **Clone and set up virtual environment**

   ```bash
   git clone https://github.com/madhanmohanreddyperam06/BookMyDoctoru.git
   cd "Doctor Appointment System"
   python -m venv venv
   venv\Scripts\activate      # Windows
   source venv/bin/activate   # macOS/Linux
   ```

2. **Install dependencies and configure `.env`**

   ```bash
   pip install -r requirements.txt
   cd frontend && npm install && cd ..
   cp .env.example .env
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

3. **Run backend and frontend**

   ```bash
   # Terminal 1: Backend (http://localhost:5000)
   python run.py

   # Terminal 2: Frontend (http://localhost:5173)
   cd frontend && npm run dev
   ```

> **Note:** In [`config/config.py`](config/config.py), if `DATABASE_URL` is unset or PostgreSQL is unreachable within 1 second, the backend automatically uses SQLite (`instance/doctor_appointment.db`). On first boot, [`app/seed.py`](app/seed.py) seeds specialities, medicines, demo accounts, 7-day shifts (`09:00–12:00`, `15:00–18:00`), 15-minute token slots, and sample appointments.

<details>
<summary>Database Scripts &amp; Migrations</summary>

| Task | Command | Behavior |
| :--- | :--- | :--- |
| Create PostgreSQL DB | `python scripts/create_postgres_db.py` | Creates `POSTGRES_DB` if missing |
| Create Schema Tables | `python scripts/create_tables.py` | Runs `db.create_all()` |
| Reset & Seed PostgreSQL | `python scripts/init_postgres_data.py` | Drops all tables and seeds 30-min slot demo data |
| Alembic Migrations | `flask db init` · `flask db migrate -m "msg"` · `flask db upgrade` | Manage schema migrations |

</details>

<details>
<summary>Seeded Demo Credentials (app/seed.py)</summary>

| Role | Name | Email | Password | Details |
| :--- | :--- | :--- | :--- | :--- |
| **Admin** | System Administrator | `admin@hospital.com` | `admin123` | Hospital Administration |
| **Doctor** | Dr. John Smith | `dr.smith@hospital.com` | `doctor123` | General Medicine · `online` · ₹500 |
| **Doctor** | Dr. Sarah Johnson | `dr.johnson@hospital.com` | `doctor123` | Cardiology · `offline` · ₹800 |
| **Doctor** | Dr. Michael Wilson | `dr.wilson@hospital.com` | `doctor123` | Pediatrics · `online` · ₹600 |
| **Doctor** | Dr. Emily Brown | `dr.brown@hospital.com` | `doctor123` | Orthopedics · `offline` · ₹700 |
| **Doctor** | Dr. Robert Davis | `dr.davis@hospital.com` | `doctor123` | Dermatology · `online` · ₹650 |
| **Patient** | Alice Johnson | `patient1@email.com` | `patient123` | Blood Group `A+` |
| **Patient** | Bob Smith | `patient2@email.com` | `patient123` | Blood Group `B+` |
| **Patient** | Carol Williams | `patient3@email.com` | `patient123` | Blood Group `O+` |

</details>

---

## Deployment

### Configuration Profiles ([`config/config.py`](config/config.py))

| Profile (`FLASK_CONFIG`) | Mode | Session & CSRF | Database |
| :--- | :--- | :--- | :--- |
| `development` / `default` | `DEBUG = True` | Standard cookie (`2h` lifetime) | `DATABASE_URL` or SQLite |
| `testing` | `TESTING = True` | `WTF_CSRF_ENABLED = False` (`2h`) | `DATABASE_URL` or SQLite |
| `production` | `DEBUG = False` | `Secure`, `HttpOnly`, `SameSite=Lax`, CSRF (`1h`) | PostgreSQL (`DATABASE_URL`) |

<details>
<summary>Environment Variables Reference (.env)</summary>

| Variable | Default / Example | Purpose |
| :--- | :--- | :--- |
| `SECRET_KEY` | `<64-char random hex>` | Flask session & CSRF key |
| `FLASK_APP` / `FLASK_ENV` / `FLASK_CONFIG` | `run.py` / `development` / `development` | Flask entry & config profile |
| `FLASK_DEBUG` | `False` | Toggles Werkzeug debug mode in `run.py` |
| `POSTGRES_HOST` / `PORT` / `USER` / `PASSWORD` / `DB` | `localhost` / `5432` / `postgres` / `doctor_appointment` | Used by `scripts/create_postgres_db.py` |
| `DATABASE_URL` | `postgresql+psycopg2://user:pass@host:5432/db` | Primary SQLAlchemy database URI |
| `VITE_API_URL` | `http://localhost:5000/api` | Optional frontend Axios base URL override |
| `MAIL_SERVER` / `PORT` / `USE_TLS` / `USERNAME` / `PASSWORD` | `smtp.gmail.com` / `587` / `true` | Optional SMTP mail settings |

</details>

### Production Steps

```bash
cd frontend && npm run build && cd ..
export FLASK_ENV=production FLASK_CONFIG=production
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

- Never commit `.env` to Git; set a unique `SECRET_KEY` and serve behind HTTPS (`SESSION_COOKIE_SECURE = True`).
- Update allowed `CORS` origins in [`app/__init__.py`](app/__init__.py) for your production domain and restrict PostgreSQL port `5432`.

---

## Project Structure

<details>
<summary>View Repository Layout</summary>

```text
Doctor Appointment System/
├── .env.example                 # Environment template
├── .gitignore                   # Git exclusions (.env, venv/, *.db, logs/)
├── LICENSE                      # MIT License
├── README.md                    # Documentation
├── requirements.txt             # Python dependencies
├── run.py                       # Flask + SocketIO entrypoint
├── app/
│   ├── __init__.py              # App factory, CORS, Limiter, LoginManager, SocketIO
│   ├── seed.py                  # Auto-seeder for demo entities
│   ├── models/                  # user, admin, doctor, patient, speciality, shift, slot, appointment, prescription, medicine
│   └── routes/                  # api, admin, doctor, patient, video, main, auth
├── config/
│   └── config.py                # Development, Testing, Production configs
├── frontend/
│   ├── package.json             # React 19 + Vite + Tailwind CSS
│   ├── vite.config.js           # /api proxy to localhost:5000
│   └── src/
│       ├── App.jsx              # Role-protected routes
│       ├── context/AuthContext.jsx
│       ├── lib/api.js
│       ├── components/
│       └── pages/               # Landing, Login, Register, admin/, doctor/, patient/
├── instance/
│   └── doctor_appointment.db    # Local SQLite fallback database
└── scripts/
    ├── create_postgres_db.py
    ├── create_tables.py
    └── init_postgres_data.py
```

</details>

---

## Testing & Support

| Task | Command |
| :--- | :--- |
| Backend Tests | `python -m pytest` · `python -m pytest --cov=app` |
| Frontend Lint & Build | `cd frontend && npm run lint && npm run build` |

### Contributing & License

1. Fork the repository and create a branch (`git checkout -b feature/your-feature`).
2. Run tests/lint checks and submit a pull request.
3. Licensed under the [MIT License](LICENSE).

---

## Contact Information

### Madhan Mohan Reddy

- **Email**: <madhanmohanreddyperam06@gmail.com>
- **Mobile**: +91 9110395993

---
<div align="center">
© 2026 Campus Finder. All rights reserved.
</div>
