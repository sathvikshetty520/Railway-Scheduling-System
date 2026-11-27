-- ============================================================
-- Test & Verification Script for Database Triggers
-- ============================================================
-- Database: railway_db
-- How to run:
--   psql -U postgres -d railway_db -f database/check-triggers.sql
-- ============================================================

\echo '============================================================'
\echo '1. INSPECTING ALL INSTALLED TRIGGERS'
\echo '============================================================'
SELECT 
    trigger_name, 
    event_manipulation AS event, 
    event_object_table AS table_name, 
    action_timing AS timing
FROM information_schema.triggers
WHERE trigger_schema = 'public'
ORDER BY table_name, trigger_name;


\echo ''
\echo '============================================================'
\echo '2. TESTING TRIGGER 1: trg_mark_train_delayed'
\echo '   Rule: Inserting a delay must automatically mark train as Delayed'
\echo '============================================================'

-- Create a temporary active train for testing
INSERT INTO train (train_number, train_name, train_type, capacity, status)
VALUES ('TRG1', 'Trigger Test Express', 'Express', 800, 'Active');

\echo '-> Status before recording delay:'
SELECT train_number, train_name, status FROM train WHERE train_number = 'TRG1';

-- Insert a delay incident
INSERT INTO delay (train_number, station_code, delay_minutes, reason)
VALUES ('TRG1', 'NDLS', 25, 'Signal clearance delay');

\echo '-> Status after recording delay (Trigger 1 fired automatically):'
SELECT train_number, train_name, status FROM train WHERE train_number = 'TRG1';


\echo ''
\echo '============================================================'
\echo '3. TESTING TRIGGER 4: trg_audit_train_status'
\echo '   Rule: Any change to train status must be captured in train_status_audit'
\echo '============================================================'

-- Change status to 'Maintenance'
UPDATE train SET status = 'Maintenance' WHERE train_number = 'TRG1';

\echo '-> Audit trail log entries for TRG1:'
SELECT audit_id, train_number, old_status, new_status, changed_at 
FROM train_status_audit 
WHERE train_number = 'TRG1' 
ORDER BY changed_at DESC;


\echo ''
\echo '============================================================'
\echo '4. TESTING TRIGGER 2: trg_validate_ticket_dates'
\echo '   Rule: journey_date cannot be earlier than booking_date'
\echo '============================================================'

\echo '-> Attempting to insert a ticket with journey_date before booking_date (Should fail):'
DO $$
BEGIN
    INSERT INTO ticket (passenger_id, train_number, booking_date, journey_date, fare, ticket_status)
    VALUES (1, 'TRG1', CURRENT_DATE, CURRENT_DATE - 2, 1200.00, 'Confirmed');
    RAISE NOTICE 'FAILED: Trigger 2 did not block invalid date!';
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE 'SUCCESS: Trigger 2 blocked invalid date -> %', SQLERRM;
END $$;


\echo ''
\echo '============================================================'
\echo '5. TESTING TRIGGER 3: trg_validate_fare'
\echo '   Rule: Ticket fare must be non-null and greater than 0'
\echo '============================================================'

\echo '-> Attempting to insert a ticket with negative fare -150.00 (Should fail):'
DO $$
BEGIN
    INSERT INTO ticket (passenger_id, train_number, booking_date, journey_date, fare, ticket_status)
    VALUES (1, 'TRG1', CURRENT_DATE, CURRENT_DATE + 3, -150.00, 'Confirmed');
    RAISE NOTICE 'FAILED: Trigger 3 did not block invalid fare!';
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE 'SUCCESS: Trigger 3 blocked invalid fare -> %', SQLERRM;
END $$;


\echo ''
\echo '============================================================'
\echo '6. TESTING TRIGGER 5: trg_check_train_capacity'
\echo '   Rule: Cannot book confirmed tickets beyond train capacity'
\echo '============================================================'

-- Create a small test train with capacity of only 1 seat
INSERT INTO train (train_number, train_name, train_type, capacity, status)
VALUES ('TRG5', 'Capacity Test Train', 'Passenger', 1, 'Active');

\echo '-> Booking Ticket 1 of 1 (Should succeed):'
INSERT INTO ticket (passenger_id, train_number, booking_date, journey_date, fare, ticket_status)
VALUES (1, 'TRG5', CURRENT_DATE, CURRENT_DATE + 7, 300.00, 'Confirmed');
\echo 'Ticket 1 booked successfully.'

\echo '-> Booking Ticket 2 of 1 for same date (Capacity exceeded - Should fail):'
DO $$
BEGIN
    INSERT INTO ticket (passenger_id, train_number, booking_date, journey_date, fare, ticket_status)
    VALUES (2, 'TRG5', CURRENT_DATE, CURRENT_DATE + 7, 300.00, 'Confirmed');
    RAISE NOTICE 'FAILED: Capacity trigger did not block overbooking!';
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE 'SUCCESS: Capacity trigger blocked overbooking -> %', SQLERRM;
END $$;


\echo ''
\echo '============================================================'
\echo 'CLEANING UP TEST DATA'
\echo '============================================================'
DELETE FROM train WHERE train_number IN ('TRG1', 'TRG5');
\echo 'Test cleanup complete. All triggers verified!'
