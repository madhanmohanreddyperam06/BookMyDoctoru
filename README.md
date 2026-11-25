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

### Admin Role

- **Dashboard Overview**: Total appointments, revenue statistics, doctor/patient counts
- **Doctor Management**: Add/update/deactivate doctors with specialities and consultation modes
- **Shift Management**: Create and manage doctor shifts (Morning/Evening/Night)
- **Slot & Token Management**: Generate time-based slots with token numbers
- **Speciality Management**: Add and manage medical specializations
- **System Monitoring**: Track appointment lifecycle and generate reports

### Doctor Role

- **Schedule Access**: View assigned duty schedules (read-only)
- **Appointment Handling**: Update appointment status (confirmed/completed/cancelled/no-show)
- **Prescription Management**: Add diagnosis, medicines, and follow-up instructions
- **Online Consultation**: Join video consultations with patients
- **Offline Consultation**: Display clinic address automatically

### Patient Role

- **Dashboard**: Toggle between Online/Offline mode, view appointments, health summary
- **Doctor Filtering**: Filter by speciality, availability, and consultation mode
- **Appointment Booking**: Select available shifts and slots, receive token numbers
- **Medical History**: View past prescriptions and consultation notes
- **Prescription Details**: Access detailed prescription records with medicines
- **Online/Offline Appointments**: Join video consultations or view clinic information
- **Enhanced Registration**: Country code support with phone number validation (10 digits)

## Tech Stack

### Backend

- **Python 3.8+** - Programming language
- **Flask 2.3.3** - Web framework
- **Flask-SQLAlchemy 3.0.5** - ORM for database management
- **SQLAlchemy 1.4.23** - SQL toolkit and ORM
- **Flask-Login 0.6.3** - User session & authentication management
- **Flask-Migrate 4.0.5** - Database schema migrations (Alembic)
- **Flask-WTF 1.1.1** - Form handling & CSRF protection
- **Flask-Bcrypt 1.0.1** - Password hashing
- **Flask-SocketIO 5.3.6** - Real-time WebSocket support
- **psycopg2-binary 2.9.9** - PostgreSQL database driver
- **python-dotenv 1.0.0** - Environment variable management
- **email-validator 2.0.0** - Email validation
- **Werkzeug 2.3.7** - WSGI utility library
- **cryptography 41.0.0+** - Cryptographic operations

### Database

- **PostgreSQL 14+** - Relational database (Development, Testing & Production)
  - `doctor_appointment_dev` — Development database
  - `doctor_appointment_test` — Testing database
  - `doctor_appointment_prod` — Production database

### API

The application provides a RESTful API for integration with any frontend:

- **Flask-CORS** - Cross-origin resource sharing
- **JSON Responses** - RESTful API endpoints
- **Cookie-based Authentication** - Session management
- **Video Consultation API** - Real-time consultation endpoints

### Video Consultation

- **Room-based consultation system** with time-gated access control
- **Flask-SocketIO** for real-time communication support

## Installation

### Prerequisites

- Python 3.8+
- PostgreSQL 14+
- pip and virtualenv

### Quick Start

1. **Clone and setup**

   ```bash
   git clone https://github.com/madhanmohanreddyperam06/BookMyDoctoru.git
   cd Doctor-Appointment-System
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # macOS/Linux
   source venv/bin/activate
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**

   Copy `.env.example` to `.env` and update with your configuration:

   ```bash
   cp .env.example .env
   ```

   Update the `.env` file with your PostgreSQL credentials and secret key:

   ```env
   POSTGRES_HOST=localhost
   POSTGRES_PORT=5432
   POSTGRES_USER=postgres
   POSTGRES_PASSWORD=your-postgres-password
   POSTGRES_DB=doctor_appointment
   SECRET_KEY=your-secret-key-here-generate-a-random-string
   DATABASE_URL=postgresql://postgres:your-postgres-password@localhost:5432/doctor_appointment
   FLASK_ENV=development
   ```

   **Important:** Generate a secure SECRET_KEY for production. You can generate one using:

   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

4. **Initialize the database**

   ```bash
   # Create PostgreSQL database
   python scripts/create_postgres_db.py

   # Seed with sample data
   python scripts/init_postgres_data.py
   ```

5. **Start the application**

   ```bash
   python run.py
   ```

6. **Access the application**

   - Open browser: `http://localhost:5000`
   - Admin: `admin@hospital.com` / `admin123`
   - Patient: `patient1@email.com` / `patient123`

