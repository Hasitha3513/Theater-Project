package com.cinenest;

import java.util.Map;
import java.util.Set;
import org.springframework.jdbc.core.simple.JdbcClient;

/** Disposable legacy-fixture cleanup only. Never installed in the application or a migration. */
final class CinemaFixtureReset {
    private CinemaFixtureReset() {}
    private static final Set<String> ALLOWED = Set.of(
        "TRUNCATE cinenest_access.access_credential,cinenest_access.access_command,cinenest_access.access_work,cinenest_access.access_attempt,cinenest_access.access_audit CASCADE",
        "TRUNCATE cinenest_booking.booking_confirmation_report_read_audit",
        "TRUNCATE cinenest_booking.booking_extension_audit,cinenest_booking.booking_extension_command,cinenest_booking.booking_extension_reservation CASCADE",
        "TRUNCATE cinenest_booking.cancellation_audit,cinenest_booking.cancellation_command,cinenest_booking.booking_cancellation CASCADE",
        "TRUNCATE cinenest_booking.hold_policy",
        "TRUNCATE cinenest_booking.hold_policy CASCADE",
        "TRUNCATE cinenest_booking.inventory_audit",
        "TRUNCATE cinenest_booking.inventory_block CASCADE",
        "TRUNCATE cinenest_booking.maintenance_impact_read_audit",
        "TRUNCATE cinenest_booking.popular_session_starts_read_audit",
        "TRUNCATE cinenest_booking.staff_booking_read_audit",
        "TRUNCATE cinenest_identity.account CASCADE",
        "TRUNCATE cinenest_identity.http_session CASCADE",
        "TRUNCATE cinenest_identity.security_audit",
        "TRUNCATE cinenest_iot.device,cinenest_iot.audit CASCADE",
        "TRUNCATE cinenest_notifications.notification_event,cinenest_notifications.notification_audit,cinenest_notifications.notification_command CASCADE",
        "TRUNCATE cinenest_payments.bank_command,cinenest_payments.bank_audit",
        "TRUNCATE cinenest_payments.bank_credit_source_revision CASCADE",
        "TRUNCATE cinenest_payments.bank_instruction_proposal,cinenest_payments.bank_instruction_publication_command,cinenest_payments.bank_instruction_publication_audit,cinenest_payments.bank_instruction_revision,cinenest_payments.bank_instruction_audit CASCADE",
        "TRUNCATE cinenest_payments.bank_policy_revision CASCADE",
        "TRUNCATE cinenest_payments.cancellation_refund_source,cinenest_payments.cancellation_refund_obligation CASCADE",
        "TRUNCATE cinenest_pricing.configuration_audit",
        "TRUNCATE cinenest_pricing.package CASCADE",
        "TRUNCATE cinenest_pricing.service_definition CASCADE",
        "TRUNCATE cinenest_rooms.configuration_audit",
        "TRUNCATE cinenest_rooms.minimum_session_policy",
        "TRUNCATE cinenest_rooms.venue CASCADE",
        "TRUNCATE cinenest_verification.verification_command,cinenest_verification.verification_audit",
        "TRUNCATE cinenest_verification.verification_policy_revision CASCADE"
    );
    private static final String GUARDS = "VALUES ('cinenest_booking','customer_hold_provenance','immutable_truncate'),('cinenest_booking','cinema_guest','immutable_truncate'),('cinenest_booking','cinema_command','immutable_truncate'),('cinenest_booking','cinema_check_in','immutable_truncate'),('cinenest_booking','cinema_session_event','immutable_truncate'),('cinenest_booking','cinema_audit','immutable_truncate'),('cinenest_booking','cinema_roster','cinema_roster_no_truncate'),('cinenest_rooms','cinema_turnover_case','immutable_truncate'),('cinenest_rooms','cinema_turnover_entry','immutable_truncate'),('cinenest_rooms','cinema_turnover_receipt','immutable_truncate'),('cinenest_rooms','cinema_turnover_audit','immutable_truncate')";
    static void truncate(JdbcClient jdbc, String sql) {
        jdbc.sql(statement(sql, System.getenv())).update();
    }
    static String statement(String sql, Map<String,String> environment) {
        String url = environment.getOrDefault("CINENEST_DB_URL", "");
        if (!url.matches("jdbc:postgresql://127\\.0\\.0\\.1:[0-9]{1,5}/cinenest_test")
                || !"cinenest_test".equals(environment.get("CINENEST_DB_USER"))) {
            throw new IllegalStateException("Disposable foundation database required");
        }
        if (!ALLOWED.contains(sql)) throw new IllegalArgumentException("Unapproved fixture cleanup statement");
        // This single DO statement is atomic. Any error rolls back temporary DDL with the failed cleanup.
        // Only the eleven NEW V48 statement-level guards are suspended. FK and row guards stay active.
        return "DO $cinema_fixture$ DECLARE item record; BEGIN "
            + "IF current_database()<>'cinenest_test' OR current_user<>'cinenest_test' THEN RAISE EXCEPTION 'Disposable fixture identity required'; END IF; "
            + "PERFORM pg_advisory_xact_lock(hashtextextended('CINENEST_DISPOSABLE_V48_CLEANUP',48)); "
            + "FOR item IN SELECT * FROM (" + GUARDS + ") AS guards(schema_name,table_name,trigger_name) LOOP "
            + "IF NOT EXISTS(SELECT 1 FROM pg_catalog.pg_trigger t JOIN pg_catalog.pg_class c ON c.oid=t.tgrelid JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname=item.schema_name AND c.relname=item.table_name AND t.tgname=item.trigger_name AND NOT t.tgisinternal AND t.tgenabled='O') THEN RAISE EXCEPTION 'Expected enabled V48 cleanup guard missing'; END IF; END LOOP; "
            + "FOR item IN SELECT * FROM (" + GUARDS + ") AS guards(schema_name,table_name,trigger_name) LOOP EXECUTE format('ALTER TABLE %I.%I DISABLE TRIGGER %I',item.schema_name,item.table_name,item.trigger_name); END LOOP; "
            + "EXECUTE '" + sql + "'; "
            + "FOR item IN SELECT * FROM (" + GUARDS + ") AS guards(schema_name,table_name,trigger_name) LOOP EXECUTE format('ALTER TABLE %I.%I ENABLE TRIGGER %I',item.schema_name,item.table_name,item.trigger_name); END LOOP; "
            + "END; $cinema_fixture$";
    }
}
