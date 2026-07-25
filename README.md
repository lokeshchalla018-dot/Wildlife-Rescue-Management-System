# 🦋 National Wildlife Rescue Portal
### Wildlife Rescue Request Management System

A full-stack Flask web application that lets citizens report injured, trapped,
orphaned, or endangered wild animals, and gives wildlife rescue officers a
professional dashboard to triage, assign, and resolve every case.

Built as an internship/portfolio-grade demonstration of full-stack
development skills: Flask, SQLAlchemy ORM, Flask-WTF, Flask-Login,
Bootstrap 5, and Chart.js.

---

## 📋 Table of Contents

1. [Features](#-features)
2. [Technology Stack](#-technology-stack)
3. [Project Structure](#-project-structure)
4. [Installation Guide](#-installation-guide)
5. [Database Schema](#-database-schema)
6. [Default Admin Credentials](#-default-admin-credentials)
7. [Status & Priority Workflow](#-status--priority-workflow)
8. [Screenshots](#-screenshots)
9. [Future Scope](#-future-scope)
10. [License](#-license)
11. [Author](#-author)

---

## ✨ Features

### Public Module
- **Home Page** — hero section, live statistics, "how it works" overview, recent reports
- **About Page** — mission, workflow, and project context
- **Report Rescue Page** — full validated form to report a wildlife emergency (with photo upload)
- **View Rescue Requests** — paginated card grid of all reports
- **Search & Filter** — search by animal, species, reporter, or location; filter by district, status, priority

### Admin Module
- **Secure Admin Login** — Flask-Login session-based authentication with hashed passwords
- **Analytics Dashboard** — total / pending / completed / critical / today's report counts
- **Live Charts** — Pie chart (by status), Bar chart (by priority), Line chart (7-day trend), powered by Chart.js and a JSON stats API
- **Manage Requests** — searchable, filterable, paginated admin table
- **Update Status** — Pending → Assigned → Rescue Team Dispatched → Animal Rescued → Closed
- **Update Priority** — Low / Medium / High / Critical
- **Delete Requests** — with a confirmation modal to prevent accidental deletion

### Cross-Cutting
- Server-side validation on every form (Flask-WTF + WTForms)
- CSRF protection on all state-changing forms
- Custom 404 and 500 error pages
- Toast notifications and a page-loading spinner
- Fully responsive Bootstrap 5 layout (desktop, tablet, mobile)

---

## 🛠 Technology Stack

| Layer          | Technology                                   |
|----------------|-----------------------------------------------|
| Backend        | Python 3, Flask                               |
| ORM            | Flask-SQLAlchemy                              |
| Forms          | Flask-WTF, WTForms                            |
| Auth           | Flask-Login                                   |
| Database       | SQLite                                        |
| Frontend       | HTML5, CSS3, Bootstrap 5, JavaScript, Jinja2  |
| Charts         | Chart.js                                      |
| Icons          | Font Awesome, Bootstrap Icons                 |

---

## 📁 Project Structure

```
wildlife_rescue_system/
├── app.py                     # Flask application factory & entry point
├── config.py                  # Environment-based configuration classes
├── extensions.py              # Shared extension instances (db, login_manager)
├── seed_data.py                # Demo admin + sample rescue request seeder
├── requirements.txt           # Python dependencies
├── .env.example                # Environment variable template
├── .gitignore
├── README.md
│
├── models/
│   ├── __init__.py             # Re-exports model classes
│   └── models.py               # RescueRequest & Admin SQLAlchemy models
│
├── forms/
│   ├── __init__.py
│   └── forms.py                # WTForms form classes with validators
│
├── routes/
│   ├── __init__.py
│   ├── public.py                # Public Blueprint (home, about, report, view/search)
│   └── admin.py                 # Admin Blueprint (login, dashboard, CRUD, stats API)
│
├── templates/
│   ├── base.html                # Shared layout: navbar, footer, toasts
│   ├── public/                  # Home, about, report, view/search, detail pages
│   ├── admin/                   # Login, dashboard, manage, edit pages
│   └── errors/                  # Custom 404 / 500 pages
│
├── static/
│   ├── css/style.css            # Forest-green professional theme
│   ├── js/main.js               # Toasts, page loader, validation styling
│   └── uploads/                 # Citizen-uploaded rescue photos
│
└── instance/                    # SQLite database file lives here (auto-created)
```

---

## 🚀 Installation Guide

### Prerequisites
- Python 3.10+ installed
- `pip` package manager

### Step 1 — Clone / extract the project
```bash
cd wildlife_rescue_system
```

### Step 2 — Create and activate a virtual environment
```bash
python3 -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### Step 3 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 4 — Configure environment variables
```bash
cp .env.example .env
# then edit .env and set a real SECRET_KEY for production use
```

### Step 5 — Initialize and seed the database
```bash
flask --app app init-db
flask --app app seed-db
```
This creates `instance/wildlife_rescue.db`, a demo admin account, and 9 sample
rescue requests covering every status and priority.

### Step 6 — Run the application
```bash
python app.py
```
Then open **http://localhost:5000** in your browser.

---

## 🗄 Database Schema

### `rescue_requests`

| Column          | Type      | Notes                                      |
|------------------|-----------|---------------------------------------------|
| id               | Integer   | Primary key                                 |
| animal_name      | String    | Required                                    |
| species          | String    | Required                                    |
| condition        | String    | Injured / Trapped / Orphaned / etc.         |
| location         | String    | Required                                    |
| district         | String    | Required                                    |
| latitude         | Float     | Optional                                    |
| longitude        | Float     | Optional                                    |
| reporter_name    | String    | Required                                    |
| phone_number     | String    | Required, digits only                       |
| priority         | String    | Low / Medium / High / Critical              |
| description      | Text      | Required, min. 20 characters                 |
| photo_url        | String    | Optional (uploaded file or pasted URL)      |
| status           | String    | Pending / Assigned / ... / Closed           |
| created_date     | DateTime  | Auto-set on creation                         |
| updated_date     | DateTime  | Auto-updated on any change                   |

### `admins`

| Column          | Type      | Notes                          |
|------------------|-----------|----------------------------------|
| id               | Integer   | Primary key                     |
| username         | String    | Unique                          |
| full_name        | String    | Display name                    |
| password_hash    | String    | Hashed with Werkzeug security   |
| created_date     | DateTime  | Auto-set on creation             |

---

## 🔑 Default Admin Credentials

After running `flask --app app seed-db`:

```
Username: admin
Password: Admin@123
```

⚠️ These are **demo credentials only**. Change `ADMIN_USERNAME` and
`ADMIN_PASSWORD` in your `.env` file before seeding a real deployment, and
never commit real credentials to version control.

---

## 🔄 Status & Priority Workflow

**Status** (in order): `Pending` → `Assigned` → `Rescue Team Dispatched` → `Animal Rescued` → `Closed`

**Priority levels**: `Low` · `Medium` · `High` · `Critical`

Each is displayed with a distinct color-coded Bootstrap badge throughout the
public and admin interfaces for quick visual triage.

---

## 📸 Screenshots

_Add screenshots of the Home page, Report form, View Requests grid, Admin
Dashboard, and Manage Requests table here once you have a running instance._

```
docs/screenshots/home.png
docs/screenshots/report-form.png
docs/screenshots/dashboard.png
docs/screenshots/manage-requests.png
```

---

## 🔮 Future Scope

- AI-based animal detection from uploaded photos (YOLOv8 / OpenCV)
- Google Maps integration for precise incident location and live GPS tracking
- Email and SMS alerts to citizens and rescue teams on status changes
- REST API for third-party and mobile app integration
- Migration to PostgreSQL for production-scale deployments
- Docker containerization for one-command deployment
- Machine learning analytics for seasonal/regional rescue trend prediction
- Wildlife population tracking dashboard across districts

---

## 📄 License

This project is released under the **MIT License**. You are free to use,
modify, and distribute it for educational and portfolio purposes.

---

## 👤 Author

Built as a full-stack development portfolio project demonstrating Flask,
SQLAlchemy, Flask-WTF, Flask-Login, Bootstrap 5, and Chart.js in a realistic,
production-style application.