## Deployment

### Production Deployment

1. **Set environment variables**

   Create a `.env` file with production values:

   ```env
   SECRET_KEY=your-production-secret-key
   DATABASE_URL=postgresql://user:password@production-host:5432/doctor_appointment
   FLASK_ENV=production
   ```

2. **Use production configuration**

   Set the `FLASK_ENV` environment variable to `production`:

   ```bash
   export FLASK_ENV=production  # Linux/macOS
   set FLASK_ENV=production     # Windows
   ```

3. **Database setup**

   Ensure PostgreSQL is configured and the database exists on the production server.

4. **Run with production server**

   For production, use a WSGI server like Gunicorn:

   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 run:app
   ```

### Security Notes

- Never commit `.env` file to version control
- Use strong, randomly generated SECRET_KEY
- Use HTTPS in production
- Configure firewall rules to restrict database access
- Keep dependencies updated regularly

### Database Setup

#### PostgreSQL (Default)

- Driver: **psycopg2-binary** via `postgresql://` connection string
- Configuration: `config.py` and `.env`
- Separate databases for Development, Testing, and Production environments

#### Database Management

```bash
# Create PostgreSQL database
python scripts/create_postgres_db.py

# Initialize with sample data
python scripts/init_postgres_data.py
```

#### Database Migrations

```bash
# Initialize migration
flask db init

# Create migration
flask db migrate -m "Initial migration"

# Apply migration
flask db upgrade
```

### Project Structure

```text
Doctor-Appointment-System/
├── 📄 .env                        # Environment variables (PostgreSQL config)
├── 📄 .env.example                # Environment variables template
├── 📄 .gitignore                  # Git ignore rules
├── 📄 LICENSE                     # MIT License
├── 📄 README.md                   # Project documentation
├── 📄 requirements.txt            # Python dependencies
├── 📄 run.py                      # Main application entry point
├──  app/                        # Main application package
│   ├── 📄 __init__.py             # App factory & extension init
│   ├── � seed.py                 # Database seeding script
│   ├── �📁 models/                 # SQLAlchemy database models
│   │   ├── 📄 user.py             # User authentication model
│   │   ├── 📄 admin.py            # Admin model
│   │   ├── 📄 doctor.py           # Doctor model
│   │   ├── 📄 patient.py          # Patient model
│   │   ├── 📄 speciality.py       # Medical speciality model
│   │   ├── 📄 shift.py            # Doctor shift model
│   │   ├── 📄 slot.py             # Appointment slot model
│   │   ├── 📄 appointment.py      # Appointment model
│   │   ├── 📄 prescription.py     # Prescription model
│   │   ├── 📄 medicine.py         # Medicine model
│   │   └── 📄 __init__.py         # Models package init
│   ├── 📁 routes/                 # Flask blueprints & route handlers
│   │   ├── 📄 api.py              # API endpoints
│   │   ├── 📄 auth.py             # Authentication routes
│   │   ├── 📄 admin.py            # Admin dashboard routes
│   │   ├── 📄 doctor.py           # Doctor dashboard routes
│   │   ├── 📄 patient.py          # Patient dashboard routes
│   │   ├── 📄 main.py             # Main routes & health check
│   │   ├── 📄 video.py            # Video consultation routes
│   │   └── 📄 __init__.py         # Routes package init
│   └── 📁 static/                 # Static assets (optional)
├── � config/                     # Configuration files
│   └── 📄 config.py               # App configuration (Dev/Test/Prod)
├── � scripts/                    # Database scripts
│   ├── 📄 create_postgres_db.py   # PostgreSQL database creator
│   ├── 📄 create_tables.py        # Table creation script
│   └── 📄 init_postgres_data.py   # Database seeder with sample data
├── � docs/                       # Documentation
├── � instance/                   # Instance data (SQLite in dev)
└── 📁 venv/                       # Virtual environment (not tracked)
```

## Database Schema

The system uses the following main entities:

- **Users** — Base user authentication with role-based access (admin/doctor/patient)
- **Admins** — Hospital administrators
- **Doctors** — Medical practitioners with specialities and consultation modes
- **Patients** — Individuals seeking medical consultations
- **Specialities** — Medical specializations (e.g., Cardiology, Dermatology)
- **Shifts** — Doctor duty schedules (Morning/Evening/Night)
- **Slots** — Time-based appointment slots with token numbers
- **Appointments** — Patient-doctor consultations with status tracking
- **Prescriptions** — Medical prescriptions with diagnosis and follow-up details
- **Medicines** — Medications linked to prescriptions

