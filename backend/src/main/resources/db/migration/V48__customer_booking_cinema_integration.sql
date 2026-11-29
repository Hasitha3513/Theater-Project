-- Additive application integration only. No accounts, grants, approvals or physical certification.
CREATE TABLE cinenest_booking.customer_hold_provenance (
 hold_id UUID PRIMARY KEY REFERENCES cinenest_booking.reservation_hold,
 package_id UUID NOT NULL, version_id UUID NOT NULL,
 credential_epoch BIGINT NOT NULL CHECK(credential_epoch>=0), account_revision BIGINT NOT NULL CHECK(account_revision>=0),
 FOREIGN KEY(version_id,package_id) REFERENCES cinenest_pricing.package_version(version_id,package_id)
);
CREATE TABLE cinenest_booking.cinema_roster (
 booking_id UUID PRIMARY KEY REFERENCES cinenest_booking.trusted_bank_booking,
 revision BIGINT NOT NULL DEFAULT 0 CHECK(revision>=0), created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()
);
CREATE TABLE cinenest_booking.cinema_guest (
 guest_id UUID PRIMARY KEY, booking_id UUID NOT NULL REFERENCES cinenest_booking.cinema_roster,
 kind TEXT NOT NULL CHECK(kind IN ('BOOKER','COMPANION')), label TEXT NOT NULL CHECK(length(label) BETWEEN 1 AND 80),
 created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(), UNIQUE(booking_id,label),UNIQUE(guest_id,booking_id)
);
CREATE UNIQUE INDEX cinema_one_booker ON cinenest_booking.cinema_guest(booking_id) WHERE kind='BOOKER';
CREATE TABLE cinenest_booking.cinema_command (
 actor_id UUID NOT NULL,command_key UUID NOT NULL,booking_id UUID NOT NULL REFERENCES cinenest_booking.trusted_bank_booking,
 action TEXT NOT NULL,payload_hash TEXT NOT NULL CHECK(payload_hash ~ '^[0-9a-f]{64}$'),
 PRIMARY KEY(actor_id,command_key),recorded_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()
);
CREATE TABLE cinenest_booking.cinema_check_in (
 actor_id UUID NOT NULL,command_key UUID NOT NULL,payload_sha256 TEXT NOT NULL CHECK(payload_sha256 ~ '^[0-9a-f]{64}$'),
 booking_id UUID NOT NULL REFERENCES cinenest_booking.cinema_roster, booking_revision BIGINT NOT NULL CHECK(booking_revision>0),
 roster_revision BIGINT NOT NULL CHECK(roster_revision>=0),venue_id UUID NOT NULL,room_id UUID NOT NULL,
 policy_version TEXT NOT NULL, recorded_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
 PRIMARY KEY(actor_id,command_key),UNIQUE(booking_id,booking_revision,roster_revision,policy_version)
);
CREATE TABLE cinenest_booking.cinema_session_event (
 event_id UUID PRIMARY KEY,booking_id UUID NOT NULL REFERENCES cinenest_booking.trusted_bank_booking,
 booking_revision BIGINT NOT NULL CHECK(booking_revision>0),roster_revision BIGINT NOT NULL CHECK(roster_revision>=0),
 venue_id UUID NOT NULL,room_id UUID NOT NULL,check_in_actor_id UUID NOT NULL,check_in_command_key UUID NOT NULL,
 actor_id UUID NOT NULL,command_key UUID NOT NULL,payload_sha256 TEXT NOT NULL CHECK(payload_sha256 ~ '^[0-9a-f]{64}$'),
 authorization_grant_id UUID NOT NULL,authorization_grant_revision BIGINT NOT NULL CHECK(authorization_grant_revision>=0),
 event_type TEXT NOT NULL CHECK(event_type IN ('START','CHECKOUT')),start_event_id UUID REFERENCES cinenest_booking.cinema_session_event,
 recorded_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
 FOREIGN KEY(check_in_actor_id,check_in_command_key) REFERENCES cinenest_booking.cinema_check_in,
 UNIQUE(actor_id,command_key),UNIQUE(booking_id,booking_revision,event_type),CHECK((event_type='CHECKOUT')=(start_event_id IS NOT NULL))
);
CREATE TABLE cinenest_booking.cinema_audit (
 event_id UUID PRIMARY KEY,actor_id UUID NOT NULL,booking_id UUID NOT NULL REFERENCES cinenest_booking.trusted_bank_booking,
 action TEXT NOT NULL,recorded_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()
);
CREATE TABLE cinenest_verification.cinema_guest_decision (
 decision_id UUID PRIMARY KEY,guest_id UUID NOT NULL,booking_id UUID NOT NULL,venue_id UUID NOT NULL,room_id UUID NOT NULL,
 booking_revision BIGINT NOT NULL CHECK(booking_revision>0),roster_revision BIGINT NOT NULL CHECK(roster_revision>=0),
 reviewer_id UUID NOT NULL,grant_id UUID NOT NULL,grant_revision BIGINT NOT NULL CHECK(grant_revision>=0),
 command_key UUID NOT NULL,payload_hash TEXT NOT NULL CHECK(payload_hash ~ '^[0-9a-f]{64}$'),
 policy_version TEXT NOT NULL,source_reference TEXT NOT NULL CHECK(length(source_reference) BETWEEN 1 AND 128),
 outcome TEXT NOT NULL CHECK(outcome IN ('ELIGIBLE','DENIED','REVOKED')),
 qualification_only BOOLEAN NOT NULL,valid_until TIMESTAMPTZ NOT NULL,recorded_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
 UNIQUE(reviewer_id,command_key),CHECK(valid_until>recorded_at)
);
CREATE FUNCTION cinenest_booking.guard_cinema_guest() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE purchased INTEGER; session_start TIMESTAMPTZ;
BEGIN
 PERFORM 1 FROM cinenest_booking.trusted_bank_booking WHERE booking_id=NEW.booking_id FOR UPDATE;
 SELECT h.guests,i.session_start INTO purchased,session_start FROM cinenest_booking.trusted_bank_booking b JOIN cinenest_booking.reservation_hold h USING(hold_id) JOIN cinenest_booking.inventory_block i USING(block_id) WHERE b.booking_id=NEW.booking_id;
 IF purchased IS NULL OR clock_timestamp()>=session_start OR (SELECT count(*) FROM cinenest_booking.cinema_guest WHERE booking_id=NEW.booking_id)>=purchased
 OR (NEW.kind='COMPANION' AND NOT EXISTS(SELECT 1 FROM cinenest_booking.cinema_guest WHERE booking_id=NEW.booking_id AND kind='BOOKER'))
 THEN RAISE EXCEPTION 'Cinema roster scope/capacity/window invalid' USING ERRCODE='23514'; END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER cinema_guest_scope BEFORE INSERT ON cinenest_booking.cinema_guest FOR EACH ROW EXECUTE FUNCTION cinenest_booking.guard_cinema_guest();
