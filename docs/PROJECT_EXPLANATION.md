# Railway Network & Dynamic Train Scheduling System
## Comprehensive Technical Project Documentation & System Manual

---

## 1. Executive Summary & Abstract

The **Railway Network & Dynamic Train Scheduling System** is an enterprise-grade full-stack Database Management System (DBMS) designed to automate, monitor, and optimize train operations, platform allocations, route planning, ticket reservations, and delay telemetry.

Traditional railway record maintenance suffers from data duplication, synchronization errors across multi-stop schedules, and an inability to project the ripple effects of train delays downstream. This project addresses these challenges through a centralized, **Third Normal Form (3NF) relational database** powered by **PostgreSQL**, a **Node.js/Express.js REST API**, and a modern **React 19 (Vite) single-page frontend application**.

A defining innovation of this system is **Dynamic Scheduling & Automated Propagation**:
When an operational disruption occurs (e.g., signal failures, bad weather), logging a delay triggers immediate database-level status updates (`Active` $\rightarrow$ `Delayed`) and calculates updated arrival and departure timings for all downstream scheduled station stops on that journey.

---

## 2. System Architecture

The application adopts a decoupled three-tier client-server architecture:

```
┌────────────────────────────────────────────────────────┐
│                   FRONTEND (TIER 1)                    │
│      React 19 (Vite) + React Router + CSS System       │
│  • Operational Dashboard  • Train Fleet Management    │
│  • Station Platforms      • Ticket Booking & Cancel   │
│  • Timetables & Schedules • Dynamic Delay Recalculator │
└───────────────────────────▲────────────────────────────┘
                            │ HTTP / RESTful JSON
                            ▼
┌────────────────────────────────────────────────────────┐
│                    BACKEND (TIER 2)                    │
│            Node.js + Express.js REST API               │
│  • Connection Pooling (pg-pool)                        │
│  • Parameterized SQL Queries (SQL Injection Guard)     │
│  • Business Logic Controllers & Exception Handling     │
└───────────────────────────▲────────────────────────────┘
                            │ Native TCP (Port 5432)
                            ▼
┌────────────────────────────────────────────────────────┐
│                   DATABASE (TIER 3)                    │
│                  PostgreSQL Database                   │
│  • 10 Relational Tables (3NF) + 1 Audit Table          │
│  • ANSI SQL Assertions (database/assertions.sql)       │
│  • 5 Triggers & PL/pgSQL Validation Functions          │
│  • Transactional Stored Procedures (`book_ticket()`)   │
│  • Dynamic Stored Functions (`record_delay_and_get...`)│
│  • Materialized / Relational SQL Views                 │
└────────────────────────────────────────────────────────┘
```

---

## 3. Database Schema & Design Principles

### 3.1 Normalization Analysis
* **First Normal Form (1NF):** Every attribute contains atomic, indivisible values. Composite attributes such as Passenger Name are broken down into `first_name` and `last_name`. Multivalued attributes (like multiple stations along a route) are resolved into discrete rows.
* **Second Normal Form (2NF):** Eliminates partial key dependencies. In junction tables with composite primary keys (`train_route` on `(train_number, route_id)` and `route_station` on `(route_id, station_code)`), non-key attributes (`sequence_number`, `distance_from_origin`) strictly depend on the entire composite key.
* **Third Normal Form (3NF):** Eliminates transitive dependencies ($X \rightarrow Y \rightarrow Z$). Station details (city, state) reside solely in the `station` table and are referenced by `station_code`. Similarly, train specifications (capacity, type) reside solely in `train`.

### 3.2 Relational Entities Breakdown

