package com.cinenest;

import com.cinenest.identity.internal.CustomerCredentialConfiguration;
import com.cinenest.identity.internal.CustomerCredentialPostgresTest;
import com.nimbusds.jose.util.JSONObjectUtils;
import com.sun.net.httpserver.HttpServer;
import java.io.*;
import java.net.*;
import java.net.http.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.*;
import java.security.cert.CertificateFactory;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.*;
import javax.net.ssl.*;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.condition.EnabledIfEnvironmentVariable;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.context.ConfigurableApplicationContext;
import org.springframework.context.annotation.*;
import org.springframework.core.env.Environment;
import org.springframework.test.context.*;
import org.springframework.test.annotation.DirtiesContext;
import org.springframework.test.util.ReflectionTestUtils;
import static org.assertj.core.api.Assertions.*;

/** Genuine HTTPS backend + restricted PostgreSQL role. Delivery is explicitly test-owned, not email. */
@EnabledIfEnvironmentVariable(named="CINENEST_TRUSTED_BANK_RUN",matches="/tmp/cinenest-customer-credential-[^/]+")
@SpringBootTest(classes={CineNestApplication.class,BookingCinemaJourneyIT.ProtectedTestConfiguration.class},webEnvironment=SpringBootTest.WebEnvironment.RANDOM_PORT,properties={"spring.datasource.hikari.maximum-pool-size=5","spring.datasource.hikari.minimum-idle=0","server.ssl.enabled=true"})
@ActiveProfiles({"customer-qualification","trusted-bank-qualification"})
@DirtiesContext(classMode=DirtiesContext.ClassMode.AFTER_CLASS)
@TestInstance(TestInstance.Lifecycle.PER_CLASS)
class BookingCinemaJourneyIT {
    static CustomerCredentialPostgresTest.Fixture fixture;
    static TrustedBankPostgresTest.Fixture bank;
    static BookingCinemaIntegrationTest.Fixture cinema;
    static final UUID ROOM=UUID.randomUUID(),PACKAGE=UUID.randomUUID(),VERSION=UUID.randomUUID(),COMMERCIAL_POLICY=UUID.randomUUID(),OPERATIONS=UUID.randomUUID(),ADMISSION=UUID.randomUUID(),CLEANER=UUID.randomUUID(),REVIEWER=UUID.randomUUID(),GUEST_REVIEWER=UUID.randomUUID();
    static String POLICY_HASH;
    static java.time.Instant SESSION_START;
    static final java.time.Instant EVIDENCE_UNTIL=java.time.Instant.now().plusSeconds(1500);