CREATE FUNCTION cinenest_booking.guard_cinema_check_in() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE b cinenest_booking.trusted_bank_booking; h cinenest_booking.inventory_block; rr BIGINT;
BEGIN
 SELECT * INTO b FROM cinenest_booking.trusted_bank_booking WHERE booking_id=NEW.booking_id FOR UPDATE;
 IF NOT FOUND THEN RAISE EXCEPTION 'Cinema booking missing' USING ERRCODE='23514'; END IF;
 SELECT i.* INTO h FROM cinenest_booking.reservation_hold r JOIN cinenest_booking.inventory_block i USING(block_id) WHERE r.hold_id=b.hold_id;
 SELECT revision INTO rr FROM cinenest_booking.cinema_roster WHERE booking_id=b.booking_id FOR UPDATE;
 NEW.recorded_at=clock_timestamp();
 IF ROW(b.venue_id,h.room_id,b.quote_revision,rr) IS DISTINCT FROM ROW(NEW.venue_id,NEW.room_id,NEW.booking_revision,NEW.roster_revision)
 OR NEW.recorded_at<h.session_start OR NEW.recorded_at>=h.session_end
 THEN RAISE EXCEPTION 'Cinema check-in scope/window invalid' USING ERRCODE='23514'; END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER cinema_check_in_scope BEFORE INSERT ON cinenest_booking.cinema_check_in FOR EACH ROW EXECUTE FUNCTION cinenest_booking.guard_cinema_check_in();
