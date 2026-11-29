-- Additive trusted manual-bank application records. No accounts, approvals, grants or live sources are seeded.
-- Authoring candidate only: exact SQL admission is mandatory before local or cloud application.
CREATE TABLE cinenest_pricing.accepted_bank_terms (
 terms_id UUID PRIMARY KEY, owner_id UUID NOT NULL, venue_id UUID NOT NULL, quote_id UUID NOT NULL,
 hold_id UUID NOT NULL, quote_revision BIGINT NOT NULL CHECK(quote_revision>0), hold_revision BIGINT NOT NULL CHECK(hold_revision>=0),
 terms_hash CHAR(64) NOT NULL CHECK(terms_hash ~ '^[0-9a-f]{64}$'), amount_minor BIGINT NOT NULL CHECK(amount_minor>0),
 currency CHAR(3) NOT NULL CHECK(currency ~ '^[A-Z]{3}$'), snapshot JSONB NOT NULL CHECK(jsonb_typeof(snapshot)='object'),
 policy_reference UUID NOT NULL, privacy_reference UUID NOT NULL, approved_until TIMESTAMPTZ NOT NULL,
 accepted_at TIMESTAMPTZ NOT NULL, expires_at TIMESTAMPTZ NOT NULL, qualification_only BOOLEAN NOT NULL,
 CHECK(isfinite(accepted_at) AND isfinite(expires_at) AND isfinite(approved_until) AND accepted_at<expires_at AND expires_at<=approved_until),
 UNIQUE(owner_id,quote_id,quote_revision)
);
CREATE TABLE cinenest_verification.commercial_booking_eligibility (
 eligibility_id UUID PRIMARY KEY, owner_id UUID NOT NULL, quote_id UUID NOT NULL, venue_id UUID NOT NULL,
 revision BIGINT NOT NULL CHECK(revision>=0), approval_reference UUID NOT NULL, privacy_reference UUID NOT NULL,
 valid_from TIMESTAMPTZ NOT NULL, valid_until TIMESTAMPTZ NOT NULL, revoked_at TIMESTAMPTZ,
 qualification_only BOOLEAN NOT NULL,
 CHECK(isfinite(valid_from) AND isfinite(valid_until) AND valid_from<valid_until),
 CHECK(revoked_at IS NULL OR isfinite(revoked_at)), UNIQUE(owner_id,quote_id,venue_id,revision)
);
CREATE TABLE cinenest_payments.trusted_bank_request (
 request_id UUID PRIMARY KEY, owner_id UUID NOT NULL, venue_id UUID NOT NULL, terms_id UUID NOT NULL,
 hold_id UUID NOT NULL, quote_id UUID NOT NULL, terms_hash CHAR(64) NOT NULL CHECK(terms_hash ~ '^[0-9a-f]{64}$'),
 amount_minor BIGINT NOT NULL CHECK(amount_minor>0), currency CHAR(3) NOT NULL CHECK(currency ~ '^[A-Z]{3}$'),
 account_ref UUID NOT NULL, source_ref UUID NOT NULL, account_revision BIGINT NOT NULL CHECK(account_revision>=0),
 source_revision BIGINT NOT NULL CHECK(source_revision>=0), policy_ref UUID NOT NULL, privacy_ref UUID NOT NULL,
 qualification_only BOOLEAN NOT NULL, revision BIGINT NOT NULL DEFAULT 0 CHECK(revision>=0),
 created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(), expires_at TIMESTAMPTZ NOT NULL,
 CHECK(isfinite(created_at) AND isfinite(expires_at) AND created_at<expires_at), UNIQUE(owner_id,terms_id)
);
CREATE TABLE cinenest_payments.trusted_bank_claim (
 claim_id UUID PRIMARY KEY, request_id UUID NOT NULL REFERENCES cinenest_payments.trusted_bank_request,
 owner_id UUID NOT NULL, declared_amount_minor BIGINT NOT NULL CHECK(declared_amount_minor>0),
 declared_paid_at TIMESTAMPTZ NOT NULL CHECK(isfinite(declared_paid_at)),
 protected_evidence UUID NOT NULL UNIQUE, sealed_receipt BYTEA NOT NULL CHECK(octet_length(sealed_receipt) BETWEEN 29 AND 5242944),
 key_version VARCHAR(128) NOT NULL CHECK(length(key_version)>0), receipt_digest CHAR(64) NOT NULL CHECK(receipt_digest ~ '^[0-9a-f]{64}$'),
 mime VARCHAR(32) NOT NULL CHECK(mime IN('image/png','image/jpeg')),
 retain_until TIMESTAMPTZ NOT NULL, submitted_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
 CHECK(isfinite(retain_until) AND retain_until>submitted_at)
);
CREATE TABLE cinenest_payments.trusted_bank_credit (
 credit_id UUID PRIMARY KEY, venue_id UUID NOT NULL, account_ref UUID NOT NULL, source_ref UUID NOT NULL,
 movement_id UUID NOT NULL, account_revision BIGINT NOT NULL CHECK(account_revision>=0), source_revision BIGINT NOT NULL CHECK(source_revision>=0),
 amount_minor BIGINT NOT NULL CHECK(amount_minor>0), currency CHAR(3) NOT NULL CHECK(currency ~ '^[A-Z]{3}$'),
 credited_at TIMESTAMPTZ NOT NULL CHECK(isfinite(credited_at)), protected_evidence UUID NOT NULL,
 evidence_digest CHAR(64) NOT NULL CHECK(evidence_digest ~ '^[0-9a-f]{64}$'),
 ingested_by UUID NOT NULL, qualification_only BOOLEAN NOT NULL, recorded_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
 UNIQUE(venue_id,account_ref,source_ref,movement_id), CHECK(credited_at<=recorded_at)
);
CREATE TABLE cinenest_payments.trusted_bank_review (
 review_id UUID PRIMARY KEY, credit_id UUID NOT NULL REFERENCES cinenest_payments.trusted_bank_credit,
 request_id UUID NOT NULL REFERENCES cinenest_payments.trusted_bank_request,
 verifier_id UUID NOT NULL, grant_id UUID NOT NULL, grant_revision BIGINT NOT NULL CHECK(grant_revision>=0),
 credit_digest CHAR(64) NOT NULL CHECK(credit_digest ~ '^[0-9a-f]{64}$'),
 reviewed_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(), UNIQUE(credit_id,request_id)
);
CREATE TABLE cinenest_payments.trusted_bank_allocation (
 allocation_id UUID PRIMARY KEY, credit_id UUID NOT NULL REFERENCES cinenest_payments.trusted_bank_credit,
 request_id UUID NOT NULL REFERENCES cinenest_payments.trusted_bank_request,
 review_id UUID NOT NULL REFERENCES cinenest_payments.trusted_bank_review,
 allocator_id UUID NOT NULL, grant_id UUID NOT NULL, grant_revision BIGINT NOT NULL CHECK(grant_revision>=0),
 amount_minor BIGINT NOT NULL CHECK(amount_minor>0), command_id UUID NOT NULL UNIQUE,
 allocated_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()
);
CREATE TABLE cinenest_payments.trusted_bank_refund (
 refund_id UUID PRIMARY KEY, credit_id UUID NOT NULL REFERENCES cinenest_payments.trusted_bank_credit,
 amount_minor BIGINT NOT NULL CHECK(amount_minor>0), requested_by UUID NOT NULL,
 policy_ref UUID NOT NULL, command_id UUID NOT NULL UNIQUE, requested_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()
);
CREATE TABLE cinenest_payments.trusted_bank_refund_review (
 refund_id UUID PRIMARY KEY REFERENCES cinenest_payments.trusted_bank_refund,
 reviewer_id UUID NOT NULL, grant_id UUID NOT NULL, reviewed_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()
);
CREATE TABLE cinenest_payments.trusted_bank_event (
 event_id UUID PRIMARY KEY, venue_id UUID NOT NULL, request_id UUID REFERENCES cinenest_payments.trusted_bank_request,
 credit_id UUID REFERENCES cinenest_payments.trusted_bank_credit, actor_id UUID,
 kind VARCHAR(40) NOT NULL CHECK(kind IN('UNMATCHED','PARTIAL','EXCESS','LATE','DISPUTED','REVERSED','BOOKING_RESOLUTION','REFUND_RESERVED','REFUND_REVIEWED')),
 command_id UUID NOT NULL, occurred_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(), UNIQUE(command_id,kind)
);
CREATE TABLE cinenest_payments.trusted_bank_command (
 command_id UUID PRIMARY KEY, actor_id UUID NOT NULL, venue_id UUID NOT NULL,
 action VARCHAR(32) NOT NULL, request_digest CHAR(64) NOT NULL CHECK(request_digest ~ '^[0-9a-f]{64}$'),
 response JSONB NOT NULL CHECK(jsonb_typeof(response)='object'), occurred_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()
);
CREATE TABLE cinenest_payments.trusted_bank_audit (
 audit_id UUID PRIMARY KEY, actor_id UUID NOT NULL, venue_id UUID NOT NULL, resource_id UUID,
 action VARCHAR(40) NOT NULL, command_id UUID, occurred_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()
);
CREATE TABLE cinenest_booking.trusted_bank_booking (
 booking_id UUID PRIMARY KEY, request_id UUID NOT NULL UNIQUE, owner_id UUID NOT NULL, venue_id UUID NOT NULL,
 hold_id UUID NOT NULL UNIQUE, terms_id UUID NOT NULL, quote_id UUID NOT NULL, quote_revision BIGINT NOT NULL CHECK(quote_revision>0),
 terms_hash CHAR(64) NOT NULL CHECK(terms_hash ~ '^[0-9a-f]{64}$'), amount_minor BIGINT NOT NULL CHECK(amount_minor>0), currency CHAR(3) NOT NULL,
 snapshot JSONB NOT NULL CHECK(jsonb_typeof(snapshot)='object'), qualification_only BOOLEAN NOT NULL,
 confirmed_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(), command_id UUID NOT NULL UNIQUE
);
CREATE FUNCTION cinenest_payments.trusted_bank_immutable() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'Immutable trusted bank history' USING ERRCODE='23514'; END $$;
DO $$ DECLARE t TEXT; BEGIN
 FOREACH t IN ARRAY ARRAY['trusted_bank_claim','trusted_bank_credit','trusted_bank_review','trusted_bank_allocation','trusted_bank_refund','trusted_bank_refund_review','trusted_bank_event','trusted_bank_command','trusted_bank_audit'] LOOP
 EXECUTE format('CREATE TRIGGER immutable_history BEFORE UPDATE OR DELETE ON cinenest_payments.%I FOR EACH ROW EXECUTE FUNCTION cinenest_payments.trusted_bank_immutable()',t);
 END LOOP;