| Table | Primary Key | Foreign Keys | Key Constraints & Rules |
| :--- | :--- | :--- | :--- |
| **`train`** | `train_number` (VARCHAR) | None | `CHECK (capacity > 0)`, `CHECK (train_type IN ('Express','Superfast','Passenger','Suburban','Freight'))`, `CHECK (status IN ('Active','Delayed','Cancelled','Maintenance'))` |
| **`station`** | `station_code` (VARCHAR) | None | `NOT NULL` on `station_name`, `city`, `state` |
| **`route`** | `route_id` (SERIAL) | None | `CHECK (total_distance > 0)` |
| **`train_route`** | `(train_number, route_id)` | `train_number` $\rightarrow$ `train`<br>`route_id` $\rightarrow$ `route` | Composite PK resolving M:N relationship between Trains and Routes |
| **`route_station`**| `(route_id, station_code)` | `route_id` $\rightarrow$ `route`<br>`station_code` $\rightarrow$ `station` | Ordered junction table; `UNIQUE (route_id, sequence_number)`, `CHECK (sequence_number > 0)` |
| **`platform`** | `platform_id` (SERIAL) | `station_code` $\rightarrow$ `station` | `UNIQUE (station_code, platform_number)` |
| **`schedule`** | `schedule_id` (SERIAL) | `train_number` $\rightarrow$ `train`<br>`station_code` $\rightarrow$ `station`<br>`platform_id` $\rightarrow$ `platform` | Single train stop on a date; `CHECK (arrival_time IS NOT NULL OR departure_time IS NOT NULL)` |
| **`passenger`** | `passenger_id` (SERIAL) | None | `UNIQUE (email)`, `phone NOT NULL` |
| **`ticket`** | `ticket_id` (SERIAL) | `passenger_id` $\rightarrow$ `passenger`<br>`train_number` $\rightarrow$ `train` | `CHECK (fare > 0)`, `CHECK (journey_date >= booking_date)`, `CHECK (ticket_status IN ('Confirmed','Waitlisted','Cancelled'))` |
| **`delay`** | `delay_id` (SERIAL) | `train_number` $\rightarrow$ `train`<br>`station_code` $\rightarrow$ `station` | `CHECK (delay_minutes > 0)` |
| **`train_status_audit`** | `audit_id` (SERIAL) | `train_number` | Logs history of `old_status` $\rightarrow$ `new_status` with timestamps |

---

## 4. Integrity Constraints, Assertions, and Triggers

### 4.1 ANSI SQL Assertions vs. Database Implementation
An **Assertion** in ANSI SQL (`CREATE ASSERTION`) is a schema-level constraint that tests conditions across multiple tables simultaneously. Because checking arbitrary assertions on every table modification induces full-table scan overhead, modern production engines (including PostgreSQL, MySQL, and Oracle) do not natively implement `CREATE ASSERTION`.

