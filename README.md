# Railway Network & Dynamic Train Scheduling System

[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16%2B-blue?logo=postgresql)](https://www.postgresql.org/)
[![Node.js](https://img.shields.io/badge/Node.js-Express.js-green?logo=node.js)](https://nodejs.org/)
[![React](https://img.shields.io/badge/React-19%20(Vite)-61DAFB?logo=react)](https://react.dev/)
[![Schema 3NF](https://img.shields.io/badge/Schema-3NF%20Normalized-purple)](#database-design)

A full-stack DBMS project that manages railway trains, routes, stations, platforms, schedules, passengers, tickets, and train delays — featuring **dynamic schedule recalculation**, **ANSI SQL assertions**, **database triggers**, and a modern **enterprise dashboard UI**.

---

## Key Highlights

- **Dynamic Scheduling Engine:** When a train delay is recorded, a database trigger automatically marks the train as `Delayed`, logs the status change into an audit table, and recalculates downstream station arrival and departure times on the fly.
- **Strict 3NF Schema:** Fully normalized database schema resolving $M:N$ relationships through junction tables (`train_route` and `route_station`).
- **Integrity Constraints & Assertions:** Comprehensive database defenses including column checks, cross-column date constraints, ANSI SQL assertions, and PL/pgSQL triggers (including overbooking prevention).
- **Modern UI:** Responsive dashboard featuring dark-navy sidebar navigation, live operational metrics, color-coded status badges, and interactive trajectory visualizers.

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 19, Vite, React Router 7, Plus Jakarta Sans & JetBrains Mono typography, Modern CSS System |
| **Backend** | Node.js, Express.js REST API, `pg` (Connection Pooling) |
| **Database** | PostgreSQL 16+ (3NF Schema, Views, Triggers, Stored Procedures) |

---

## Project Structure

```
railway-scheduling-system/
├── database/                   # SQL Scripts (Run in numerical/logical order)
│   ├── schema.sql              # Relational 3NF tables & CHECK constraints
│   ├── seed-data.sql           # Initial mock data for trains, stations, routes, etc.
│   ├── views.sql               # Relational views for reporting and schedules
│   ├── triggers.sql            # Automated triggers (delays, capacity, audit, dates)
│   ├── procedures.sql          # Stored functions (book_ticket, record_delay)
│   ├── assertions.sql          # Theoretical ANSI standard SQL assertions
│   └── queries/                # Analytical query scripts
├── backend/                    # Express.js REST API
│   └── src/
│       ├── config/             # PostgreSQL connection pool (db.js)
│       ├── controllers/        # Business logic per entity
│       ├── routes/             # REST route definitions
│       └── server.js           # Express app entrypoint
├── frontend/                   # React 19 + Vite Web Application
│   └── src/
│       ├── components/         # Shared UI elements (ConfirmModal, etc.)
│       ├── pages/              # One dedicated page per module:
│       │   ├── Dashboard.jsx   # Metrics, telemetry, quick actions
│       │   ├── Trains.jsx      # Fleet management & status badges
│       │   ├── Stations.jsx    # Stations & platform capacities
│       │   ├── Routes.jsx      # Route map & sequence distance
│       │   ├── Schedules.jsx   # Date-filterable timetables
│       │   ├── Passengers.jsx  # Passenger directory & booking history
│       │   ├── Tickets.jsx     # Booking engine & cancellation
│       │   ├── Delays.jsx      # Dynamic delay propagation console
│       │   └── Reports.jsx     # Revenue analytics & delay reports
│       ├── services/           # Centralized API client (api.js)
│       ├── App.jsx             # Main shell, sidebar & topbar
│       └── App.css             # Enterprise design system
└── docs/                       # Project documentation & diagrams
    ├── dbms_er_diagram.png     # Entity-Relationship diagram
    └── PROJECT_EXPLANATION.md  # Comprehensive technical manual & viva guide
```

---

## Quick Start & Running Guide

### 1. Database Setup
Ensure PostgreSQL is running, then execute the SQL scripts in this exact order:

```bash
# 1. Create Database
psql -U postgres -c "CREATE DATABASE railway_db;"

# 2. Run Scripts in Order
psql -U postgres -d railway_db -f database/schema.sql
psql -U postgres -d railway_db -f database/seed-data.sql
psql -U postgres -d railway_db -f database/views.sql
psql -U postgres -d railway_db -f database/triggers.sql
psql -U postgres -d railway_db -f database/procedures.sql
```

---

### 2. Running via Windows Command Prompt (`cmd.exe`)

#### Terminal 1 — Backend
```cmd
cd /d C:\Railway\railway-scheduling-system\backend
npm install
node src/server.js
```
*Backend runs at: [http://localhost:5000](http://localhost:5000) (Health check: `/health`)*

#### Terminal 2 — Frontend
```cmd
cd /d C:\Railway\railway-scheduling-system\frontend
npm install
npm run dev
```
*Frontend runs at: [http://localhost:5173](http://localhost:5173)*

---

### 3. Running via PowerShell

#### Terminal 1 — Backend
```powershell
Set-Location "C:\Railway\railway-scheduling-system\backend"
npm.cmd install
node src/server.js
```

#### Terminal 2 — Frontend
```powershell
Set-Location "C:\Railway\railway-scheduling-system\frontend"
npm.cmd install
npm.cmd run dev
```

---

## Database Design & Integrity Rules

![ER Diagram](docs/dbms_er_diagram.png)

### Assertions & Triggers
* **Capacity Constraint (Overbooking Prevention):** Standard ANSI SQL multi-table assertion (`assert_train_capacity_not_exceeded` in `database/assertions.sql`) actively enforced via PostgreSQL trigger `trg_check_train_capacity` on `ticket`. Rejects reservations exceeding the train's total seats on that date.
* **Auto-Delay Propagation:** `trg_mark_train_delayed` flags train status as `'Delayed'` when a record enters `delay`.
* **Chronological Date Integrity:** `trg_validate_ticket_dates` and `CHECK (journey_date >= booking_date)` prevent invalid travel dates.
* **Audit Trail:** `trg_audit_train_status` automatically captures status transitions into `train_status_audit`.

---

## API Overview

| Module | Base Endpoint | Key Operations |
| :--- | :--- | :--- |
| **Trains** | `/api/trains` | GET all, GET by ID, POST create, PUT update, DELETE |
| **Stations** | `/api/stations` | GET all, GET platforms (`/:code/platforms`) |
| **Routes** | `/api/routes` | GET all, GET ordered stations (`/:id/stations`), GET trains (`/:id/trains`) |
| **Schedules** | `/api/schedules` | GET all (supports `?date=YYYY-MM-DD`), GET by train |
| **Passengers** | `/api/passengers` | GET all, POST create, DELETE, GET passenger tickets (`/:id/tickets`) |
| **Tickets** | `/api/tickets` | GET all, POST book (via `book_ticket()`), PUT cancel |
| **Delays** | `/api/delays` | GET all, POST record delay & recalculate (`record_delay_and_get_impact()`) |
| **Reports** | `/api/reports` | Dashboard summary, revenue per train, delay statistics |

---

## Detailed Documentation
For an in-depth breakdown of relational schema mapping, normalization (1NF–3NF), transaction handling, and DBMS viva questions, see:
👉 **[`docs/PROJECT_EXPLANATION.md`](docs/PROJECT_EXPLANATION.md)**