CREATE FUNCTION cinenest_booking.guard_cinema_session() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE b cinenest_booking.trusted_bank_booking; h cinenest_booking.inventory_block; c cinenest_booking.cinema_check_in; started cinenest_booking.cinema_session_event; rr BIGINT;
BEGIN
 IF current_setting('transaction_isolation')<>'read committed' THEN RAISE EXCEPTION 'READ COMMITTED required' USING ERRCODE='23514'; END IF;
 SELECT * INTO b FROM cinenest_booking.trusted_bank_booking WHERE booking_id=NEW.booking_id FOR UPDATE;
 IF NOT FOUND THEN RAISE EXCEPTION 'Cinema booking missing' USING ERRCODE='23514'; END IF;
 SELECT i.* INTO h FROM cinenest_booking.reservation_hold r JOIN cinenest_booking.inventory_block i USING(block_id) WHERE r.hold_id=b.hold_id;
 SELECT revision INTO rr FROM cinenest_booking.cinema_roster WHERE booking_id=b.booking_id FOR UPDATE;
 SELECT * INTO c FROM cinenest_booking.cinema_check_in WHERE actor_id=NEW.check_in_actor_id AND command_key=NEW.check_in_command_key;
 NEW.recorded_at=clock_timestamp();
 IF ROW(c.booking_id,c.booking_revision,c.roster_revision,c.venue_id,c.room_id) IS DISTINCT FROM ROW(NEW.booking_id,NEW.booking_revision,NEW.roster_revision,NEW.venue_id,NEW.room_id)
 OR ROW(b.venue_id,h.room_id,b.quote_revision,rr) IS DISTINCT FROM ROW(NEW.venue_id,NEW.room_id,NEW.booking_revision,NEW.roster_revision)
 OR NEW.recorded_at<c.recorded_at THEN RAISE EXCEPTION 'Cinema session scope invalid' USING ERRCODE='23514'; END IF;
 IF NEW.event_type='START' AND (NEW.recorded_at<h.session_start OR NEW.recorded_at>=h.session_end) THEN RAISE EXCEPTION 'Cinema START window invalid' USING ERRCODE='23514'; END IF;
 IF NEW.event_type='CHECKOUT' THEN
  SELECT * INTO started FROM cinenest_booking.cinema_session_event WHERE event_id=NEW.start_event_id AND event_type='START';
  IF ROW(started.booking_id,started.booking_revision,started.roster_revision,started.check_in_actor_id,started.check_in_command_key,started.venue_id,started.room_id)
   IS DISTINCT FROM ROW(NEW.booking_id,NEW.booking_revision,NEW.roster_revision,NEW.check_in_actor_id,NEW.check_in_command_key,NEW.venue_id,NEW.room_id)
   OR NEW.recorded_at<started.recorded_at THEN RAISE EXCEPTION 'Matching cinema START required' USING ERRCODE='23514'; END IF;
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER cinema_session_scope BEFORE INSERT ON cinenest_booking.cinema_session_event FOR EACH ROW EXECUTE FUNCTION cinenest_booking.guard_cinema_session();
DO $$ DECLARE item TEXT; BEGIN
 FOREACH item IN ARRAY ARRAY['customer_hold_provenance','cinema_guest','cinema_command','cinema_check_in','cinema_session_event','cinema_audit'] LOOP
 EXECUTE format('CREATE TRIGGER immutable_history BEFORE UPDATE OR DELETE ON cinenest_booking.%I FOR EACH ROW EXECUTE FUNCTION cinenest_payments.trusted_bank_immutable()',item);
 EXECUTE format('CREATE TRIGGER immutable_truncate BEFORE TRUNCATE ON cinenest_booking.%I FOR EACH STATEMENT EXECUTE FUNCTION cinenest_payments.trusted_bank_immutable()',item);
 EXECUTE format('REVOKE ALL ON cinenest_booking.%I FROM PUBLIC',item);
 END LOOP;