## Default Login Credentials

### Admin

- Email: `admin@hospital.com`
- Password: `admin123`

### Doctors

- Dr. John Smith: `dr.smith@hospital.com` / `smith123`
- Dr. Sarah Johnson: `dr.johnson@hospital.com` / `johnson123`
- Dr. Michael Wilson: `dr.wilson@hospital.com` / `wilson123`
- Dr. Emily Brown: `dr.brown@hospital.com` / `brown123`
- Dr. Robert Davis: `dr.davis@hospital.com` / `davis123`

### Patients

- Alice Johnson: `patient1@email.com` / `patient123`
- Bob Smith: `patient2@email.com` / `patient123`
- Carol Williams: `patient3@email.com` / `patient123`

## Key Features

- **Role-based Access Control**: Separate Admin, Doctor, and Patient workflows
- **Online/Offline Consultation Modes**: Distinct consultation pathways
- **Token-based Booking**: Unique appointment tokens per slot
- **Shift Management**: Morning/Evening/Night shift scheduling
- **Prescription System**: Complete medical prescriptions with medicines
- **Video Consultation**: Time-gated room-based video consultation system
- **RESTful API**: Complete API for frontend integration
- **Cookie-based Authentication**: Secure session management
- **PostgreSQL Database**: Production-ready relational database with sample data

## Technical Features

- **Flask Application Factory**: Modular app creation pattern
- **Blueprint Architecture**: Route separation by role (api, auth, admin, doctor, patient, video, main)
- **SQLAlchemy ORM**: Type-safe database models and relationships
- **Flask-Login**: Session-based authentication with user loader
- **Flask-Bcrypt**: Secure password hashing
- **Flask-Migrate**: Alembic-based database schema migrations
- **Flask-WTF**: CSRF protection and form validation
- **Flask-SocketIO**: WebSocket support for real-time features
- **Flask-CORS**: Cross-origin resource sharing for API access
- **Environment Configuration**: Separate Dev/Test/Prod configs via `config/config.py`

## Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
# Flask Configuration
FLASK_APP=run.py
FLASK_ENV=development
FLASK_CONFIG=development

# Database Configuration - PostgreSQL
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password
POSTGRES_DB=doctor_appointment

DATABASE_URL=postgresql://postgres:your_password@localhost:5432/doctor_appointment
DEV_DATABASE_URL=postgresql://postgres:your_password@localhost:5432/doctor_appointment_dev
TEST_DATABASE_URL=postgresql://postgres:your_password@localhost:5432/doctor_appointment_test

# Security
SECRET_KEY=your-secret-key-here

# Email Configuration (Optional)
MAIL_SERVER=
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=
MAIL_PASSWORD=
```

### Application Configuration

Database and application settings are managed in `config/config.py` with separate classes:

| Config Class        | Purpose                | Database                        |
| ------------------- | ---------------------- | ------------------------------- |
| `DevelopmentConfig` | Local development      | `doctor_appointment_dev`        |
| `TestingConfig`     | Automated testing      | `doctor_appointment_test`       |
| `ProductionConfig`  | Production deployment  | `doctor_appointment_prod`       |

## Testing

```bash
# Test PostgreSQL connection
python scripts/create_postgres_db.py

# Run tests
python -m pytest

# Run with coverage
python -m pytest --cov=app
```

## Development

### Adding New Features

1. Create models in `app/models/`
2. Add routes in `app/routes/`
3. Create templates in `app/templates/`
4. Update static files in `app/static/`
5. Register new blueprints in `app/__init__.py`

### Database Changes

```bash
# Create a new migration after model changes
flask db migrate -m "Description of changes"

# Apply the migration
flask db upgrade

# Or reinitialize with fresh data
python scripts/create_postgres_db.py
python scripts/init_postgres_data.py
```

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Support

For support and questions, please open an issue in the repository or contact:

### Madhan Mohan Reddy Peram

- Email: [madhanmohanreddyperam06@gmail.com](mailto:madhanmohanreddyperam06@gmail.com)
- Mobile: +91 9110395993
- LinkedIn: [Madhan Mohan Reddy Peram](https://www.linkedin.com/in/madhan-mohan-reddy-peram-63181b253)
- Twitter: [@MadhanM16616334](https://x.com/MadhanM16616334)
