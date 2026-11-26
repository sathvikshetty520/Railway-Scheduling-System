-- ============================================================
-- Theoretical ANSI SQL Assertions
-- ============================================================
-- NOTE:
-- Standard SQL defines the 'CREATE ASSERTION' statement for database-wide,
-- multi-table integrity constraints. However, PostgreSQL (like most major RDBMS engines)
-- does not natively implement 'CREATE ASSERTION'.
--
-- In this project, these assertion conditions are actively enforced using:
-- 1. Table CHECK constraints in `schema.sql`
-- 2. PL/pgSQL Triggers in `triggers.sql` (e.g., `trg_check_train_capacity`, `trg_validate_ticket_dates`)
-- ============================================================

-- 1. Assertion: Ticket journey date cannot be earlier than booking date
-- Enforced in PostgreSQL via: CHECK (journey_date >= booking_date) in schema.sql & trg_validate_ticket_dates
CREATE ASSERTION assert_valid_ticket_dates
CHECK (
    NOT EXISTS (
        SELECT 1
        FROM ticket
        WHERE journey_date < booking_date
    )
);

-- 2. Assertion: Multi-table Train Capacity Constraint (Prevent Overbooking)
-- Ensures that the total number of confirmed tickets for a train on any journey date
-- never exceeds the seating capacity of that train.
-- Enforced in PostgreSQL via: trg_check_train_capacity in triggers.sql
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

-- 3. Assertion: Positive Fare and Positive Capacity Constraints
-- Enforced in PostgreSQL via: CHECK constraints in schema.sql
CREATE ASSERTION assert_positive_values
CHECK (
    NOT EXISTS (SELECT 1 FROM ticket WHERE fare <= 0)
    AND
    NOT EXISTS (SELECT 1 FROM train WHERE capacity <= 0)
    AND
    NOT EXISTS (SELECT 1 FROM delay WHERE delay_minutes <= 0)
);