END $$;
CREATE TRIGGER cinema_decision_immutable BEFORE UPDATE OR DELETE ON cinenest_verification.cinema_guest_decision FOR EACH ROW EXECUTE FUNCTION cinenest_payments.trusted_bank_immutable();
CREATE TRIGGER cinema_decision_no_truncate BEFORE TRUNCATE ON cinenest_verification.cinema_guest_decision FOR EACH STATEMENT EXECUTE FUNCTION cinenest_payments.trusted_bank_immutable();
REVOKE ALL ON cinenest_booking.cinema_roster,cinenest_verification.cinema_guest_decision FROM PUBLIC;
CREATE FUNCTION cinenest_booking.guard_cinema_roster_revision() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF TG_OP='DELETE' OR NEW.booking_id<>OLD.booking_id OR NEW.created_at<>OLD.created_at OR NEW.revision<>OLD.revision+1 THEN RAISE EXCEPTION 'Immutable cinema roster history' USING ERRCODE='23514'; END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER cinema_roster_revision BEFORE UPDATE OR DELETE ON cinenest_booking.cinema_roster FOR EACH ROW EXECUTE FUNCTION cinenest_booking.guard_cinema_roster_revision();
CREATE FUNCTION cinenest_booking.guard_cinema_booker() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF (SELECT count(*) FROM cinenest_booking.cinema_guest WHERE booking_id=NEW.booking_id AND kind='BOOKER')<>1 THEN RAISE EXCEPTION 'Exactly one booker required' USING ERRCODE='23514'; END IF;
 RETURN NEW;
END $$;
CREATE CONSTRAINT TRIGGER cinema_booker_required AFTER INSERT OR UPDATE ON cinenest_booking.cinema_roster DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION cinenest_booking.guard_cinema_booker();
CREATE TRIGGER cinema_roster_no_truncate BEFORE TRUNCATE ON cinenest_booking.cinema_roster FOR EACH STATEMENT EXECUTE FUNCTION cinenest_payments.trusted_bank_immutable();
-- Funded booking turnover is distinct from the historical synthetic-only case table.
CREATE TABLE cinenest_rooms.cinema_turnover_case (LIKE cinenest_rooms.turnover_case INCLUDING DEFAULTS);
ALTER TABLE cinenest_rooms.cinema_turnover_case ADD PRIMARY KEY(case_id),
 ADD FOREIGN KEY(venue_id) REFERENCES cinenest_rooms.venue,
 ADD FOREIGN KEY(room_id,venue_id) REFERENCES cinenest_rooms.room(room_id,venue_id),
 ADD FOREIGN KEY(booking_id) REFERENCES cinenest_booking.trusted_bank_booking,
 ADD FOREIGN KEY(case_id) REFERENCES cinenest_booking.cinema_session_event,
 ADD UNIQUE(case_id,venue_id,room_id),
 ADD CHECK(booking_id IS NOT NULL AND booking_revision>0),
 ADD CHECK(state IN ('OPEN','ACKNOWLEDGED','ASSERTED','RESOLVED')),
 ADD CHECK(revision>=0),ADD CHECK(jsonb_typeof(checklist)='array' AND jsonb_array_length(checklist)>0),
 ADD CHECK(state='OPEN' OR (assignee_id IS NOT NULL AND acknowledged_by=assignee_id));