END $$;
CREATE TRIGGER trusted_terms_immutable BEFORE UPDATE OR DELETE ON cinenest_pricing.accepted_bank_terms FOR EACH ROW EXECUTE FUNCTION cinenest_payments.trusted_bank_immutable();
CREATE TRIGGER trusted_booking_immutable BEFORE UPDATE OR DELETE ON cinenest_booking.trusted_bank_booking FOR EACH ROW EXECUTE FUNCTION cinenest_payments.trusted_bank_immutable();
REVOKE ALL ON cinenest_pricing.accepted_bank_terms,cinenest_verification.commercial_booking_eligibility,cinenest_booking.trusted_bank_booking FROM PUBLIC;
REVOKE ALL ON cinenest_payments.trusted_bank_request,cinenest_payments.trusted_bank_claim,cinenest_payments.trusted_bank_credit,cinenest_payments.trusted_bank_review,cinenest_payments.trusted_bank_allocation,cinenest_payments.trusted_bank_refund,cinenest_payments.trusted_bank_refund_review,cinenest_payments.trusted_bank_event,cinenest_payments.trusted_bank_command,cinenest_payments.trusted_bank_audit FROM PUBLIC;
REVOKE ALL ON FUNCTION cinenest_payments.trusted_bank_immutable() FROM PUBLIC;

