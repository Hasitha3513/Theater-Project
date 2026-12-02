-- Candidate only: exact-byte disposable SQL admission is required before application.
-- Each module owns its durable work; no roles, credentials or financial decisions are created.

CREATE TABLE cinenest_identity.deferred_wakeup (
 intent_id uuid PRIMARY KEY,
 target_id uuid NOT NULL,
 kind text NOT NULL CHECK (kind='DELIVERY'),
 due_at timestamptz NOT NULL,
 deadline timestamptz NOT NULL,
 next_delivery_at timestamptz NOT NULL,
 state text NOT NULL DEFAULT 'PENDING' CHECK (state IN ('PENDING','LEASED','DONE','QUARANTINED')),
 fence bigint NOT NULL DEFAULT 0 CHECK (fence>=0),
 attempts integer NOT NULL DEFAULT 0 CHECK (attempts BETWEEN 0 AND 5),
 lease_until timestamptz,
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 CHECK (next_delivery_at<=due_at),
 CHECK (due_at<deadline AND deadline<=due_at+interval '15 minutes'),
 CHECK ((state='LEASED')=(lease_until IS NOT NULL))
);
REVOKE ALL ON cinenest_identity.deferred_wakeup FROM PUBLIC;
CREATE INDEX deferred_wakeup_pending_idx ON cinenest_identity.deferred_wakeup(due_at) WHERE state IN ('PENDING','LEASED');

CREATE TABLE cinenest_booking.deferred_wakeup (
 intent_id uuid PRIMARY KEY,
 target_id uuid NOT NULL,
 kind text NOT NULL CHECK (kind IN ('HOLD_EXPIRY','EXTENSION_EXPIRY')),
 due_at timestamptz NOT NULL,
 deadline timestamptz NOT NULL,
 next_delivery_at timestamptz NOT NULL,
 state text NOT NULL DEFAULT 'PENDING' CHECK (state IN ('PENDING','LEASED','DONE','QUARANTINED')),
 fence bigint NOT NULL DEFAULT 0 CHECK (fence>=0),
 attempts integer NOT NULL DEFAULT 0 CHECK (attempts BETWEEN 0 AND 5),
 lease_until timestamptz,
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 CHECK (next_delivery_at<=due_at),
 CHECK (due_at<deadline AND deadline<=due_at+interval '15 minutes'),
 CHECK ((state='LEASED')=(lease_until IS NOT NULL))
);
REVOKE ALL ON cinenest_booking.deferred_wakeup FROM PUBLIC;
CREATE INDEX deferred_wakeup_pending_idx ON cinenest_booking.deferred_wakeup(due_at) WHERE state IN ('PENDING','LEASED');

CREATE TABLE cinenest_pricing.deferred_wakeup (
 intent_id uuid PRIMARY KEY,
 target_id uuid NOT NULL,
 kind text NOT NULL CHECK (kind='PUBLICATION'),
 due_at timestamptz NOT NULL,
 deadline timestamptz NOT NULL,
 next_delivery_at timestamptz NOT NULL,
 state text NOT NULL DEFAULT 'PENDING' CHECK (state IN ('PENDING','LEASED','DONE','QUARANTINED')),
 fence bigint NOT NULL DEFAULT 0 CHECK (fence>=0),
 attempts integer NOT NULL DEFAULT 0 CHECK (attempts BETWEEN 0 AND 5),
 lease_until timestamptz,
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 CHECK (next_delivery_at<=due_at),
 CHECK (due_at<deadline AND deadline<=due_at+interval '15 minutes'),
 CHECK ((state='LEASED')=(lease_until IS NOT NULL))
);
REVOKE ALL ON cinenest_pricing.deferred_wakeup FROM PUBLIC;
CREATE INDEX deferred_wakeup_pending_idx ON cinenest_pricing.deferred_wakeup(due_at) WHERE state IN ('PENDING','LEASED');

CREATE TABLE cinenest_verification.deferred_wakeup (
 intent_id uuid PRIMARY KEY,
 target_id uuid NOT NULL,
 kind text NOT NULL CHECK (kind='RECONCILE'),
 due_at timestamptz NOT NULL,
 deadline timestamptz NOT NULL,
 next_delivery_at timestamptz NOT NULL,
 state text NOT NULL DEFAULT 'PENDING' CHECK (state IN ('PENDING','LEASED','DONE','QUARANTINED')),
 fence bigint NOT NULL DEFAULT 0 CHECK (fence>=0),
 attempts integer NOT NULL DEFAULT 0 CHECK (attempts BETWEEN 0 AND 5),
 lease_until timestamptz,
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 CHECK (next_delivery_at<=due_at),
 CHECK (due_at<deadline AND deadline<=due_at+interval '15 minutes'),
 CHECK ((state='LEASED')=(lease_until IS NOT NULL))
);
REVOKE ALL ON cinenest_verification.deferred_wakeup FROM PUBLIC;
CREATE INDEX deferred_wakeup_pending_idx ON cinenest_verification.deferred_wakeup(due_at) WHERE state IN ('PENDING','LEASED');

CREATE TABLE cinenest_notifications.deferred_wakeup (
 intent_id uuid PRIMARY KEY,
 target_id uuid NOT NULL,
 kind text NOT NULL CHECK (kind='RESOLVE'),
 due_at timestamptz NOT NULL,
 deadline timestamptz NOT NULL,
 next_delivery_at timestamptz NOT NULL,
 state text NOT NULL DEFAULT 'PENDING' CHECK (state IN ('PENDING','LEASED','DONE','QUARANTINED')),
 fence bigint NOT NULL DEFAULT 0 CHECK (fence>=0),
 attempts integer NOT NULL DEFAULT 0 CHECK (attempts BETWEEN 0 AND 5),
 lease_until timestamptz,
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 CHECK (next_delivery_at<=due_at),
 CHECK (due_at<deadline AND deadline<=due_at+interval '15 minutes'),
 CHECK ((state='LEASED')=(lease_until IS NOT NULL))
);
REVOKE ALL ON cinenest_notifications.deferred_wakeup FROM PUBLIC;
CREATE INDEX deferred_wakeup_pending_idx ON cinenest_notifications.deferred_wakeup(due_at) WHERE state IN ('PENDING','LEASED');
