package com.cinenest;

import com.cinenest.foundation.internal.ProductionRuntimeConfiguration;
import java.nio.file.*;
import java.util.*;
import org.flywaydb.core.*;
import org.flywaydb.core.api.*;
import org.junit.jupiter.api.*;
import org.springframework.mock.env.MockEnvironment;
import static org.assertj.core.api.Assertions.*;
import static org.mockito.Mockito.*;

class ProductionRuntimeConfigurationTest {
    @org.junit.jupiter.api.io.TempDir Path temp;
    MockEnvironment valid()throws Exception{
        Path ca=temp.resolve("ca.pem");Files.writeString(ca,"TEST_CA_METADATA_ONLY");
        MockEnvironment e=new MockEnvironment();e.setActiveProfiles("production");
        for(var p:Map.ofEntries(Map.entry("PORT","8081"),Map.entry("CINENEST_DB_POOL_MAX","2"),Map.entry("CINENEST_BIND_ADDRESS","0.0.0.0"),
            Map.entry("CINENEST_PRODUCTION_REALM","customer"),Map.entry("spring.flyway.enabled","false"),Map.entry("spring.flyway.clean-disabled","true"),Map.entry("spring.sql.init.mode","never"),
            Map.entry("cinenest.identity.enabled","true"),Map.entry("cinenest.identity.customer.enabled","true"),Map.entry("cinenest.identity.operational-enabled","false"),
            Map.entry("CINENEST_WORKER_MODEL","INSTANCE_CPU"),Map.entry("CINENEST_PUBLIC_ORIGIN","https://pixoralounge.lk"),
            Map.entry("CINENEST_DB_HOST","approved.private.invalid"),Map.entry("CINENEST_DB_USER","restricted_runtime"),Map.entry("CINENEST_DB_PASSWORD","SYNTHETIC_NOT_A_REAL_PASSWORD"),
            Map.entry("CINENEST_DB_URL","jdbc:postgresql://approved.private.invalid:5432/isolated_test?sslmode=verify-full&sslrootcert="+ca)).entrySet())e.setProperty(p.getKey(),p.getValue());
        for(String key:List.of("CINENEST_DEPLOYMENT_APPROVAL_REF","CINENEST_PRIVACY_APPROVAL_REF","CINENEST_RETENTION_APPROVAL_REF","CINENEST_WORKER_APPROVAL_REF"))e.setProperty(key,"SYNTHETIC_TEST_REFERENCE");
        for(String key:List.of("CINENEST_DB_USER_REF","CINENEST_DB_PASSWORD_REF","CINENEST_DB_CA_REF"))e.setProperty(key,"projects/123/secrets/synthetic-only/versions/1");
        return e;
    }
    void denied(MockEnvironment e){assertThatThrownBy(()->ProductionRuntimeConfiguration.validate(e)).isInstanceOf(IllegalStateException.class).hasMessage(ProductionRuntimeConfiguration.DENIED).hasNoCause();}
    @Test void validCustomerAndSeparateStaffConfiguration()throws Exception{
        assertThatCode(()->ProductionRuntimeConfiguration.validate(valid())).doesNotThrowAnyException();
        var e=valid().withProperty("CINENEST_PRODUCTION_REALM","staff").withProperty("cinenest.identity.customer.enabled","false").withProperty("cinenest.identity.operational-enabled","true").withProperty("cinenest.identity.staff-oidc.enabled","true");
        assertThatCode(()->ProductionRuntimeConfiguration.validate(e)).doesNotThrowAnyException();
    }
    @Test void idleStaffModeRequiresExplicitlyDisabledBackgroundWorkers()throws Exception{
        var e=valid().withProperty("CINENEST_PRODUCTION_REALM","staff").withProperty("cinenest.identity.customer.enabled","false").withProperty("cinenest.identity.operational-enabled","true").withProperty("cinenest.identity.staff-oidc.enabled","true").withProperty("CINENEST_WORKER_MODEL","NO_BACKGROUND_WORKERS");
        denied(e);
        for(String key:List.of("cinenest.pricing.publication-worker.enabled","cinenest.booking.worker.enabled","cinenest.booking.extension-reservations.worker-enabled","cinenest.verification.worker-enabled","cinenest.identity.customer.delivery-worker.enabled"))e.setProperty(key,"false");
        assertThatCode(()->ProductionRuntimeConfiguration.validate(e)).doesNotThrowAnyException();
        e.setProperty("cinenest.booking.worker.enabled","true");denied(e);
    }
    @Test void refusesMissingReferencesAndSecretsWithoutPayloadEcho()throws Exception{
        for(String key:List.of("PORT","CINENEST_DB_HOST","CINENEST_DB_USER","CINENEST_DB_PASSWORD","CINENEST_DB_PASSWORD_REF","CINENEST_PRIVACY_APPROVAL_REF","CINENEST_RETENTION_APPROVAL_REF","CINENEST_WORKER_APPROVAL_REF"))denied(valid().withProperty(key,""));
    }
    @Test void refusesUnpinnedOrRelativeCredentialReferences()throws Exception{
        for(String ref:List.of("latest","projects/123/secrets/a/versions/latest","../secret","projects/123/secrets/a/versions/0"))denied(valid().withProperty("CINENEST_DB_CA_REF",ref));
    }
    @Test void preservesRealmIsolation()throws Exception{
        denied(valid().withProperty("cinenest.identity.staff-oidc.enabled","true"));
        denied(valid().withProperty("cinenest.identity.operational-enabled","true"));
        denied(valid().withProperty("CINENEST_PRODUCTION_REALM","combined"));
        denied(valid().withProperty("cinenest.identity.customer.enabled","false"));
    }
    @Test void refusesSyntheticUnknownAndLiveQualificationFlags()throws Exception{
        for(String key:List.of("cinenest.identity.manual.enabled","CINENEST_BANK_LEDGER_ENABLED","cinenest.identity.google.live-execution","cinenest.booking.synthetic-check-in.enabled","cinenest.future.enabled","cinenest.rooms.turnover.synthetic-checklist","cinenest.bank.qualification.staff"))denied(valid().withProperty(key,"true"));
    }
    @Test void refusesMixedProfilesAndIdlePollingClaims()throws Exception{
        for(String profile:List.of("cloud-run","customer-qualification","local-synthetic")){var e=valid();e.setActiveProfiles("production",profile);denied(e);}
        for(String model:List.of("REQUEST_CPU","AUTHENTICATED_WAKEUP",""))denied(valid().withProperty("CINENEST_WORKER_MODEL",model));
    }
    @Test void refusesAutomaticSchemaMutationAndAdministrativeUsers()throws Exception{
        denied(valid().withProperty("spring.flyway.enabled","true"));denied(valid().withProperty("spring.sql.init.mode","always"));denied(valid().withProperty("spring.flyway.clean-disabled","false"));
        for(String user:List.of("postgres","fixture_owner","cine-nest-2026","cinenest_qualification_migrator"))denied(valid().withProperty("CINENEST_DB_USER",user));
    }
    @Test void refusesTlsFallbackCredentialsHostDriftAndDuplicateOptions()throws Exception{
        for(String url:List.of("jdbc:postgresql://approved.private.invalid:5432/isolated_test?sslmode=require","jdbc:postgresql://user:private@approved.private.invalid:5432/isolated_test?sslmode=verify-full","jdbc:postgresql://other.invalid:5432/isolated_test?sslmode=verify-full","jdbc:postgresql://approved.private.invalid:5432/postgres?sslmode=verify-full","jdbc:postgresql://approved.private.invalid:5432/isolated_test?sslmode=verify-full&sslmode=disable"))denied(valid().withProperty("CINENEST_DB_URL",url));
        var e=valid();Files.delete(temp.resolve("ca.pem"));denied(e);
    }
    @Test void refusesUnsafePortsPoolAndOrigins()throws Exception{
        for(var pair:Map.of("PORT","80","CINENEST_DB_POOL_MAX","33","CINENEST_BIND_ADDRESS","public.invalid").entrySet())denied(valid().withProperty(pair.getKey(),pair.getValue()));
        for(String origin:List.of("http://pixoralounge.lk","https://user:secret@pixoralounge.lk","https://pixoralounge.lk/?private=value","https://pixoralounge.lk:8443"))denied(valid().withProperty("CINENEST_PUBLIC_ORIGIN",origin));
    }
    Flyway schema(String version,int applied,int pending){
        var f=mock(Flyway.class);var info=mock(MigrationInfoService.class);var current=mock(MigrationInfo.class);when(f.info()).thenReturn(info);
        if(version!=null){when(current.getVersion()).thenReturn(org.flywaydb.core.api.MigrationVersion.fromVersion(version));when(info.current()).thenReturn(current);}
        when(info.applied()).thenReturn(new MigrationInfo[applied]);when(info.pending()).thenReturn(new MigrationInfo[pending]);return f;
    }
    @Test void validatesExactInactiveV48OrV49WithoutMigrationOrCleaning(){
        var f=schema("48",47,0);ProductionRuntimeConfiguration.schema(f);verify(f).validate();verify(f,never()).migrate();verify(f,never()).clean();verify(f,never()).repair();
        for(var f2:List.of(schema(null,0,0),schema("45",44,3),schema("48",46,0),schema("49",47,0),schema("49",48,1),schema("50",49,0),schema("48",47,1)))assertThatThrownBy(()->ProductionRuntimeConfiguration.schema(f2)).hasMessage(ProductionRuntimeConfiguration.DENIED);
    }
    @Test void schemaChecksumFailurePropagatesWithoutMutation(){var f=schema("48",47,0);doThrow(new IllegalStateException("checksum mismatch")).when(f).validate();assertThatThrownBy(()->ProductionRuntimeConfiguration.schema(f)).hasMessage("checksum mismatch");verify(f,never()).migrate();}
    @Test void runtimeAuthorityAndTlsFailureAreRedacted()throws Exception{
        for(boolean elevated:List.of(false,true))for(boolean ssl:List.of(false,true)){
            var source=mock(javax.sql.DataSource.class);var connection=mock(java.sql.Connection.class);var statement=mock(java.sql.Statement.class);var rows=mock(java.sql.ResultSet.class);
            when(source.getConnection()).thenReturn(connection);when(connection.createStatement()).thenReturn(statement);when(statement.executeQuery(anyString())).thenReturn(rows);when(rows.next()).thenReturn(true,false);when(rows.getBoolean(1)).thenReturn(elevated);when(rows.getBoolean(2)).thenReturn(ssl);
            if(!elevated&&ssl)assertThatCode(()->ProductionRuntimeConfiguration.runtimeRole(source)).doesNotThrowAnyException();else assertThatThrownBy(()->ProductionRuntimeConfiguration.runtimeRole(source)).hasMessage(ProductionRuntimeConfiguration.DENIED).hasNoCause();
            verify(statement).setQueryTimeout(5);verify(statement).close();verify(connection).close();
        }
        var broken=mock(javax.sql.DataSource.class);when(broken.getConnection()).thenThrow(new java.sql.SQLException("PRIVATE_SENTINEL"));assertThatThrownBy(()->ProductionRuntimeConfiguration.runtimeRole(broken)).hasMessage(ProductionRuntimeConfiguration.DENIED).hasNoCause();
    }
    @Test void readinessFailureIsRedactedAndLivenessDoesNotReadTheDatabase()throws Exception{
        var flyway=schema("48",47,0);var source=mock(javax.sql.DataSource.class);when(source.getConnection()).thenThrow(new java.sql.SQLException("PRIVATE_HEALTH_SENTINEL"));
        var type=Class.forName("com.cinenest.foundation.internal.ProductionRuntimeConfiguration$ProductionHealth");var constructor=type.getDeclaredConstructor(Flyway.class,javax.sql.DataSource.class);constructor.setAccessible(true);var controller=constructor.newInstance(flyway,source);
        var ready=type.getDeclaredMethod("ready");ready.setAccessible(true);var response=(org.springframework.http.ResponseEntity<?>)ready.invoke(controller);
        assertThat(response.getStatusCode().value()).isEqualTo(503);assertThat(response.getBody()).isEqualTo(Map.of("status","DOWN"));assertThat(response.toString()).doesNotContain("PRIVATE_HEALTH_SENTINEL");
        clearInvocations(flyway,source);var live=type.getDeclaredMethod("live");live.setAccessible(true);assertThat(((org.springframework.http.ResponseEntity<?>)live.invoke(controller)).getStatusCode().value()).isEqualTo(200);verifyNoInteractions(flyway,source);
    }
    @Test void foundationDoesNotImportOwnerModuleInternals()throws Exception{
        String s=Files.readString(Path.of("src/main/java/com/cinenest/foundation/internal/ProductionRuntimeConfiguration.java"));
        assertThat(s).doesNotContain("com.cinenest.identity.internal","com.cinenest.payments.internal","CREATE ROLE","GRANT ","ALTER ROLE","pg_authid","rolpassword");
        assertThat(s).contains("pg_has_role","elevated.oid,current_database()","pg_stat_ssl","current_user<>session_user");
    }
    MockEnvironment eventDriven()throws Exception{
        var e=valid().withProperty("CINENEST_WORKER_MODEL","EVENT_DRIVEN").withProperty("cinenest.deferred.enabled","true")
            .withProperty("CINENEST_TASK_QUEUE","projects/project-cinenest/locations/us-east1/queues/qualification")
            .withProperty("CINENEST_TASK_ORIGIN","https://cinenest-123.us-east1.run.app")
            .withProperty("CINENEST_TASK_IDENTITY","queue-worker@project-cinenest.iam.gserviceaccount.com");
        for(String key:List.of("cinenest.pricing.publication-worker.enabled","cinenest.booking.worker.enabled","cinenest.booking.extension-reservations.worker-enabled","cinenest.verification.worker-enabled","cinenest.identity.customer.delivery-worker.enabled","cinenest.notifications.worker-enabled","cinenest.bank.worker-enabled","cinenest.bank.ledger.worker-enabled","cinenest.access.worker-enabled","cinenest.iot.worker-enabled"))e.setProperty(key,"false");
        for(String key:List.of("CINENEST_SERVERLESS_QUALIFICATION_REF","CINENEST_DB_NETWORK_APPROVAL_REF","CINENEST_ORIGIN_SECURITY_APPROVAL_REF"))e.setProperty(key,"SYNTHETIC_REFERENCE_NOT_RELEASE_AUTHORITY");
        return e;
    }
    @Test void explicitEventModeRequiresEveryPollingFlagOff()throws Exception{
        assertThatCode(()->ProductionRuntimeConfiguration.validate(eventDriven())).doesNotThrowAnyException();
        for(String key:List.of("cinenest.pricing.publication-worker.enabled","cinenest.booking.worker.enabled","cinenest.booking.extension-reservations.worker-enabled","cinenest.verification.worker-enabled","cinenest.identity.customer.delivery-worker.enabled","cinenest.notifications.worker-enabled","cinenest.bank.worker-enabled","cinenest.bank.ledger.worker-enabled","cinenest.access.worker-enabled","cinenest.iot.worker-enabled"))denied(eventDriven().withProperty(key,"true"));
    }
    @Test void refusesImplicitEventModeAndMissingProviderSecurityReferences()throws Exception{
        denied(valid().withProperty("cinenest.deferred.enabled","true"));
        denied(eventDriven().withProperty("cinenest.deferred.enabled","false"));
        denied(eventDriven().withProperty("CINENEST_DB_POOL_MAX","3"));
        for(String ref:List.of("CINENEST_SERVERLESS_QUALIFICATION_REF","CINENEST_DB_NETWORK_APPROVAL_REF","CINENEST_ORIGIN_SECURITY_APPROVAL_REF"))denied(eventDriven().withProperty(ref,""));
        denied(eventDriven().withProperty("CINENEST_TASK_IDENTITY","queue-worker@other-project.iam.gserviceaccount.com"));
    }
    @Test void exactV49IsSeparateFromPreservedLegacySchemaAndNeverMigrates(){
        var f=schema("49",48,0);ProductionRuntimeConfiguration.schema(f,true);
        verify(f).validate();verify(f,never()).migrate();verify(f,never()).clean();verify(f,never()).repair();
        for(var bad:List.of(schema("48",47,0),schema("49",47,0),schema("49",48,1),schema("50",49,0)))assertThatThrownBy(()->ProductionRuntimeConfiguration.schema(bad,true)).hasMessage(ProductionRuntimeConfiguration.DENIED);
        ProductionRuntimeConfiguration.schema(f,false); // V49 readiness does not authorize or enable deferred workers.
    }

}