CREATE FUNCTION cinenest_payments.trusted_bank_balance_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE c cinenest_payments.trusted_bank_credit%ROWTYPE; r cinenest_payments.trusted_bank_request%ROWTYPE;
 review cinenest_payments.trusted_bank_review%ROWTYPE; used NUMERIC; reserved NUMERIC;
BEGIN
 -- Every application path locks request then credit. Refunds lock only credit and cannot consume allocation funds.
 IF TG_TABLE_NAME='trusted_bank_allocation' THEN
  SELECT * INTO STRICT r FROM cinenest_payments.trusted_bank_request WHERE request_id=NEW.request_id FOR UPDATE;
 END IF;
 SELECT * INTO STRICT c FROM cinenest_payments.trusted_bank_credit WHERE credit_id=NEW.credit_id FOR UPDATE;
 SELECT coalesce(sum(amount_minor),0) INTO used FROM cinenest_payments.trusted_bank_allocation WHERE credit_id=c.credit_id;
 SELECT coalesce(sum(amount_minor),0) INTO reserved FROM cinenest_payments.trusted_bank_refund WHERE credit_id=c.credit_id;
 IF used+reserved+NEW.amount_minor>c.amount_minor THEN RAISE EXCEPTION 'Credit balance exceeded' USING ERRCODE='23514'; END IF;
 IF EXISTS(SELECT 1 FROM cinenest_payments.trusted_bank_event WHERE credit_id=c.credit_id AND kind IN('DISPUTED','REVERSED')) THEN RAISE EXCEPTION 'Credit disputed' USING ERRCODE='23514'; END IF;
 IF TG_TABLE_NAME='trusted_bank_allocation' THEN
  SELECT * INTO STRICT review FROM cinenest_payments.trusted_bank_review WHERE review_id=NEW.review_id;
  IF review.credit_id<>c.credit_id OR review.request_id<>r.request_id OR review.verifier_id=NEW.allocator_id OR review.verifier_id=r.owner_id OR NEW.allocator_id=r.owner_id OR review.credit_digest<>c.evidence_digest
    OR c.venue_id<>r.venue_id OR c.account_ref<>r.account_ref OR c.source_ref<>r.source_ref OR c.account_revision<>r.account_revision OR c.source_revision<>r.source_revision OR c.currency<>r.currency OR c.qualification_only<>r.qualification_only
    OR r.expires_at<=clock_timestamp() OR c.credited_at>r.expires_at THEN RAISE EXCEPTION 'Independent reviewed allocation required' USING ERRCODE='23514'; END IF;
  IF (SELECT coalesce(sum(amount_minor),0) FROM cinenest_payments.trusted_bank_allocation WHERE request_id=r.request_id)+NEW.amount_minor>r.amount_minor THEN RAISE EXCEPTION 'Request balance exceeded' USING ERRCODE='23514'; END IF;
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER trusted_allocation_balance BEFORE INSERT ON cinenest_payments.trusted_bank_allocation FOR EACH ROW EXECUTE FUNCTION cinenest_payments.trusted_bank_balance_guard();
CREATE TRIGGER trusted_refund_balance BEFORE INSERT ON cinenest_payments.trusted_bank_refund FOR EACH ROW EXECUTE FUNCTION cinenest_payments.trusted_bank_balance_guard();
CREATE FUNCTION cinenest_payments.trusted_refund_independence() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF (SELECT requested_by FROM cinenest_payments.trusted_bank_refund WHERE refund_id=NEW.refund_id)=NEW.reviewer_id THEN RAISE EXCEPTION 'Independent refund review required' USING ERRCODE='23514'; END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER trusted_refund_independence BEFORE INSERT ON cinenest_payments.trusted_bank_refund_review FOR EACH ROW EXECUTE FUNCTION cinenest_payments.trusted_refund_independence();
REVOKE ALL ON FUNCTION cinenest_payments.trusted_bank_balance_guard(),cinenest_payments.trusted_refund_independence() FROM PUBLIC;