CREATE TABLE cinenest_rooms.cinema_turnover_entry (LIKE cinenest_rooms.turnover_entry INCLUDING DEFAULTS);
ALTER TABLE cinenest_rooms.cinema_turnover_entry ADD PRIMARY KEY(entry_id),
 ADD FOREIGN KEY(case_id) REFERENCES cinenest_rooms.cinema_turnover_case,
 ADD CHECK(kind IN ('CREATE','ASSIGN','ACKNOWLEDGE','CHECKLIST','COMPLETE','EXCEPTION','RESOLVE_EXCEPTION','REVIEW'));
CREATE TABLE cinenest_rooms.cinema_turnover_receipt (LIKE cinenest_rooms.turnover_receipt INCLUDING DEFAULTS);
ALTER TABLE cinenest_rooms.cinema_turnover_receipt ADD PRIMARY KEY(actor_id,command_key),ADD FOREIGN KEY(case_id) REFERENCES cinenest_rooms.cinema_turnover_case;
CREATE TABLE cinenest_rooms.cinema_turnover_audit (LIKE cinenest_rooms.turnover_audit INCLUDING DEFAULTS);
ALTER TABLE cinenest_rooms.cinema_turnover_audit ADD PRIMARY KEY(audit_id),ADD FOREIGN KEY(case_id) REFERENCES cinenest_rooms.cinema_turnover_case;
CREATE FUNCTION cinenest_rooms.guard_cinema_turnover_origin() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF NOT EXISTS(SELECT 1 FROM cinenest_booking.cinema_session_event e JOIN cinenest_booking.trusted_bank_booking b USING(booking_id)
 WHERE e.event_id=NEW.case_id AND e.event_type='CHECKOUT' AND e.booking_id=NEW.booking_id AND e.booking_revision=NEW.booking_revision
 AND e.venue_id=NEW.venue_id AND e.room_id=NEW.room_id AND b.qualification_only=NEW.synthetic)
 THEN RAISE EXCEPTION 'Exact committed checkout and booking classification required' USING ERRCODE='23514'; END IF;
 PERFORM pg_advisory_xact_lock(hashtextextended(NEW.checklist_version,17018));
 IF EXISTS(SELECT 1 FROM cinenest_rooms.cinema_turnover_case WHERE checklist_version=NEW.checklist_version AND checklist<>NEW.checklist)
 OR EXISTS(SELECT 1 FROM cinenest_rooms.turnover_case WHERE checklist_version=NEW.checklist_version AND checklist<>NEW.checklist)
 THEN RAISE EXCEPTION 'Checklist version conflict' USING ERRCODE='23514'; END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER cinema_turnover_origin BEFORE INSERT ON cinenest_rooms.cinema_turnover_case FOR EACH ROW EXECUTE FUNCTION cinenest_rooms.guard_cinema_turnover_origin();
CREATE TRIGGER cinema_turnover_revision BEFORE UPDATE OR DELETE ON cinenest_rooms.cinema_turnover_case FOR EACH ROW EXECUTE FUNCTION cinenest_rooms.turnover_guard();
DO $$ DECLARE item TEXT; BEGIN
 FOREACH item IN ARRAY ARRAY['cinema_turnover_entry','cinema_turnover_receipt','cinema_turnover_audit'] LOOP
 EXECUTE format('CREATE TRIGGER immutable_history BEFORE UPDATE OR DELETE ON cinenest_rooms.%I FOR EACH ROW EXECUTE FUNCTION cinenest_payments.trusted_bank_immutable()',item);
 END LOOP;
 FOREACH item IN ARRAY ARRAY['cinema_turnover_case','cinema_turnover_entry','cinema_turnover_receipt','cinema_turnover_audit'] LOOP
 EXECUTE format('CREATE TRIGGER immutable_truncate BEFORE TRUNCATE ON cinenest_rooms.%I FOR EACH STATEMENT EXECUTE FUNCTION cinenest_payments.trusted_bank_immutable()',item);
 EXECUTE format('REVOKE ALL ON cinenest_rooms.%I FROM PUBLIC',item);
 END LOOP;
END $$;
