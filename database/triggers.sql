-- ============================================================
-- Triggers
-- ============================================================

-- 1. Auto-update train status to 'Delayed' when a delay is recorded
CREATE OR REPLACE FUNCTION fn_mark_train_delayed()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE train
    SET status = 'Delayed'
    WHERE train_number = NEW.train_number
      AND status = 'Active';
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_mark_train_delayed ON delay;
CREATE TRIGGER trg_mark_train_delayed
AFTER INSERT ON delay
FOR EACH ROW
EXECUTE FUNCTION fn_mark_train_delayed();


-- 2. Validate ticket booking dates: journey_date cannot be before booking_date
CREATE OR REPLACE FUNCTION fn_validate_ticket_dates()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.journey_date < NEW.booking_date THEN
        RAISE EXCEPTION 'journey_date (%) cannot be earlier than booking_date (%)',
            NEW.journey_date, NEW.booking_date;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_validate_ticket_dates ON ticket;
CREATE TRIGGER trg_validate_ticket_dates
BEFORE INSERT OR UPDATE ON ticket
FOR EACH ROW
EXECUTE FUNCTION fn_validate_ticket_dates();


-- 3. Prevent invalid fare values (defense in depth alongside CHECK constraint)
CREATE OR REPLACE FUNCTION fn_validate_fare()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.fare IS NULL OR NEW.fare <= 0 THEN
        RAISE EXCEPTION 'Invalid fare value: %', NEW.fare;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_validate_fare ON ticket;
CREATE TRIGGER trg_validate_fare
BEFORE INSERT OR UPDATE ON ticket
FOR EACH ROW
EXECUTE FUNCTION fn_validate_fare();


-- 4. Audit log for train status changes
CREATE TABLE IF NOT EXISTS train_status_audit (
    audit_id      SERIAL PRIMARY KEY,
    train_number  VARCHAR(10) NOT NULL,
    old_status    VARCHAR(20),
    new_status    VARCHAR(20),
    changed_at    TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE OR REPLACE FUNCTION fn_audit_train_status()
RETURNS TRIGGER AS $$
BEGIN
    IF OLD.status IS DISTINCT FROM NEW.status THEN
        INSERT INTO train_status_audit (train_number, old_status, new_status)
        VALUES (NEW.train_number, OLD.status, NEW.status);
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_audit_train_status ON train;
CREATE TRIGGER trg_audit_train_status
AFTER UPDATE ON train
FOR EACH ROW
EXECUTE FUNCTION fn_audit_train_status();


-- 5. Multi-Table Assertion Condition: Prevent overbooking beyond train capacity
-- Equivalent theoretical ANSI SQL:
--   CREATE ASSERTION assert_train_capacity
--   CHECK (NOT EXISTS (
--       SELECT train_number, journey_date FROM ticket WHERE ticket_status = 'Confirmed'
--       GROUP BY train_number, journey_date
--       HAVING COUNT(*) > (SELECT capacity FROM train WHERE train.train_number = ticket.train_number)
--   ));
CREATE OR REPLACE FUNCTION fn_check_train_capacity()
RETURNS TRIGGER AS $$
DECLARE
    v_capacity INTEGER;
    v_booked_count INTEGER;
BEGIN
    -- Only validate when the ticket is or becomes 'Confirmed'
    IF NEW.ticket_status = 'Confirmed' THEN
        -- Retrieve capacity of the train
        SELECT capacity INTO v_capacity
        FROM train
        WHERE train_number = NEW.train_number;

        IF v_capacity IS NULL THEN
            RAISE EXCEPTION 'Train % does not exist.', NEW.train_number;
        END IF;

        -- Count confirmed bookings for this train on the journey date
        SELECT COUNT(*) INTO v_booked_count
        FROM ticket
        WHERE train_number = NEW.train_number
          AND journey_date = NEW.journey_date
          AND ticket_status = 'Confirmed'
          AND (TG_OP = 'INSERT' OR ticket_id <> NEW.ticket_id);

        IF v_booked_count >= v_capacity THEN
            RAISE EXCEPTION 'Cannot book ticket: Train % is fully booked for date % (Capacity: %, Booked: %)',
                NEW.train_number, NEW.journey_date, v_capacity, v_booked_count;
        END IF;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_check_train_capacity ON ticket;
CREATE TRIGGER trg_check_train_capacity
BEFORE INSERT OR UPDATE ON ticket
FOR EACH ROW
EXECUTE FUNCTION fn_check_train_capacity();