-- Statement-level truncation must not bypass row immutability.
DO $$ DECLARE t TEXT; BEGIN
 FOREACH t IN ARRAY ARRAY['trusted_bank_claim','trusted_bank_credit','trusted_bank_review','trusted_bank_allocation','trusted_bank_refund','trusted_bank_refund_review','trusted_bank_event','trusted_bank_command','trusted_bank_audit'] LOOP
 EXECUTE format('CREATE TRIGGER immutable_truncate BEFORE TRUNCATE ON cinenest_payments.%I FOR EACH STATEMENT EXECUTE FUNCTION cinenest_payments.trusted_bank_immutable()',t);
 END LOOP;
END $$;
CREATE TRIGGER trusted_terms_truncate BEFORE TRUNCATE ON cinenest_pricing.accepted_bank_terms FOR EACH STATEMENT EXECUTE FUNCTION cinenest_payments.trusted_bank_immutable();
CREATE TRIGGER trusted_booking_truncate BEFORE TRUNCATE ON cinenest_booking.trusted_bank_booking FOR EACH STATEMENT EXECUTE FUNCTION cinenest_payments.trusted_bank_immutable();
CREATE FUNCTION cinenest_payments.trusted_request_revision_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF TG_OP='DELETE' OR (to_jsonb(NEW)-'revision') IS DISTINCT FROM (to_jsonb(OLD)-'revision') OR NEW.revision<>OLD.revision+1 THEN RAISE EXCEPTION 'Immutable request facts;monotonic revision required' USING ERRCODE='23514'; END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER trusted_request_revision BEFORE UPDATE OR DELETE ON cinenest_payments.trusted_bank_request FOR EACH ROW EXECUTE FUNCTION cinenest_payments.trusted_request_revision_guard();
CREATE TRIGGER trusted_request_truncate BEFORE TRUNCATE ON cinenest_payments.trusted_bank_request FOR EACH STATEMENT EXECUTE FUNCTION cinenest_payments.trusted_bank_immutable();
CREATE TABLE cinenest_pricing.accepted_bank_terms_revocation (
 terms_id UUID PRIMARY KEY REFERENCES cinenest_pricing.accepted_bank_terms,
 revocation_reference UUID NOT NULL, revoked_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()
);
CREATE TRIGGER trusted_terms_revocation_immutable BEFORE UPDATE OR DELETE ON cinenest_pricing.accepted_bank_terms_revocation FOR EACH ROW EXECUTE FUNCTION cinenest_payments.trusted_bank_immutable();
CREATE TRIGGER trusted_terms_revocation_truncate BEFORE TRUNCATE ON cinenest_pricing.accepted_bank_terms_revocation FOR EACH STATEMENT EXECUTE FUNCTION cinenest_payments.trusted_bank_immutable();
REVOKE ALL ON cinenest_pricing.accepted_bank_terms_revocation FROM PUBLIC;
REVOKE ALL ON FUNCTION cinenest_payments.trusted_request_revision_guard() FROM PUBLIC;

