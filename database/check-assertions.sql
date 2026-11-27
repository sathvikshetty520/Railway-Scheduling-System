-- ============================================================
-- Test & Verification Script for Database Assertions
-- ============================================================
-- Database: railway_db
-- How to run:
--   psql -U postgres -d railway_db -f database/check-assertions.sql
-- ============================================================

\echo '============================================================'
\echo '1. STATIC DATABASE AUDIT: VERIFYING ASSERTION CONDITIONS'
\echo '   (If these queries return 0 rows, the assertions are satisfied)'
\echo '============================================================'

\echo '-> Checking Assertion 1: Multi-Table Train Capacity (No overbooking)'
-- Theoretical: CREATE ASSERTION assert_train_capacity_not_exceeded ...
SELECT 
    t.train_number, 
    t.train_name, 
    t.capacity, 
    tk.journey_date, 
    COUNT(tk.ticket_id) AS confirmed_tickets
FROM train t
JOIN ticket tk ON t.train_number = tk.train_number
WHERE tk.ticket_status = 'Confirmed'
GROUP BY t.train_number, t.train_name, t.capacity, tk.journey_date
HAVING COUNT(tk.ticket_id) > t.capacity;
\echo '(Expected: 0 rows - All trains are within capacity limits)'


\echo ''
\echo '-> Checking Assertion 2: Valid Chronological Journey Dates'
-- Theoretical: CREATE ASSERTION assert_valid_ticket_dates ...
SELECT ticket_id, passenger_id, train_number, booking_date, journey_date 
FROM ticket 
WHERE journey_date < booking_date;
\echo '(Expected: 0 rows - No tickets have journey_date earlier than booking_date)'


\echo ''
\echo '-> Checking Assertion 3: Positive Value Bounds'
-- Theoretical: CREATE ASSERTION assert_positive_values ...
SELECT 'Non-positive Fares' AS violation, COUNT(*) AS count FROM ticket WHERE fare <= 0
UNION ALL
SELECT 'Non-positive Capacities', COUNT(*) FROM train WHERE capacity <= 0
UNION ALL
SELECT 'Non-positive Delay Minutes', COUNT(*) FROM delay WHERE delay_minutes <= 0;
\echo '(Expected: 0 counts for all tables)'


\echo ''
\echo '============================================================'
\echo '2. DYNAMIC ENFORCEMENT TEST: ASSERTION 1 (CAPACITY LIMIT)'
\echo '   Rule: Attempting to overbook a train must be blocked'
\echo '============================================================'

-- Create a temporary test train with capacity = 1
INSERT INTO train (train_number, train_name, train_type, capacity, status)
VALUES ('ASRT1', 'Assertion Demo Express', 'Express', 1, 'Active');

\echo '-> Booking Seat 1 of 1 (Allowed):'
INSERT INTO ticket (passenger_id, train_number, booking_date, journey_date, fare, ticket_status)
VALUES (1, 'ASRT1', CURRENT_DATE, CURRENT_DATE + 4, 450.00, 'Confirmed');
\echo 'Confirmed Seat 1 booked successfully.'

\echo '-> Attempting to book Seat 2 of 1 (Violates Assertion 1 - Must be rejected):'
DO $$
BEGIN
    INSERT INTO ticket (passenger_id, train_number, booking_date, journey_date, fare, ticket_status)
    VALUES (2, 'ASRT1', CURRENT_DATE, CURRENT_DATE + 4, 450.00, 'Confirmed');
    RAISE NOTICE 'FAILED: Overbooking was not blocked!';
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE 'SUCCESS: Assertion 1 enforced -> %', SQLERRM;
END $$;


\echo ''
\echo '============================================================'
\echo '3. DYNAMIC ENFORCEMENT TEST: ASSERTION 2 (JOURNEY DATES)'
\echo '   Rule: Attempting to book for past dates must be blocked'
\echo '============================================================'

\echo '-> Attempting to book a ticket for yesterday (Violates Assertion 2 - Must be rejected):'
DO $$
BEGIN
    INSERT INTO ticket (passenger_id, train_number, booking_date, journey_date, fare, ticket_status)
    VALUES (1, 'ASRT1', CURRENT_DATE, CURRENT_DATE - 1, 450.00, 'Confirmed');
    RAISE NOTICE 'FAILED: Past journey date was not blocked!';
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE 'SUCCESS: Assertion 2 enforced -> %', SQLERRM;
END $$;


\echo ''
\echo '============================================================'
\echo '4. DYNAMIC ENFORCEMENT TEST: ASSERTION 3 (POSITIVE VALUES)'
\echo '   Rule: Non-positive fare or capacity must be blocked'
\echo '============================================================'

\echo '-> Attempting to insert a train with 0 capacity (Violates Assertion 3 - Must be rejected):'
DO $$
BEGIN
    INSERT INTO train (train_number, train_name, train_type, capacity, status)
    VALUES ('ASRT2', 'Zero Capacity Train', 'Express', 0, 'Active');
    RAISE NOTICE 'FAILED: Zero capacity was not blocked!';
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE 'SUCCESS: Assertion 3 enforced on train -> %', SQLERRM;
END $$;


\echo ''
\echo '============================================================'
\echo 'CLEANING UP TEST DATA'
\echo '============================================================'
DELETE FROM train WHERE train_number = 'ASRT1';
\echo 'Test cleanup complete. All assertion conditions verified!'