In this project:
1. **Theoretical ANSI SQL Assertions** are formally defined in [`database/assertions.sql`](file:///c:/Railway/railway-scheduling-system/database/assertions.sql).
2. **Production Database Enforcement** is implemented using table `CHECK` constraints and **PL/pgSQL Triggers** in [`database/triggers.sql`](file:///c:/Railway/railway-scheduling-system/database/triggers.sql).

#### Assertion 1: Multi-Table Capacity Limit (Overbooking Prevention)
* **Rule:** A train cannot have more confirmed tickets on any single journey date than its seating capacity.
* **Theoretical ANSI SQL Syntax:**
  ```sql
  CREATE ASSERTION assert_train_capacity_not_exceeded
  CHECK (
      NOT EXISTS (
          SELECT tk.train_number, tk.journey_date
          FROM ticket tk
          JOIN train tr ON tr.train_number = tk.train_number
          WHERE tk.ticket_status = 'Confirmed'
          GROUP BY tk.train_number, tk.journey_date, tr.capacity
          HAVING COUNT(tk.ticket_id) > tr.capacity
      )
  );
  ```
* **Active PostgreSQL Enforcement:** Enforced via `trg_check_train_capacity` (`BEFORE INSERT OR UPDATE ON ticket`). It queries `train.capacity`, calculates existing confirmed reservations for that date, and aborts with a descriptive exception if capacity is exhausted.

#### Assertion 2: Valid Chronological Journey Date
* **Rule:** `journey_date` cannot occur before `booking_date`.
* **Enforcement:** Enforced at table level via `CHECK (journey_date >= booking_date)` and guarded via trigger `trg_validate_ticket_dates`.

#### Assertion 3: Positive Value Bounds
* **Rule:** Non-negative constraints across `fare`, `capacity`, `total_distance`, and `delay_minutes`.
* **Enforcement:** Enforced via `CHECK` constraints on their respective table declarations.

---

### 4.2 SQL Triggers Overview

| Trigger Name | Target Table | Timing & Event | Associated Procedure | Functionality |
| :--- | :--- | :--- | :--- | :--- |
| **`trg_mark_train_delayed`** | `delay` | `AFTER INSERT` | `fn_mark_train_delayed()` | Immediately updates `train.status = 'Delayed'` when a delay is logged. |
| **`trg_validate_ticket_dates`** | `ticket` | `BEFORE INSERT OR UPDATE` | `fn_validate_ticket_dates()` | Rejects tickets where `journey_date < booking_date`. |
| **`trg_validate_fare`** | `ticket` | `BEFORE INSERT OR UPDATE` | `fn_validate_fare()` | Defense-in-depth: Rejects tickets with non-positive or null fares. |
| **`trg_audit_train_status`** | `train` | `AFTER UPDATE` | `fn_audit_train_status()` | Appends status transition records to `train_status_audit` if status changes. |
| **`trg_check_train_capacity`** | `ticket` | `BEFORE INSERT OR UPDATE` | `fn_check_train_capacity()` | Rejects booking if train seating capacity for that date is reached. |

---

## 5. Stored Procedures and Dynamic Scheduling

Stored procedures and PL/pgSQL functions located in [`database/procedures.sql`](file:///c:/Railway/railway-scheduling-system/database/procedures.sql):

### 5.1 `book_ticket(p_passenger_id, p_train_number, p_journey_date, p_fare)`
* Wraps the validation of foreign keys (passenger and train existence) and insertion into `ticket` inside an atomic transaction.
* Automatically rolls back if capacity triggers or validation rules fail.

### 5.2 `record_delay_and_get_impact(p_train_number, p_station_code, p_delay_minutes, p_reason)`
* **The Dynamic Engine:**
  1. Inserts the delay incident into `delay` (firing `trg_mark_train_delayed` and `trg_audit_train_status`).
  2. Queries all remaining schedule stops for that train from the current date onward.
  3. Uses interval arithmetic `(arrival_time + (delay_minutes || ' minutes')::INTERVAL)::TIME` to project recalculated arrival and departure times for downstream stations.
  4. Returns the result set directly to the REST API and UI for real-time operator alerts.

### 5.3 `total_revenue_for_train(p_train_number)`
* Computes aggregate ticket revenue for a train while omitting cancelled tickets (`ticket_status != 'Cancelled'`).

---

## 6. Frontend UI Architecture & Visual Redesign

The frontend is built with React 19 and Vite, styled using a bespoke enterprise CSS system:

* **Fluid Layout & Sidebar:** Replaced standard centered containers with a fluid application shell. Features a persistent dark gradient navy sidebar (`TrackMaster`), SVG icon navigation, active state pill highlights, and real-time database connection pulses.
* **Operations Dashboard:** Instant telemetry metrics (Active Trains, Delayed Trains, Daily Bookings, Total System Revenue) rendered on interactive cards.
* **Fleet Management (`Trains`):** Clean tabular layout with color-coded status badges (🟢 Active, 🟡 Delayed, 🔴 Cancelled) and inline editing.
* **Interactive Station Platforms:** Accordion list expanding platform numbers and platform types (Island, Side, Bay).
* **Route Trajectory Visualizer:** Displays stops ordered by `sequence_number` and incremental distance from origin.
* **Dynamic Delay Console:** Immediate visualization of original schedule vs. updated schedule (`orig → updated`) upon incident submission.
* **Passenger & Ticket Modules:** Fast booking workflows with client-side error handling that clearly presents database trigger rejection reasons.

---

## 7. Setup & Execution Reference

### 7.1 Database Initialization
Execute the SQL files in order using `psql`:
```bash
psql -U postgres -c "CREATE DATABASE railway_db;"
psql -U postgres -d railway_db -f database/schema.sql
psql -U postgres -d railway_db -f database/seed-data.sql
psql -U postgres -d railway_db -f database/views.sql
psql -U postgres -d railway_db -f database/triggers.sql
psql -U postgres -d railway_db -f database/procedures.sql
```

### 7.2 Running via Windows Command Prompt (`cmd.exe`)
* **Terminal 1 (Backend):**
  ```cmd
  cd /d C:\Railway\railway-scheduling-system\backend
  node src/server.js
  ```
* **Terminal 2 (Frontend):**
  ```cmd
  cd /d C:\Railway\railway-scheduling-system\frontend
  npm run dev
  ```
* **Access URL:** `http://localhost:5173`

---

## 8. Common DBMS Viva & Presentation Questions

1. **Why is the database in 3NF?**
   * Redundancy is minimized. Station details exist once in `station`, train details in `train`. Routes and Trains, as well as Routes and Stations, have many-to-many relationships decomposed via junction tables (`train_route` and `route_station`).
2. **Why can't `CREATE ASSERTION` be run directly in PostgreSQL?**
   * Standard SQL defines `CREATE ASSERTION`, but virtually no mainstream RDBMS engine implements it due to extreme performance costs of checking multi-table predicates on every write. PostgreSQL implements equivalent logic with high efficiency using PL/pgSQL `BEFORE` triggers.
3. **How does the system ensure ACID properties during booking?**
   * `book_ticket()` executes within a transaction. If validation fails or the train capacity trigger raises an exception, the entire operation is automatically rolled back.
4. **How does dynamic scheduling work?**
   * When an operator inputs delay minutes at a station, `record_delay_and_get_impact()` stores the delay, the trigger marks the train as `Delayed`, and downstream schedule intervals are computed on the fly.