-- Minimal column-level lock privileges may target only immutable identifiers.
-- Verification facts stay immutable; revocation is one-way and reserved for its qualified owner.
CREATE TRIGGER trusted_eligibility_fact_immutable BEFORE UPDATE OF eligibility_id,owner_id,quote_id,venue_id,revision,approval_reference,privacy_reference,valid_from,valid_until,qualification_only OR DELETE
 ON cinenest_verification.commercial_booking_eligibility FOR EACH ROW EXECUTE FUNCTION cinenest_payments.trusted_bank_immutable();
CREATE TRIGGER trusted_eligibility_truncate BEFORE TRUNCATE ON cinenest_verification.commercial_booking_eligibility FOR EACH STATEMENT EXECUTE FUNCTION cinenest_payments.trusted_bank_immutable();
CREATE FUNCTION cinenest_verification.trusted_eligibility_revocation_guard() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog AS $$
BEGIN
 IF OLD.revoked_at IS NOT NULL AND NEW.revoked_at IS DISTINCT FROM OLD.revoked_at THEN RAISE EXCEPTION 'Eligibility revocation is final' USING ERRCODE='23514'; END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER trusted_eligibility_revocation BEFORE UPDATE ON cinenest_verification.commercial_booking_eligibility FOR EACH ROW EXECUTE FUNCTION cinenest_verification.trusted_eligibility_revocation_guard();
REVOKE ALL ON FUNCTION cinenest_verification.trusted_eligibility_revocation_guard() FROM PUBLIC;
