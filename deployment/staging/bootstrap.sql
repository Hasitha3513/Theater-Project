-- STAGING ONLY. NOT AUTHORITY TO EXECUTE SQL. Separate exact database/mutation approval required.
-- Run once using a separately approved migrator, strict TLS and a privately reviewed binding_json.
-- Never put passwords in psql variables, command lines, SQL history or this file.
\set ON_ERROR_STOP on
BEGIN;
SELECT set_config('cinenest.staging.binding', :'binding_json', true);
DO $$
DECLARE b jsonb := current_setting('cinenest.staging.binding')::jsonb;
BEGIN
 IF NOT (b ?& ARRAY['database','classification','approvalReference','expiresAt'])
    OR (SELECT count(*) FROM jsonb_object_keys(b))<>4
    OR current_user<>'cn_staging_migrator' OR current_database() IS DISTINCT FROM b->>'database'
    OR current_database() !~ '^cinenest_staging_[a-z0-9_]{1,40}$'
    OR b->>'classification' IS DISTINCT FROM 'SYNTHETIC_STAGING_ONLY'
    OR coalesce(b->>'approvalReference','') !~ '^[A-Za-z0-9._:/-]{1,160}$'
    OR b->>'expiresAt' IS NULL OR NOT clock_timestamp() < (b->>'expiresAt')::timestamptz
    OR NOT (SELECT ssl FROM pg_stat_ssl WHERE pid=pg_backend_pid())
    OR (SELECT count(*) FROM public.flyway_schema_history WHERE success)<>48
    OR (SELECT version FROM public.flyway_schema_history ORDER BY installed_rank DESC LIMIT 1)<>'49'
    OR EXISTS(SELECT 1 FROM public.flyway_schema_history WHERE NOT success)
    OR EXISTS(SELECT 1 FROM cinenest_rooms.venue)
    OR EXISTS(SELECT 1 FROM cinenest_pricing.package)
 THEN RAISE EXCEPTION 'Staging bootstrap denied'; END IF;
END $$;

-- Deterministic noncommercial fixtures. These are not physical venue facts or business approvals.
INSERT INTO cinenest_rooms.venue(venue_id,code,display_name,timezone,cleaning_buffer_minutes,enabled)
VALUES('20000000-0000-4000-8000-000000000001','SYNTHETIC-STAGING','Isolated synthetic staging venue','Asia/Colombo',7,true);
INSERT INTO cinenest_rooms.venue_operating_window
SELECT '20000000-0000-4000-8000-000000000001'::uuid,day,600,1320 FROM generate_series(1,7) day;
INSERT INTO cinenest_rooms.room(room_id,venue_id,code,name,capacity,enabled)
VALUES('20000000-0000-4000-8000-000000000002','20000000-0000-4000-8000-000000000001','SYNTHETIC-ROOM','Synthetic demonstration room',4,true);
INSERT INTO cinenest_rooms.minimum_session_policy(policy_id,venue_id,revision,minimum_minutes,effective_from,approval_reference,approved_by)
VALUES('20000000-0000-4000-8000-000000000003','20000000-0000-4000-8000-000000000001',1,180,clock_timestamp()-interval '1 hour','SYNTHETIC staging fixture; no commercial approval','20000000-0000-4000-8000-000000000010');
INSERT INTO cinenest_pricing.package(package_id,venue_id,code)
VALUES('20000000-0000-4000-8000-000000000004','20000000-0000-4000-8000-000000000001','SYNTHETIC-PACKAGE');
WITH fixture AS (
 SELECT jsonb_build_object('code','SYNTHETIC-PACKAGE','name','Synthetic staging package','description','NOT PAYABLE; NO REAL MONEY',
 'currency','LKR','basePriceMinor','10000','includedMinutes',180,'minimumMinutes',180,'maximumMinutes',180,
 'extensionsEnabled',false,'extensionStepMinutes',NULL,'extensionPriceMinor',NULL,'includedGuests',4,'maximumGuests',4,
 'extraGuestPriceMinor','0','venueWide',false,'roomIds',jsonb_build_array('20000000-0000-4000-8000-000000000002'),
 'options','[]'::jsonb,'taxStatus','UNRESOLVED','feeStatus','UNRESOLVED','purchasable',false,
 'priceLabel','INDICATIVE - NOT A PAYABLE QUOTATION') AS snapshot
)
INSERT INTO cinenest_pricing.package_version(version_id,package_id,version_no,source_revision,content_hash,snapshot,policy_refs,author_id,publisher_id,reason)
SELECT '20000000-0000-4000-8000-000000000005','20000000-0000-4000-8000-000000000004',1,0,
 encode(sha256(convert_to(snapshot::text,'UTF8')),'hex'),snapshot,'{}'::jsonb,
 '20000000-0000-4000-8000-000000000010','20000000-0000-4000-8000-000000000011',
 'SEEDED SYNTHETIC OBSERVATION; NOT AN INDEPENDENT HUMAN PUBLICATION' FROM fixture;
INSERT INTO cinenest_pricing.package_version_room
VALUES('20000000-0000-4000-8000-000000000005','20000000-0000-4000-8000-000000000002');
INSERT INTO cinenest_pricing.package_publication(publication_id,version_id,package_id,room_ids,sales_from,sales_to,session_from,session_to,timezone,local_dates,state,idempotency_key,request_hash)
SELECT '20000000-0000-4000-8000-000000000006','20000000-0000-4000-8000-000000000005','20000000-0000-4000-8000-000000000004',
 ARRAY['20000000-0000-4000-8000-000000000002'::uuid],clock_timestamp(),(b->>'expiresAt')::timestamptz,
 clock_timestamp(),(b->>'expiresAt')::timestamptz,'Asia/Colombo','{}'::jsonb,'ACTIVE',
 '20000000-0000-4000-8000-000000000007',encode(sha256(convert_to('SEEDED-SYNTHETIC-STAGING-PUBLICATION-V1','UTF8')),'hex')
FROM (SELECT current_setting('cinenest.staging.binding')::jsonb b) bound;
-- No grants, credentials, production records, verified credit, purchased booking, PIN or device data.
-- Existing pending bank records require a separately reviewed exact fixture and mutation admission.
-- Their owned read APIs are available; no invented pending request or bypassed verification is seeded here.
COMMIT;
