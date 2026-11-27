# Railway Network & Dynamic Train Scheduling System
## Master Execution & Command Reference Manual

This document contains **all commands** required to configure, initialize, execute, test, and query the project on Windows.

---

## 1. Prerequisites & Service Management

### Start PostgreSQL 18 Service

#### Option A: Command Prompt (`cmd.exe` as Administrator)
```cmd
net start postgresql-x64-18
```

#### Option B: PowerShell (as Administrator)
```powershell
Start-Service postgresql-x64-18
```

#### Option C: Windows GUI
Press `Win + R`, type `services.msc`, locate `postgresql-x64-18`, right-click and select **Start**.

---

## 2. Database Initialization (Setup / Reset)

Run these SQL scripts in numerical/logical order from the project root:

```bash
cd /d C:\Railway\railway-scheduling-system

# 1. Create the database
psql -U postgres -c "CREATE DATABASE railway_db;"

# 2. Schema (Create tables and CHECK constraints)
psql -U postgres -d railway_db -f database/schema.sql

# 3. Seed Data (Initial mock records for trains, stations, routes)
psql -U postgres -d railway_db -f database/seed-data.sql

# 4. Views (Reporting & analytics views)
psql -U postgres -d railway_db -f database/views.sql

# 5. Triggers (Automated status change, capacity assertion, audit trail)
psql -U postgres -d railway_db -f database/triggers.sql

# 6. Stored Procedures (book_ticket, record_delay)
psql -U postgres -d railway_db -f database/procedures.sql
```
*(When prompted for a password, enter: `Sonushetty`)*

---

## 3. Running the Backend Server (Terminal 1)

### Command Prompt (`cmd.exe`)
```cmd
cd /d C:\Railway\railway-scheduling-system\backend
npm install
node src/server.js
```

### PowerShell
```powershell
Set-Location "C:\Railway\railway-scheduling-system\backend"
npm.cmd install
node src/server.js
```

> **Expected Terminal Output:**
> ```text
> Connected to PostgreSQL database
> Server running on http://localhost:5000
> ```

---

## 4. Running the Frontend UI (Terminal 2)

### Command Prompt (`cmd.exe`)
```cmd
cd /d C:\Railway\railway-scheduling-system\frontend
npm install
npm run dev
```

### PowerShell
```powershell
Set-Location "C:\Railway\railway-scheduling-system\frontend"
npm.cmd install
npm.cmd run dev
```

> **Expected Terminal Output:**
> ```text
>   VITE v8.3.0  ready in ... ms
> 
>   ➜  Local:   http://localhost:5173/
> ```

---

## 5. Daily Quick-Run (When Already Installed)

Whenever you want to start the project quickly:

| Window | Directory | Command |
| :--- | :--- | :--- |
| **Terminal 1 (Backend)** | `C:\Railway\railway-scheduling-system\backend` | `node src/server.js` |
| **Terminal 2 (Frontend)** | `C:\Railway\railway-scheduling-system\frontend` | `npm run dev` |

---

## 6. Accessing the Application

* **Frontend Web App:** [http://localhost:5173](http://localhost:5173)
* **Backend Health Check:** [http://localhost:5000/health](http://localhost:5000/health)
* **Backend REST Trains:** [http://localhost:5000/api/trains](http://localhost:5000/api/trains)

---

## 7. Viewing Table Contents (Database Inspection)

### Option A: Interactive PostgreSQL Shell (`psql`)
```bash
psql -U postgres -d railway_db
```

Once inside `railway_db=>`, run:

```sql
-- 1. Trains
SELECT * FROM train;

-- 2. Stations
SELECT * FROM station;

-- 3. Routes
SELECT * FROM route;

-- 4. Train ↔ Route Junction
SELECT * FROM train_route;

-- 5. Route ↔ Station Junction
SELECT * FROM route_station ORDER BY route_id, sequence_number;

-- 6. Platforms
SELECT * FROM platform ORDER BY station_code, platform_number;

-- 7. Schedules
SELECT * FROM schedule ORDER BY schedule_date, train_number;

-- 8. Passengers
SELECT * FROM passenger;

-- 9. Tickets
SELECT * FROM ticket ORDER BY ticket_id;

-- 10. Delays
SELECT * FROM delay ORDER BY recorded_time DESC;

-- 11. Train Status Audit Log (Trigger 4)
SELECT * FROM train_status_audit ORDER BY changed_at DESC;

-- Exit psql:
\q
```

### Option B: Quick CLI Inspection (One-liners from CMD / PowerShell)
```cmd
psql -U postgres -d railway_db -c "SELECT * FROM train;"
psql -U postgres -d railway_db -c "SELECT * FROM station;"
psql -U postgres -d railway_db -c "SELECT * FROM ticket;"
psql -U postgres -d railway_db -c "SELECT * FROM delay;"
```

---

## 8. Generating Project Diagrams

To re-generate the high-resolution diagrams:

```powershell
# Generate the 10-Table Relational Schema Diagram:
& "C:\Users\keert\AppData\Local\Python\pythoncore-3.11-64\python.exe" "C:\Railway\railway-scheduling-system\docs\draw_schema_diagram.py"

# Generate the Enhanced ER Diagram:
& "C:\Users\keert\AppData\Local\Python\pythoncore-3.11-64\python.exe" "C:\Railway\railway-scheduling-system\docs\draw_er_diagram.py"
```
Outputs will be saved in `docs/`:
* `docs/relational_schema_diagram.png`
* `docs/dbms_er_diagram_enhanced.png`