    static final SyntheticOidcIssuer STAFF_ISSUER=new SyntheticOidcIssuer();
    static final UUID MOVEMENT=UUID.randomUUID();
    static final java.time.Instant FIXTURE_CREDITED_AT=java.time.Instant.now().minusSeconds(2);
    ConfigurableApplicationContext staffContext;
    @Autowired ConfigurableApplicationContext context;@Autowired Environment env;
    HttpServer control;ExecutorService controlExecutor;String controlKey;Path run;
    @DynamicPropertySource static void properties(DynamicPropertyRegistry p)throws Exception{
        BookingCinemaIntegrationTest.sqlAdmission();cinema=new BookingCinemaIntegrationTest.Fixture();bank=cinema.bank;fixture=cinema.identity;
        bank.staff(bank.verifier,"bank-verifier",STAFF_ISSUER.issuer(),"bank.trusted.ingest","bank.trusted.verify","bank.trusted.read","bank.trusted.evidence.read");
        bank.staff(bank.allocator,"bank-allocator",STAFF_ISSUER.issuer(),"bank.trusted.allocate","bank.trusted.read","bank.trusted.refund.reserve","bank.trusted.reconcile");
        bank.staff(OPERATIONS,"operations",STAFF_ISSUER.issuer(),"operations.synthetic.read","operations.synthetic.assign","operations.synthetic.handoff.retry","operations.synthetic.record");
        bank.staff(ADMISSION,"admission",STAFF_ISSUER.issuer(),"booking.cinema.read","guest.cinema.read","guest.cinema.admission.read","guest.cinema.check-in","booking.cinema.session.read","booking.cinema.session.start","booking.cinema.session.checkout","operations.synthetic.read","operations.synthetic.record","operations.synthetic.handoff.retry","operations.synthetic.assign");
        bank.staff(CLEANER,"cleaner",STAFF_ISSUER.issuer(),"operations.synthetic.read","operations.synthetic.record","operations.synthetic.review");
        bank.staff(REVIEWER,"turnover-reviewer",STAFF_ISSUER.issuer(),"operations.synthetic.read","operations.synthetic.review");
        bank.staff(GUEST_REVIEWER,"guest-reviewer",STAFF_ISSUER.issuer(),"booking.cinema.read","guest.cinema.read","guest.eligibility.review");
        seedCatalog();
        p.add("cinenest.booking.journey.enabled",()->true);p.add("cinenest.booking.holds.enabled",()->true);p.add("cinenest.booking.holds.ttl-seconds",()->600);p.add("cinenest.booking.holds.rate-count",()->100);p.add("cinenest.booking.holds.rate-seconds",()->60);p.add("cinenest.booking.holds.approval-reference",()->"SYNTHETIC_TEST_ONLY");p.add("cinenest.commercial.operational.enabled",()->true);p.add("cinenest.commercial.operational.issuance-enabled",()->true);
        p.add("cinenest.bank.trusted.enabled",()->true);
        p.add("spring.flyway.enabled",()->false);p.add("spring.sql.init.mode",()->"never");p.add("spring.datasource.url",()->fixture.url);p.add("spring.datasource.username",()->fixture.user);p.add("spring.datasource.password",()->fixture.password);
        p.add("cinenest.identity.enabled",()->true);p.add("cinenest.identity.customer.enabled",()->true);p.add("cinenest.identity.session-timeout-seconds",()->120);
        p.add("cinenest.identity.customer.policy-revision",()->"TEST_POLICY_V1");p.add("cinenest.identity.customer.privacy-revision",()->"TEST_PRIVACY_V1");p.add("cinenest.identity.customer.delivery-revision",()->"TEST_DELIVERY_V1");p.add("cinenest.identity.customer.address-policy",()->"ASCII_CASEFOLD_V1");
        p.add("cinenest.identity.customer.capability-seconds",()->900);p.add("cinenest.identity.customer.attempt-limit",()->100);p.add("cinenest.identity.customer.window-seconds",()->60);p.add("cinenest.identity.customer.hash-concurrency",()->2);p.add("cinenest.identity.customer.registration-seconds",()->3600);p.add("cinenest.identity.customer.resend-cooldown-seconds",()->1);p.add("cinenest.identity.customer.delivery-worker.enabled",()->false);
        p.add("server.ssl.key-store",()->Path.of(System.getenv("CINENEST_CUSTOMER_TLS_P12")).toUri().toString());p.add("server.ssl.key-store-password",()->System.getenv("CINENEST_CUSTOMER_TLS_PASSWORD"));p.add("server.ssl.key-store-type",()->"PKCS12");
    }
    static Object construct(String name,Object... args){try{Class<?> c=Class.forName(name);for(var constructor:c.getDeclaredConstructors())if(constructor.getParameterCount()==args.length){constructor.setAccessible(true);try{return constructor.newInstance(args);}catch(IllegalArgumentException mismatch){/* Different overload;try next. */}}throw new IllegalStateException("Fixture constructor unavailable");}catch(ReflectiveOperationException e){throw new IllegalStateException("Fixture construction unavailable",e);}}
    static Object commercialEvidence(){return construct("com.cinenest.pricing.internal.OperationalCommercialAuthority$Evidence","cinema-qualification",1L,"c".repeat(64),EVIDENCE_UNTIL);}
    static Object commercialAuthority(){try{
        var type=Class.forName("com.cinenest.pricing.internal.OperationalCommercialAuthority");
        return java.lang.reflect.Proxy.newProxyInstance(type.getClassLoader(),new Class<?>[]{type},(proxy,method,args)->switch(method.getName()){
            case "qualificationOnly"->true;
            case "verifyRevocations"->commercialEvidence();
            case "verify"->{Object expected=construct("com.cinenest.pricing.internal.OperationalCommercialAuthority$Scope",bank.venue,ROOM,VERSION,COMMERCIAL_POLICY,1L,POLICY_HASH);if(!expected.equals(args[0]))throw new IllegalStateException("Synthetic commercial scope differs");yield commercialEvidence();}
            case "toString"->"SYNTHETIC_TEST_ONLY_COMMERCIAL_AUTHORITY";
            case "hashCode"->System.identityHashCode(proxy);
            case "equals"->proxy==args[0];
            default->throw new IllegalStateException("Unsupported fixture authority method");
        });
    }catch(ClassNotFoundException e){throw new IllegalStateException(e);}}
    @SuppressWarnings("unchecked") static void seedCatalog()throws Exception{
        var metadataDataSource=new org.springframework.jdbc.datasource.DriverManagerDataSource(fixture.url,fixture.migrator,fixture.migrationPassword);var db=org.springframework.jdbc.core.simple.JdbcClient.create(metadataDataSource);SESSION_START=java.time.Instant.now().plusSeconds(240).truncatedTo(java.time.temporal.ChronoUnit.MINUTES);UUID minimum=UUID.randomUUID();
        db.sql("INSERT INTO cinenest_rooms.venue(venue_id,code,display_name,timezone,cleaning_buffer_minutes,enabled) VALUES(:v,:code,'CineNest Main Branch (DEMO) SYNTHETIC_TEST_ONLY','Asia/Colombo',15,true)").param("v",bank.venue).param("code","CINEMA_"+bank.venue.toString().replace("-","").toUpperCase(java.util.Locale.ROOT)).update();
        db.sql("INSERT INTO cinenest_rooms.room(room_id,venue_id,code,name,capacity,enabled) VALUES(:r,:v,'PRIVATE_01','Private Cinema Room 01 SYNTHETIC_TEST_ONLY',5,true)").param("r",ROOM).param("v",bank.venue).update();
        for(int day=1;day<=7;day++)db.sql("INSERT INTO cinenest_rooms.venue_operating_window VALUES(:v,:d,0,1440)").param("v",bank.venue).param("d",day).update();
        db.sql("INSERT INTO cinenest_rooms.minimum_session_policy(policy_id,venue_id,revision,minimum_minutes,effective_from,approval_reference,approved_by) VALUES(:m,:v,1,180,clock_timestamp()-interval '1 day','SYNTHETIC_TEST_ONLY_NOT_SITE_APPROVAL',:a)").param("m",minimum).param("v",bank.venue).param("a",OPERATIONS).update();
        db.sql("INSERT INTO cinenest_pricing.package(package_id,venue_id,code) VALUES(:p,:v,'CINEMA_DEMO')").param("p",PACKAGE).param("v",bank.venue).update();
        var snapshot=new LinkedHashMap<String,Object>();snapshot.put("name","CineNest 180 minute package SYNTHETIC_TEST_ONLY");snapshot.put("description","Synthetic configuration;not an approved commercial tariff");snapshot.put("currency","LKR");snapshot.put("minimumMinutes",180);snapshot.put("includedMinutes",180);snapshot.put("maximumMinutes",360);snapshot.put("extensionsEnabled",true);snapshot.put("extensionStepMinutes",60);snapshot.put("extensionPriceMinor","100000");snapshot.put("basePriceMinor","250000");snapshot.put("includedGuests",4);snapshot.put("maximumGuests",5);snapshot.put("extraGuestPriceMinor","80000");snapshot.put("roomIds",List.of(ROOM.toString()));snapshot.put("options",List.of());
        var publication=new HashMap<String,Object>();publication.put("publicationId",UUID.randomUUID());publication.put("versionId",VERSION);publication.put("packageId",PACKAGE);publication.put("sourceRevision",0L);publication.put("contentHash","b".repeat(64));publication.put("snapshot",snapshot);publication.put("policyRefs",Map.of());publication.put("authorId",OPERATIONS);publication.put("publisherId",REVIEWER);publication.put("reason","SYNTHETIC_TEST_ONLY catalog setup");publication.put("timezone","Asia/Colombo");publication.put("state","ACTIVE");publication.put("idempotencyKey",UUID.randomUUID());publication.put("requestHash","b".repeat(64));publication.put("salesFrom",java.time.Instant.now().minusSeconds(60).toString());publication.put("salesTo",java.time.Instant.now().plusSeconds(86400).toString());publication.put("sessionFrom",java.time.Instant.now().minusSeconds(60).toString());publication.put("sessionTo",java.time.Instant.now().plusSeconds(172800).toString());publication.put("localDates",Map.of());
        Object publications=construct("com.cinenest.pricing.internal.JdbcPublicationRepository",db);ReflectionTestUtils.invokeMethod(publications,"insert",publication);
        // Immutable synthetic specialist/policy setup;not a customer command,staff appointment or real approval.
        UUID author=UUID.randomUUID(),grant=UUID.randomUUID();db.sql("INSERT INTO cinenest_identity.account(account_id,synthetic,eligibility,revision) VALUES(:a,true,'ELIGIBLE',0)").param("a",author).update();db.sql("INSERT INTO cinenest_identity.account_scope VALUES(:a,:v)").param("a",author).param("v",bank.venue).update();db.sql("INSERT INTO cinenest_identity.access_grant(grant_id,account_id,permission,scope_kind,venue_id,state,valid_from,valid_until,revision) VALUES(:g,:a,'commercial.policy.edit','VENUE',:v,'ACTIVE',clock_timestamp()-interval '1 minute',clock_timestamp()+interval '30 minutes',0)").param("g",grant).param("a",author).param("v",bank.venue).update();
        Class<?> fixtureType=Class.forName("com.cinenest.pricing.internal.CommercialPolicyActivationPostgresTest");var terms=(Map<String,Object>)ReflectionTestUtils.invokeMethod(fixtureType,"document");terms.put("effectiveFromProposal",java.time.Instant.now().minusSeconds(60).toString());terms.put("effectiveUntilProposal",java.time.Instant.now().plusSeconds(86400).toString());
        Object document=ReflectionTestUtils.invokeMethod(Class.forName("com.cinenest.pricing.internal.CommercialPolicyDraftRules"),"document",terms);
        Object writer=construct("com.cinenest.pricing.internal.JdbcCommercialPolicyDraftRepository",db);var policyGrant=new com.cinenest.identity.ScopedAuthorization.MatchedGrant(author,0,0,bank.venue,grant,0,"commercial.policy.edit");
        var ds=metadataDataSource;var tx=new org.springframework.transaction.support.TransactionTemplate(new org.springframework.jdbc.datasource.DataSourceTransactionManager(ds));
        tx.executeWithoutResult(status->ReflectionTestUtils.invokeMethod(writer,"write",policyGrant,COMMERCIAL_POLICY,PACKAGE,UUID.randomUUID(),"CREATE",0L,"a".repeat(64),"SYNTHETIC_TEST_ONLY policy fixture",document,null));
        POLICY_HASH=db.sql("SELECT content_hash FROM cinenest_pricing.commercial_policy_revision WHERE policy_id=:p").param("p",COMMERCIAL_POLICY).query(String.class).single();
        Object repository=construct("com.cinenest.pricing.internal.JdbcOperationalCommercialRepository",db);Object evidence=commercialEvidence();Object scope=construct("com.cinenest.pricing.internal.OperationalCommercialAuthority$Scope",bank.venue,ROOM,VERSION,COMMERCIAL_POLICY,1L,POLICY_HASH);
        tx.executeWithoutResult(status->{ReflectionTestUtils.invokeMethod(repository,"acceptRevocations",evidence);ReflectionTestUtils.invokeMethod(repository,"insertActivation",policyGrant,scope,java.time.Instant.now().minusSeconds(60),java.time.Instant.now().plusSeconds(86400),evidence,UUID.randomUUID(),"a".repeat(64),true);});
        for(String schema:List.of("cinenest_pricing","cinenest_rooms","cinenest_booking","cinenest_verification"))db.sql("GRANT USAGE ON SCHEMA "+schema+" TO "+fixture.user).update();
        for(String table:List.of("package","package_version","package_version_room","package_version_option","package_publication","operational_policy_activation","commercial_policy_draft","commercial_policy_revision","accepted_bank_terms_revocation"))db.sql("GRANT SELECT ON cinenest_pricing."+table+" TO "+fixture.user).update();
        db.sql("GRANT SELECT ON cinenest_pricing.service_definition,cinenest_pricing.service_rate_version TO "+fixture.user).update();
        db.sql("GRANT UPDATE(service_id) ON cinenest_pricing.service_definition TO "+fixture.user).update();db.sql("GRANT UPDATE(rate_version_id) ON cinenest_pricing.service_rate_version TO "+fixture.user).update();
        fixture.jdbc.sql("SELECT s.service_id FROM cinenest_pricing.service_definition s JOIN cinenest_pricing.service_rate_version r USING(service_id) WHERE s.venue_id=:v AND s.approved=TRUE FOR SHARE OF s,r").param("v",bank.venue).query(UUID.class).list();
        for(String table:List.of("operational_quote","operational_quote_audit","operational_revocation_observation"))db.sql("GRANT SELECT,INSERT ON cinenest_pricing."+table+" TO "+fixture.user).update();
        db.sql("GRANT INSERT ON cinenest_pricing.accepted_bank_terms TO "+fixture.user).update();
        for(String table:List.of("venue","room","venue_operating_window","minimum_session_policy","room_facility","room_image"))db.sql("GRANT SELECT ON cinenest_rooms."+table+" TO "+fixture.user).update();
        assertThat(fixture.jdbc.sql("SELECT has_table_privilege(current_user,'cinenest_rooms.room_image','SELECT')").query(Boolean.class).single()).isTrue();
        db.sql("GRANT INSERT ON cinenest_rooms.configuration_audit TO "+fixture.user).update();
        assertThat(fixture.jdbc.sql("SELECT has_table_privilege(current_user,'cinenest_rooms.configuration_audit','INSERT')").query(Boolean.class).single()).isTrue();
        for(String denied:List.of("UPDATE","DELETE","TRUNCATE"))assertThat(fixture.jdbc.sql("SELECT has_table_privilege(current_user,'cinenest_rooms.configuration_audit',:permission)").param("permission",denied).query(Boolean.class).single()).isFalse();
        db.sql("GRANT INSERT ON cinenest_booking.staff_booking_read_audit TO "+fixture.user).update();
        assertThat(fixture.jdbc.sql("SELECT has_table_privilege(current_user,'cinenest_booking.staff_booking_read_audit','INSERT')").query(Boolean.class).single()).isTrue();
        for(String table:List.of("reservation_hold","inventory_block","hold_policy","inventory_command","inventory_audit"))db.sql("GRANT SELECT,INSERT ON cinenest_booking."+table+" TO "+fixture.user).update();
        db.sql("GRANT UPDATE(package_id) ON cinenest_pricing.package TO "+fixture.user).update();db.sql("GRANT UPDATE(policy_id) ON cinenest_pricing.commercial_policy_draft TO "+fixture.user).update();db.sql("GRANT UPDATE(version) ON cinenest_rooms.room TO "+fixture.user).update();db.sql("GRANT UPDATE(booking_id) ON cinenest_booking.trusted_bank_booking TO "+fixture.user).update();
        for(String table:List.of("turnover_case","turnover_entry","turnover_receipt","turnover_audit","cinema_turnover_case","cinema_turnover_entry","cinema_turnover_receipt","cinema_turnover_audit"))db.sql("GRANT SELECT,INSERT ON cinenest_rooms."+table+" TO "+fixture.user).update();db.sql("GRANT UPDATE(state,assignee_id,acknowledged_by,revision,updated_at) ON cinenest_rooms.turnover_case,cinenest_rooms.cinema_turnover_case TO "+fixture.user).update();
    }

    @TestConfiguration(proxyBeanMethods=false)
    @org.springframework.boot.autoconfigure.condition.ConditionalOnProperty(name="cinenest.identity.customer.enabled",havingValue="true")
    static class ProtectedTestConfiguration {
        @Bean static org.springframework.beans.factory.config.BeanFactoryPostProcessor cinemaAuthority(){return factory->factory.registerSingleton("cinemaQualificationAuthority",commercialAuthority());}

        @Bean com.cinenest.payments.internal.TrustedBankConfiguration.KeySource bankKeys(){return new com.cinenest.payments.internal.TrustedBankConfiguration.KeySource(){public String version(){return "SYNTHETIC_TEST_ONLY_V1";}public byte[] key(){byte[] k=new byte[32];Arrays.fill(k,(byte)42);return k;}};}
        @Bean com.cinenest.payments.internal.TrustedBankEvidenceGateway protectedBankSource(){return new com.cinenest.payments.internal.TrustedBankEvidenceGateway(){
            public boolean qualified(){return true;}public boolean qualificationOnly(){return true;}
            public Optional<Scope> current(UUID venue){if(!venue.equals(bank.venue))return Optional.empty();var now=bank.owner.sql("SELECT clock_timestamp()").query(java.time.OffsetDateTime.class).single().toInstant();return Optional.of(new Scope(bank.venue,bank.account,bank.source,1,1,bank.policy,bank.privacy,now.minusSeconds(60),now.plusSeconds(600),"LKR","SYNTHETIC_TEST_ONLY — DO NOT TRANSFER REAL MONEY",540,3600,100,true,true));}
            public Optional<Movement> fetch(UUID venue,UUID id){if(!venue.equals(bank.venue)||!id.equals(MOVEMENT))return Optional.empty();var now=bank.owner.sql("SELECT clock_timestamp()").query(java.time.OffsetDateTime.class).single().toInstant();return Optional.of(new Movement(id,venue,bank.account,bank.source,1,1,330000,"LKR",FIXTURE_CREDITED_AT,UUID.nameUUIDFromBytes(id.toString().getBytes(java.nio.charset.StandardCharsets.US_ASCII)),"b".repeat(64)));}
        };}
        @Bean CustomerCredentialConfiguration.KeySource testKeys(){return fixture::keys;}
        @Bean CustomerCredentialConfiguration.DeliveryGateway privateMailbox(){return new CustomerCredentialConfiguration.DeliveryGateway(){
            public boolean qualified(){return true;}public boolean qualificationOnly(){return true;}
            public CustomerCredentialConfiguration.DeliveryStatus send(CustomerCredentialConfiguration.DeliveryMessage message){fixture.mailbox().put(message.address()+":"+message.purpose(),message);return CustomerCredentialConfiguration.DeliveryStatus.ACCEPTED;}
        };}
    }
    static final class StaffContextInitializer implements org.springframework.context.ApplicationContextInitializer<ConfigurableApplicationContext> {
        private final Map<String,Object> properties;
        StaffContextInitializer(Map<String,Object> properties){this.properties=Map.copyOf(properties);}
        @Override public void initialize(ConfigurableApplicationContext c){
            c.getEnvironment().getPropertySources().addFirst(new org.springframework.core.env.MapPropertySource("ownedBankStaffFixture",properties));
            c.getBeanFactory().registerSingleton("bankQualificationTypeExclusion",new QualificationTypeExclusion());
        }
    }
    static final class QualificationTypeExclusion extends org.springframework.boot.context.TypeExcludeFilter {
        @Override public boolean match(org.springframework.core.type.classreading.MetadataReader reader,org.springframework.core.type.classreading.MetadataReaderFactory factory){var a=reader.getAnnotationMetadata();return a.hasAnnotation("org.springframework.boot.test.context.TestConfiguration")||a.hasMetaAnnotation("org.springframework.boot.test.context.TestComponent");}
        @Override public boolean equals(Object other){return other instanceof QualificationTypeExclusion;}
        @Override public int hashCode(){return QualificationTypeExclusion.class.hashCode();}
    }
    @TestConfiguration(proxyBeanMethods=false)
    @org.springframework.boot.autoconfigure.condition.ConditionalOnProperty(name="cinenest.bank.qualification.staff",havingValue="true")
    static class ProtectedBankOnlyConfiguration {
        @Bean static org.springframework.beans.factory.config.BeanFactoryPostProcessor cinemaAuthority(){return factory->factory.registerSingleton("cinemaQualificationAuthority",commercialAuthority());}
        @Bean com.cinenest.identity.ScopedAuthorization.GuestEvidence.Trust guestEvidenceTrust(){return (reference,scope,guest)->scope.qualificationOnly()&&scope.venue().equals(bank.venue)&&reference.equals("SYNTHETIC_TEST_ONLY_"+guest)?Optional.of(new com.cinenest.identity.ScopedAuthorization.GuestEvidence.Evidence(reference,true,EVIDENCE_UNTIL)):Optional.empty();}

        @Bean com.cinenest.payments.internal.TrustedBankConfiguration.KeySource bankKeys(){return new ProtectedTestConfiguration().bankKeys();}
        @Bean com.cinenest.payments.internal.TrustedBankEvidenceGateway protectedBankSource(){return new ProtectedTestConfiguration().protectedBankSource();}
    }
    SSLContext trust()throws Exception{var ca=CertificateFactory.getInstance("X.509").generateCertificate(Files.newInputStream(Path.of(System.getenv("CINENEST_CUSTOMER_CA"))));var store=KeyStore.getInstance(KeyStore.getDefaultType());store.load(null,null);store.setCertificateEntry("owned-test-ca",ca);var managers=TrustManagerFactory.getInstance(TrustManagerFactory.getDefaultAlgorithm());managers.init(store);var ssl=SSLContext.getInstance("TLS");ssl.init(null,managers.getTrustManagers(),null);return ssl;}
    @BeforeAll void startControl()throws Exception{
        var staffProperties=new HashMap<String,Object>();
        staffProperties.put("cinenest.bank.qualification.staff",true);staffProperties.put("server.port",0);staffProperties.put("server.ssl.enabled",true);staffProperties.put("server.ssl.key-store",Path.of(System.getenv("CINENEST_CUSTOMER_TLS_P12")).toUri().toString());staffProperties.put("server.ssl.key-store-password",System.getenv("CINENEST_CUSTOMER_TLS_PASSWORD"));staffProperties.put("server.ssl.key-store-type","PKCS12");
        staffProperties.put("spring.datasource.url",fixture.url);staffProperties.put("spring.datasource.username",fixture.user);staffProperties.put("spring.datasource.password",fixture.password);staffProperties.put("spring.datasource.hikari.maximum-pool-size",3);staffProperties.put("spring.datasource.hikari.minimum-idle",0);staffProperties.put("spring.flyway.enabled",false);staffProperties.put("spring.sql.init.mode","never");staffProperties.put("cinenest.bank.trusted.enabled",true);
        staffProperties.put("cinenest.identity.enabled",true);staffProperties.put("cinenest.identity.customer.enabled",false);staffProperties.put("cinenest.identity.operational-enabled",true);staffProperties.put("cinenest.identity.session-timeout-seconds",120);staffProperties.put("cinenest.identity.issuer",STAFF_ISSUER.issuer());staffProperties.put("cinenest.identity.authorization-uri",STAFF_ISSUER.issuer()+"/authorize");staffProperties.put("cinenest.identity.token-uri",STAFF_ISSUER.issuer()+"/token");staffProperties.put("cinenest.identity.jwk-set-uri",STAFF_ISSUER.issuer()+"/jwks");staffProperties.put("cinenest.identity.client-id",STAFF_ISSUER.clientId);staffProperties.put("cinenest.identity.client-secret",STAFF_ISSUER.clientSecret);
        staffProperties.put("cinenest.identity.customer.policy-revision","TEST_POLICY_V1");staffProperties.put("cinenest.identity.customer.privacy-revision","TEST_PRIVACY_V1");staffProperties.put("cinenest.identity.customer.delivery-revision","TEST_DELIVERY_V1");
        staffProperties.put("cinenest.booking.staff-read.enabled",true);
        staffProperties.put("cinenest.booking.journey.enabled",true);staffProperties.put("cinenest.commercial.operational.enabled",true);staffProperties.put("cinenest.commercial.operational.issuance-enabled",true);staffProperties.put("cinenest.rooms.turnover.enabled",true);staffProperties.put("cinenest.rooms.turnover.synthetic-checklist","SYNTHETIC_CINEMA_V1:CLEAN,EXIT_CLEAR");
        staffContext=new org.springframework.boot.builder.SpringApplicationBuilder(CineNestApplication.class,ProtectedBankOnlyConfiguration.class).profiles("trusted-bank-qualification").properties(staffProperties).initializers(new StaffContextInitializer(staffProperties)).run();
        run=Path.of(System.getenv("CINENEST_CUSTOMER_RUN"));controlKey=System.getenv("CINENEST_CUSTOMER_CONTROL_KEY");if(controlKey==null||!controlKey.matches("[A-Za-z0-9_-]{32,128}"))throw new IllegalStateException("Protected test control credential required");
        control=HttpServer.create(new InetSocketAddress("127.0.0.1",0),0);controlExecutor=Executors.newFixedThreadPool(2);control.setExecutor(controlExecutor);
        control.createContext("/control",exchange->{
            int status=400;Map<String,Object> result=Map.of("ok",false);
            try{
                if(!exchange.getRequestMethod().equals("POST")||!MessageDigest.isEqual(controlKey.getBytes(StandardCharsets.US_ASCII),String.valueOf(exchange.getRequestHeaders().getFirst("X-Cinenest-Test-Control")).getBytes(StandardCharsets.US_ASCII)))status=403;
                else{
                    byte[] body=exchange.getRequestBody().readNBytes(2049);if(body.length>2048)throw new IllegalArgumentException();var command=JSONObjectUtils.parse(new String(body,StandardCharsets.UTF_8));String op=String.valueOf(command.get("op")),address=String.valueOf(command.get("email"));
                    if(!Set.of("credential-browser@qualification.invalid","duplicate-browser@qualification.invalid").contains(address))throw new IllegalArgumentException();
                    if(op.equals("mail")){
                        if(!command.keySet().equals(Set.of("op","email","purpose")))throw new IllegalArgumentException();String purpose=String.valueOf(command.get("purpose"));if(!Set.of("VERIFY_EMAIL","RECOVER_ACCOUNT").contains(purpose))throw new IllegalArgumentException();
                        ReflectionTestUtils.invokeMethod(context.getBean("customerCredentialDispatcher"),"dispatchPending",4);
                        var message=fixture.mailbox().get(address+":"+purpose);if(message==null)throw new IllegalStateException();result=Map.of("token",message.token());status=200;
                    }else if(op.equals("assert-state")){
                        if(!command.keySet().equals(Set.of("op","email","phase")))throw new IllegalArgumentException();String phase=String.valueOf(command.get("phase"));
                        var rows=fixture.jdbc.sql("SELECT c.state,c.credential_epoch,a.synthetic,a.eligibility FROM cinenest_identity.customer_credential c JOIN cinenest_identity.account a USING(account_id) WHERE c.address_lookup=:lookup").param("lookup",fixture.lookup(address)).query((r,n)->new Object[]{r.getString(1),r.getLong(2),r.getBoolean(3),r.getString(4)}).list();
                        if(rows.size()!=1||!Boolean.FALSE.equals(rows.getFirst()[2]))throw new IllegalStateException();var row=rows.getFirst();
                        boolean expected=switch(phase){case "REGISTERED"->row[0].equals("PENDING")&&row[3].equals("INELIGIBLE");case "VERIFIED"->row[0].equals("VERIFIED")&&row[3].equals("ELIGIBLE")&&((Long)row[1])==0;case "RESET"->row[0].equals("VERIFIED")&&((Long)row[1])==1;default->false;};
                        if(!expected)throw new IllegalStateException();result=Map.of("ok",true);status=200;
                    }
                }
            }catch(Exception failure){status=400;result=Map.of("ok",false);}
            byte[] payload=JSONObjectUtils.toJSONString(result).getBytes(StandardCharsets.UTF_8);exchange.getResponseHeaders().set("Content-Type","application/json");exchange.getResponseHeaders().set("Cache-Control","no-store");exchange.sendResponseHeaders(status,payload.length);try(var out=exchange.getResponseBody()){out.write(payload);}exchange.close();
        });
        control.createContext("/bank-control",exchange->{
            int status=400;Map<String,Object> result=Map.of("ok",false);
            try{if(!exchange.getRequestMethod().equals("POST")||!MessageDigest.isEqual(controlKey.getBytes(StandardCharsets.US_ASCII),String.valueOf(exchange.getRequestHeaders().getFirst("X-Cinenest-Test-Control")).getBytes(StandardCharsets.US_ASCII)))status=403;
            else{byte[] body=exchange.getRequestBody().readNBytes(2049);if(body.length>2048)throw new IllegalArgumentException();var command=JSONObjectUtils.parse(new String(body,StandardCharsets.UTF_8));String op=String.valueOf(command.get("op"));
             if(op.equals("catalog")&&command.keySet().equals(Set.of("op"))){assertThat(fixture.owner.sql("SELECT count(*) FROM cinenest_booking.reservation_hold").query(Long.class).single()).isZero();result=Map.of("venueId",bank.venue,"roomId",ROOM,"packageId",PACKAGE,"versionId",VERSION,"movementId",MOVEMENT,"sessionStart",SESSION_START.toString(),"localStart",java.time.LocalDateTime.ofInstant(SESSION_START,java.time.ZoneId.of("Asia/Colombo")).toString(),"cleanerId",CLEANER);status=200;}
             else if(op.equals("qualify-quote")&&command.keySet().equals(Set.of("op"))){UUID owner=fixture.jdbc.sql("SELECT account_id FROM cinenest_identity.customer_credential WHERE address_lookup=:lookup AND state='VERIFIED' AND abandoned_at IS NULL").param("lookup",fixture.lookup("credential-browser@qualification.invalid")).query(UUID.class).single();var quote=fixture.owner.sql("SELECT quote_id,total_minor FROM cinenest_pricing.operational_quote WHERE actor_id=:a").param("a",owner).query().singleRow();assertThat(((Number)quote.get("total_minor")).longValue()).isEqualTo(330000);fixture.owner.sql("INSERT INTO cinenest_verification.commercial_booking_eligibility VALUES(:id,:a,:q,:v,0,:approval,:privacy,clock_timestamp()-interval '1 second',clock_timestamp()+interval '10 minutes',NULL,true)").param("id",UUID.randomUUID()).param("a",owner).param("q",quote.get("quote_id")).param("v",bank.venue).param("approval",UUID.randomUUID()).param("privacy",bank.privacy).update();result=Map.of("quoteId",quote.get("quote_id"));status=200;}

             else if(op.equals("assert-cinema")&&command.keySet().equals(Set.of("op"))){assertThat(fixture.owner.sql("SELECT count(*) FROM cinenest_booking.trusted_bank_booking").query(Long.class).single()).isEqualTo(1);assertThat(fixture.owner.sql("SELECT count(*) FROM cinenest_booking.booking").query(Long.class).single()).isZero();assertThat(fixture.owner.sql("SELECT count(*) FROM cinenest_booking.cinema_guest").query(Long.class).single()).isEqualTo(5);assertThat(fixture.owner.sql("SELECT count(*) FROM cinenest_booking.cinema_check_in").query(Long.class).single()).isEqualTo(1);assertThat(fixture.owner.sql("SELECT count(*) FROM cinenest_booking.cinema_session_event").query(Long.class).single()).isEqualTo(2);assertThat(fixture.owner.sql("SELECT kind FROM cinenest_booking.inventory_block WHERE venue_id=:v").param("v",bank.venue).query(String.class).single()).isEqualTo("CONFIRMED");assertThat(fixture.owner.sql("SELECT buffer_minutes FROM cinenest_booking.inventory_block WHERE venue_id=:v").param("v",bank.venue).query(Integer.class).single()).isEqualTo(15);assertThat(fixture.owner.sql("SELECT count(*) FROM cinenest_rooms.cinema_turnover_case WHERE state='RESOLVED' AND booking_id IS NOT NULL").query(Long.class).single()).isEqualTo(1);result=Map.of("ok",true);status=200;}
             else if(op.equals("staff-role")&&command.keySet().equals(Set.of("op","role"))&&Set.of("bank-verifier","bank-allocator","operations","admission","cleaner","turnover-reviewer","guest-reviewer").contains(String.valueOf(command.get("role")))){STAFF_ISSUER.subject=String.valueOf(command.get("role"));result=Map.of("ok",true);status=200;}
             else if(op.equals("audit-deny")&&command.keySet().equals(Set.of("op"))){bank.auditInsert(false);result=Map.of("ok",true);status=200;}
             else if(op.equals("audit-restore-and-assert")&&command.keySet().equals(Set.of("op"))){try{bank.assertAllocationRolledBack();result=Map.of("ok",true);status=200;}finally{bank.auditInsert(true);}}
             else if(op.equals("revoke-verifier")&&command.keySet().equals(Set.of("op"))){bank.revokeVerifier();result=Map.of("ok",true);status=200;}
             else if(op.equals("assert-bank")&&command.keySet().equals(Set.of("op"))){assertThat(bank.count("trusted_bank_credit")).isEqualTo(1);assertThat(bank.count("trusted_bank_allocation")).isEqualTo(1);assertThat(bank.owner.sql("SELECT count(*) FROM cinenest_booking.trusted_bank_booking WHERE qualification_only").query(Long.class).single()).isEqualTo(1);result=Map.of("ok",true,"credits",1,"allocations",1,"bookings",1,"physicalReadiness","UNVERIFIED");status=200;}
            }}catch(Exception failure){status=400;Throwable cause=failure;while(cause.getCause()!=null)cause=cause.getCause();String state=cause instanceof java.sql.SQLException sql?sql.getSQLState():"";result=Map.of("ok",false,"failureCategory",state!=null&&state.matches("[A-Z0-9]{5}")?"SQL_STATE_"+state:"FIXTURE_REJECTED");}
            byte[] payload=JSONObjectUtils.toJSONString(result).getBytes(StandardCharsets.UTF_8);exchange.getResponseHeaders().set("Content-Type","application/json");exchange.getResponseHeaders().set("Cache-Control","no-store");exchange.sendResponseHeaders(status,payload.length);try(var out=exchange.getResponseBody()){out.write(payload);}exchange.close();
        });control.start();
        Path bankConfig=run.resolve("bank-config.json");Files.createFile(bankConfig,PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));Files.writeString(bankConfig,JSONObjectUtils.toJSONString(Map.of("staffOrigin","https://127.0.0.1:"+staffContext.getEnvironment().getRequiredProperty("local.server.port"))));
        var config=Map.of("backendOrigin","https://127.0.0.1:"+env.getRequiredProperty("local.server.port"),"controlOrigin","http://127.0.0.1:"+control.getAddress().getPort(),"caPath",System.getenv("CINENEST_CUSTOMER_CA"),"tlsCertPath",System.getenv("CINENEST_CUSTOMER_TLS_CERT"),"tlsKeyPath",System.getenv("CINENEST_CUSTOMER_TLS_KEY"));
        Path target=run.resolve("config.json");Files.createFile(target,PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));Files.writeString(target,JSONObjectUtils.toJSONString(config));
    }
    @Test void realHttpsDeniesAnonymousAccountAndMissingCsrf()throws Exception{
        var client=HttpClient.newBuilder().sslContext(trust()).connectTimeout(Duration.ofSeconds(5)).followRedirects(HttpClient.Redirect.NEVER).build();String base="https://127.0.0.1:"+env.getRequiredProperty("local.server.port");
        assertThat(client.send(HttpRequest.newBuilder(URI.create(base+"/api/accounts/me")).GET().build(),HttpResponse.BodyHandlers.discarding()).statusCode()).isEqualTo(401);
        assertThat(client.send(HttpRequest.newBuilder(URI.create(base+"/api/auth/registrations")).header("Content-Type","application/json").POST(HttpRequest.BodyPublishers.ofString("{}")).build(),HttpResponse.BodyHandlers.discarding()).statusCode()).isEqualTo(403);
    }
    final class BrowserClient {
        final HttpClient client;
        BrowserClient()throws Exception{client=HttpClient.newBuilder().sslContext(trust()).cookieHandler(new CookieManager(null,CookiePolicy.ACCEPT_ALL)).connectTimeout(Duration.ofSeconds(5)).followRedirects(HttpClient.Redirect.NEVER).build();}
        HttpResponse<String> request(String method,String path,Map<String,?> body,String csrf)throws Exception{var builder=HttpRequest.newBuilder(URI.create("https://127.0.0.1:"+env.getRequiredProperty("local.server.port")+path)).timeout(Duration.ofSeconds(15));if(csrf!=null)builder.header("X-CSRF-TOKEN",csrf);if(body==null)builder.method(method,HttpRequest.BodyPublishers.noBody());else builder.header("Content-Type","application/json").method(method,HttpRequest.BodyPublishers.ofString(JSONObjectUtils.toJSONString(body)));return client.send(builder.build(),HttpResponse.BodyHandlers.ofString());}
        HttpResponse<String> get(String path)throws Exception{return request("GET",path,null,null);}
        HttpResponse<String> post(String path,Map<String,?> body)throws Exception{var csrf=get("/api/auth/csrf");assertThat(csrf.statusCode()).isEqualTo(200);return request("POST",path,body,String.valueOf(JSONObjectUtils.parse(csrf.body()).get("token")));}
    }
    UUID verifiedCustomer(String address,BrowserClient browser)throws Exception{
        String password="Synthetic HTTP qualification password 2026!";
        assertThat(browser.post("/api/auth/registrations",Map.of("commandId",UUID.randomUUID().toString(),"email",address,"password",password,"privacyRevision","TEST_PRIVACY_V1")).statusCode()).isEqualTo(202);
        ReflectionTestUtils.invokeMethod(context.getBean("customerCredentialDispatcher"),"dispatchPending",4);var message=fixture.mailbox().get(address+":VERIFY_EMAIL");assertThat(message!=null).isTrue();
        assertThat(browser.post("/api/auth/email-verifications",Map.of("commandId",UUID.randomUUID().toString(),"token",message.token(),"password",password)).statusCode()).isEqualTo(204);
        assertThat(browser.post("/api/auth/login",Map.of("commandId",UUID.randomUUID().toString(),"email",address,"password",password)).statusCode()).isEqualTo(204);
        return fixture.jdbc.sql("SELECT account_id FROM cinenest_identity.customer_credential WHERE address_lookup=:lookup AND abandoned_at IS NULL").param("lookup",fixture.lookup(address)).query(UUID.class).single();
    }
    @Test void actualCustomerHttpCannotReadOthersOrUseStaffFinancialAdmissionEvenWithErroneousGrants()throws Exception{
        var browser=new BrowserClient();UUID account=verifiedCustomer("authority-http@qualification.invalid",browser),venue=UUID.randomUUID();
        fixture.owner.sql("INSERT INTO cinenest_identity.account_scope(account_id,venue_id) VALUES(:account,:venue)").param("account",account).param("venue",venue).update();
        for(String permission:List.of("account.read","bank.synthetic.credit.verify","guest.check-in.synthetic.record"))fixture.owner.sql("INSERT INTO cinenest_identity.access_grant(grant_id,account_id,permission,scope_kind,venue_id,state,valid_from,valid_until,revision) VALUES(:grant,:account,:permission,'VENUE',:venue,'ACTIVE',clock_timestamp()-interval '1 second',clock_timestamp()+interval '5 minutes',0)").param("grant",UUID.randomUUID()).param("account",account).param("permission",permission).param("venue",venue).update();
        assertThat(browser.get("/api/accounts/me").statusCode()).isEqualTo(200);assertThat(browser.get("/api/accounts/"+UUID.randomUUID()).statusCode()).isEqualTo(403);assertThat(browser.get("/api/admin/venues/"+venue+"/accounts").statusCode()).isEqualTo(403);assertThat(browser.get("/api/admin/venues/"+venue+"/bank/credits").statusCode()).isEqualTo(403);assertThat(browser.post("/api/admin/venues/"+venue+"/bookings/"+UUID.randomUUID()+"/guest-check-in",Map.of()).statusCode()).isEqualTo(403);
    }
    @Test void actualCustomerHttpRejectsSuspendedAccountAndStaleCredentialEpoch()throws Exception{
        var suspended=new BrowserClient();UUID account=verifiedCustomer("suspended-http@qualification.invalid",suspended);fixture.owner.sql("UPDATE cinenest_identity.account SET eligibility='SUSPENDED',revision=revision+1 WHERE account_id=:id").param("id",account).update();assertThat(suspended.get("/api/accounts/me").statusCode()).isEqualTo(401);
        var original=new BrowserClient();verifiedCustomer("epoch-http@qualification.invalid",original);var reset=new BrowserClient();assertThat(reset.post("/api/auth/recovery-requests",Map.of("commandId",UUID.randomUUID().toString(),"email","epoch-http@qualification.invalid")).statusCode()).isEqualTo(202);ReflectionTestUtils.invokeMethod(context.getBean("customerCredentialDispatcher"),"dispatchPending",4);var message=fixture.mailbox().get("epoch-http@qualification.invalid:RECOVER_ACCOUNT");assertThat(message!=null).isTrue();assertThat(reset.post("/api/auth/recoveries",Map.of("commandId",UUID.randomUUID().toString(),"token",message.token(),"newPassword","Changed HTTP qualification password 2026!")).statusCode()).isEqualTo(204);assertThat(original.get("/api/accounts/me").statusCode()).isEqualTo(401);assertThat(reset.get("/api/accounts/me").statusCode()).isEqualTo(401);
    }
    @Test void actualHttpSessionRejectsChangedTrustedCurrentPolicy()throws Exception{
        var browser=new BrowserClient();verifiedCustomer("policy-http@qualification.invalid",browser);Object store=context.getBean("identityStore");Object previous=ReflectionTestUtils.getField(store,"customerPolicy");try{ReflectionTestUtils.setField(store,"customerPolicy","TEST_CHANGED_CURRENT_POLICY");assertThat(browser.get("/api/accounts/me").statusCode()).isEqualTo(401);}finally{ReflectionTestUtils.setField(store,"customerPolicy",previous);}
    }
    @Test void actualChromiumCustomerCredentialJourney()throws Exception{
        Path root=Path.of("..").toRealPath();var builder=new ProcessBuilder(System.getenv("CINENEST_NODE"),root.resolve("frontend/tests/booking-cinema-journey-e2e.mjs").toString());builder.directory(root.toFile());var inherited=new HashMap<>(builder.environment());builder.environment().clear();for(String key:List.of("PATH","HOME","PLAYWRIGHT_MODULE_PATH","NODE_EXTRA_CA_CERTS"))if(inherited.containsKey(key))builder.environment().put(key,inherited.get(key));builder.environment().put("CINENEST_CUSTOMER_RUN",run.toString());builder.environment().put("CINENEST_CUSTOMER_CONTROL_KEY",controlKey);
        Path log=run.resolve("browser-process.log");builder.redirectOutput(log.toFile()).redirectErrorStream(true);var process=builder.start();boolean done=process.waitFor(600,TimeUnit.SECONDS);if(!done){process.destroy();if(!process.waitFor(3,TimeUnit.SECONDS))process.destroyForcibly();}assertThat(done).as("Owned browser journey completed within bound; sanitized evidence is local only").isTrue();assertThat(process.exitValue()).as("Real backend browser qualification result; private output is not copied to assertions").isZero();
        var result=JSONObjectUtils.parse(Files.readString(run.resolve("browser-results.json")));assertThat(result.get("status")).isEqualTo("PASS");assertThat(result.get("interceptedRequests")).isEqualTo(0L);var groups=(List<?>)result.get("groups");assertThat(groups).hasSize(16);for(Object group:groups)assertThat(((Map<?,?>)group).get("status")).isEqualTo("PASS");
    }
    @AfterAll void cleanup()throws Exception{if(control!=null)control.stop(0);if(controlExecutor!=null){controlExecutor.shutdownNow();controlExecutor.awaitTermination(3,TimeUnit.SECONDS);}/* @DirtiesContext owns Spring shutdown; closing it here breaks afterTestClass callbacks. */if(staffContext!=null)staffContext.close();STAFF_ISSUER.close();if(cinema!=null)cinema.close();}
}
