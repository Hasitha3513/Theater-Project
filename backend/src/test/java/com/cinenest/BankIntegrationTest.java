package com.cinenest;

import com.nimbusds.jose.util.JSONObjectUtils;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.sql.DriverManager;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import org.flywaydb.core.Flyway;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.system.CapturedOutput;
import org.springframework.boot.test.system.OutputCaptureExtension;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.dao.DataAccessException;
import org.springframework.core.env.Environment;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT, properties={"cinenest.booking.staff-session.enabled=true","cinenest.booking.staff-check-in.enabled=true","cinenest.booking.guest-admission.enabled=true","cinenest.booking.extension-reservations.enabled=true","cinenest.booking.extension-reservations.worker-enabled=false","cinenest.booking.extension-reservations.rate-count=5","cinenest.booking.extension-reservations.rate-seconds=60","cinenest.booking.extension-reservations.approval-reference=CN-EXTENSION-ADMISSION-BUDGET-APPROVAL-001 synthetic test","cinenest.booking.staff-read.enabled=true","cinenest.booking.guests.enabled=true","cinenest.booking.amendments.enabled=true","cinenest.bank.refunds.enabled=true","cinenest.bank.refunds.maximum-minor=50000","spring.datasource.hikari.maximum-pool-size=4","spring.datasource.hikari.minimum-idle=0","cinenest.bank.enabled=true","cinenest.bank.ledger.enabled=true","cinenest.bank.ledger.resolution-seconds=60","cinenest.bank.worker-enabled=false","cinenest.bank.policy-version=SYNTHETIC-BANK1","cinenest.bank.lead-seconds=60","cinenest.bank.request-seconds=3000","cinenest.bank.initiation-seconds=900","cinenest.bank.submission-seconds=1200","cinenest.bank.review-seconds=1800","cinenest.bank.hold-seconds=2400","cinenest.bank.escalation-seconds=2500","cinenest.bank.upload-seconds=60","cinenest.bank.retention-seconds=3600","cinenest.bank.cleanup-seconds=1","cinenest.bank.review-opens=00:00","cinenest.bank.review-closes=23:59:59.999999999","cinenest.verification.enabled=true","cinenest.verification.worker-enabled=false","cinenest.verification.policy-version=SYNTHETIC-V1","cinenest.verification.upload-seconds=60","cinenest.verification.retention-seconds=3600","cinenest.verification.decision-seconds=600","cinenest.verification.cleanup-seconds=1","cinenest.pricing.synthetic-quotes.enabled=true","cinenest.pricing.synthetic-quotes.tax-profile=SYNTHETIC_FIXED_MINOR_V1","cinenest.pricing.synthetic-quotes.tax-minor=7","cinenest.pricing.synthetic-quotes.approval-reference=SYNTHETIC test fixture only","cinenest.pricing.synthetic-quotes.rate-count=100","cinenest.pricing.synthetic-quotes.rate-seconds=60","cinenest.pricing.publication-worker.enabled=false","cinenest.booking.holds.enabled=true","cinenest.booking.holds.rate-count=100","cinenest.booking.holds.rate-seconds=60","cinenest.booking.holds.approval-reference=SYNTHETIC owner-approved inventory test"})
@ExtendWith(OutputCaptureExtension.class)
@org.springframework.test.context.ActiveProfiles("synthetic-quotation")
@org.springframework.test.annotation.DirtiesContext(classMode=org.springframework.test.annotation.DirtiesContext.ClassMode.AFTER_CLASS)
class BankIntegrationTest {
    static final SyntheticOidcIssuer IDP = new SyntheticOidcIssuer();
    static final UUID A = id("customer-a"), B = id("customer-b"), STAFF = id("staff");
    static final UUID VA = id("venue-a"), VB = id("venue-b");
    @Autowired JdbcClient jdbc;
    @Autowired com.cinenest.identity.ScopedAuthorization scopedAuthorization;
    @Autowired com.cinenest.rooms.PackageConstraints packageConstraints;
    @Autowired org.springframework.transaction.PlatformTransactionManager transactions;
    @Autowired Environment environment;
    final HttpClient client = HttpClient.newBuilder().followRedirects(HttpClient.Redirect.NEVER).build();

    static final String CREDIT_TIME=java.time.Instant.now().minusSeconds(60).toString();
    static final byte[] IMAGE=image(),RECEIPT=receipt();
    static byte[] receipt(){try{var img=new java.awt.image.BufferedImage(320,120,java.awt.image.BufferedImage.TYPE_INT_RGB);var g=img.createGraphics();g.setColor(java.awt.Color.WHITE);g.fillRect(0,0,320,120);g.setColor(java.awt.Color.BLACK);g.drawString("SYNTHETIC RECEIPT - NO REAL MONEY",10,40);g.drawString("TEST ONLY / NOT BANK CREDIT",10,70);g.dispose();var out=new java.io.ByteArrayOutputStream();javax.imageio.ImageIO.write(img,"png",out);return out.toByteArray();}catch(Exception e){throw new IllegalStateException(e);}}
    static final java.nio.file.Path STORE=store();
    static java.nio.file.Path store(){try{String run=System.getenv("CINENEST_E2E_RUN");return run==null?java.nio.file.Files.createTempDirectory("cinenest-synthetic-evidence-"):java.nio.file.Files.createTempDirectory(java.nio.file.Path.of(run),"evidence-");}catch(Exception e){throw new IllegalStateException(e);}}
    static byte[] image(){try{var img=new java.awt.image.BufferedImage(320,120,java.awt.image.BufferedImage.TYPE_INT_RGB);var g=img.createGraphics();g.setColor(java.awt.Color.WHITE);g.fillRect(0,0,320,120);g.setColor(java.awt.Color.BLACK);g.drawString("SYNTHETIC NIC - NOT A REAL PERSON",10,40);g.drawString("TEST ONLY / AGE 18+ / NO ADMISSION",10,70);g.dispose();var out=new java.io.ByteArrayOutputStream();javax.imageio.ImageIO.write(img,"png",out);return out.toByteArray();}catch(Exception e){throw new IllegalStateException(e);}}
    static String hash(byte[] bytes){try{return java.util.HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(bytes));}catch(Exception e){throw new IllegalStateException(e);}}
    @DynamicPropertySource static void properties(DynamicPropertyRegistry properties) {
        properties.add("cinenest.reporting.synthetic-bank.enabled",()->"true");properties.add("cinenest.reporting.synthetic-bank.maximum-days",()->"366");
        properties.add("cinenest.rooms.turnover.enabled",()->"true");properties.add("cinenest.rooms.turnover.synthetic-checklist",()->"SYNTHETIC_V1:SURFACES,FLOOR");
        properties.add("cinenest.iot.enabled",()->"true");properties.add("cinenest.iot.mode",()->"SYNTHETIC_LIGHTING");properties.add("cinenest.iot.worker-enabled",()->"false");
        for(String n:java.util.List.of("ttl-seconds","freshness-seconds","rate-count","rate-seconds","attempt-limit")){String v=switch(n){case "rate-count"->"1000";case "attempt-limit"->"3";default->"60";};properties.add("cinenest.iot."+n,()->v);}
        properties.add("cinenest.notifications.worker-delay-ms",()->"100");properties.add("cinenest.notifications.enabled",()->"true");properties.add("cinenest.notifications.channel",()->"IN_APP_SYNTHETIC");properties.add("cinenest.notifications.adapter",()->"LOCAL_CAPTURE_SIMULATOR");properties.add("cinenest.notifications.worker-enabled",()->"false");properties.add("cinenest.notifications.synthetic-accounts",()->A+","+B+","+STAFF);
        for(String n:java.util.List.of("expiry-seconds","retention-seconds","attempt-limit","retry-seconds","lease-seconds","rate-count","rate-seconds")){String v=switch(n){case "expiry-seconds"->"3600";case "retention-seconds"->"7200";case "attempt-limit"->"3";case "retry-seconds"->"1";case "lease-seconds"->"30";case "rate-count"->"1000";default->"60";};properties.add("cinenest.notifications."+n,()->v);}
        properties.add("cinenest.access.enabled",()->"true");properties.add("cinenest.access.mode",()->"SYNTHETIC_BANK_ONLY");properties.add("cinenest.access.key-version",()->"test-v1");properties.add("cinenest.access.keys.test-v1",()->java.util.Base64.getEncoder().encodeToString(new byte[32]));
        for(String k:java.util.List.of("attempt-limit","retry-limit","rate-count","rate-seconds","disclosure-limit","retention-seconds")){String value=switch(k){case "rate-count"->"1000";case "retention-seconds"->"604800";case "rate-seconds"->"60";default->"3";};properties.add("cinenest.access."+k,()->value);}
        properties.add("cinenest.bank.ledger.venue-id",VA::toString);
        properties.add("cinenest.bank.ledger.fixture-credited-at",()->CREDIT_TIME);
        properties.add("cinenest.bank.fixture-sha256",()->hash(RECEIPT));
        properties.add("cinenest.bank.storage-root",()->STORE.resolve("bank").toString());
        properties.add("cinenest.bank.encryption-key",()->java.util.Base64.getEncoder().encodeToString(new byte[32]));
        properties.add("cinenest.verification.fixture-sha256",()->hash(IMAGE));
        properties.add("cinenest.verification.storage-root",STORE::toString);
        properties.add("cinenest.verification.encryption-key",()->java.util.Base64.getEncoder().encodeToString(new byte[32])); // Disposable synthetic test key, never production configuration.

        properties.add("cinenest.identity.enabled", () -> "true");
        properties.add("cinenest.identity.session-timeout-seconds", () -> "120"); // Synthetic test value, not production policy.
        properties.add("cinenest.identity.issuer", IDP::issuer);
        properties.add("cinenest.identity.authorization-uri", () -> IDP.issuer() + "/authorize");
        properties.add("cinenest.identity.token-uri", () -> IDP.issuer() + "/token");
        properties.add("cinenest.identity.jwk-set-uri", () -> IDP.issuer() + "/jwks");
        properties.add("cinenest.identity.client-id", () -> IDP.clientId);
        properties.add("cinenest.identity.client-secret", () -> IDP.clientSecret);
    }
    @AfterAll static void stopIssuer() { IDP.close(); }
    static UUID id(String value) { return UUID.nameUUIDFromBytes(value.getBytes(java.nio.charset.StandardCharsets.UTF_8)); }
    static final UUID RID=id("pricing-room"),POLICY=id("pricing-policy"),SERVICE=id("pricing-service"),RATE=id("pricing-rate");
    String base() { return "http://127.0.0.1:" + environment.getRequiredProperty("local.server.port"); }

    @BeforeEach void fixtures() {
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_payments.bank_instruction_proposal,cinenest_payments.bank_instruction_publication_command,cinenest_payments.bank_instruction_publication_audit,cinenest_payments.bank_instruction_revision,cinenest_payments.bank_instruction_audit CASCADE");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_booking.booking_extension_audit,cinenest_booking.booking_extension_command,cinenest_booking.booking_extension_reservation CASCADE");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_booking.cancellation_audit,cinenest_booking.cancellation_command,cinenest_booking.booking_cancellation CASCADE");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_payments.cancellation_refund_source,cinenest_payments.cancellation_refund_obligation CASCADE");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_booking.popular_session_starts_read_audit");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_booking.booking_confirmation_report_read_audit");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_booking.staff_booking_read_audit");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_iot.device,cinenest_iot.audit CASCADE");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_notifications.notification_event,cinenest_notifications.notification_audit,cinenest_notifications.notification_command CASCADE");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_access.access_credential,cinenest_access.access_command,cinenest_access.access_work,cinenest_access.access_attempt,cinenest_access.access_audit CASCADE");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_payments.bank_credit_source_revision CASCADE");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_payments.bank_policy_revision CASCADE");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_payments.bank_command,cinenest_payments.bank_audit");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_verification.verification_policy_revision CASCADE");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_verification.verification_command,cinenest_verification.verification_audit");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_booking.hold_policy CASCADE");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_booking.inventory_block CASCADE");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_booking.inventory_audit");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_pricing.package CASCADE");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_pricing.configuration_audit");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_pricing.service_definition CASCADE");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_rooms.venue CASCADE");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_rooms.configuration_audit");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_identity.account CASCADE");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_identity.http_session CASCADE");
        CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_identity.security_audit");
        IDP.mode = "VALID";
        IDP.codes.clear();
        for (String subject : new String[]{"customer-a", "customer-b", "staff"}) {
            UUID account = id(subject);
            jdbc.sql("INSERT INTO cinenest_identity.account VALUES (:id,TRUE,'ELIGIBLE',0)").param("id", account).update();
            jdbc.sql("INSERT INTO cinenest_identity.external_identity VALUES (:issuer,:subject,:id)")
                .param("issuer", IDP.issuer()).param("subject", subject).param("id", account).update();
        }
        scope(A, VA); scope(B, VB); scope(STAFF, VA); scope(STAFF, VB);
        jdbc.sql("INSERT INTO cinenest_rooms.venue(venue_id,code,display_name,timezone,cleaning_buffer_minutes,enabled) VALUES(:id,'SYNTHETIC-A','Synthetic Venue A','Asia/Colombo',7,TRUE)").param("id",VA).update();
        jdbc.sql("INSERT INTO cinenest_rooms.venue(venue_id,code,display_name,timezone) VALUES(:id,'SYNTHETIC-B','Synthetic Venue B','Asia/Colombo')").param("id",VB).update();
        jdbc.sql("INSERT INTO cinenest_rooms.venue_operating_window SELECT :id,day,0,1440 FROM generate_series(1,7) day").param("id",VA).update();
        jdbc.sql("INSERT INTO cinenest_rooms.room(room_id,venue_id,code,name,capacity,enabled) VALUES(:id,:v,'SYNTHETIC-ROOM','Synthetic room',5,TRUE)").param("id",RID).param("v",VA).update();
        jdbc.sql("INSERT INTO cinenest_rooms.room_facility VALUES(:room,'HDMI','HDMI input',0)").param("room",RID).update();
        jdbc.sql("INSERT INTO cinenest_rooms.minimum_session_policy(policy_id,venue_id,revision,minimum_minutes,effective_from,approval_reference,approved_by) VALUES(:id,:v,1,180,clock_timestamp()-INTERVAL '1 hour','SYNTHETIC owner OD-21 fixture',:actor)").param("id",POLICY).param("v",VA).param("actor",STAFF).update();
        jdbc.sql("INSERT INTO cinenest_pricing.service_definition VALUES(:id,:v,'HDMI-SERVICE','HDMI equipment','HDMI',TRUE,'SYNTHETIC approved physical capability')").param("id",SERVICE).param("v",VA).update();
        jdbc.sql("INSERT INTO cinenest_pricing.service_rate_version(rate_version_id,service_id,revision,currency,unit_price_minor,pricing_basis) VALUES(:id,:service,1,'LKR',123,'PER_SESSION')").param("id",RATE).param("service",SERVICE).update();


    }
    void scope(UUID actor, UUID venue) {
        jdbc.sql("INSERT INTO cinenest_identity.account_scope VALUES (:id,:venue)").param("id",actor).param("venue",venue).update();
    }
    UUID grant(String permission, String kind, UUID venue) {
        UUID grant = UUID.randomUUID();
        jdbc.sql("INSERT INTO cinenest_identity.access_grant VALUES (:grant,:actor,:permission,:kind,:venue,'ACTIVE',CURRENT_TIMESTAMP - INTERVAL '1 minute',CURRENT_TIMESTAMP + INTERVAL '1 hour',0)")
            .param("grant",grant).param("actor",STAFF).param("permission",permission).param("kind",kind)
            .param("venue",venue,java.sql.Types.OTHER).update();
        return grant;
    }
    final class Browser {
        String cookie;
        String csrfToken;
        String callback;
        HttpResponse<String> call(String method, String uri, Map<String,String> headers) throws Exception {
            var builder = HttpRequest.newBuilder(URI.create(uri.startsWith("http") ? uri : base()+uri))
                .method(method, HttpRequest.BodyPublishers.noBody());
            // Explicit loopback protocol harness: secure cookies remain secure in application configuration.
            if (cookie != null) builder.header("Cookie", cookie);
            headers.forEach(builder::header);
            var response = client.send(builder.build(), HttpResponse.BodyHandlers.ofString());
            for (String header : response.headers().allValues("Set-Cookie")) {
                if (header.startsWith("CINENEST_SESSION=")) cookie = header.split(";",2)[0];
            }
            return response;
        }
        HttpResponse<String> get(String path) throws Exception { return call("GET",path,Map.of()); }
        HttpResponse<String> login(String subject) throws Exception {
            IDP.subject = subject;
            var start = get("/oauth2/authorization/cinenest");
            assertThat(start.statusCode()).isEqualTo(302);
            var authorization = client.send(HttpRequest.newBuilder(URI.create(start.headers().firstValue("Location").orElseThrow())).build(), HttpResponse.BodyHandlers.ofString());
            callback = authorization.headers().firstValue("Location").orElseThrow();
            return get(callback);
        }
        HttpResponse<String> logout() throws Exception {
            var csrf = JSONObjectUtils.parse(get("/api/session/csrf").body());
            return call("POST","/api/session/logout",Map.of((String)csrf.get("headerName"),(String)csrf.get("token")));
        }
    }
    Browser signedIn(String subject) throws Exception {
        var browser = new Browser();
        assertThat(browser.login(subject).statusCode()).isEqualTo(204);
        return browser;
    }




    @Autowired org.springframework.context.ApplicationContext context;
    HttpResponse<String> write(Browser browser,String method,String path,String json)throws Exception {
        synchronized(browser){if(browser.csrfToken==null)browser.csrfToken=(String)JSONObjectUtils.parse(browser.get("/api/session/csrf").body()).get("token");}
        return client.send(HttpRequest.newBuilder(URI.create(base()+path)).header("Cookie",browser.cookie).header("Content-Type","application/json").header("X-CSRF-TOKEN",browser.csrfToken).method(method,HttpRequest.BodyPublishers.ofString(json)).build(),HttpResponse.BodyHandlers.ofString());
    }
    String local(){return java.time.LocalDate.now(java.time.ZoneId.of("Asia/Colombo")).plusDays(2).atTime(10,0).toString();}
    Map<String,Object> inquiry(Browser b,String start,int minutes,int guests)throws Exception {
        var response=b.get("/api/rooms/"+RID+"/availability?sessionStartLocal="+start+"&durationMinutes="+minutes+"&guests="+guests);
        assertThat(response.statusCode()).as(response.body()).isEqualTo(200);return JSONObjectUtils.parse(response.body());
    }
    Map<String,Object> request(Browser b,String start)throws Exception {
        return new HashMap<>(Map.of("roomId",RID.toString(),"sessionStartLocal",start,"durationMinutes",180,"guests",4,"expectedConfiguration",inquiry(b,start,180,4).get("configuration"),"idempotencyKey",UUID.randomUUID().toString()));
    }
    HttpResponse<String> create(Browser b,Map<String,Object> req)throws Exception {return write(b,"POST","/api/holds",JSONObjectUtils.toJSONString(req));}
    Map<String,Object> held(Browser b,Map<String,Object> req)throws Exception {var r=create(b,req);assertThat(r.statusCode()).as(r.body()).isEqualTo(200);return JSONObjectUtils.parse(r.body());}
    String holdPath(Map<String,Object> h){return "/api/holds/"+h.get("holdId");}
    void reconcile(){org.springframework.test.util.ReflectionTestUtils.invokeMethod(context.getBean("inventoryService"),"reconcile",VA);}
    void expire(Map<String,Object> h){jdbc.sql("UPDATE cinenest_booking.reservation_hold SET created_at=clock_timestamp()-INTERVAL '20 minutes',expires_at=clock_timestamp()-INTERVAL '1 minute' WHERE hold_id=:id").param("id",UUID.fromString(h.get("holdId").toString())).update();}
    String collection(){return "/api/admin/venues/"+VA+"/packages";}
    String draft(String code){return "{\"code\":\""+code+"\",\"name\":\"SYNTHETIC package\",\"description\":\"Neutral equipment\",\"currency\":\"LKR\",\"basePriceMinor\":\"12345\",\"includedMinutes\":180,\"minimumMinutes\":180,\"maximumMinutes\":240,\"extensionsEnabled\":true,\"extensionStepMinutes\":60,\"extensionPriceMinor\":\"100\",\"includedGuests\":4,\"maximumGuests\":5,\"extraGuestPriceMinor\":\"25\",\"venueWide\":false,\"roomIds\":[\""+RID+"\"],\"options\":[{\"serviceId\":\""+SERVICE+"\",\"rateVersionId\":\""+RATE+"\",\"mode\":\"INCLUDED\"}],\"reason\":\"SYNTHETIC test adjustment\"}";}
    UUID create(Browser b,String code)throws Exception {var response=write(b,"POST",collection(),draft(code));assertThat(response.statusCode()).as(response.body()).isEqualTo(201);return UUID.fromString((String)JSONObjectUtils.parse(response.body()).get("packageId"));}
    UUID grantTo(UUID actor,UUID venue,String permission){jdbc.sql("INSERT INTO cinenest_identity.account_scope VALUES(:a,:v) ON CONFLICT DO NOTHING").param("a",actor).param("v",venue).update();UUID grant=grant(permission,"VENUE",venue);jdbc.sql("UPDATE cinenest_identity.access_grant SET account_id=:a WHERE grant_id=:g").param("a",actor).param("g",grant).update();return grant;}
    Map<String,Object> request(boolean future){var now=java.time.LocalDateTime.now(java.time.ZoneId.of("Asia/Colombo")).withNano(0);var m=new HashMap<String,Object>();m.put("expectedRevision",0);m.put("idempotencyKey",UUID.randomUUID().toString());m.put("reason","SYNTHETIC independent publication");m.put("salesFromLocal",now.plusMinutes(future?5:-5).toString());m.put("salesToLocal",now.plusDays(2).toString());m.put("sessionFromLocal",now.plusDays(1).toString());m.put("sessionToLocal",now.plusDays(4).toString());return m;}
    String path(UUID pkg){return collection()+"/"+pkg;}
    Map<String,Object> reviewed(Browser pub,UUID pkg,Map<String,Object> req)throws Exception {var r=write(pub,"POST",path(pkg)+"/publication-preview",JSONObjectUtils.toJSONString(req));assertThat(r.statusCode()).as(r.body()).isEqualTo(200);req.put("contentHash",JSONObjectUtils.parse(r.body()).get("contentHash"));return req;}
    Map<String,Object> published(Browser pub,UUID pkg,Map<String,Object> req)throws Exception {reviewed(pub,pkg,req);var r=write(pub,"POST",path(pkg)+"/publications",JSONObjectUtils.toJSONString(req));assertThat(r.statusCode()).as(r.body()).isEqualTo(200);return JSONObjectUtils.parse(r.body());}
    UUID setup(Browser editor)throws Exception {grant("package.edit","VENUE",VA);return create(editor,"PUBLIC");}
    void activate(UUID id){new org.springframework.transaction.support.TransactionTemplate(transactions).executeWithoutResult(s->org.springframework.test.util.ReflectionTestUtils.invokeMethod(context.getBean("publicationService"),"activate",id));}

    Map<String,Object> issueRequest(Browser b,Map<String,Object> h)throws Exception {
        UUID pkg=setup(signedIn("staff"));grantTo(B,VA,"package.publish");var pub=signedIn("customer-b");var published=published(pub,pkg,request(false));
        return new HashMap<>(Map.of("holdId",h.get("holdId"),"packageId",pkg.toString(),"packageVersionId",published.get("versionId"),"expectedHoldRevision",h.get("revision"),"optionalServiceIds",java.util.List.of(),"paymentMethod","BANK","idempotencyKey",UUID.randomUUID().toString()));
    }
    Map<String,Object> quote(Browser b,Map<String,Object> req)throws Exception {var r=write(b,"POST","/api/quotes",JSONObjectUtils.toJSONString(req));assertThat(r.statusCode()).as(r.body()).isEqualTo(200);return JSONObjectUtils.parse(r.body());}
    String quotePath(Map<String,Object> q){return "/api/quotes/"+q.get("quoteId");}


    Map<String,Object> createCase(Browser customer)throws Exception{
        var h=held(customer,request(customer,local()));var q=quote(customer,issueRequest(customer,h));
        json(write(customer,"POST",quotePath(q)+"/accept",JSONObjectUtils.toJSONString(Map.of("expectedRevision",q.get("revision"),"contentHash",q.get("contentHash"),"disclosures",q.get("disclosures"),"idempotencyKey",UUID.randomUUID().toString()))));
        return json(write(customer,"POST","/api/verification/requests",JSONObjectUtils.toJSONString(Map.of("commandKey",UUID.randomUUID().toString(),"quoteId",q.get("quoteId"),"policyVersion","SYNTHETIC-V1","consent",true))));
    }
    Map<String,Object> json(HttpResponse<String> response)throws Exception{assertThat(response.statusCode()).as(response.body()).isEqualTo(200);return JSONObjectUtils.parse(response.body());}
    String casePath(Map<String,Object> request){return "/api/verification/requests/"+request.get("id");}
    String reviewPath(Map<String,Object> request){return "/api/admin/venues/"+VA+"/verification/requests/"+request.get("id");}
    Map<String,Object> cmd(long revision){return new HashMap<>(Map.of("revision",revision,"commandKey",UUID.randomUUID().toString()));}
    Map<String,Object> allocate(Browser customer,Map<String,Object> request)throws Exception{var b=cmd(((Number)request.get("revision")).longValue());b.put("documentType","NIC");return json(write(customer,"POST",casePath(request)+"/uploads",JSONObjectUtils.toJSONString(b)));}
    HttpResponse<String> upload(Browser customer,String id,byte[] image,String mime)throws Exception{
        customer.csrfToken=(String)JSONObjectUtils.parse(customer.get("/api/session/csrf").body()).get("token");
        return client.send(HttpRequest.newBuilder(URI.create(base()+"/api/verification/uploads/"+id+"/content")).header("Cookie",customer.cookie).header("X-CSRF-TOKEN",customer.csrfToken).header("Content-Type",mime).PUT(HttpRequest.BodyPublishers.ofByteArray(image)).build(),HttpResponse.BodyHandlers.ofString());
    }
    void work(){org.springframework.test.util.ReflectionTestUtils.invokeMethod(context.getBean("verificationService"),"reconcile");}
    Map<String,Object> ready(Browser customer)throws Exception{var r=allocate(customer,createCase(customer));assertThat(upload(customer,r.get("uploadId").toString(),IMAGE,"image/png").statusCode()).isEqualTo(200);json(write(customer,"POST","/api/verification/uploads/"+r.get("uploadId")+"/complete",JSONObjectUtils.toJSONString(cmd(((Number)r.get("revision")).longValue()))));work();return json(customer.get(casePath(r)));}
    void reviewerGrants(){grant("verification.review","VENUE",VA);grant("verification.evidence.read","VENUE",VA);}
    Map<String,Object> decision(Map<String,Object> r,String verdict){var b=cmd(((Number)r.get("revision")).longValue());b.put("verdict",verdict);b.put("reason",verdict.equals("VERIFIED")?"SYNTHETIC_MATCH_18_PLUS":"CORRECTION_REQUIRED");return b;}

    Map<String,Object> bankBody(Browser a)throws Exception{
      var staff=signedIn("staff");reviewerGrants();var r=ready(a);json(write(staff,"POST",reviewPath(r)+"/decisions",JSONObjectUtils.toJSONString(decision(r,"VERIFIED"))));
      var q=json(a.get("/api/quotes/"+r.get("quoteId")));
      assertThat(q.get("state")).isEqualTo("ACCEPTED"); // Verification already required exact explicit acceptance.
      return new HashMap<>(Map.of("quoteId",q.get("quoteId"),"quoteRevision",q.get("revision"),"contentHash",q.get("contentHash"),"commandKey",UUID.randomUUID().toString()));
    }
    Map<String,Object> bank(Browser a)throws Exception{return json(write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(bankBody(a))));}
    String bankPath(Map<String,Object> r){return "/api/bank/requests/"+r.get("id");}
    String readinessPath(Object quote){return "/api/bank/requests/readiness?quote="+quote;}
    // Persisted domain snapshots exclude Identity's normal session/security bookkeeping.
    Map<String,String> businessSnapshot(){
      var result=new java.util.TreeMap<String,String>();
      var tables=jdbc.sql("SELECT schemaname||'.'||tablename FROM pg_tables WHERE schemaname IN ('cinenest_pricing','cinenest_verification','cinenest_booking','cinenest_payments','cinenest_notifications','cinenest_access','cinenest_iot','cinenest_rooms') ORDER BY 1").query(String.class).list();
      for(String table:tables)result.put(table,jdbc.sql("SELECT coalesce(jsonb_agg(row_data ORDER BY row_data::text),'[]'::jsonb)::text FROM (SELECT to_jsonb(t) AS row_data FROM "+table+" t) s").query(String.class).single());
      return result;
    }
    Map<String,Object> unchangedReadiness(Browser customer,Object quote,String reason)throws Exception{
      var before=businessSnapshot();var response=customer.get(readinessPath(quote));var result=json(response);
      assertThat(response.headers().firstValue("Cache-Control").orElse("")).contains("private","no-store");
      assertThat(result).containsEntry("reason",reason).containsEntry("eligible",reason.equals("ELIGIBLE")).containsEntry("paymentVerified",false).containsEntry("bookingConfirmed",false);
      assertThat(businessSnapshot()).isEqualTo(before);return result;
    }
    @Test void bankReadinessIsOwnerScopedNonCreatingAndPostReplayRemainsAuthoritative()throws Exception{
      var a=signedIn("customer-a");var body=bankBody(a);var result=unchangedReadiness(a,body.get("quoteId"),"ELIGIBLE");
      assertThat(result).containsEntry("quoteRevision",body.get("quoteRevision")).containsEntry("contentHash",body.get("contentHash")).containsEntry("verificationReadiness","ELIGIBLE");
      assertThat(result.keySet()).containsExactlyInAnyOrder("quoteId","quoteRevision","contentHash","quoteExpiresAt","quoteSummary","verificationReadiness","eligible","reason","serverNow","synthetic","paymentVerified","bookingConfirmed","labels");
      assertThat(result.toString()).doesNotContain("uploadId","object_id","identity_evidence","access_grant","encryption-key");
      var created=json(write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(body)));
      assertThat(json(write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(body)))).isEqualTo(created);
      unchangedReadiness(a,body.get("quoteId"),"HOLD_ALREADY_CONVERTED");
      body.put("commandKey",UUID.randomUUID().toString());assertThat(write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(409);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_payment_request").query(Integer.class).single()).isEqualTo(1);
    }
    @ParameterizedTest @ValueSource(strings={"MISSING","PENDING","REJECTED"})
    void bankReadinessCannotSubstituteForCurrentVerification(String state)throws Exception{
      var a=signedIn("customer-a");Object quote;
      if(state.equals("MISSING")){var h=held(a,request(a,local()));var q=quote(a,issueRequest(a,h));json(write(a,"POST",quotePath(q)+"/accept",JSONObjectUtils.toJSONString(Map.of("expectedRevision",q.get("revision"),"contentHash",q.get("contentHash"),"disclosures",q.get("disclosures"),"idempotencyKey",UUID.randomUUID().toString()))));quote=q.get("quoteId");}
      else if(state.equals("PENDING"))quote=createCase(a).get("quoteId");
      else{var r=ready(a);reviewerGrants();json(write(signedIn("staff"),"POST",reviewPath(r)+"/decisions",JSONObjectUtils.toJSONString(decision(r,"REJECTED"))));quote=r.get("quoteId");}
      var result=unchangedReadiness(a,quote,"VERIFICATION_REQUIRED");assertThat(result.get("verificationReadiness")).isEqualTo("REQUIRED");
      var q=json(a.get("/api/quotes/"+quote));assertThat(write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(Map.of("quoteId",quote,"quoteRevision",q.get("revision"),"contentHash",q.get("contentHash"),"commandKey",UUID.randomUUID().toString()))).statusCode()).isEqualTo(409);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_payment_request").query(Integer.class).single()).isZero();
    }
    @Test void bankReadinessHidesForeignQuoteAndRequiresAuthenticationAndValidReference()throws Exception{
      var a=signedIn("customer-a");var body=bankBody(a);var b=signedIn("customer-b");
      var unknown=b.get(readinessPath(UUID.randomUUID()));var foreign=b.get(readinessPath(body.get("quoteId")));
      assertThat(foreign.statusCode()).isEqualTo(404);assertThat(foreign.body()).isEqualTo(unknown.body()).doesNotContain(body.get("contentHash").toString());
      assertThat(client.send(HttpRequest.newBuilder(URI.create(base()+readinessPath(body.get("quoteId")))).GET().build(),HttpResponse.BodyHandlers.ofString()).statusCode()).isEqualTo(401);
      assertThat(a.get(readinessPath("malformed")).statusCode()).isEqualTo(400);assertThat(a.get("/api/bank/requests/readiness").statusCode()).isEqualTo(400);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_payment_request").query(Integer.class).single()).isZero();
    }
    @Test void bankReadinessLoadsCurrentRevisionButNeverAcceptsIssuedQuote()throws Exception{
      var a=signedIn("customer-a");var h=held(a,request(a,local()));var q=quote(a,issueRequest(a,h));
      var changed=json(write(a,"POST",quotePath(q)+"/revisions",JSONObjectUtils.toJSONString(Map.of("expectedRevision",q.get("revision"),"optionalServiceIds",java.util.List.of(),"paymentMethod","BANK","idempotencyKey",UUID.randomUUID().toString()))));
      var read=unchangedReadiness(a,q.get("quoteId"),"QUOTE_NOT_ACCEPTED");assertThat(read).containsEntry("quoteRevision",changed.get("revision")).containsEntry("contentHash",changed.get("contentHash"));
      assertThat(write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(Map.of("quoteId",q.get("quoteId"),"quoteRevision",q.get("revision"),"contentHash",q.get("contentHash"),"commandKey",UUID.randomUUID().toString()))).statusCode()).isEqualTo(409);
    }
    @Test void bankReadinessFailsClosedWhenSyntheticPolicyIsUnavailable()throws Exception{
      var a=signedIn("customer-a");var body=bankBody(a);var env=(org.springframework.core.env.ConfigurableEnvironment)environment;env.getPropertySources().addFirst(new org.springframework.core.env.MapPropertySource("readiness-policy-unavailable",Map.of("cinenest.bank.request-seconds","0")));
      try{var response=a.get(readinessPath(body.get("quoteId")));assertThat(response.statusCode()).isEqualTo(503);assertThat(response.body()).doesNotContain(body.get("contentHash").toString());}finally{env.getPropertySources().remove("readiness-policy-unavailable");}
    }
    @Test void bankReadinessDoesNotReconcileExpiredOrOperationallyInvalidHolds()throws Exception{
      var a=signedIn("customer-a");var body=bankBody(a);UUID hold=jdbc.sql("SELECT hold_id FROM cinenest_pricing.quotation WHERE quote_id=:id").param("id",UUID.fromString(body.get("quoteId").toString())).query(UUID.class).single();
      jdbc.sql("UPDATE cinenest_rooms.room SET enabled=FALSE,version=version+1 WHERE room_id=:id").param("id",RID).update();unchangedReadiness(a,body.get("quoteId"),"HOLD_INELIGIBLE");
      jdbc.sql("UPDATE cinenest_rooms.room SET enabled=TRUE,version=version+1 WHERE room_id=:id").param("id",RID).update();expire(Map.of("holdId",hold));unchangedReadiness(a,body.get("quoteId"),"HOLD_EXPIRED");
      assertThat(jdbc.sql("SELECT state FROM cinenest_booking.reservation_hold WHERE hold_id=:id").param("id",hold).query(String.class).single()).isEqualTo("ACTIVE");
      assertThat(write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(409);
    }
    @Test void bankPostRejectsStaleRevisionHashAndVerificationChangedAfterReadiness()throws Exception{
      var a=signedIn("customer-a");var body=bankBody(a);unchangedReadiness(a,body.get("quoteId"),"ELIGIBLE");
      var stale=new HashMap<>(body);stale.put("quoteRevision",((Number)body.get("quoteRevision")).longValue()+1);assertThat(write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(stale)).statusCode()).isEqualTo(409);
      stale=new HashMap<>(body);stale.put("contentHash","0".repeat(64));assertThat(write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(stale)).statusCode()).isEqualTo(409);
      jdbc.sql("UPDATE cinenest_verification.verification_request SET state='REVOKED',revision=revision+1 WHERE quote_id=:q").param("q",UUID.fromString(body.get("quoteId").toString())).update();unchangedReadiness(a,body.get("quoteId"),"VERIFICATION_REQUIRED");
      assertThat(write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(409);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_bank_request_hold").query(Integer.class).single()).isZero();
    }
    @ParameterizedTest @ValueSource(strings={"LEAD_TIME_REQUIRED","DEADLINES_EXCEED_SESSION_START","REVIEW_WINDOW_CLOSED"})
    void bankReadinessAndCreationShareConfiguredTimingRules(String reason)throws Exception{
      var a=signedIn("customer-a");var body=bankBody(a);Map<String,Object> overrides=switch(reason){case "LEAD_TIME_REQUIRED"->Map.of("cinenest.bank.lead-seconds","1000000");case "DEADLINES_EXCEED_SESSION_START"->Map.of("cinenest.bank.request-seconds","1000000");default->{var local=java.time.LocalTime.now(java.time.ZoneId.of("Asia/Colombo"));yield local.isBefore(java.time.LocalTime.NOON)?Map.of("cinenest.bank.review-opens","12:00","cinenest.bank.review-closes","13:00"):Map.of("cinenest.bank.review-opens","00:00","cinenest.bank.review-closes","01:00");}};
      var env=(org.springframework.core.env.ConfigurableEnvironment)environment;env.getPropertySources().addFirst(new org.springframework.core.env.MapPropertySource("bank-readiness-timing",overrides));
      try{unchangedReadiness(a,body.get("quoteId"),reason);assertThat(write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(409);}finally{env.getPropertySources().remove("bank-readiness-timing");}
    }
    @Test void bankReadinessDoesNotPermitPostAfterAccountSuspension()throws Exception{
      var a=signedIn("customer-a");var body=bankBody(a);unchangedReadiness(a,body.get("quoteId"),"ELIGIBLE");jdbc.sql("UPDATE cinenest_identity.account SET eligibility='SUSPENDED' WHERE account_id=:id").param("id",A).update();
      assertThat(write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(body)).statusCode()).isIn(401,403);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_payment_request").query(Integer.class).single()).isZero();
    }
    @Test void bankReadinessDoesNotWaitForVerificationRowLock()throws Exception{
      var a=signedIn("customer-a");var body=bankBody(a);
      try(var connection=DriverManager.getConnection(System.getenv("CINENEST_DB_URL"),System.getenv("CINENEST_DB_USER"),System.getenv("CINENEST_DB_PASSWORD"));var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){
        connection.setAutoCommit(false);try(var statement=connection.prepareStatement("SELECT request_id FROM cinenest_verification.verification_request WHERE quote_id=? FOR UPDATE")){statement.setObject(1,UUID.fromString(body.get("quoteId").toString()));statement.executeQuery().close();}
        var read=pool.submit(()->json(a.get(readinessPath(body.get("quoteId")))));
        try{assertThat(read.get(5,java.util.concurrent.TimeUnit.SECONDS)).containsEntry("eligible",true);}finally{connection.rollback();}
      }
    }
    @Test void concurrentBankCommandsAfterReadinessProduceOnlyOneConversion()throws Exception{
      var a=signedIn("customer-a");var body=bankBody(a);unchangedReadiness(a,body.get("quoteId"),"ELIGIBLE");var other=new HashMap<>(body);other.put("commandKey",UUID.randomUUID().toString());
      try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){
        var first=pool.submit(()->write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(body)));var second=pool.submit(()->write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(other)));
        assertThat(java.util.List.of(first.get(10,java.util.concurrent.TimeUnit.SECONDS).statusCode(),second.get(10,java.util.concurrent.TimeUnit.SECONDS).statusCode())).containsExactlyInAnyOrder(200,409);
      }
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_bank_request_hold").query(Integer.class).single()).isEqualTo(1);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_payment_request").query(Integer.class).single()).isEqualTo(1);
    }
    String financePath(Map<String,Object> r){return "/api/admin/venues/"+VA+"/bank/requests/"+r.get("id");}
    void bankGrants(){grant("bank.claim.review","VENUE",VA);grant("bank.evidence.read","VENUE",VA);grant("bank.claim.escalate","VENUE",VA);}
    Map<String,Object> claimBody(Map<String,Object> r){var b=cmd(((Number)r.get("revision")).longValue());b.put("declaredPaidAt",java.time.Instant.now().toString());b.put("declaredAmountMinor","1");b.put("declaredReference","SYNTHETIC-NOT-A-BANK-REFERENCE");return b;}
    Map<String,Object> claim(Browser a,Map<String,Object> r)throws Exception{return json(write(a,"POST",bankPath(r)+"/claims",JSONObjectUtils.toJSONString(claimBody(r))));}
    Map<String,Object> bankReady(Browser a)throws Exception{var r=claim(a,bank(a));r=json(write(a,"POST","/api/bank/claims/"+r.get("claimId")+"/uploads",JSONObjectUtils.toJSONString(cmd(((Number)r.get("revision")).longValue()))));String upload=r.get("uploadId").toString();assertThat(bankUpload(a,upload,RECEIPT,"image/png").statusCode()).isEqualTo(200);r=json(write(a,"POST","/api/bank/uploads/"+upload+"/complete",JSONObjectUtils.toJSONString(cmd(((Number)r.get("revision")).longValue()))));bankWork();return json(a.get(bankPath(r)));}
    HttpResponse<String> bankUpload(Browser a,String id,byte[] bytes,String mime)throws Exception{if(a.csrfToken==null)a.csrfToken=(String)JSONObjectUtils.parse(a.get("/api/session/csrf").body()).get("token");return client.send(HttpRequest.newBuilder(URI.create(base()+"/api/bank/uploads/"+id+"/content")).header("Cookie",a.cookie).header("X-CSRF-TOKEN",a.csrfToken).header("Content-Type",mime).PUT(HttpRequest.BodyPublishers.ofByteArray(bytes)).build(),HttpResponse.BodyHandlers.ofString());}
    void bankWork(){org.springframework.test.util.ReflectionTestUtils.invokeMethod(context.getBean("bankService"),"reconcile");}
    Map<String,Object> outcome(Map<String,Object> r,String action){var b=cmd(((Number)r.get("revision")).longValue());b.put("action",action);b.put("reason",action.equals("REVIEWED")?"SYNTHETIC_REVIEW":"CORRECTION_REQUIRED");return b;}
    @Test void realDatabaseRequestConvertsExactlyOneHoldAndPreservesSyntheticTerms()throws Exception{
      var a=signedIn("customer-a");var r=bank(a);assertThat(r.get("synthetic")).isEqualTo(true);assertThat(r.get("paymentVerified")).isEqualTo(false);assertThat(r.get("bookingConfirmed")).isEqualTo(false);assertThat(r.get("inventoryState")).isEqualTo("ACTIVE");assertThat(r.get("amountMinor")).isEqualTo("12352");
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_bank_request_hold").query(Integer.class).single()).isEqualTo(1);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.inventory_block WHERE blocking").query(Integer.class).single()).isEqualTo(1);
      assertThatThrownBy(()->jdbc.sql("UPDATE cinenest_payments.bank_payment_request SET amount_minor=1,revision=revision+1").update()).isInstanceOf(DataAccessException.class);
      assertThat(a.get("/api/bank/requests/"+r.get("id")+"/allocate").statusCode()).isEqualTo(403);
    }
    @Test void claimIdempotencyRejectsChangedPayloadAndNeverChangesExpectedMoney()throws Exception{
      var a=signedIn("customer-a");var r=bank(a);var b=claimBody(r);var result=json(write(a,"POST",bankPath(r)+"/claims",JSONObjectUtils.toJSONString(b)));assertThat(result.get("amountMinor")).isEqualTo(r.get("amountMinor"));assertThat(json(write(a,"POST",bankPath(r)+"/claims",JSONObjectUtils.toJSONString(b))).get("claimId")).isEqualTo(result.get("claimId"));b.put("declaredAmountMinor","2");assertThat(write(a,"POST",bankPath(r)+"/claims",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);
    }
    @Test void privateEvidenceReviewedWithoutCreditAllocationOrConfirmation()throws Exception{
      var a=signedIn("customer-a");var staff=signedIn("staff");bankGrants();var r=bankReady(a);assertThat(r.get("evidence").toString()).contains("READY");var decided=json(write(staff,"POST",financePath(r)+"/decisions",JSONObjectUtils.toJSONString(outcome(r,"REVIEWED"))));assertThat(decided.get("reviewState")).isEqualTo("REVIEWED");assertThat(decided.get("paymentVerified")).isEqualTo(false);assertThat(decided.get("bookingConfirmed")).isEqualTo(false);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_work WHERE kind='NOTIFY'").query(Integer.class).single()).isGreaterThan(0);bankWork();bankWork();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_work WHERE kind='NOTIFY' AND state='DELIVERY_DISABLED'").query(Integer.class).single()).isGreaterThan(0);
    }
    @Test void ownerVenueSelfReviewStitchingAndRevocationAreDenied()throws Exception{
      var a=signedIn("customer-a");var b=signedIn("customer-b");var staff=signedIn("staff");var r=bank(a);assertThat(b.get(bankPath(r)).statusCode()).isEqualTo(404);assertThat(staff.get(financePath(r)).statusCode()).isEqualTo(403);grant("bank.claim.review","VENUE",VA);grant("bank.evidence.read","VENUE",VB);assertThat(staff.get(financePath(r)).statusCode()).isEqualTo(403);var g=grant("bank.evidence.read","VENUE",VA);assertThat(staff.get(financePath(r)).statusCode()).isEqualTo(200);jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE grant_id=:id").param("id",g).update();assertThat(staff.get(financePath(r)).statusCode()).isEqualTo(403);grantTo(A,VA,"bank.claim.review");grantTo(A,VA,"bank.evidence.read");assertThat(a.get(financePath(r)).statusCode()).isEqualTo(404);jdbc.sql("UPDATE cinenest_identity.account SET eligibility='SUSPENDED' WHERE account_id=:a").param("a",A).update();assertThat(a.get(bankPath(r)).statusCode()).isEqualTo(401);
    }
    @Test void csrfAndRealReceiptAndPdfAreRejected()throws Exception{
      var a=signedIn("customer-a");var r=claim(a,bank(a));assertThat(a.call("POST",base()+bankPath(r)+"/resubmissions",Map.of()).statusCode()).isEqualTo(403);r=json(write(a,"POST","/api/bank/claims/"+r.get("claimId")+"/uploads",JSONObjectUtils.toJSONString(cmd(((Number)r.get("revision")).longValue()))));assertThat(bankUpload(a,r.get("uploadId").toString(),IMAGE,"image/png").statusCode()).isEqualTo(415);
      var current=json(a.get(bankPath(r)));current=json(write(a,"POST","/api/bank/claims/"+current.get("claimId")+"/uploads",JSONObjectUtils.toJSONString(cmd(((Number)current.get("revision")).longValue()))));assertThat(bankUpload(a,current.get("uploadId").toString(),"%PDF synthetic".getBytes(),"application/pdf").statusCode()).isEqualTo(415);
    }
    @Test void concurrentReviewDecisionsAreGuarded()throws Exception{
      var a=signedIn("customer-a");var staff=signedIn("staff");bankGrants();var r=bankReady(a);var one=outcome(r,"REVIEWED");var two=outcome(r,"REJECTED");try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){var f=pool.submit(()->write(staff,"POST",financePath(r)+"/decisions",JSONObjectUtils.toJSONString(one)));var g=pool.submit(()->write(staff,"POST",financePath(r)+"/decisions",JSONObjectUtils.toJSONString(two)));assertThat(java.util.List.of(f.get().statusCode(),g.get().statusCode())).containsExactlyInAnyOrder(200,409);}assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_review_decision").query(Integer.class).single()).isEqualTo(1);
    }
    @Test void populatedV8UpgradeAndRepeatPreserveExistingRows()throws Exception{
      String url=System.getenv("CINENEST_DB_URL"),user=System.getenv("CINENEST_DB_USER"),password=System.getenv("CINENEST_DB_PASSWORD"),database="bank_upgrade_"+UUID.randomUUID().toString().replace("-","");String target=url.substring(0,url.lastIndexOf('/')+1)+database;
      try(var c=DriverManager.getConnection(url,user,password);var sql=c.createStatement()){sql.execute("CREATE DATABASE "+database);}try{Flyway.configure().dataSource(target,user,password).target("8").load().migrate();try(var c=DriverManager.getConnection(target,user,password);var sql=c.createStatement()){sql.execute("INSERT INTO cinenest_rooms.venue(venue_id,code,display_name,timezone) VALUES('00000000-0000-4000-8000-000000000001','KEEP','Retained V8','Asia/Colombo')");}var f=Flyway.configure().dataSource(target,user,password).target("9").load();assertThat(f.migrate().migrationsExecuted).isEqualTo(1);assertThat(f.migrate().migrationsExecuted).isZero();f.validate();try(var c=DriverManager.getConnection(target,user,password);var sql=c.createStatement();var rs=sql.executeQuery("SELECT display_name FROM cinenest_rooms.venue WHERE code='KEEP'")){assertThat(rs.next()).isTrue();assertThat(rs.getString(1)).isEqualTo("Retained V8");}}finally{try(var c=DriverManager.getConnection(url,user,password);var sql=c.createStatement()){sql.execute("DROP DATABASE "+database);}}
    }
    @Test void mandatoryAuditFailureRollsBackDecisionAndIdempotency()throws Exception{
      var a=signedIn("customer-a");var staff=signedIn("staff");bankGrants();var r=bankReady(a);var body=outcome(r,"REVIEWED");
      jdbc.sql("CREATE FUNCTION cinenest_payments.test_audit_failure() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'SYNTHETIC audit unavailable'; END $$").update();
      jdbc.sql("CREATE TRIGGER test_audit_failure BEFORE INSERT ON cinenest_payments.bank_audit FOR EACH ROW EXECUTE FUNCTION cinenest_payments.test_audit_failure()").update();
      try{assertThat(write(staff,"POST",financePath(r)+"/decisions",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(503);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_review_decision").query(Integer.class).single()).isZero();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_command WHERE command_key=:key").param("key",UUID.fromString(body.get("commandKey").toString())).query(Integer.class).single()).isZero();}
      finally{jdbc.sql("DROP TRIGGER test_audit_failure ON cinenest_payments.bank_audit").update();jdbc.sql("DROP FUNCTION cinenest_payments.test_audit_failure()").update();}
      assertThat(write(staff,"POST",financePath(r)+"/decisions",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(200);
    }
    @Test void duplicateHintsAndRestrictedAuditedPreviewsDoNotProveFunds()throws Exception{
      var a=signedIn("customer-a");var staff=signedIn("staff");var r=bankReady(a);var evidence=((java.util.List<Map<String,Object>>)r.get("evidence")).getFirst();String path=financePath(r)+"/evidence/"+evidence.get("id");assertThat(staff.get(path).statusCode()).isEqualTo(403);bankGrants();assertThat(staff.get(path).statusCode()).isEqualTo(200);assertThat(a.get(path).statusCode()).isEqualTo(403);
      var more=json(write(a,"POST","/api/bank/claims/"+r.get("claimId")+"/uploads",JSONObjectUtils.toJSONString(cmd(((Number)r.get("revision")).longValue()))));assertThat(bankUpload(a,more.get("uploadId").toString(),RECEIPT,"image/png").statusCode()).isEqualTo(200);more=json(write(a,"POST","/api/bank/uploads/"+more.get("uploadId")+"/complete",JSONObjectUtils.toJSONString(cmd(((Number)more.get("revision")).longValue()))));bankWork();r=json(a.get(bankPath(more)));assertThat(r.get("evidence").toString()).contains("possibleDuplicate=true");assertThat(r.get("paymentVerified")).isEqualTo(false);assertThat(write(a,"POST","/api/bank/claims/"+r.get("claimId")+"/uploads",JSONObjectUtils.toJSONString(cmd(((Number)r.get("revision")).longValue()))).statusCode()).isEqualTo(409);
    }
    @Test void evidenceCompletionAloneDefinesTimelinessAndExpiryDoesNotRenewInventory()throws Exception{
      var env=(org.springframework.core.env.ConfigurableEnvironment)environment;var overrides=new org.springframework.core.env.MapPropertySource("bank-short-test",Map.of("cinenest.bank.request-seconds","1","cinenest.bank.initiation-seconds","1","cinenest.bank.submission-seconds","1","cinenest.bank.review-seconds","1","cinenest.bank.hold-seconds","1","cinenest.bank.escalation-seconds","2"));env.getPropertySources().addFirst(overrides);
      try{var a=signedIn("customer-a");var r=claim(a,bank(a));assertThat(r.get("submissionTimely")).isEqualTo(false);String until=r.get("inventoryExpiresAt").toString();Thread.sleep(1200);bankWork();r=json(a.get(bankPath(r)));assertThat(r.get("requestState")).isEqualTo("EXPIRED");assertThat(r.get("inventoryState")).isEqualTo("EXPIRED");var late=json(write(a,"POST",bankPath(r)+"/resubmissions",JSONObjectUtils.toJSONString(claimBody(r))));assertThat(late.get("inventoryExpiresAt")).isEqualTo(until);assertThat(late.get("inventoryState")).isEqualTo("EXPIRED");assertThat(late.get("paymentVerified")).isEqualTo(false);}
      finally{env.getPropertySources().remove("bank-short-test");}
    }
    @Test void disabledAndFailedNotificationIntentSurvivesRetryAndWorkerReentry()throws Exception{
      var a=signedIn("customer-a");var r=claim(a,bank(a));Object service=context.getBean("bankService"),original=org.springframework.test.util.ReflectionTestUtils.getField(service,"notice");org.springframework.test.util.ReflectionTestUtils.setField(service,"notice",com.cinenest.payments.internal.BankFaults.noticeFailure());
      try{bankWork();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_work WHERE kind='NOTIFY' AND state='FAILED'").query(Integer.class).single()).isEqualTo(1);assertThat(json(a.get(bankPath(r))).get("reviewState")).isEqualTo("PENDING");}finally{org.springframework.test.util.ReflectionTestUtils.setField(service,"notice",original);}
      Thread.sleep(1100);bankWork();bankWork();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_work WHERE kind='NOTIFY' AND state='DELIVERY_DISABLED'").query(Integer.class).single()).isEqualTo(1);
    }
    @Test void cleanupReconcilesOnlyBankOwnedEncryptedObjects()throws Exception{
      var env=(org.springframework.core.env.ConfigurableEnvironment)environment;env.getPropertySources().addFirst(new org.springframework.core.env.MapPropertySource("bank-retention-test",Map.of("cinenest.bank.upload-seconds","1","cinenest.bank.retention-seconds","2")));
      try{var a=signedIn("customer-a");var r=bankReady(a);var dir=STORE.resolve("bank");var unrelated=dir.resolve("unrelated-"+UUID.randomUUID()+".enc");java.nio.file.Files.writeString(unrelated,"SYNTHETIC unrelated content");Thread.sleep(2200);bankWork();assertThat(jdbc.sql("SELECT state FROM cinenest_payments.bank_receipt_evidence").query(String.class).single()).isEqualTo("DELETED");assertThat(java.nio.file.Files.exists(unrelated)).isTrue();assertThat(json(a.get(bankPath(r))).get("paymentVerified")).isEqualTo(false);}
      finally{env.getPropertySources().remove("bank-retention-test");}
    }

    @Test void expiredCheckoutHoldCannotConvertAndMissingTimingFailsClosed()throws Exception{
      var a=signedIn("customer-a");var body=bankBody(a);var env=(org.springframework.core.env.ConfigurableEnvironment)environment;env.getPropertySources().addFirst(new org.springframework.core.env.MapPropertySource("bank-missing-policy",Map.of("cinenest.bank.request-seconds","0")));try{assertThat(write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(503);}finally{env.getPropertySources().remove("bank-missing-policy");}
      var quote=json(a.get("/api/quotes/"+body.get("quoteId")));expire(Map.of("holdId",quote.get("holdId")));assertThat(write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(409);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_bank_request_hold").query(Integer.class).single()).isZero();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_payment_request").query(Integer.class).single()).isZero();
    }
    @Test void handoverRequiresAnotherCurrentlyScopedReviewerAndAppendsAttribution()throws Exception{
      var a=signedIn("customer-a");var staff=signedIn("staff");bankGrants();var r=bankReady(a);var b=outcome(r,"REVIEWED");b.put("action","HANDOVER");b.put("reason","STAFF_HANDOVER");b.put("handoverTo",B.toString());assertThat(write(staff,"POST",financePath(r)+"/escalations",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(403);grantTo(B,VA,"bank.claim.review");grantTo(B,VA,"bank.evidence.read");var result=json(write(staff,"POST",financePath(r)+"/escalations",JSONObjectUtils.toJSONString(b)));assertThat(result.get("history").toString()).contains("HANDOVER",B.toString());assertThat(result.get("paymentVerified")).isEqualTo(false);
    }

    @Test void expiredProcessingLeaseRecoversAndStaleWorkerCannotOverwriteNewAttempt()throws Exception{
      var a=signedIn("customer-a");var r=claim(a,bank(a));r=json(write(a,"POST","/api/bank/claims/"+r.get("claimId")+"/uploads",JSONObjectUtils.toJSONString(cmd(((Number)r.get("revision")).longValue()))));String upload=r.get("uploadId").toString();assertThat(bankUpload(a,upload,RECEIPT,"image/png").statusCode()).isEqualTo(200);json(write(a,"POST","/api/bank/uploads/"+upload+"/complete",JSONObjectUtils.toJSONString(cmd(((Number)r.get("revision")).longValue()))));
      Object service=context.getBean("bankService"),original=org.springframework.test.util.ReflectionTestUtils.getField(service,"scanner");var entered=new java.util.concurrent.CountDownLatch(1);var release=new java.util.concurrent.CountDownLatch(1);org.springframework.test.util.ReflectionTestUtils.setField(service,"scanner",com.cinenest.payments.internal.BankFaults.delayedScanner(entered,release));
      try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){var stale=pool.submit(()->bankWork());try{assertThat(entered.await(5,java.util.concurrent.TimeUnit.SECONDS)).isTrue();Thread.sleep(1100);org.springframework.test.util.ReflectionTestUtils.setField(service,"scanner",original);bankWork();}finally{release.countDown();org.springframework.test.util.ReflectionTestUtils.setField(service,"scanner",original);}stale.get(10,java.util.concurrent.TimeUnit.SECONDS);}
      assertThat(jdbc.sql("SELECT state FROM cinenest_payments.bank_receipt_evidence WHERE evidence_id=:id").param("id",UUID.fromString(upload)).query(String.class).single()).isEqualTo("READY");assertThat(jdbc.sql("SELECT attempts FROM cinenest_payments.bank_work WHERE evidence_id=:id AND kind='SCAN'").param("id",UUID.fromString(upload)).query(Integer.class).single()).isEqualTo(2);
    }

    @Test void eligibilityDeadlineIsRecheckedAfterWaitingForDecisionLock()throws Exception{
      var a=signedIn("customer-a");var staff=signedIn("staff");reviewerGrants();var r=ready(a);json(write(staff,"POST",reviewPath(r)+"/decisions",JSONObjectUtils.toJSONString(decision(r,"VERIFIED"))));UUID request=UUID.fromString(r.get("id").toString()),quote=UUID.fromString(r.get("quoteId").toString());
      jdbc.sql("UPDATE cinenest_verification.verification_request SET valid_until=clock_timestamp()+INTERVAL '2 seconds',revision=revision+1 WHERE request_id=:id").param("id",request).update();
      try(var connection=DriverManager.getConnection(System.getenv("CINENEST_DB_URL"),System.getenv("CINENEST_DB_USER"),System.getenv("CINENEST_DB_PASSWORD"));var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){
        connection.setAutoCommit(false);try(var statement=connection.prepareStatement("SELECT request_id FROM cinenest_verification.verification_request WHERE request_id=? FOR UPDATE")){statement.setObject(1,request);statement.executeQuery().close();}
        var pid=new java.util.concurrent.atomic.AtomicInteger();var waiting=pool.submit(()->new org.springframework.transaction.support.TransactionTemplate(transactions).execute(t->{pid.set(jdbc.sql("SELECT pg_backend_pid()").query(Integer.class).single());return context.getBean(com.cinenest.verification.BankEligibility.class).eligible(A,quote,VA);}));
        boolean blocked=false;for(int n=0;n<30;n++){if(pid.get()!=0&&jdbc.sql("SELECT count(*) FROM pg_stat_activity WHERE pid=:pid AND wait_event_type='Lock'").param("pid",pid.get()).query(Integer.class).single()==1){blocked=true;break;}Thread.sleep(20);}assertThat(blocked).isTrue();Thread.sleep(2100);connection.commit();assertThat(waiting.get(5,java.util.concurrent.TimeUnit.SECONDS)).isFalse();
      }
    }

    @Test void failedRequestAuditAtomicallyRollsBackBookingConversionAndCanRetry()throws Exception{
      var a=signedIn("customer-a");var body=bankBody(a);var quote=json(a.get("/api/quotes/"+body.get("quoteId")));UUID hold=UUID.fromString(quote.get("holdId").toString());var original=jdbc.sql("SELECT expires_at FROM cinenest_booking.reservation_hold WHERE hold_id=:id").param("id",hold).query(java.time.OffsetDateTime.class).single();
      jdbc.sql("CREATE FUNCTION cinenest_payments.test_create_audit_failure() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'SYNTHETIC audit unavailable'; END $$").update();jdbc.sql("CREATE TRIGGER test_create_audit_failure BEFORE INSERT ON cinenest_payments.bank_audit FOR EACH ROW EXECUTE FUNCTION cinenest_payments.test_create_audit_failure()").update();
      try{assertThat(write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(503);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_bank_request_hold").query(Integer.class).single()).isZero();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_payment_request").query(Integer.class).single()).isZero();assertThat(jdbc.sql("SELECT expires_at FROM cinenest_booking.reservation_hold WHERE hold_id=:id").param("id",hold).query(java.time.OffsetDateTime.class).single()).isEqualTo(original);}
      finally{jdbc.sql("DROP TRIGGER test_create_audit_failure ON cinenest_payments.bank_audit").update();jdbc.sql("DROP FUNCTION cinenest_payments.test_create_audit_failure()").update();}
      assertThat(write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(200);
    }

    Process restartedWorker(String name)throws Exception{
      var config=new HashMap<String,Object>();for(String key:java.util.List.of("policy-version","lead-seconds","request-seconds","initiation-seconds","submission-seconds","review-seconds","hold-seconds","escalation-seconds","upload-seconds","retention-seconds","cleanup-seconds","review-opens","review-closes","fixture-sha256","storage-root","encryption-key"))config.put("cinenest.bank."+key,environment.getRequiredProperty("cinenest.bank."+key));
      config.put("cinenest.bank.ledger.enabled",false);config.put("cinenest.bank.ledger.worker-enabled",true);config.put("cinenest.bank.ledger.worker-delay-ms",100);for(String k:java.util.List.of("venue-id","fixture-credited-at","resolution-seconds"))config.put("cinenest.bank.ledger."+k,environment.getRequiredProperty("cinenest.bank.ledger."+k));config.put("cinenest.bank.enabled",false);config.put("cinenest.bank.worker-enabled",true);config.put("cinenest.bank.worker-delay-ms",100);config.put("spring.datasource.hikari.maximum-pool-size",2);config.put("spring.datasource.hikari.minimum-idle",0);config.put("cinenest.pricing.publication-worker.enabled",false);
      if(name.startsWith("iot-")){for(String k:java.util.List.of("enabled","mode","ttl-seconds","freshness-seconds","rate-count","rate-seconds","attempt-limit"))config.put("cinenest.iot."+k,environment.getRequiredProperty("cinenest.iot."+k));config.put("cinenest.iot.worker-enabled",true);config.put("cinenest.iot.worker-delay-ms",100);}
      if(name.startsWith("notification-")){for(String k:java.util.List.of("enabled","channel","adapter","synthetic-accounts","expiry-seconds","retention-seconds","attempt-limit","retry-seconds","lease-seconds","rate-count","rate-seconds","worker-delay-ms"))config.put("cinenest.notifications."+k,environment.getRequiredProperty("cinenest.notifications."+k));config.put("cinenest.notifications.worker-enabled",true);}
      config.put("cinenest.booking.extension-reservations.worker-enabled",name.startsWith("extension-"));
      if(name.startsWith("extension-")){config.put("cinenest.identity.enabled",true);for(String k:java.util.List.of("session-timeout-seconds","issuer","authorization-uri","token-uri","jwk-set-uri","client-id","client-secret"))config.put("cinenest.identity."+k,environment.getRequiredProperty("cinenest.identity."+k));for(String key:java.util.List.of("enabled","rate-count","rate-seconds","approval-reference"))config.put("cinenest.booking.extension-reservations."+key,environment.getRequiredProperty("cinenest.booking.extension-reservations."+key));config.put("cinenest.booking.extension-reservations.poll-ms",100);}
      if(name.startsWith("recovery-read-")){config.put("cinenest.identity.enabled",true);for(String k:java.util.List.of("session-timeout-seconds","issuer","authorization-uri","token-uri","jwk-set-uri","client-id","client-secret"))config.put("cinenest.identity."+k,environment.getRequiredProperty("cinenest.identity."+k));config.put("cinenest.booking.extension-reservations.enabled",false);config.put("cinenest.booking.extension-reservations.worker-enabled",false);config.put("cinenest.bank.worker-enabled",false);config.put("cinenest.bank.ledger.worker-enabled",false);}
      var builder=new ProcessBuilder(PathJava(),"-Djava.awt.headless=true","-cp",System.getProperty("surefire.test.class.path",System.getProperty("java.class.path")),"com.cinenest.CineNestApplication","--spring.profiles.active=synthetic-quotation","--server.address=127.0.0.1","--server.port=0");builder.environment().put("SPRING_APPLICATION_JSON",JSONObjectUtils.toJSONString(config));builder.redirectErrorStream(true);builder.redirectOutput(STORE.resolve(name+".log").toFile());return builder.start();
    }
    String PathJava(){return java.nio.file.Path.of(System.getProperty("java.home"),"bin","java").toString();}
    void stopWorker(Process child)throws Exception{child.destroy();if(!child.waitFor(10,java.util.concurrent.TimeUnit.SECONDS)){child.destroyForcibly();assertThat(child.waitFor(5,java.util.concurrent.TimeUnit.SECONDS)).isTrue();}}
    void awaitDisabled(Process child,int count)throws Exception{for(int n=0;n<300;n++){assertThat(child.isAlive()).as("Isolated restarted worker must remain available; inspect synthetic test log").isTrue();if(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_work WHERE kind='NOTIFY' AND state='DELIVERY_DISABLED'").query(Integer.class).single()==count)return;Thread.sleep(50);}throw new AssertionError("Restarted worker did not recover durable notification intent");}
    @Test void actualWorkerProcessRestartRecoversDurableIntentWithoutLiveDelivery()throws Exception{
      var a=signedIn("customer-a");var r=claim(a,bank(a));Process first=restartedWorker("worker-before-restart");try{awaitDisabled(first,1);}finally{stopWorker(first);}
      r=json(a.get(bankPath(r)));r=json(write(a,"POST",bankPath(r)+"/resubmissions",JSONObjectUtils.toJSONString(claimBody(r))));Process second=restartedWorker("worker-after-restart");try{awaitDisabled(second,2);}finally{stopWorker(second);}
      var current=json(a.get(bankPath(r)));assertThat(current.get("reviewState")).isEqualTo("PENDING");assertThat(current.get("paymentVerified")).isEqualTo(false);assertThat(current.get("bookingConfirmed")).isEqualTo(false);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_receipt_claim").query(Integer.class).single()).isEqualTo(2);
    }


    String ledgerRoot(){return "/api/admin/venues/"+VA+"/bank";}
    Map<String,Object> financial(long revision){return new HashMap<>(Map.of("expectedRevision",revision,"commandKey",UUID.randomUUID().toString(),"reason","SYNTHETIC controlled financial test"));}
    void financeGrants(){jdbc.sql("INSERT INTO cinenest_identity.account_scope VALUES(:a,:v) ON CONFLICT DO NOTHING").param("a",B).param("v",VA).update();for(UUID actor:java.util.List.of(STAFF,B))for(String permission:java.util.List.of("bank.synthetic.credit.verify","bank.synthetic.credit.read","bank.synthetic.allocate","bank.synthetic.resolve","bank.synthetic.correct.request","bank.synthetic.correct.approve"))jdbc.sql("INSERT INTO cinenest_identity.access_grant VALUES(:id,:a,:p,'VENUE',:v,'ACTIVE',clock_timestamp()-INTERVAL '1 minute',clock_timestamp()+INTERVAL '1 hour',0)").param("id",UUID.randomUUID()).param("a",actor).param("p",permission).param("v",VA).update();}
    Map<String,Object> credit(Browser staff,String fixture)throws Exception{var b=financial(0);b.put("fixtureKey",fixture);return json(write(staff,"POST",ledgerRoot()+"/credits",JSONObjectUtils.toJSONString(b)));}
    Map<String,Object> match(Browser allocator,Map<String,Object> r,Map<String,Object> c)throws Exception{var b=financial(((Number)r.get("revision")).longValue());b.put("requestId",r.get("id"));json(write(allocator,"POST",ledgerRoot()+"/credits/"+c.get("id")+"/matches",JSONObjectUtils.toJSONString(b)));return json(signedIn("customer-a").get(bankPath(r)));}
    HttpResponse<String> allocateCredit(Browser allocator,Map<String,Object> r,Map<String,Object> c,long amount)throws Exception{var b=financial(((Number)r.get("revision")).longValue());b.put("creditId",c.get("id"));b.put("amountMinor",amount);return write(allocator,"POST",ledgerRoot()+"/requests/"+r.get("id")+"/allocations",JSONObjectUtils.toJSONString(b));}
    @Test void syntheticCreditAdmissionRequiresIndependentSourceAndDeduplicatesOverlappingStatements()throws Exception{
      financeGrants();var staff=signedIn("staff");var body=financial(0);body.put("fixtureKey","REAL-BANK-UNKNOWN");assertThat(write(staff,"POST",ledgerRoot()+"/credits",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(400);
      var c=credit(staff,"SYNTHETIC-BANK-100");assertThat(c.get("paymentVerified")).isEqualTo(false);assertThat(java.time.Instant.parse(c.get("creditedAt").toString())).isNotNull();assertThat(c.toString()).doesNotContain("owner_id","account_identity","movement_identity");body.put("fixtureKey","SYNTHETIC-OVERLAP-100");assertThat(write(staff,"POST",ledgerRoot()+"/credits",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(409);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.incoming_payment_credit").query(Integer.class).single()).isEqualTo(1);
      assertThat(staff.get(ledgerRoot()+"/credits").statusCode()).isEqualTo(200);
    }
    @Test void partialTopupsAndFinalFundingCreateOneSyntheticProtectedBooking()throws Exception{
      financeGrants();var customer=signedIn("customer-a");var staff=signedIn("staff");var allocator=signedIn("customer-b");var r=bank(customer);var first=credit(staff,"SYNTHETIC-BANK-100");r=match(allocator,r,first);json(allocateCredit(allocator,r,first,100));r=json(customer.get(bankPath(r)));var second=credit(staff,"SYNTHETIC-BANK-50000");r=match(allocator,r,second);long due=Long.parseLong(r.get("amountMinor").toString());var result=json(allocateCredit(allocator,r,second,due-100));assertThat(result.get("syntheticBookingStatus")).isEqualTo("SIMULATED_CONFIRMED");assertThat(result.get("bookingConfirmed")).isEqualTo(false);assertThat(customer.get("/api/bookings/"+result.get("bookingId")).statusCode()).isEqualTo(200);assertThat(allocator.get("/api/bookings/"+result.get("bookingId")).statusCode()).isEqualTo(200);
      assertThat(jdbc.sql("SELECT actor_id FROM cinenest_booking.inventory_audit WHERE action='SYNTHETIC_CONFIRM'").query(UUID.class).single()).isEqualTo(B);assertThat(jdbc.sql("SELECT state FROM cinenest_booking.reservation_hold").query(String.class).single()).isEqualTo("CONSUMED");bankWork();assertThat(jdbc.sql("SELECT blocking FROM cinenest_booking.inventory_block").query(Boolean.class).single()).isTrue();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking").query(Integer.class).single()).isEqualTo(1);
      assertThat(staff.get(ledgerRoot()+"/credits/"+second.get("id")).body()).contains("availableMinor");
    }
    @Test void expiredInventoryRollsBackFinalAllocationButRetainsCreditAndDurableException()throws Exception{
      financeGrants();var customer=signedIn("customer-a");var staff=signedIn("staff");var allocator=signedIn("customer-b");var r=bank(customer);var c=credit(staff,"SYNTHETIC-BANK-50000");r=match(allocator,r,c);jdbc.sql("UPDATE cinenest_booking.reservation_hold SET expires_at=clock_timestamp()-INTERVAL '1 second',created_at=clock_timestamp()-INTERVAL '1 hour'").update();assertThat(allocateCredit(allocator,r,c,Long.parseLong(r.get("amountMinor").toString())).statusCode()).isEqualTo(409);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.incoming_payment_credit").query(Integer.class).single()).isEqualTo(1);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.payment_allocation").query(Integer.class).single()).isZero();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking").query(Integer.class).single()).isZero();assertThat(allocator.get(ledgerRoot()+"/exceptions").body()).contains("BOOKING_RESOLUTION");
    }
    @Test void financialPrivilegesCannotBeBorrowedFromReceiptReviewOrOtherVenue()throws Exception{
      var staff=signedIn("staff");bankGrants();var b=financial(0);b.put("fixtureKey","SYNTHETIC-BANK-100");assertThat(write(staff,"POST",ledgerRoot()+"/credits",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(403);grant("bank.synthetic.credit.verify","VENUE",VB);assertThat(write(staff,"POST",ledgerRoot()+"/credits",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(403);financeGrants();assertThat(write(staff,"POST",ledgerRoot()+"/credits",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(200);jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE permission='bank.synthetic.credit.verify'").update();b.put("commandKey",UUID.randomUUID().toString());assertThat(write(staff,"POST",ledgerRoot()+"/credits",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(403);
    }
    @Test void selfVerificationAndSameVerifierAllocatorAreRejected()throws Exception{
      financeGrants();var a=signedIn("customer-a");var staff=signedIn("staff");var r=bank(a);var c=credit(staff,"SYNTHETIC-BANK-100");var b=financial(((Number)r.get("revision")).longValue());b.put("requestId",r.get("id"));assertThat(write(staff,"POST",ledgerRoot()+"/credits/"+c.get("id")+"/matches",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(403);assertThat(write(a,"POST",ledgerRoot()+"/credits/"+c.get("id")+"/matches",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(403);
    }
    @Test void creditCommandsAreIdempotentAndRejectChangedPayloadOrForgedAmounts()throws Exception{
      financeGrants();var staff=signedIn("staff");var b=financial(0);b.put("fixtureKey","SYNTHETIC-BANK-100");var c=json(write(staff,"POST",ledgerRoot()+"/credits",JSONObjectUtils.toJSONString(b)));assertThat(json(write(staff,"POST",ledgerRoot()+"/credits",JSONObjectUtils.toJSONString(b))).get("id")).isEqualTo(c.get("id"));b.put("fixtureKey","SYNTHETIC-BANK-200");assertThat(write(staff,"POST",ledgerRoot()+"/credits",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);b.put("amountMinor",-1);assertThat(write(staff,"POST",ledgerRoot()+"/credits",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(400);
    }
    @Test void concurrentFinalAllocatorsCommitOnlyOneBookingAndAllocation()throws Exception{
      financeGrants();var customer=signedIn("customer-a");var staff=signedIn("staff");var allocator=signedIn("customer-b");var r=bank(customer);var c=credit(staff,"SYNTHETIC-BANK-50000");var current=match(allocator,r,c);long due=Long.parseLong(r.get("amountMinor").toString());try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){var one=pool.submit(()->allocateCredit(allocator,current,c,due));var two=pool.submit(()->allocateCredit(allocator,current,c,due));assertThat(java.util.List.of(one.get().statusCode(),two.get().statusCode())).containsExactlyInAnyOrder(200,409);}assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking").query(Integer.class).single()).isEqualTo(1);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.payment_allocation").query(Integer.class).single()).isEqualTo(1);
    }
    @Test void independentSourceReversalPreservesConfirmedBookingAndFinancialHistory()throws Exception{
      financeGrants();var customer=signedIn("customer-a");var staff=signedIn("staff");var allocator=signedIn("customer-b");var r=bank(customer);var c=credit(staff,"SYNTHETIC-BANK-50000");r=match(allocator,r,c);json(allocateCredit(allocator,r,c,Long.parseLong(r.get("amountMinor").toString())));var b=financial(0);b.put("sourceKey","SYNTHETIC-REVERSAL-"+c.get("id"));var correction=json(write(allocator,"POST",ledgerRoot()+"/credits/"+c.get("id")+"/corrections",JSONObjectUtils.toJSONString(b)));String path=ledgerRoot()+"/corrections/"+correction.get("adjustmentId")+"/decisions";assertThat(write(allocator,"POST",path,JSONObjectUtils.toJSONString(financial(0))).statusCode()).isEqualTo(403);json(write(staff,"POST",path,JSONObjectUtils.toJSONString(financial(0))));assertThat(jdbc.sql("SELECT state FROM cinenest_booking.booking").query(String.class).single()).isEqualTo("SIMULATED_CONFIRMED");assertThat(customer.get(bankPath(r)).body()).contains("DISPUTED");var financialStatus=(Map<String,Object>)json(customer.get(bankPath(r))).get("financial");assertThat(((Number)financialStatus.get("fundingShortfallMinor")).longValue()).isEqualTo(Long.parseLong(r.get("amountMinor").toString()));assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.payment_allocation").query(Integer.class).single()).isEqualTo(1);
    }

    @Test void mixedSyntheticSourcesRespectOneObligationAndRetainExcess()throws Exception{
      financeGrants();var customer=signedIn("customer-a");var staff=signedIn("staff");var allocator=signedIn("customer-b");var r=bank(customer);var bankCredit=credit(staff,"SYNTHETIC-BANK-100");r=match(allocator,r,bankCredit);json(allocateCredit(allocator,r,bankCredit,100));r=json(customer.get(bankPath(r)));var gateway=credit(staff,"SYNTHETIC-GATEWAY-50000");r=match(allocator,r,gateway);json(allocateCredit(allocator,r,gateway,Long.parseLong(r.get("amountMinor").toString())-100));assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.incoming_payment_credit").query(Integer.class).single()).isEqualTo(2);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking").query(Integer.class).single()).isEqualTo(1);assertThat(staff.get(ledgerRoot()+"/credits/"+gateway.get("id")).body()).contains("SYNTHETIC_GATEWAY","availableMinor");
    }
    @Test void auditFailureRollsBackFinalFundingAndBookingButNotEarlierCredit()throws Exception{
      financeGrants();var customer=signedIn("customer-a");var staff=signedIn("staff");var allocator=signedIn("customer-b");var r=bank(customer);var c=credit(staff,"SYNTHETIC-BANK-50000");r=match(allocator,r,c);jdbc.sql("CREATE FUNCTION cinenest_payments.test_financial_audit_failure() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.action LIKE 'LEDGER_%' THEN RAISE EXCEPTION 'SYNTHETIC financial audit failure'; END IF; RETURN NEW; END $$").update();jdbc.sql("CREATE TRIGGER test_financial_audit_failure BEFORE INSERT ON cinenest_payments.bank_audit FOR EACH ROW EXECUTE FUNCTION cinenest_payments.test_financial_audit_failure()").update();try{assertThat(allocateCredit(allocator,r,c,Long.parseLong(r.get("amountMinor").toString())).statusCode()).isEqualTo(503);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.payment_allocation").query(Integer.class).single()).isZero();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking").query(Integer.class).single()).isZero();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.incoming_payment_credit").query(Integer.class).single()).isEqualTo(1);assertThat(allocator.get(ledgerRoot()+"/exceptions").body()).contains("BOOKING_RESOLUTION");}finally{jdbc.sql("DROP TRIGGER test_financial_audit_failure ON cinenest_payments.bank_audit").update();jdbc.sql("DROP FUNCTION cinenest_payments.test_financial_audit_failure()").update();}
    }
    @Test void actualRestartEscalatesDurableFinancialExceptionsWithCommandsDisabled()throws Exception{
      financeGrants();var staff=signedIn("staff");credit(staff,"SYNTHETIC-BANK-100");jdbc.sql("UPDATE cinenest_payments.bank_financial_exception SET due_at=clock_timestamp()-INTERVAL '1 second'").update();Process one=restartedWorker("financial-worker-first");try{awaitFinancial(one,1);}finally{stopWorker(one);}credit(staff,"SYNTHETIC-BANK-200");jdbc.sql("UPDATE cinenest_payments.bank_financial_exception SET due_at=clock_timestamp()-INTERVAL '1 second' WHERE state='OPEN'").update();Process two=restartedWorker("financial-worker-restarted");try{awaitFinancial(two,2);}finally{stopWorker(two);}
    }
    void awaitFinancial(Process child,int expected)throws Exception{for(int n=0;n<300;n++){assertThat(child.isAlive()).isTrue();if(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_financial_exception WHERE state='ESCALATED'").query(Integer.class).single()==expected)return;Thread.sleep(50);}throw new AssertionError("Durable financial exceptions not recovered");}
    @Test void populatedV9LedgerUpgradePreservesExistingVenueAndRepeats()throws Exception{
      String url=environment.getRequiredProperty("spring.datasource.url"),user=environment.getRequiredProperty("spring.datasource.username"),password=environment.getRequiredProperty("spring.datasource.password"),database="ledger_upgrade_"+UUID.randomUUID().toString().replace("-","");String target=url.substring(0,url.lastIndexOf('/')+1)+database;
      try(var c=DriverManager.getConnection(url,user,password);var sql=c.createStatement()){sql.execute("CREATE DATABASE "+database);}try{Flyway.configure().dataSource(target,user,password).target("9").load().migrate();try(var c=DriverManager.getConnection(target,user,password);var sql=c.createStatement()){sql.execute("INSERT INTO cinenest_rooms.venue(venue_id,code,display_name,timezone) VALUES('00000000-0000-4000-8000-000000000001','KEEP','Retained V9','Asia/Colombo')");}var f=Flyway.configure().dataSource(target,user,password).target("10").load();assertThat(f.migrate().migrationsExecuted).isEqualTo(1);assertThat(f.migrate().migrationsExecuted).isZero();f.validate();try(var c=DriverManager.getConnection(target,user,password);var sql=c.createStatement();var rs=sql.executeQuery("SELECT display_name FROM cinenest_rooms.venue WHERE code='KEEP'")){assertThat(rs.next()).isTrue();assertThat(rs.getString(1)).isEqualTo("Retained V9");}}finally{try(var c=DriverManager.getConnection(url,user,password);var sql=c.createStatement()){sql.execute("DROP DATABASE "+database);}}
    }

    @Test void financialApisRejectCsrfCrossVenueNegativeOverflowAndForgedCurrency()throws Exception{
      financeGrants();var customer=signedIn("customer-a");var staff=signedIn("staff");var allocator=signedIn("customer-b");var body=financial(0);body.put("fixtureKey","SYNTHETIC-BANK-100");assertThat(client.send(HttpRequest.newBuilder(URI.create(base()+ledgerRoot()+"/credits")).header("Cookie",staff.cookie).header("Content-Type","application/json").POST(HttpRequest.BodyPublishers.ofString(JSONObjectUtils.toJSONString(body))).build(),HttpResponse.BodyHandlers.ofString()).statusCode()).isEqualTo(403);assertThat(staff.get("/api/admin/venues/"+VB+"/bank/credits").statusCode()).isEqualTo(403);
      var r=bank(customer);var c=credit(staff,"SYNTHETIC-BANK-50000");r=match(allocator,r,c);for(String amount:java.util.List.of("-1","0","9223372036854775808")){var b=financial(((Number)r.get("revision")).longValue());b.put("creditId",c.get("id"));b.put("amountMinor",amount);assertThat(write(allocator,"POST",financePath(r)+"/allocations",JSONObjectUtils.toJSONString(b)).statusCode()).isIn(400,409);}var b=financial(((Number)r.get("revision")).longValue());b.put("creditId",c.get("id"));b.put("amountMinor",1);b.put("currency","USD");assertThat(write(allocator,"POST",financePath(r)+"/allocations",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(400);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.payment_allocation").query(Integer.class).single()).isZero();assertThat(customer.get(ledgerRoot()+"/credits/"+c.get("id")).statusCode()).isEqualTo(403);
    }
    @Test void postgresRejectsOverAllocationAndImmutableCreditHistory()throws Exception{
      financeGrants();var customer=signedIn("customer-a");var staff=signedIn("staff");var allocator=signedIn("customer-b");var r=bank(customer);var c=credit(staff,"SYNTHETIC-BANK-100");r=match(allocator,r,c);UUID credit=UUID.fromString(c.get("id").toString()),request=UUID.fromString(r.get("id").toString());assertThatThrownBy(()->jdbc.sql("UPDATE cinenest_payments.incoming_payment_credit SET amount_minor=200 WHERE credit_id=:c").param("c",credit).update()).isInstanceOf(DataAccessException.class);assertThatThrownBy(()->jdbc.sql("INSERT INTO cinenest_payments.payment_allocation VALUES(:id,:c,:r,101,'LKR',:a,:key,clock_timestamp())").param("id",UUID.randomUUID()).param("c",credit).param("r",request).param("a",B).param("key",UUID.randomUUID()).update()).isInstanceOf(DataAccessException.class);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.payment_allocation").query(Integer.class).single()).isZero();
    }
    void refundGrants(){financeGrants();for(UUID who:java.util.List.of(STAFF,B))for(String permission:java.util.List.of("refund.synthetic.read","refund.synthetic.review","refund.synthetic.destination.verify","refund.synthetic.approve","refund.synthetic.execute","refund.synthetic.reconcile"))jdbc.sql("INSERT INTO cinenest_identity.access_grant VALUES(:id,:a,:p,'VENUE',:v,'ACTIVE',clock_timestamp()-INTERVAL '1 minute',clock_timestamp()+INTERVAL '1 hour',0)").param("id",UUID.randomUUID()).param("a",who).param("p",permission).param("v",VA).update();}
    record RefundCase(Browser customer,Browser reviewer,Browser executor,Map<String,Object> request,Map<String,Object> credit,Map<String,Object> refund){}
    RefundCase refundCase(long amount)throws Exception{refundGrants();var customer=signedIn("customer-a");var reviewer=signedIn("staff");var executor=signedIn("customer-b");var request=bank(customer);var credit=credit(reviewer,"SYNTHETIC-BANK-50000");request=match(executor,request,credit);var body=financial(((Number)request.get("revision")).longValue());body.put("creditId",credit.get("id"));body.put("amountMinor",Long.toString(amount));body.put("currency","LKR");var refund=json(write(customer,"POST",bankPath(request)+"/refunds",JSONObjectUtils.toJSONString(body)));return new RefundCase(customer,reviewer,executor,request,credit,refund);}
    String refundRoot(Map<String,Object> r){return "/api/admin/venues/"+VA+"/refunds/"+r.get("id");}
    Map<String,Object> refundWrite(Browser actor,Map<String,Object> refund,String suffix,Map<String,Object> fields)throws Exception{var body=financial(((Number)refund.get("revision")).longValue());body.putAll(fields);return json(write(actor,"POST",refundRoot(refund)+suffix,JSONObjectUtils.toJSONString(body)));}
    Map<String,Object> approveRefund(RefundCase c)throws Exception{var r=refundWrite(c.reviewer(),c.refund(),"/decisions",Map.of("action","REVIEW"));r=refundWrite(c.reviewer(),r,"/destination-verifications",Map.of("destinationReference","SYNTHETIC-PAYER-50000"));return refundWrite(c.reviewer(),r,"/decisions",Map.of("action","APPROVE"));}
    Map<String,Object> outgoing(RefundCase c,Map<String,Object> r,String fixture)throws Exception{var attempts=(java.util.List<Map<String,Object>>)r.get("attempts");r=refundWrite(c.executor(),r,"/attempts/"+attempts.getLast().get("id")+"/evidence",Map.of("fixtureKey",fixture));assertThat(r.get("state")).isEqualTo("AWAITING_EVIDENCE");return refundWrite(c.reviewer(),r,"/attempts/"+attempts.getLast().get("id")+"/evidence",Map.of("fixtureKey",fixture));}
    @Test void refundApprovalIsNotRepaymentAndConfirmedReturnReplacesReservationOnce()throws Exception{
      var c=refundCase(100);var r=approveRefund(c);assertThat(r.get("state")).isEqualTo("APPROVED");assertThat(r.get("realRepayment")).isEqualTo(false);assertThat(r.get("availableMinor")).isEqualTo("49900");r=refundWrite(c.executor(),r,"/attempts",Map.of());r=outgoing(c,r,"SYNTHETIC-CONFIRMED");assertThat(r.get("state")).isEqualTo("SIMULATED_CONFIRMED");assertThat(r.get("availableMinor")).isEqualTo("49900");assertThat(c.customer().get("/api/refunds/"+r.get("id")).body()).doesNotContain("destinationReference","executor_id","manifest_hash");assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking").query(Integer.class).single()).isZero();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.incoming_payment_credit").query(Integer.class).single()).isEqualTo(1);
    }
    @Test void unknownRefundCannotResendOrWithdrawAndReconciliationSurvivesNewSession()throws Exception{
      var c=refundCase(50000);var r=refundWrite(c.executor(),approveRefund(c),"/attempts",Map.of());r=outgoing(c,r,"SYNTHETIC-UNKNOWN");assertThat(r.get("availableMinor")).isEqualTo("0");var body=financial(((Number)r.get("revision")).longValue());assertThat(write(c.executor(),"POST",refundRoot(r)+"/attempts",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(409);body.put("action","WITHDRAW");assertThat(write(c.reviewer(),"POST",refundRoot(r)+"/decisions",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(409);var recovered=json(signedIn("staff").get("/api/refunds/"+r.get("id")));assertThat(recovered.get("resolution")).isEqualTo("RECONCILIATION_REQUIRED");r=reconcileRefund(c,recovered,"SYNTHETIC-CONFIRMED");assertThat(r.get("state")).isEqualTo("SIMULATED_CONFIRMED");assertThat(r.get("availableMinor")).isEqualTo("0");
    }
    @Test void confirmedFailureRetainsObligationThenSafeRetryUsesNewStableAttempt()throws Exception{var c=refundCase(100);var r=refundWrite(c.executor(),approveRefund(c),"/attempts",Map.of());r=outgoing(c,r,"SYNTHETIC-FAILED");assertThat(r.get("availableMinor")).isEqualTo("49900");r=refundWrite(c.executor(),r,"/attempts",Map.of());assertThat((java.util.List<?>)r.get("attempts")).hasSize(2);assertThat(outgoing(c,r,"SYNTHETIC-CONFIRMED").get("availableMinor")).isEqualTo("49900");}
    @Test void refundSeparationDirectApiCsrfAndOwnerVenueBoundaries()throws Exception{
      var c=refundCase(100);assertThat(c.executor().get("/api/refunds/"+c.refund().get("id")).statusCode()).isEqualTo(200);var body=financial(0);body.put("action","REVIEW");assertThat(write(c.customer(),"POST",refundRoot(c.refund())+"/decisions",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(403);assertThat(c.reviewer().call("POST",refundRoot(c.refund())+"/decisions",Map.of()).statusCode()).isEqualTo(403);assertThat(write(c.reviewer(),"POST",refundRoot(c.refund()).replace(VA.toString(),VB.toString())+"/decisions",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(403);var r=approveRefund(c);body=financial(((Number)r.get("revision")).longValue());assertThat(write(c.reviewer(),"POST",refundRoot(r)+"/attempts",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(409);r=refundWrite(c.executor(),r,"/attempts",Map.of());body=financial(((Number)r.get("revision")).longValue());body.put("fixtureKey","SYNTHETIC-CONFIRMED");var attempts=(java.util.List<Map<String,Object>>)r.get("attempts");r=refundWrite(c.executor(),r,"/attempts/"+attempts.getLast().get("id")+"/evidence",Map.of("fixtureKey","SYNTHETIC-CONFIRMED"));body=financial(((Number)r.get("revision")).longValue());body.put("fixtureKey","SYNTHETIC-CONFIRMED");assertThat(write(c.executor(),"POST",refundRoot(r)+"/attempts/"+attempts.getLast().get("id")+"/evidence",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(403);
    }
    @Test void refundDestinationSubstitutionRevocationAndGrantStitchingDenied()throws Exception{var c=refundCase(100);var r=refundWrite(c.reviewer(),c.refund(),"/decisions",Map.of("action","REVIEW"));var body=financial(((Number)r.get("revision")).longValue());body.put("destinationReference","SYNTHETIC-PAYER-100");assertThat(write(c.reviewer(),"POST",refundRoot(r)+"/destination-verifications",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(400);jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE permission='refund.synthetic.destination.verify' AND venue_id=:v").param("v",VA).update();grant("refund.synthetic.destination.verify","VENUE",VB);body.put("destinationReference","SYNTHETIC-PAYER-50000");assertThat(write(c.reviewer(),"POST",refundRoot(r)+"/destination-verifications",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(403);}
    @Test void refundIdempotencyChangedPayloadAndMissingApprovalAreSafe()throws Exception{var c=refundCase(100);var body=financial(0);body.put("action","REVIEW");var path=refundRoot(c.refund())+"/decisions";String data=JSONObjectUtils.toJSONString(body);var first=json(write(c.reviewer(),"POST",path,data));assertThat(json(write(c.reviewer(),"POST",path,data))).isEqualTo(first);body.put("reason","SYNTHETIC changed payload");assertThat(write(c.reviewer(),"POST",path,JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(409);body=financial(((Number)first.get("revision")).longValue());assertThat(write(c.executor(),"POST",refundRoot(first)+"/attempts",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(409);}
    @Test void refundFullReservationBlocksAllocationAndDatabaseOverReservation()throws Exception{var c=refundCase(50000);var r=approveRefund(c);assertThat(allocateCredit(c.executor(),c.request(),c.credit(),100).statusCode()).isEqualTo(409);assertThatThrownBy(()->jdbc.sql("UPDATE cinenest_payments.refund_obligation SET amount_minor=50001 WHERE refund_id=:id").param("id",UUID.fromString(r.get("id").toString())).update()).isInstanceOf(DataAccessException.class);assertThatThrownBy(()->jdbc.sql("DELETE FROM cinenest_payments.refund_obligation WHERE refund_id=:id").param("id",UUID.fromString(r.get("id").toString())).update()).isInstanceOf(DataAccessException.class);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.payment_allocation").query(Integer.class).single()).isZero();}
    @Test void refundAmountCurrencyOverflowLimitOwnerAndAllocatedFundsRejected()throws Exception{var c=refundCase(100);for(String value:java.util.List.of("0","-1","1.2","9223372036854775808","50001")){var b=financial(((Number)c.request().get("revision")).longValue());b.put("creditId",c.credit().get("id"));b.put("amountMinor",value);b.put("currency","LKR");assertThat(write(c.customer(),"POST",bankPath(c.request())+"/refunds",JSONObjectUtils.toJSONString(b)).statusCode()).isIn(400,409);}var b=financial(((Number)c.request().get("revision")).longValue());b.put("creditId",c.credit().get("id"));b.put("amountMinor","100");b.put("currency","USD");assertThat(write(c.customer(),"POST",bankPath(c.request())+"/refunds",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(400);b.put("currency","LKR");assertThat(write(c.executor(),"POST",bankPath(c.request())+"/refunds",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(403);}
    @Test void refundConcurrentApprovalsNeverReserveMoreThanCredit()throws Exception{var c=refundCase(50000);var secondBody=financial(((Number)c.request().get("revision")).longValue());secondBody.putAll(Map.of("creditId",c.credit().get("id"),"amountMinor","50000","currency","LKR"));var other=json(write(c.customer(),"POST",bankPath(c.request())+"/refunds",JSONObjectUtils.toJSONString(secondBody)));var left=refundWrite(c.reviewer(),c.refund(),"/decisions",Map.of("action","REVIEW"));left=refundWrite(c.reviewer(),left,"/destination-verifications",Map.of("destinationReference","SYNTHETIC-PAYER-50000"));var right=refundWrite(c.reviewer(),other,"/decisions",Map.of("action","REVIEW"));right=refundWrite(c.reviewer(),right,"/destination-verifications",Map.of("destinationReference","SYNTHETIC-PAYER-50000"));final var l=left;final var rr=right;try(var pool=java.util.concurrent.Executors.newFixedThreadPool(2)){var f1=pool.submit(()->{var b=financial(((Number)l.get("revision")).longValue());b.put("action","APPROVE");return write(c.reviewer(),"POST",refundRoot(l)+"/decisions",JSONObjectUtils.toJSONString(b)).statusCode();});var second=signedIn("customer-b");var f2=pool.submit(()->{var b=financial(((Number)rr.get("revision")).longValue());b.put("action","APPROVE");return write(second,"POST",refundRoot(rr)+"/decisions",JSONObjectUtils.toJSONString(b)).statusCode();});assertThat(java.util.List.of(f1.get(),f2.get())).containsExactlyInAnyOrder(200,409);}assertThat(jdbc.sql("SELECT cinenest_payments.refund_committed(:c)").param("c",UUID.fromString(c.credit().get("id").toString())).query(Long.class).single()).isEqualTo(50000);}
    @Test void refundFinancialAuditFailureRollsBackReservationAndDecision()throws Exception{var c=refundCase(100);var r=refundWrite(c.reviewer(),c.refund(),"/decisions",Map.of("action","REVIEW"));r=refundWrite(c.reviewer(),r,"/destination-verifications",Map.of("destinationReference","SYNTHETIC-PAYER-50000"));jdbc.sql("CREATE FUNCTION cinenest_payments.refund_test_audit_failure() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'Synthetic audit failure'; END $$").update();jdbc.sql("CREATE TRIGGER refund_test_audit_failure BEFORE INSERT ON cinenest_payments.bank_audit FOR EACH ROW WHEN (NEW.action='REFUND_DECISION') EXECUTE FUNCTION cinenest_payments.refund_test_audit_failure()").update();try{var b=financial(((Number)r.get("revision")).longValue());b.put("action","APPROVE");assertThat(write(c.reviewer(),"POST",refundRoot(r)+"/decisions",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(503);assertThat(jdbc.sql("SELECT state FROM cinenest_payments.refund_obligation").query(String.class).single()).isEqualTo("UNDER_REVIEW");}finally{jdbc.sql("DROP TRIGGER refund_test_audit_failure ON cinenest_payments.bank_audit").update();jdbc.sql("DROP FUNCTION cinenest_payments.refund_test_audit_failure()").update();}}
    @Test void refundUpgradeFromPopulatedV11IsAdditiveAndRepeatable()throws Exception{String url=System.getenv("CINENEST_DB_URL"),user=System.getenv("CINENEST_DB_USER"),password=System.getenv("CINENEST_DB_PASSWORD"),database="refund_upgrade_"+UUID.randomUUID().toString().replace("-","");String target=url.substring(0,url.lastIndexOf('/')+1)+database;try(var c=DriverManager.getConnection(url,user,password);var sql=c.createStatement()){sql.execute("CREATE DATABASE "+database);}try{Flyway.configure().dataSource(target,user,password).target("11").load().migrate();try(var c=DriverManager.getConnection(target,user,password);var sql=c.createStatement()){sql.execute("INSERT INTO cinenest_rooms.venue(venue_id,code,display_name,timezone) VALUES('00000000-0000-4000-8000-000000000001','KEEP','Retained V11','Asia/Colombo')");}var flyway=Flyway.configure().dataSource(target,user,password).target("12").load();assertThat(flyway.migrate().migrationsExecuted).isEqualTo(1);assertThat(flyway.migrate().migrationsExecuted).isZero();flyway.validate();try(var c=DriverManager.getConnection(target,user,password);var sql=c.createStatement();var rs=sql.executeQuery("SELECT display_name FROM cinenest_rooms.venue WHERE code='KEEP'")){assertThat(rs.next()).isTrue();assertThat(rs.getString(1)).isEqualTo("Retained V11");}}finally{try(var c=DriverManager.getConnection(url,user,password);var sql=c.createStatement()){sql.execute("DROP DATABASE "+database);}}}

    @Test void allocationAndRefundApprovalRaceSharesOneCreditGuard()throws Exception{
      var c=refundCase(50000);var r=refundWrite(c.reviewer(),c.refund(),"/decisions",Map.of("action","REVIEW"));r=refundWrite(c.reviewer(),r,"/destination-verifications",Map.of("destinationReference","SYNTHETIC-PAYER-50000"));final var ready=r;
      try(var pool=java.util.concurrent.Executors.newFixedThreadPool(2)){var approve=pool.submit(()->{var b=financial(((Number)ready.get("revision")).longValue());b.put("action","APPROVE");return write(c.reviewer(),"POST",refundRoot(ready)+"/decisions",JSONObjectUtils.toJSONString(b)).statusCode();});var allocation=pool.submit(()->allocateCredit(c.executor(),c.request(),c.credit(),100).statusCode());assertThat(java.util.List.of(approve.get(),allocation.get())).containsExactlyInAnyOrder(200,409);}
      long allocation=jdbc.sql("SELECT COALESCE(sum(amount_minor),0) FROM cinenest_payments.payment_allocation").query(Long.class).single();long committed=jdbc.sql("SELECT cinenest_payments.refund_committed(:c)").param("c",UUID.fromString(c.credit().get("id").toString())).query(Long.class).single();assertThat(allocation+committed).isLessThanOrEqualTo(50000);assertThat(allocation==100||committed==50000).isTrue();
    }
    @Test void allocatedPortionCannotBeReturnedButUnallocatedExcessCan()throws Exception{var c=refundCase(100);json(allocateCredit(c.executor(),c.request(),c.credit(),100));var req=json(c.customer().get(bankPath(c.request())));var body=financial(((Number)req.get("revision")).longValue());body.putAll(Map.of("creditId",c.credit().get("id"),"amountMinor","50000","currency","LKR"));assertThat(write(c.customer(),"POST",bankPath(req)+"/refunds",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(409);body.put("amountMinor","49900");var second=json(write(c.customer(),"POST",bankPath(req)+"/refunds",JSONObjectUtils.toJSONString(body)));var excess=new RefundCase(c.customer(),c.reviewer(),c.executor(),req,c.credit(),second);assertThat(approveRefund(excess).get("availableMinor")).isEqualTo("0");}
    @Test void reversedCreditFreezesNewOutgoingButDoesNotEraseRefundObligation()throws Exception{var c=refundCase(100);var r=approveRefund(c);var b=financial(0);b.put("sourceKey","SYNTHETIC-REVERSAL-"+c.credit().get("id"));json(write(c.executor(),"POST",ledgerRoot()+"/credits/"+c.credit().get("id")+"/corrections",JSONObjectUtils.toJSONString(b)));b=financial(((Number)r.get("revision")).longValue());assertThat(write(c.executor(),"POST",refundRoot(r)+"/attempts",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);assertThat(jdbc.sql("SELECT cinenest_payments.refund_committed(:c)").param("c",UUID.fromString(c.credit().get("id").toString())).query(Long.class).single()).isEqualTo(100);assertThat(json(c.customer().get("/api/refunds/"+r.get("id"))).get("availableMinor")).isEqualTo("0");}
    @Test void gatewayCreditAndUnmatchedCreditCannotEnterBankRefundSlice()throws Exception{refundGrants();var customer=signedIn("customer-a");var staff=signedIn("staff");var executor=signedIn("customer-b");var request=bank(customer);var credit=credit(staff,"SYNTHETIC-GATEWAY-50000");request=match(executor,request,credit);var b=financial(((Number)request.get("revision")).longValue());b.putAll(Map.of("creditId",credit.get("id"),"amountMinor","100","currency","LKR"));assertThat(write(customer,"POST",bankPath(request)+"/refunds",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);credit=credit(staff,"SYNTHETIC-BANK-100");b.put("creditId",credit.get("id"));b.put("commandKey",UUID.randomUUID().toString());assertThat(write(customer,"POST",bankPath(request)+"/refunds",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);}
    void awaitRefundRestart(Process child,String name)throws Exception{for(int n=0;n<300;n++){assertThat(child.isAlive()).isTrue();if(java.nio.file.Files.readString(STORE.resolve(name+".log")).contains("Started CineNestApplication"))return;Thread.sleep(50);}throw new AssertionError("Isolated restart did not become ready");}
    @Test void refundUnknownWorkSurvivesActualApplicationProcessRestarts()throws Exception{var c=refundCase(100);var r=outgoing(c,refundWrite(c.executor(),approveRefund(c),"/attempts",Map.of()),"SYNTHETIC-UNKNOWN");for(String name:java.util.List.of("refund-restart-one","refund-restart-two")){Process child=restartedWorker(name);try{awaitRefundRestart(child,name);assertThat(jdbc.sql("SELECT state FROM cinenest_payments.refund_work").query(String.class).single()).isEqualTo("RECONCILIATION_REQUIRED");assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.refund_attempt").query(Integer.class).single()).isEqualTo(1);}finally{stopWorker(child);}}assertThat(reconcileRefund(c,r,"SYNTHETIC-FAILED").get("state")).isEqualTo("FAILED_CONFIRMED");}

    @Test void otherCustomerCannotReadRefundWithMissingOrWrongVenueAuthority()throws Exception{var c=refundCase(100);jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE account_id=:a AND permission='refund.synthetic.read'").param("a",B).update();assertThat(c.executor().get("/api/refunds/"+c.refund().get("id")).statusCode()).isEqualTo(403);jdbc.sql("INSERT INTO cinenest_identity.access_grant VALUES(:id,:a,'refund.synthetic.read','VENUE',:v,'ACTIVE',clock_timestamp()-INTERVAL '1 minute',clock_timestamp()+INTERVAL '1 hour',0)").param("id",UUID.randomUUID()).param("a",B).param("v",VB).update();assertThat(c.executor().get("/api/refunds/"+c.refund().get("id")).statusCode()).isEqualTo(403);assertThat(c.customer().get("/api/refunds/"+c.refund().get("id")).statusCode()).isEqualTo(200);}

    Map<String,Object> reconcileRefund(RefundCase c,Map<String,Object> r,String fixture)throws Exception{r=refundWrite(c.executor(),r,"/reconciliations",Map.of("fixtureKey",fixture));assertThat(r.get("state")).isEqualTo("UNKNOWN_RECONCILIATION_REQUIRED");return refundWrite(c.reviewer(),r,"/reconciliations",Map.of("fixtureKey",fixture));}

    @Test void refundCommandPersistenceFailureRollsBackApprovalAndReservation()throws Exception{var c=refundCase(100);var r=refundWrite(c.reviewer(),c.refund(),"/decisions",Map.of("action","REVIEW"));r=refundWrite(c.reviewer(),r,"/destination-verifications",Map.of("destinationReference","SYNTHETIC-PAYER-50000"));jdbc.sql("CREATE FUNCTION cinenest_payments.refund_command_test_failure() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'Synthetic command persistence failure'; END $$").update();jdbc.sql("CREATE TRIGGER refund_command_test_failure BEFORE INSERT ON cinenest_payments.refund_command FOR EACH ROW EXECUTE FUNCTION cinenest_payments.refund_command_test_failure()").update();try{var b=financial(((Number)r.get("revision")).longValue());b.put("action","APPROVE");assertThat(write(c.reviewer(),"POST",refundRoot(r)+"/decisions",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(503);assertThat(jdbc.sql("SELECT state FROM cinenest_payments.refund_obligation").query(String.class).single()).isEqualTo("UNDER_REVIEW");assertThat(jdbc.sql("SELECT cinenest_payments.refund_committed(:c)").param("c",UUID.fromString(c.credit().get("id").toString())).query(Long.class).single()).isZero();}finally{jdbc.sql("DROP TRIGGER refund_command_test_failure ON cinenest_payments.refund_command").update();jdbc.sql("DROP FUNCTION cinenest_payments.refund_command_test_failure()").update();}}


    String staffBookingAccess(AccessCase c){return "/api/admin/venues/"+VA+"/bookings/"+c.booking()+"/access";}
    @Test void staffAccessReadExactUnissuedContextAndErrorEnvelope()throws Exception{
      var c=accessCase();var response=c.staff().get(staffBookingAccess(c));assertThat(response.statusCode()).isEqualTo(200);assertThat(response.headers().firstValue("Cache-Control")).contains("no-store");var r=json(response);
      assertThat(r.keySet()).containsExactlyInAnyOrder("bookingId","venueId","roomId","bookingRevision","sessionStart","sessionEnd","timezone","observedAt","credentialExists","state","credential","permittedActions","synthetic","doorControlled");
      assertThat(r.get("bookingId")).isEqualTo(c.booking().toString());assertThat(r.get("venueId")).isEqualTo(VA.toString());assertThat(r.get("state")).isEqualTo("NOT_ISSUED");assertThat(r.get("credentialExists")).isEqualTo(false);assertThat(r.get("credential")).isNull();assertThat((java.util.List<?>)r.get("permittedActions")).isEmpty();
      assertThat(c.staff().get(staffBookingAccess(c).replace(c.booking().toString(),UUID.randomUUID().toString())).statusCode()).isEqualTo(404);
      assertThat(c.staff().get(staffBookingAccess(c).replace(c.booking().toString(),"bad-reference")).statusCode()).isEqualTo(400);
      assertThat(new Browser().get(staffBookingAccess(c)).statusCode()).isEqualTo(401);
      c.staff().logout();assertThat(c.staff().get(staffBookingAccess(c)).statusCode()).isEqualTo(401);
    }
    @Test void staffAccessReadRequiresIndependentCurrentSameVenueGrant()throws Exception{
      var c=accessCase();jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE permission='access.synthetic.review'").update();grantTo(STAFF,VA,"booking.synthetic.read");
      assertThat(c.staff().get(staffBookingAccess(c)).statusCode()).isEqualTo(403);assertThat(c.customer().get(staffBookingAccess(c)).statusCode()).isEqualTo(403);
      grantTo(STAFF,VB,"access.synthetic.review");assertThat(c.staff().get(staffBookingAccess(c)).statusCode()).isEqualTo(403);
      assertThat(c.staff().get(staffBookingAccess(c).replace(VA.toString(),VB.toString())).statusCode()).isEqualTo(403);
      grantTo(STAFF,VA,"access.synthetic.review");assertThat(c.staff().get(staffBookingAccess(c)).statusCode()).isEqualTo(200);
      jdbc.sql("UPDATE cinenest_identity.access_grant SET valid_until=clock_timestamp()-INTERVAL '1 second' WHERE account_id=:a AND permission='access.synthetic.review' AND venue_id=:v").param("a",STAFF).param("v",VA).update();assertThat(c.staff().get(staffBookingAccess(c)).statusCode()).isEqualTo(403);
      grantTo(STAFF,VA,"access.synthetic.review");jdbc.sql("UPDATE cinenest_identity.account SET eligibility='SUSPENDED' WHERE account_id=:a").param("a",STAFF).update();assertThat(c.staff().get(staffBookingAccess(c)).statusCode()).isEqualTo(401);
    }
    String accessReadDomainSnapshot(){
      var all=new java.util.TreeMap<String,String>();
      for(String schema:java.util.List.of("cinenest_access","cinenest_booking","cinenest_payments","cinenest_notifications","cinenest_iot")){
        for(String table:jdbc.sql("SELECT table_name FROM information_schema.tables WHERE table_schema=:s AND table_type='BASE TABLE' ORDER BY table_name").param("s",schema).query(String.class).list()){
          if(schema.equals("cinenest_access")&&table.equals("access_audit"))continue;
          all.put(schema+"."+table,jdbc.sql("SELECT COALESCE(string_agg(row_to_json(t)::text,'|' ORDER BY row_to_json(t)::text),'') FROM "+schema+"."+table+" t").query(String.class).single());
        }
      }return all.toString();
    }
    @Test void staffAccessReadProjectsSafeIssuedUnknownAndEffectiveExpiryWithoutWrites()throws Exception{
      var c=accessCase();var issued=simulateAccess(c,issueAccess(c),"SYNTHETIC-UNKNOWN",false);String before=accessReadDomainSnapshot();
      var response=c.staff().get(staffBookingAccess(c));assertThat(response.statusCode()).isEqualTo(200);var r=json(response);assertThat(r.get("state")).isEqualTo("SCHEDULED");
      var metadata=(Map<?,?>)r.get("credential");assertThat(metadata.keySet().stream().map(Object::toString).toList()).containsExactlyInAnyOrder("id","version","revision","bookingRevision","provisioning","operationId");assertThat(metadata.get("provisioning")).isEqualTo("UNKNOWN");
      assertThat(response.body()).doesNotContain("token","secret","hash","owner","amount","key_version","history","evidence");assertThat(accessReadDomainSnapshot()).isEqualTo(before);
      Object clock=accessClock(c,0);try{assertThat(json(c.staff().get(staffBookingAccess(c))).get("state")).isEqualTo("ACTIVE");assertThat(accessReadDomainSnapshot()).isEqualTo(before);}finally{restoreAccessClock(clock);}
      clock=accessClock(c,20000);try{r=json(c.staff().get(staffBookingAccess(c)));assertThat(r.get("state")).isEqualTo("EXPIRED");assertThat(((java.util.List<?>)r.get("permittedActions")).stream().map(Object::toString).toList()).doesNotContain("SIMULATE");assertThat(accessReadDomainSnapshot()).isEqualTo(before);}finally{restoreAccessClock(clock);}
      assertThat(jdbc.sql("SELECT state FROM cinenest_access.access_credential").query(String.class).single()).isEqualTo("SCHEDULED");
      assertThat(c.staff().get(accessPath(c)).statusCode()).isEqualTo(403);
    }
    @Test void staffAccessReadUsesLatestHistoricalVersionAndSeparateActionGrants()throws Exception{
      var c=accessCase();var first=issueAccess(c);var body=accessBody(first);body.put("mode","REISSUE");var latest=json(write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(body)));
      var r=json(c.staff().get(staffBookingAccess(c)));assertThat(((Map<?,?>)r.get("credential")).get("id")).isEqualTo(latest.get("id"));assertThat(((Number)((Map<?,?>)r.get("credential")).get("version")).intValue()).isEqualTo(2);
      jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE permission IN('access.synthetic.revoke','access.synthetic.simulate')").update();grantTo(STAFF,VB,"access.synthetic.simulate");
      r=json(c.staff().get(staffBookingAccess(c)));assertThat((java.util.List<?>)r.get("permittedActions")).isEmpty();
      grantTo(STAFF,VA,"access.synthetic.revoke");assertThat(write(c.staff(),"POST",accessAdmin(latest)+"/revocations",JSONObjectUtils.toJSONString(accessBody(latest))).statusCode()).isEqualTo(200);
      assertThat(json(c.staff().get(staffBookingAccess(c))).get("state")).isEqualTo("REVOKED");
    }
    @Test void staffAccessReadBindingAndWorkCorruptionFailClosed()throws Exception{
      var c=accessCase();issueAccess(c);jdbc.sql("UPDATE cinenest_access.access_credential SET booking_revision=2").update();assertThat(c.staff().get(staffBookingAccess(c)).statusCode()).isEqualTo(409);
      jdbc.sql("UPDATE cinenest_access.access_credential SET booking_revision=1").update();jdbc.sql("UPDATE cinenest_access.access_work SET credential_version=2").update();assertThat(c.staff().get(staffBookingAccess(c)).statusCode()).isEqualTo(409);
    }
    @Test void staffAccessReadAndConcurrentIssueReturnSerializedObservations()throws Exception{
      var c=accessCase();try(var pool=java.util.concurrent.Executors.newFixedThreadPool(2)){
        var read=pool.submit(()->c.staff().get(staffBookingAccess(c)));var issue=pool.submit(()->issueAccess(c));
        var result=read.get(15,java.util.concurrent.TimeUnit.SECONDS);assertThat(result.statusCode()).isIn(200,503);if(result.statusCode()==200)assertThat(json(result).get("state")).isIn("NOT_ISSUED","SCHEDULED");
        var issued=issue.get(15,java.util.concurrent.TimeUnit.SECONDS);assertThat(issued.get("id")).isNotNull();assertThat(((Map<?,?>)json(c.staff().get(staffBookingAccess(c))).get("credential")).get("id")).isEqualTo(issued.get("id"));
      }
    }
    @Test void staffAccessReadAndConcurrentRevokeDoNotResurrectCredential()throws Exception{
      var c=accessCase();var issued=issueAccess(c);try(var pool=java.util.concurrent.Executors.newFixedThreadPool(2)){
        var read=pool.submit(()->c.staff().get(staffBookingAccess(c)));var revoke=pool.submit(()->write(c.staff(),"POST",accessAdmin(issued)+"/revocations",JSONObjectUtils.toJSONString(accessBody(issued))));
        var observed=read.get(15,java.util.concurrent.TimeUnit.SECONDS);assertThat(observed.statusCode()).isIn(200,503);if(observed.statusCode()==200)assertThat(json(observed).get("state")).isIn("SCHEDULED","REVOKED");
        assertThat(revoke.get(15,java.util.concurrent.TimeUnit.SECONDS).statusCode()).isEqualTo(200);
        assertThat(json(c.staff().get(staffBookingAccess(c))).get("state")).isEqualTo("REVOKED");
      }
    }
    @Test void staffAccessReadAndConcurrentAmendmentObserveOnePurchasedRevision()throws Exception{
      var c=accessCase();var original=new org.springframework.transaction.support.TransactionTemplate(transactions).execute(t->context.getBean(com.cinenest.booking.BookingAccess.class).lock(c.booking()).orElseThrow());var amendment=proposedAmendment(c);try(var pool=java.util.concurrent.Executors.newFixedThreadPool(2)){
        var read=pool.submit(()->c.staff().get(staffBookingAccess(c)));var confirm=pool.submit(()->write(c.customer(),"POST",amendments(c)+"/"+amendment.get("id")+"/confirm",JSONObjectUtils.toJSONString(amendmentCommand(amendment))));
        var observed=read.get(15,java.util.concurrent.TimeUnit.SECONDS);assertThat(observed.statusCode()).isIn(200,503);
        if(observed.statusCode()==200){var r=json(observed);assertThat(((Number)r.get("bookingRevision")).intValue()).isIn(1,2);assertThat(r.get("state")).isEqualTo("NOT_ISSUED");}
        assertThat(confirm.get(15,java.util.concurrent.TimeUnit.SECONDS).statusCode()).isEqualTo(200);
        var finalRead=json(c.staff().get(staffBookingAccess(c)));assertThat(((Number)finalRead.get("bookingRevision")).intValue()).isEqualTo(2);
        var b=new org.springframework.transaction.support.TransactionTemplate(transactions).execute(t->context.getBean(com.cinenest.booking.BookingAccess.class).lock(c.booking()).orElseThrow());
        assertThat(java.time.Instant.parse(finalRead.get("sessionStart").toString())).isEqualTo(b.start());
        if(observed.statusCode()==200){var r=json(observed);var expected=((Number)r.get("bookingRevision")).intValue()==1?original:b;
          assertThat(java.time.Instant.parse(r.get("sessionStart").toString())).isEqualTo(expected.start());assertThat(java.time.Instant.parse(r.get("sessionEnd").toString())).isEqualTo(expected.end());}

      }
    }
    @Test void staffAccessReadWaitsForGrantRevocationAndRechecks()throws Exception{
      var c=accessCase();try(var connection=DriverManager.getConnection(System.getenv("CINENEST_DB_URL"),System.getenv("CINENEST_DB_USER"),System.getenv("CINENEST_DB_PASSWORD"));var pool=java.util.concurrent.Executors.newSingleThreadExecutor()){
        connection.setAutoCommit(false);
        try(var statement=connection.prepareStatement("SELECT grant_id FROM cinenest_identity.access_grant WHERE account_id=? AND venue_id=? FOR UPDATE")){statement.setObject(1,STAFF);statement.setObject(2,VA);statement.executeQuery().close();}
        var read=pool.submit(()->c.staff().get(staffBookingAccess(c)));
        long deadline=System.nanoTime()+java.util.concurrent.TimeUnit.SECONDS.toNanos(5);boolean waiting=false;
        while(System.nanoTime()<deadline){
          waiting=jdbc.sql("SELECT EXISTS(SELECT 1 FROM pg_stat_activity WHERE wait_event_type='Lock' AND query LIKE '%SELECT grant_id FROM cinenest_identity.access_grant%' AND pid<>pg_backend_pid())").query(Boolean.class).single();
          if(waiting)break;Thread.sleep(10);
        }
        try{
          assertThat(waiting).isTrue();
          try(var statement=connection.prepareStatement("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE account_id=? AND venue_id=? AND permission='access.synthetic.review'")){statement.setObject(1,STAFF);statement.setObject(2,VA);statement.executeUpdate();}
          connection.commit();assertThat(read.get(15,java.util.concurrent.TimeUnit.SECONDS).statusCode()).isEqualTo(403);
        }finally{connection.rollback();}
      }
    }
    @Test void staffAccessReadConsumedCredentialNeverBecomesLive()throws Exception{
      var c=accessCase();var issued=simulateAccess(c,issueAccess(c),"SYNTHETIC-INSTALLED",false);Object clock=accessClock(c,0);
      try{var current=json(c.customer().get(accessPath(c)));var body=accessBody(current);var revealed=json(write(c.customer(),"POST",accessPath(c)+"/credentials/"+current.get("id")+"/reveal",JSONObjectUtils.toJSONString(body)));
        body=accessBody(revealed);body.put("credentialId",revealed.get("id"));body.put("token",revealed.get("token"));assertThat(write(c.customer(),"POST",accessPath(c)+"/simulated-attempts",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(200);
        var read=json(c.staff().get(staffBookingAccess(c)));assertThat(read.get("state")).isEqualTo("CONSUMED");assertThat(read.toString()).doesNotContain(revealed.get("token").toString());
      }finally{restoreAccessClock(clock);}
    }
    @Test void staffAccessReadExpiredSessionAndMandatoryAuditFailure()throws Exception{
      var c=accessCase();
      jdbc.sql("ALTER TABLE cinenest_access.access_audit ADD CONSTRAINT test_staff_access_audit CHECK(action<>'STAFF_BOOKING_READ')").update();
      try{var response=c.staff().get(staffBookingAccess(c));assertThat(response.statusCode()).isEqualTo(503);assertThat(response.body()).doesNotContain("bookingId","credentialExists");}
      finally{jdbc.sql("ALTER TABLE cinenest_access.access_audit DROP CONSTRAINT test_staff_access_audit").update();}
      jdbc.sql("UPDATE cinenest_identity.http_session SET expiry_time=0,last_access_time=0").update();assertThat(c.staff().get(staffBookingAccess(c)).statusCode()).isEqualTo(401);
    }
    record AccessCase(Browser customer,Browser staff, Browser allocator,Map<String,Object> request,Map<String,Object> credit,UUID booking){}
    AccessCase accessCase()throws Exception{financeGrants();var customer=signedIn("customer-a");var staff=signedIn("staff");var allocator=signedIn("customer-b");var r=bank(customer);var c=credit(staff,"SYNTHETIC-BANK-50000");r=match(allocator,r,c);var confirmed=json(allocateCredit(allocator,r,c,Long.parseLong(r.get("amountMinor").toString())));for(String permission:java.util.List.of("access.synthetic.read","access.synthetic.issue","access.synthetic.reveal","access.synthetic.attempt"))jdbc.sql("INSERT INTO cinenest_identity.access_grant VALUES(:id,:a,:p,'SELF',NULL,'ACTIVE',clock_timestamp()-INTERVAL '1 minute',clock_timestamp()+INTERVAL '2 days',0)").param("id",UUID.randomUUID()).param("a",A).param("p",permission).update();for(String permission:java.util.List.of("access.synthetic.review","access.synthetic.revoke","access.synthetic.simulate"))grantTo(STAFF,VA,permission);return new AccessCase(customer,staff,allocator,r,c,UUID.fromString(confirmed.get("bookingId").toString()));}
    String accessPath(AccessCase c){return "/api/bookings/"+c.booking()+"/access";}
    String accessAdmin(Map<String,Object> r){return "/api/admin/venues/"+VA+"/access/credentials/"+r.get("id");}
    Map<String,Object> accessBody(Map<String,Object> r){var b=financial(r.containsKey("revision")?((Number)r.get("revision")).longValue():0);b.put("bookingRevision",1);b.put("expectedVersion",r.getOrDefault("version",0));return b;}
    Map<String,Object> issueAccess(AccessCase c)throws Exception{var b=accessBody(Map.of());b.put("mode","ISSUE");return json(write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(b)));}
    Map<String,Object> simulateAccess(AccessCase c,Map<String,Object> r,String fixture,boolean reconcile)throws Exception{var b=accessBody(r);b.put("operationId",r.get("operationId"));b.put("credentialVersion",r.get("version"));b.put("fixture",fixture);b.put("reconcile",reconcile);return json(write(c.staff(),"POST",accessAdmin(r)+"/simulations",JSONObjectUtils.toJSONString(b)));}
    Object accessClock(AccessCase c,long seconds)throws Exception{var b=new org.springframework.transaction.support.TransactionTemplate(transactions).execute(t->context.getBean(com.cinenest.booking.BookingAccess.class).lock(c.booking()).orElseThrow());return com.cinenest.access.internal.AccessFaults.clock(context.getBean("accessService"),b.start().plusSeconds(seconds));}
    void restoreAccessClock(Object repo)throws Exception{com.cinenest.access.internal.AccessFaults.restore(context.getBean("accessService"),repo);}
    @Test void accessUsesConfirmedPurchasedContextNotConsumedHoldAndProtectsStoredMaterial(CapturedOutput output)throws Exception{var c=accessCase();var r=issueAccess(c);assertThat(r.get("state")).isEqualTo("SCHEDULED");assertThat(r.get("doorControlled")).isEqualTo(false);assertThat(c.customer().get(accessPath(c)).headers().firstValue("Cache-Control")).contains("no-store");assertThat(jdbc.sql("SELECT state FROM cinenest_booking.reservation_hold").query(String.class).single()).isEqualTo("CONSUMED");var stored=jdbc.sql("SELECT token_hash,protected_secret,key_version FROM cinenest_access.access_credential").query().singleRow();assertThat((byte[])stored.get("token_hash")).hasSize(32);assertThat((byte[])stored.get("protected_secret")).hasSizeGreaterThan(43);assertThat(c.staff().get(accessAdmin(r)).body()).doesNotContain("protected_secret","token_hash","token\"");assertThat(output.getAll()).doesNotContain(stored.get("protected_secret").toString());}
    @Test void accessSingleUseDisclosureReplayAndAtomicReissue()throws Exception{var c=accessCase();var r=simulateAccess(c,issueAccess(c),"SYNTHETIC-INSTALLED",false);Object repo=accessClock(c,0);try{r=json(c.customer().get(accessPath(c)));var b=accessBody(r);String reveal=accessPath(c)+"/credentials/"+r.get("id")+"/reveal";var visible=json(write(c.customer(),"POST",reveal,JSONObjectUtils.toJSONString(b)));String token=visible.get("token").toString();assertThat(java.util.Base64.getUrlDecoder().decode(token)).hasSize(32);assertThat(write(c.customer(),"POST",reveal,JSONObjectUtils.toJSONString(b)).body()).doesNotContain(token,"\"token\"");assertThat(jdbc.sql("SELECT protected_secret FROM cinenest_access.access_credential").query().singleRow().get("protected_secret")).isNull();b=accessBody(visible);b.put("credentialId",visible.get("id"));b.put("token",token);var used=json(write(c.customer(),"POST",accessPath(c)+"/simulated-attempts",JSONObjectUtils.toJSONString(b)));assertThat(used.get("state")).isEqualTo("CONSUMED");b.put("commandKey",UUID.randomUUID().toString());assertThat(write(c.customer(),"POST",accessPath(c)+"/simulated-attempts",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);b=accessBody(used);b.put("mode","REISSUE");var next=json(write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(b)));assertThat(((Number)next.get("version")).intValue()).isEqualTo(2);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_access.access_credential WHERE state='SUPERSEDED'").query(Integer.class).single()).isEqualTo(1);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_access.access_command WHERE payload_hash LIKE :token").param("token","%"+token+"%").query(Integer.class).single()).isZero();}finally{restoreAccessClock(repo);}}
    @Test void accessRejectsEarlyEntryAndEndExclusiveIncludingCleaningTime()throws Exception{var c=accessCase();var r=simulateAccess(c,issueAccess(c),"SYNTHETIC-INSTALLED",false);Object repo=accessClock(c,-1);try{var b=accessBody(r);assertThat(write(c.customer(),"POST",accessPath(c)+"/credentials/"+r.get("id")+"/reveal",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);}finally{restoreAccessClock(repo);}repo=accessClock(c,180*60);try{var b=accessBody(r);assertThat(write(c.customer(),"POST",accessPath(c)+"/credentials/"+r.get("id")+"/reveal",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);assertThat(json(c.customer().get(accessPath(c))).get("state")).isEqualTo("EXPIRED");}finally{restoreAccessClock(repo);}}
    @Test void accessUnknownRequiresMatchingOperationReconciliationAndFailedRetryIsBounded()throws Exception{var c=accessCase();var r=simulateAccess(c,issueAccess(c),"SYNTHETIC-UNKNOWN",false);assertThat(r.get("provisioning")).isEqualTo("UNKNOWN");var b=accessBody(r);b.putAll(Map.of("operationId",r.get("operationId"),"credentialVersion",r.get("version"),"fixture","SYNTHETIC-INSTALLED","reconcile",false));assertThat(write(c.staff(),"POST",accessAdmin(r)+"/simulations",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);b.put("reconcile",true);b.put("operationId",UUID.randomUUID().toString());assertThat(write(c.staff(),"POST",accessAdmin(r)+"/simulations",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);r=simulateAccess(c,r,"SYNTHETIC-FAILED",true);r=simulateAccess(c,r,"SYNTHETIC-FAILED",false);r=simulateAccess(c,r,"SYNTHETIC-FAILED",false);b=accessBody(r);b.putAll(Map.of("operationId",r.get("operationId"),"credentialVersion",r.get("version"),"fixture","SYNTHETIC-INSTALLED","reconcile",false));assertThat(write(c.staff(),"POST",accessAdmin(r)+"/simulations",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(429);}
    @Test void accessMissingPermissionsCrossOwnerVenueAndGrantStitchingAreDenied()throws Exception{var c=accessCase();var r=issueAccess(c);assertThat(c.allocator().get(accessPath(c)).statusCode()).isEqualTo(403);assertThat(c.staff().get(accessAdmin(r).replace(VA.toString(),VB.toString())).statusCode()).isEqualTo(403);jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE permission='access.synthetic.simulate'").update();grantTo(STAFF,VB,"access.synthetic.simulate");var b=accessBody(r);b.putAll(Map.of("operationId",r.get("operationId"),"credentialVersion",r.get("version"),"fixture","SYNTHETIC-INSTALLED","reconcile",false));assertThat(write(c.staff(),"POST",accessAdmin(r)+"/simulations",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(403);assertThat(c.staff().call("POST",accessAdmin(r)+"/revocations",Map.of()).statusCode()).isEqualTo(403);jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE permission='access.synthetic.read'").update();assertThat(c.customer().get(accessPath(c)).statusCode()).isEqualTo(403);}
    @Test void accessSuspensionVerificationExpiryAndFundingDisputeDenyReissue()throws Exception{var c=accessCase();var r=issueAccess(c);var b=accessBody(r);b.put("mode","REISSUE");jdbc.sql("UPDATE cinenest_identity.account SET eligibility='SUSPENDED' WHERE account_id=:a").param("a",A).update();assertThat(write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(401);jdbc.sql("UPDATE cinenest_identity.account SET eligibility='ELIGIBLE' WHERE account_id=:a").param("a",A).update();assertThat(c.customer().get("/api/accounts/me").statusCode()).isEqualTo(401);assertThat(c.customer().login("customer-a").statusCode()).isEqualTo(204);c.customer().csrfToken=null;var correction=financial(0);correction.put("sourceKey","SYNTHETIC-REVERSAL-"+c.credit().get("id"));json(write(c.allocator(),"POST",ledgerRoot()+"/credits/"+c.credit().get("id")+"/corrections",JSONObjectUtils.toJSONString(correction)));assertThat(write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);assertThat(jdbc.sql("SELECT state FROM cinenest_access.access_credential").query(String.class).single()).isEqualTo("SCHEDULED");}
    @Test void accessCurrentVerificationExpiryDeniesIssue()throws Exception{var c=accessCase();jdbc.sql("UPDATE cinenest_verification.verification_request SET valid_until=clock_timestamp()-INTERVAL '1 second',revision=revision+1").update();var b=accessBody(Map.of());b.put("mode","ISSUE");assertThat(write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);}
    @Test void accessRevocationAndStaleRevisionPreventDisclosureAndReissue()throws Exception{var c=accessCase();var r=issueAccess(c);var b=accessBody(r);b.put("bookingRevision",2);b.put("mode","REISSUE");assertThat(write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);b=accessBody(r);var revoked=json(write(c.staff(),"POST",accessAdmin(r)+"/revocations",JSONObjectUtils.toJSONString(b)));assertThat(revoked.get("state")).isEqualTo("REVOKED");assertThat(write(c.customer(),"POST",accessPath(c)+"/credentials/"+r.get("id")+"/reveal",JSONObjectUtils.toJSONString(accessBody(revoked))).statusCode()).isEqualTo(409);}
    @Test void accessConcurrentIssueIsSerializedAndChangedPayloadReplayConflicts()throws Exception{var c=accessCase();var b=accessBody(Map.of());b.put("mode","ISSUE");String payload=JSONObjectUtils.toJSONString(b);try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){var one=pool.submit(()->write(c.customer(),"POST",accessPath(c)+"/credentials",payload));var two=pool.submit(()->write(c.customer(),"POST",accessPath(c)+"/credentials",payload));assertThat(one.get().statusCode()).isEqualTo(200);assertThat(two.get().statusCode()).isEqualTo(200);}assertThat(jdbc.sql("SELECT count(*) FROM cinenest_access.access_credential").query(Integer.class).single()).isEqualTo(1);b.put("mode","REISSUE");assertThat(write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);}
    @Test void accessAttemptThrottlingPersistsDenialsWithoutPlaintextAndConsumptionIsAtomic()throws Exception{var c=accessCase();var r=simulateAccess(c,issueAccess(c),"SYNTHETIC-INSTALLED",false);Object repo=accessClock(c,0);try{r=json(c.customer().get(accessPath(c)));var b=accessBody(r);b.put("credentialId",r.get("id"));b.put("token","SYNTHETIC-WRONG");for(int n=0;n<3;n++){b.put("commandKey",UUID.randomUUID().toString());assertThat(write(c.customer(),"POST",accessPath(c)+"/simulated-attempts",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(403);}b.put("commandKey",UUID.randomUUID().toString());assertThat(write(c.customer(),"POST",accessPath(c)+"/simulated-attempts",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(429);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_access.access_attempt WHERE outcome='DENIED'").query(Integer.class).single()).isEqualTo(3);}finally{restoreAccessClock(repo);}}
    @Test void accessConcurrentSingleUseHasOnlyOneSuccess()throws Exception{var c=accessCase();var r=simulateAccess(c,issueAccess(c),"SYNTHETIC-INSTALLED",false);Object repo=accessClock(c,0);try{r=json(c.customer().get(accessPath(c)));var visible=json(write(c.customer(),"POST",accessPath(c)+"/credentials/"+r.get("id")+"/reveal",JSONObjectUtils.toJSONString(accessBody(r))));var one=accessBody(visible);one.put("token",visible.get("token"));one.put("credentialId",visible.get("id"));var two=new HashMap<>(one);two.put("commandKey",UUID.randomUUID().toString());try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){var a=pool.submit(()->write(c.customer(),"POST",accessPath(c)+"/simulated-attempts",JSONObjectUtils.toJSONString(one)));var b=pool.submit(()->write(c.customer(),"POST",accessPath(c)+"/simulated-attempts",JSONObjectUtils.toJSONString(two)));assertThat(java.util.List.of(a.get().statusCode(),b.get().statusCode())).containsExactlyInAnyOrder(200,409);}assertThat(jdbc.sql("SELECT count(*) FROM cinenest_access.access_attempt WHERE outcome='SIMULATED_ENTRY'").query(Integer.class).single()).isEqualTo(1);}finally{restoreAccessClock(repo);}}
    @Test void accessMissingPolicyAndAuditFailureFailClosedWithoutPartialCredential()throws Exception{var c=accessCase();var env=(org.springframework.core.env.ConfigurableEnvironment)environment;env.getPropertySources().addFirst(new org.springframework.core.env.MapPropertySource("access-broken",Map.of("cinenest.access.attempt-limit","0")));try{assertThat(c.customer().get(accessPath(c)).statusCode()).isEqualTo(503);}finally{env.getPropertySources().remove("access-broken");}jdbc.sql("CREATE FUNCTION cinenest_access.test_audit_failure() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'Synthetic audit unavailable'; END $$").update();jdbc.sql("CREATE TRIGGER test_audit_failure BEFORE INSERT ON cinenest_access.access_audit FOR EACH ROW EXECUTE FUNCTION cinenest_access.test_audit_failure()").update();try{var b=accessBody(Map.of());b.put("mode","ISSUE");assertThat(write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(503);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_access.access_credential").query(Integer.class).single()).isZero();}finally{jdbc.sql("DROP TRIGGER test_audit_failure ON cinenest_access.access_audit").update();jdbc.sql("DROP FUNCTION cinenest_access.test_audit_failure()").update();}}
    @Test void accessUnknownWorkSurvivesTwoFreshApplicationProcesses()throws Exception{var c=accessCase();var r=simulateAccess(c,issueAccess(c),"SYNTHETIC-UNKNOWN",false);for(String name:java.util.List.of("access-restart-one","access-restart-two")){Process child=restartedWorker(name);try{awaitRefundRestart(child,name);assertThat(jdbc.sql("SELECT state FROM cinenest_access.access_work").query(String.class).single()).isEqualTo("UNKNOWN");}finally{stopWorker(child);}}assertThat(simulateAccess(c,r,"SYNTHETIC-INSTALLED",true).get("provisioning")).isEqualTo("SIMULATOR_INSTALLED");}
    @Test void accessUpgradeFromPopulatedV12PreservesDataAndRepeats()throws Exception{String url=System.getenv("CINENEST_DB_URL"),user=System.getenv("CINENEST_DB_USER"),password=System.getenv("CINENEST_DB_PASSWORD"),db="access_upgrade_"+UUID.randomUUID().toString().replace("-","");String target=url.substring(0,url.lastIndexOf('/')+1)+db;try(var c=DriverManager.getConnection(url,user,password);var st=c.createStatement()){st.execute("CREATE DATABASE "+db);}try{Flyway.configure().dataSource(target,user,password).target("12").load().migrate();try(var c=DriverManager.getConnection(target,user,password);var st=c.createStatement()){st.execute("INSERT INTO cinenest_rooms.venue(venue_id,code,display_name,timezone) VALUES('00000000-0000-4000-8000-000000000001','KEEP','Retained V12','Asia/Colombo')");}var f=Flyway.configure().dataSource(target,user,password).target("13").load();assertThat(f.migrate().migrationsExecuted).isEqualTo(1);assertThat(f.migrate().migrationsExecuted).isZero();f.validate();try(var c=DriverManager.getConnection(target,user,password);var st=c.createStatement();var rs=st.executeQuery("SELECT display_name FROM cinenest_rooms.venue WHERE code='KEEP'")){assertThat(rs.next()).isTrue();assertThat(rs.getString(1)).isEqualTo("Retained V12");}}finally{try(var c=DriverManager.getConnection(url,user,password);var st=c.createStatement()){st.execute("DROP DATABASE "+db);}}}


    @Test void accessUnallocatedExcessRefundPreservesFundedCredentialEligibility()throws Exception{var c=accessCase();refundGrants();var request=json(c.customer().get(bankPath(c.request())));var b=financial(((Number)request.get("revision")).longValue());b.putAll(Map.of("creditId",c.credit().get("id"),"amountMinor","100","currency","LKR"));var refund=json(write(c.customer(),"POST",bankPath(request)+"/refunds",JSONObjectUtils.toJSONString(b)));var rc=new RefundCase(c.customer(),c.staff(),c.allocator(),request,c.credit(),refund);var returned=outgoing(rc,refundWrite(rc.executor(),approveRefund(rc),"/attempts",Map.of()),"SYNTHETIC-CONFIRMED");assertThat(returned.get("state")).isEqualTo("SIMULATED_CONFIRMED");assertThat(issueAccess(c).get("state")).isEqualTo("SCHEDULED");}
    @Test void accessUnconfirmedAndExpiredUnconvertedHoldCannotYieldAccess()throws Exception{var c=signedIn("customer-a");var r=bank(c);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking").query(Integer.class).single()).isZero();var body=accessBody(Map.of());body.put("mode","ISSUE");assertThat(write(c,"POST","/api/bookings/"+r.get("id")+"/access/credentials",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(409);expire(Map.of("holdId",jdbc.sql("SELECT hold_id FROM cinenest_booking.reservation_hold").query(UUID.class).single()));assertThat(write(c,"POST","/api/bookings/"+r.get("id")+"/access/credentials",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(409);}
    @Test void accessScopeSpoofingExpiredGrantsAndUnauthenticatedRequestsFail()throws Exception{var c=accessCase();var b=accessBody(Map.of());b.put("mode","ISSUE");b.put("roomId",UUID.randomUUID().toString());assertThat(write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(400);b.remove("roomId");jdbc.sql("UPDATE cinenest_identity.access_grant SET valid_from=clock_timestamp()-INTERVAL '2 hours',valid_until=clock_timestamp()-INTERVAL '1 hour' WHERE permission='access.synthetic.issue'").update();assertThat(write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(403);assertThat(client.send(HttpRequest.newBuilder(URI.create(base()+accessPath(c))).GET().build(),HttpResponse.BodyHandlers.ofString()).statusCode()).isEqualTo(401);}
    @Test void accessUnknownCannotBeBypassedByReissueAndRateLimitIsDatabaseBacked()throws Exception{var c=accessCase();var r=simulateAccess(c,issueAccess(c),"SYNTHETIC-UNKNOWN",false);var b=accessBody(r);b.put("mode","REISSUE");assertThat(write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);var env=(org.springframework.core.env.ConfigurableEnvironment)environment;env.getPropertySources().addFirst(new org.springframework.core.env.MapPropertySource("access-rate",Map.of("cinenest.access.rate-count","1")));try{assertThat(c.customer().get(accessPath(c)).statusCode()).isEqualTo(429);}finally{env.getPropertySources().remove("access-rate");}}
    @Test void accessConcurrentReissueLeavesOneActiveVersionAndOldTokenCannotEnter()throws Exception{var c=accessCase();var r=issueAccess(c);var one=accessBody(r);one.put("mode","REISSUE");var two=new HashMap<>(one);two.put("commandKey",UUID.randomUUID().toString());try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){var a=pool.submit(()->write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(one)));var b=pool.submit(()->write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(two)));assertThat(java.util.List.of(a.get().statusCode(),b.get().statusCode())).containsExactlyInAnyOrder(200,409);}assertThat(jdbc.sql("SELECT count(*) FROM cinenest_access.access_credential WHERE state IN('SCHEDULED','ACTIVE')").query(Integer.class).single()).isEqualTo(1);}
    @Test void accessPrivateKeyRotationAndRetentionFailSafeWithoutDeletingEvidence()throws Exception{var c=accessCase();var r=issueAccess(c);jdbc.sql("UPDATE cinenest_access.access_credential SET retain_until=clock_timestamp()-INTERVAL '1 second'").update();org.springframework.test.util.ReflectionTestUtils.invokeMethod(context.getBean("accessService"),"cleanup");assertThat(jdbc.sql("SELECT protected_secret FROM cinenest_access.access_credential").query().singleRow().get("protected_secret")).isNull();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_access.access_work").query(Integer.class).single()).isEqualTo(1);assertThatThrownBy(()->jdbc.sql("DELETE FROM cinenest_access.access_audit").update()).isInstanceOf(DataAccessException.class);assertThatThrownBy(()->jdbc.sql("UPDATE cinenest_access.access_credential SET ends_at=starts_at").update()).isInstanceOf(DataAccessException.class);}

    @Test void accessOldSecretCannotEnterNewVersionAndNeverAppearsInLogsOrCommandAudit(CapturedOutput output)throws Exception{var c=accessCase();var r=simulateAccess(c,issueAccess(c),"SYNTHETIC-INSTALLED",false);Object repo=accessClock(c,0);try{r=json(c.customer().get(accessPath(c)));var old=json(write(c.customer(),"POST",accessPath(c)+"/credentials/"+r.get("id")+"/reveal",JSONObjectUtils.toJSONString(accessBody(r))));String token=old.get("token").toString();var b=accessBody(old);b.put("mode","REISSUE");var next=simulateAccess(c,json(write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(b))),"SYNTHETIC-INSTALLED",false);b=accessBody(next);b.put("token",token);b.put("credentialId",next.get("id"));assertThat(write(c.customer(),"POST",accessPath(c)+"/simulated-attempts",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(403);b=accessBody(old);b.put("token",token);b.put("credentialId",old.get("id"));assertThat(write(c.customer(),"POST",accessPath(c)+"/simulated-attempts",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);for(String table:java.util.List.of("access_command","access_audit","access_attempt"))assertThat(jdbc.sql("SELECT COALESCE(string_agg(row_to_json(t)::text,''),'') FROM cinenest_access."+table+" t").query(String.class).single()).doesNotContain(token);assertThat(output.getAll()).doesNotContain(token);}finally{restoreAccessClock(repo);}}
    @Test void accessFundingPortRejectsInsufficiencyWrongScopeAndCurrency()throws Exception{var c=accessCase();var port=context.getBean(com.cinenest.payments.AccessFunding.class);var tx=new org.springframework.transaction.support.TransactionTemplate(transactions);UUID request=UUID.fromString(c.request().get("id").toString());long due=Long.parseLong(c.request().get("amountMinor").toString());assertThat((boolean)tx.execute(t->port.eligible(request,A,VA,due,"LKR"))).isTrue();assertThat((boolean)tx.execute(t->port.eligible(request,A,VA,due+1,"LKR"))).isFalse();assertThat((boolean)tx.execute(t->port.eligible(request,B,VA,due,"LKR"))).isFalse();assertThat((boolean)tx.execute(t->port.eligible(request,A,VB,due,"LKR"))).isFalse();assertThat((boolean)tx.execute(t->port.eligible(request,A,VA,due,"USD"))).isFalse();}

    void notificationGrants(){for(UUID a:java.util.List.of(A,B,STAFF))for(String p:java.util.List.of("notification.read","notification.mark-read"))jdbc.sql("INSERT INTO cinenest_identity.access_grant VALUES(:g,:a,:p,'SELF',NULL,'ACTIVE',clock_timestamp()-INTERVAL '1 minute',clock_timestamp()+INTERVAL '1 hour',0)").param("g",UUID.randomUUID()).param("a",a).param("p",p).update();for(String p:java.util.List.of("notification.admin.read","notification.admin.retries","notification.admin.reconciliations","notification.admin.simulations"))grantTo(STAFF,VA,p);}
    void noticeTick(){com.cinenest.notifications.internal.NotificationTestDriver.tick(context);}
    void noticeResolve(){com.cinenest.notifications.internal.NotificationTestDriver.resolve(context);}
    void noticeFact(UUID event,Map<String,Object> r,boolean reviewers){new org.springframework.transaction.support.TransactionTemplate(transactions).executeWithoutResult(t->context.getBean(com.cinenest.notifications.NotificationFacts.class).record(new com.cinenest.notifications.NotificationFacts.Fact(event,"PAYMENTS",UUID.fromString(r.get("id").toString()),((Number)r.get("revision")).longValue(),A,VA,com.cinenest.notifications.NotificationFacts.Kind.BANK_CLAIM_RECEIVED,reviewers)));}
    Map<String,Object> noticeFixture(Browser c)throws Exception{notificationGrants();var r=bank(c);noticeFact(UUID.randomUUID(),r,false);noticeResolve();return jdbc.sql("SELECT intent_id AS id,revision FROM cinenest_notifications.notification_intent WHERE recipient_id=:a").param("a",A).query().singleRow();}
    String noticeAdmin(Object id){return "/api/admin/venues/"+VA+"/notifications/"+id;}
    Map<String,Object> noticeBody(Map<String,Object> r){return new HashMap<>(Map.of("commandKey",UUID.randomUUID().toString(),"expectedRevision",r.get("revision")));}
    @Test void notificationSourceTransactionsRollbackAndDedupeWithoutPayloadReplay()throws Exception{var c=signedIn("customer-a");notificationGrants();var r=bank(c);UUID event=UUID.randomUUID();var tx=new org.springframework.transaction.support.TransactionTemplate(transactions);tx.executeWithoutResult(t->{context.getBean(com.cinenest.notifications.NotificationFacts.class).record(new com.cinenest.notifications.NotificationFacts.Fact(event,"PAYMENTS",UUID.fromString(r.get("id").toString()),((Number)r.get("revision")).longValue(),A,VA,com.cinenest.notifications.NotificationFacts.Kind.BANK_CLAIM_RECEIVED,false));t.setRollbackOnly();});assertThat(jdbc.sql("SELECT count(*) FROM cinenest_notifications.notification_event").query(Integer.class).single()).isZero();noticeFact(event,r,false);noticeFact(event,r,false);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_notifications.notification_event").query(Integer.class).single()).isEqualTo(1);var changed=new HashMap<>(r);changed.put("revision",999);assertThatThrownBy(()->noticeFact(event,changed,false)).isInstanceOf(RuntimeException.class);noticeTick();noticeTick();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_notifications.notification_intent").query(Integer.class).single()).isEqualTo(1);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_notifications.notification_attempt WHERE outcome='SIMULATOR_ACCEPTED'").query(Integer.class).single()).isEqualTo(1);}
    @Test void notificationRecipientReadsMarkReadReplayConflictAndCsrf()throws Exception{var c=signedIn("customer-a");var n=noticeFixture(c);noticeTick();var inbox=json(c.get("/api/notifications"));assertThat(((Number)inbox.get("unreadCount")).intValue()).isEqualTo(1);var detail=json(c.get("/api/notifications/"+n.get("id")));assertThat(detail.get("destination")).isEqualTo("/bank");assertThat(detail.get("message").toString()).contains("not bank credit");var b=noticeBody(detail);String path="/api/notifications/"+n.get("id")+"/read";assertThat(c.call("POST",path,Map.of()).statusCode()).isEqualTo(403);assertThat(write(c,"POST",path,JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(200);assertThat(write(c,"POST",path,JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(200);b.put("expectedRevision",99);assertThat(write(c,"POST",path,JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);assertThat(((Number)json(c.get("/api/notifications")).get("unreadCount")).intValue()).isZero();}
    @Test void notificationWrongOwnerVenueAndRevokedAuthorityCannotRead()throws Exception{var c=signedIn("customer-a");var n=noticeFixture(c);noticeTick();var b=signedIn("customer-b");var staff=signedIn("staff");assertThat(b.get("/api/notifications/"+n.get("id")).statusCode()).isEqualTo(404);assertThat(staff.get("/api/admin/venues/"+VB+"/notifications/"+n.get("id")).statusCode()).isEqualTo(403);assertThat(staff.get(noticeAdmin(n.get("id"))).body()).doesNotContain("message","destination","recipient_id");jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE account_id=:a AND permission='notification.read'").param("a",A).update();assertThat(c.get("/api/notifications").statusCode()).isEqualTo(403);}
    @Test void notificationStaffRecipientsRequireBothCurrentSameVenueGrants()throws Exception{var c=signedIn("customer-a");notificationGrants();var r=bank(c);grant("bank.claim.review","VENUE",VA);grant("bank.evidence.read","VENUE",VB);noticeFact(UUID.randomUUID(),r,true);noticeTick();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_notifications.notification_intent WHERE recipient_id=:a").param("a",STAFF).query(Integer.class).single()).isZero();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_notifications.notification_work WHERE state='UNASSIGNED'").query(Integer.class).single()).isEqualTo(1);grant("bank.evidence.read","VENUE",VA);noticeTick();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_notifications.notification_intent WHERE recipient_id=:a").param("a",STAFF).query(Integer.class).single()).isEqualTo(1);var staff=signedIn("staff");assertThat(((Number)json(staff.get("/api/notifications")).get("unreadCount")).intValue()).isEqualTo(1);jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE permission='bank.evidence.read' AND venue_id=:v").param("v",VA).update();assertThat(((Number)json(staff.get("/api/notifications")).get("unreadCount")).intValue()).isZero();}
    @Test void notificationUnknownMustReconcileMatchingDurableCaptureBeforeRetry()throws Exception{var c=signedIn("customer-a");var n=noticeFixture(c);var staff=signedIn("staff");var d=json(staff.get(noticeAdmin(n.get("id"))));var body=noticeBody(d);body.put("fixture","UNKNOWN_ACCEPTED");assertThat(write(staff,"POST",noticeAdmin(n.get("id"))+"/simulations",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(200);noticeTick();d=json(staff.get(noticeAdmin(n.get("id"))));assertThat(d.get("state")).isEqualTo("DELIVERY_UNKNOWN");assertThat(write(staff,"POST",noticeAdmin(n.get("id"))+"/retries",JSONObjectUtils.toJSONString(noticeBody(d))).statusCode()).isEqualTo(409);assertThat(((Number)json(c.get("/api/notifications")).get("unreadCount")).intValue()).isZero();var reconciled=json(write(staff,"POST",noticeAdmin(n.get("id"))+"/reconciliations",JSONObjectUtils.toJSONString(noticeBody(d))));assertThat(reconciled.get("state")).isEqualTo("SIMULATOR_ACCEPTED");assertThat(((Number)json(c.get("/api/notifications")).get("unreadCount")).intValue()).isEqualTo(1);}
    @Test void notificationFailurePreservesBankFactsAndRetryIsBounded()throws Exception{var c=signedIn("customer-a");var n=noticeFixture(c);var staff=signedIn("staff");var source=jdbc.sql("SELECT request_id,revision,state,review_state FROM cinenest_payments.bank_payment_request").query().singleRow();var d=json(staff.get(noticeAdmin(n.get("id"))));var body=noticeBody(d);body.put("fixture","FAILED");assertThat(write(staff,"POST",noticeAdmin(n.get("id"))+"/simulations",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(200);noticeTick();d=json(staff.get(noticeAdmin(n.get("id"))));assertThat(d.get("state")).isEqualTo("DELIVERY_FAILED");assertThat(jdbc.sql("SELECT request_id,revision,state,review_state FROM cinenest_payments.bank_payment_request").query().singleRow()).isEqualTo(source);assertThat(write(staff,"POST",noticeAdmin(n.get("id"))+"/retries",JSONObjectUtils.toJSONString(noticeBody(d))).statusCode()).isEqualTo(200);jdbc.sql("UPDATE cinenest_notifications.notification_work SET due_at=clock_timestamp()-INTERVAL '1 second',fixture='ACCEPTED' WHERE intent_id=:id").param("id",n.get("id")).update();noticeTick();assertThat(json(staff.get(noticeAdmin(n.get("id")))).get("state")).isEqualTo("SIMULATOR_ACCEPTED");}
    @Test void notificationExpiredLeaseCannotReplayOrPublishStaleFence()throws Exception{var c=signedIn("customer-a");var n=noticeFixture(c);UUID op=jdbc.sql("SELECT operation_id FROM cinenest_notifications.notification_work WHERE intent_id=:id").param("id",n.get("id")).query(UUID.class).single();var claim=com.cinenest.notifications.internal.NotificationTestDriver.claim(context,op);jdbc.sql("UPDATE cinenest_notifications.notification_work SET lease_until=clock_timestamp()-INTERVAL '1 second' WHERE operation_id=:op").param("op",op).update();noticeTick();com.cinenest.notifications.internal.NotificationTestDriver.finish(context,claim);assertThat(jdbc.sql("SELECT state FROM cinenest_notifications.notification_work WHERE operation_id=:op").param("op",op).query(String.class).single()).isEqualTo("DELIVERY_UNKNOWN");assertThat(((Number)json(c.get("/api/notifications")).get("unreadCount")).intValue()).isZero();}
    @Test void notificationExpirySupersessionAndSuspensionSuppressReadAndDispatch()throws Exception{var c=signedIn("customer-a");var n=noticeFixture(c);jdbc.sql("UPDATE cinenest_notifications.notification_intent SET expires_at=clock_timestamp()-INTERVAL '1 second'").update();noticeTick();assertThat(c.get("/api/notifications/"+n.get("id")).statusCode()).isEqualTo(404);assertThat(jdbc.sql("SELECT state FROM cinenest_notifications.notification_work WHERE intent_id=:i").param("i",n.get("id")).query(String.class).single()).isEqualTo("SUPPRESSED");jdbc.sql("UPDATE cinenest_identity.account SET eligibility='SUSPENDED' WHERE account_id=:a").param("a",A).update();assertThat(c.get("/api/notifications").statusCode()).isEqualTo(401);}
    @Test void notificationAuditFailureRollsBackReadState()throws Exception{var c=signedIn("customer-a");var n=noticeFixture(c);noticeTick();var detail=json(c.get("/api/notifications/"+n.get("id")));jdbc.sql("CREATE FUNCTION cinenest_notifications.fail_audit() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'Synthetic audit fault'; END $$").update();jdbc.sql("CREATE TRIGGER fail_audit BEFORE INSERT ON cinenest_notifications.notification_audit FOR EACH ROW EXECUTE FUNCTION cinenest_notifications.fail_audit()").update();try{assertThat(write(c,"POST","/api/notifications/"+n.get("id")+"/read",JSONObjectUtils.toJSONString(noticeBody(detail))).statusCode()).isEqualTo(503);assertThat(jdbc.sql("SELECT read_at IS NULL FROM cinenest_notifications.notification_intent WHERE intent_id=:i").param("i",n.get("id")).query(Boolean.class).single()).isTrue();}finally{jdbc.sql("DROP TRIGGER fail_audit ON cinenest_notifications.notification_audit").update();jdbc.sql("DROP FUNCTION cinenest_notifications.fail_audit()").update();}}
    @Test void notificationAtomicBankClaimAndAccessInstallEventsHaveNoSecrets()throws Exception{notificationGrants();var c=accessCase();var credential=issueAccess(c);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_notifications.notification_event WHERE kind='SYNTHETIC_ACCESS_READY'").query(Integer.class).single()).isZero();simulateAccess(c,credential,"SYNTHETIC-INSTALLED",false);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_notifications.notification_event WHERE kind='SYNTHETIC_ACCESS_READY'").query(Integer.class).single()).isEqualTo(1);noticeTick();String response=c.customer().get("/api/notifications").body();assertThat(response).doesNotContain("protected_secret","token_hash","receipt","declaredReference","token\"");}
    @Test void notificationConcurrentMarkReadUsesRevisionAndCommandGuards()throws Exception{var c=signedIn("customer-a");var n=noticeFixture(c);noticeTick();var d=json(c.get("/api/notifications/"+n.get("id")));var body=JSONObjectUtils.toJSONString(noticeBody(d));var pool=java.util.concurrent.Executors.newFixedThreadPool(2);try{var first=pool.submit(()->write(c,"POST","/api/notifications/"+n.get("id")+"/read",body).statusCode());var second=pool.submit(()->write(c,"POST","/api/notifications/"+n.get("id")+"/read",body).statusCode());assertThat(first.get()).isEqualTo(200);assertThat(second.get()).isEqualTo(200);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_notifications.notification_command").query(Integer.class).single()).isEqualTo(1);}finally{pool.shutdownNow();}}
    @Test void notificationV13UpgradePreservesPopulatedDataAndRepeatStartup()throws Exception{String url=System.getenv("CINENEST_DB_URL"),user=System.getenv("CINENEST_DB_USER"),password=System.getenv("CINENEST_DB_PASSWORD"),db="notify_upgrade_"+UUID.randomUUID().toString().replace("-","");String target=url.substring(0,url.lastIndexOf('/')+1)+db;try(var c=DriverManager.getConnection(url,user,password);var st=c.createStatement()){st.execute("CREATE DATABASE "+db);}try{Flyway.configure().dataSource(target,user,password).target("13").load().migrate();try(var c=DriverManager.getConnection(target,user,password);var st=c.createStatement()){st.execute("INSERT INTO cinenest_rooms.venue(venue_id,code,display_name,timezone) VALUES('00000000-0000-4000-8000-000000000001','KEEP','Retained V13','Asia/Colombo')");}var f=Flyway.configure().dataSource(target,user,password).target("14").load();assertThat(f.migrate().migrationsExecuted).isEqualTo(1);assertThat(f.migrate().migrationsExecuted).isZero();f.validate();try(var c=DriverManager.getConnection(target,user,password);var st=c.createStatement();var rs=st.executeQuery("SELECT count(*) FROM information_schema.tables WHERE table_schema='cinenest_notifications'")){assertThat(rs.next()).isTrue();assertThat(rs.getInt(1)).isEqualTo(6);}}finally{try(var c=DriverManager.getConnection(url,user,password);var st=c.createStatement()){st.execute("DROP DATABASE "+db);}}}

    @Test void notificationActualBankClaimAndReviewCommitTheirMinimalHandoffAtomically()throws Exception{notificationGrants();var c=signedIn("customer-a");var staff=signedIn("staff");bankGrants();var r=claim(c,bank(c));assertThat(jdbc.sql("SELECT count(*) FROM cinenest_notifications.notification_event WHERE kind='BANK_CLAIM_RECEIVED'").query(Integer.class).single()).isEqualTo(1);var body=outcome(r,"NEEDS_INFORMATION");assertThat(write(staff,"POST",financePath(r)+"/decisions",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(200);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_notifications.notification_event WHERE kind='BANK_REVIEW_NEEDS_INFORMATION'").query(Integer.class).single()).isEqualTo(1);noticeTick();assertThat(c.get("/api/notifications").body()).contains("BANK_REVIEW_NEEDS_INFORMATION").doesNotContain("BANK_CLAIM_RECEIVED");}
    @Test void notificationHandoffAuditFailureRollsBackTheSourceClaim()throws Exception{notificationGrants();var c=signedIn("customer-a");var r=bank(c);jdbc.sql("CREATE FUNCTION cinenest_notifications.fail_event() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'Synthetic handoff fault'; END $$").update();jdbc.sql("CREATE TRIGGER fail_event BEFORE INSERT ON cinenest_notifications.notification_event FOR EACH ROW EXECUTE FUNCTION cinenest_notifications.fail_event()").update();try{assertThat(write(c,"POST",bankPath(r)+"/claims",JSONObjectUtils.toJSONString(claimBody(r))).statusCode()).isEqualTo(503);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_receipt_claim").query(Integer.class).single()).isZero();assertThat(jdbc.sql("SELECT state FROM cinenest_payments.bank_payment_request").query(String.class).single()).isEqualTo("OPEN");}finally{jdbc.sql("DROP TRIGGER fail_event ON cinenest_notifications.notification_event").update();jdbc.sql("DROP FUNCTION cinenest_notifications.fail_event()").update();}}
    @Test void notificationMetadataRateLimitAndPaginationAreEnforced()throws Exception{var c=signedIn("customer-a");noticeFixture(c);noticeTick();assertThat(c.get("/api/notifications?size=51").statusCode()).isEqualTo(400);assertThat(c.get("/api/notifications?page=-1").statusCode()).isEqualTo(400);jdbc.sql("INSERT INTO cinenest_notifications.notification_audit(audit_id,actor_id,action,outcome) SELECT gen_random_uuid(),:a,'SYNTHETIC_RATE','ALLOW' FROM generate_series(1,1001)").param("a",A).update();assertThat(c.get("/api/notifications").statusCode()).isEqualTo(429);}
    @Test void notificationUnknownSurvivesFreshApplicationProcessWithoutBlindRetry()throws Exception{var c=signedIn("customer-a");var n=noticeFixture(c);var staff=signedIn("staff");var d=json(staff.get(noticeAdmin(n.get("id"))));var body=noticeBody(d);body.put("fixture","UNKNOWN_FAILED");assertThat(write(staff,"POST",noticeAdmin(n.get("id"))+"/simulations",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(200);noticeTick();Process child=restartedWorker("notification-restart");try{awaitRefundRestart(child,"notification-restart");assertThat(jdbc.sql("SELECT state FROM cinenest_notifications.notification_work WHERE intent_id=:i").param("i",n.get("id")).query(String.class).single()).isEqualTo("DELIVERY_UNKNOWN");assertThat(jdbc.sql("SELECT count(*) FROM cinenest_notifications.notification_attempt WHERE outcome='DELIVERY_ATTEMPTED'").query(Integer.class).single()).isEqualTo(1);}finally{stopWorker(child);}}
    @Test void notificationConcurrentWorkersClaimOnceAndHistoryCannotBeRewritten()throws Exception{var c=signedIn("customer-a");var n=noticeFixture(c);UUID operation=jdbc.sql("SELECT operation_id FROM cinenest_notifications.notification_work WHERE intent_id=:i").param("i",n.get("id")).query(UUID.class).single();var pool=java.util.concurrent.Executors.newFixedThreadPool(2);try{var a=pool.submit(()->com.cinenest.notifications.internal.NotificationTestDriver.claim(context,operation));var b=pool.submit(()->com.cinenest.notifications.internal.NotificationTestDriver.claim(context,operation));assertThat(java.util.List.of(a.get(),b.get()).stream().filter(x->!x.isEmpty()).count()).isEqualTo(1);}finally{pool.shutdownNow();}assertThatThrownBy(()->jdbc.sql("DELETE FROM cinenest_notifications.notification_attempt").update()).isInstanceOf(DataAccessException.class);assertThatThrownBy(()->jdbc.sql("UPDATE cinenest_notifications.notification_event SET kind='SYNTHETIC_OPERATION_EXCEPTION'").update()).isInstanceOf(DataAccessException.class);}

    @Test void notificationAccessRevokeAndExpiryUseActualLifecycleRevision()throws Exception{notificationGrants();var c=accessCase();var r=simulateAccess(c,issueAccess(c),"SYNTHETIC-INSTALLED",false);var revoke=accessBody(r);assertThat(write(c.staff(),"POST",accessAdmin(r)+"/revocations",JSONObjectUtils.toJSONString(revoke)).statusCode()).isEqualTo(200);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_notifications.notification_event WHERE kind='SYNTHETIC_ACCESS_REVOKED'").query(Integer.class).single()).isEqualTo(1);noticeTick();assertThat(c.customer().get("/api/notifications").body()).contains("SYNTHETIC_ACCESS_REVOKED").doesNotContain("SYNTHETIC_ACCESS_READY");var body=accessBody(json(c.customer().get(accessPath(c))));body.put("mode","REISSUE");r=json(write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(body)));Object original=accessClock(c,20000);try{c.customer().get(accessPath(c));assertThat(jdbc.sql("SELECT count(*) FROM cinenest_notifications.notification_event WHERE kind='SYNTHETIC_ACCESS_EXPIRED'").query(Integer.class).single()).isEqualTo(1);}finally{restoreAccessClock(original);}}
    @Test void notificationBankRejectedAndExceptionFactsDoNotDeclareFunds()throws Exception{notificationGrants();var c=signedIn("customer-a");var staff=signedIn("staff");bankGrants();var r=claim(c,bank(c));r=json(write(staff,"POST",financePath(r)+"/decisions",JSONObjectUtils.toJSONString(outcome(r,"REJECTED"))));assertThat(jdbc.sql("SELECT count(*) FROM cinenest_notifications.notification_event WHERE kind='BANK_REVIEW_REJECTED'").query(Integer.class).single()).isEqualTo(1);var b=outcome(r,"DISPUTE");b.put("reason","DISPUTED");assertThat(write(staff,"POST",financePath(r)+"/escalations",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(200);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_notifications.notification_event WHERE kind='SYNTHETIC_OPERATION_EXCEPTION'").query(Integer.class).single()).isEqualTo(1);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking").query(Integer.class).single()).isZero();}
    @Test void notificationOwnershipAndVenueConstraintsRejectMalformedIntent()throws Exception{var c=signedIn("customer-a");var n=noticeFixture(c);assertThatThrownBy(()->jdbc.sql("UPDATE cinenest_notifications.notification_intent SET recipient_id=:b WHERE intent_id=:id").param("b",B).param("id",n.get("id")).update()).isInstanceOf(DataIntegrityViolationException.class);assertThatThrownBy(()->jdbc.sql("UPDATE cinenest_notifications.notification_intent SET venue_id=:v WHERE intent_id=:id").param("v",VB).param("id",n.get("id")).update()).isInstanceOf(DataIntegrityViolationException.class);}

    @Test void notificationDeliveryFailureCannotDeleteCompletedReviewOrAlterMoney()throws Exception{notificationGrants();var c=signedIn("customer-a");var staff=signedIn("staff");bankGrants();var r=bankReady(c);r=json(write(staff,"POST",financePath(r)+"/decisions",JSONObjectUtils.toJSONString(outcome(r,"REVIEWED"))));noticeResolve();UUID intent=jdbc.sql("SELECT i.intent_id FROM cinenest_notifications.notification_intent i JOIN cinenest_notifications.notification_event e USING(event_id) WHERE e.kind='BANK_REVIEW_COMPLETED' AND i.recipient_id=:a").param("a",A).query(UUID.class).single();var d=json(staff.get(noticeAdmin(intent)));var b=noticeBody(d);b.put("fixture","FAILED");assertThat(write(staff,"POST",noticeAdmin(intent)+"/simulations",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(200);noticeTick();assertThat(json(staff.get(noticeAdmin(intent))).get("state")).isEqualTo("DELIVERY_FAILED");assertThat(json(c.get(bankPath(r))).get("reviewState")).isEqualTo("REVIEWED");assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_review_decision").query(Integer.class).single()).isEqualTo(1);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking").query(Integer.class).single()).isZero();}

    @SuppressWarnings("unchecked") java.util.List<Map<String,Object>> customerItems(HttpResponse<String> response)throws Exception{return (java.util.List<Map<String,Object>>)json(response).get("items");}
    @Test void customerHistoryOwnsImmutablePurchasedTermsAndNeverBroadensStaffDirectory()throws Exception{
      var c=accessCase();String path="/api/bookings/"+c.booking();var original=json(c.customer().get(path));var list=c.customer().get("/api/bookings?page=0&size=1");assertThat(list.statusCode()).isEqualTo(200);assertThat(list.headers().firstValue("Cache-Control").orElse("")).contains("no-store");var item=customerItems(list).getFirst();assertThat(item.get("id")).isEqualTo(c.booking().toString());assertThat(item.get("revision")).isEqualTo(1L);assertThat(item.get("state")).isEqualTo("SIMULATED_CONFIRMED");assertThat(item.get("purchase")).isEqualTo(original.get("purchase"));assertThat(customerItems(c.staff().get("/api/bookings"))).isEmpty();assertThat(customerItems(c.allocator().get("/api/bookings"))).isEmpty();assertThat(c.staff().get(path).statusCode()).isEqualTo(200);assertThat(list.body()).doesNotContain("owner_id","actor_id","quote_hash","token","destinationReference");
      assertThatThrownBy(()->jdbc.sql("UPDATE cinenest_booking.booking_revision SET amount_minor=1").update()).isInstanceOf(DataAccessException.class);assertThat(json(c.customer().get(path)).get("purchase")).isEqualTo(original.get("purchase"));assertThat(customerItems(c.customer().get("/api/bookings")).getFirst().get("purchase")).isEqualTo(original.get("purchase"));
    }
    @Test void customerPendingRequestDiscoveryNeverInventsBookingOrCredit()throws Exception{
      var a=signedIn("customer-a");var r=bank(a);var list=a.get("/api/bank/requests");var item=customerItems(list).getFirst();assertThat(item.get("id")).isEqualTo(r.get("id"));assertThat(item.get("claimSubmitted")).isEqualTo(false);assertThat(item.get("reviewState")).isEqualTo("PENDING");assertThat(item.get("funding").toString()).contains("NOT_CONFIRMED","UNFUNDED");assertThat(customerItems(a.get("/api/bookings"))).isEmpty();assertThat(customerItems(signedIn("staff").get("/api/bank/requests"))).isEmpty();assertThat(list.body()).doesNotContain("declared_reference","object_key","preview_key","actor_id","destinationReference","bank_account");
    }
    @Test void customerListsEnforceBoundsAndMalformedInput()throws Exception{
      var a=signedIn("customer-a");var request=bank(a);
      for(String path:java.util.List.of("/api/bookings","/api/bank/requests",bankPath(request)+"/refunds")){
        for(String query:java.util.List.of("?page=-1","?size=0","?size=26","?page=10001","?page=x","?size=999999999999"))assertThat(a.get(path+query).statusCode()).as(path+query).isEqualTo(400);
        assertThat(a.get(path+"?page=10000&size=25").statusCode()).isEqualTo(200);
      }
    }
    @Test void customerReadSessionAndSuspensionCannotBeBypassedByDirectGet()throws Exception{
      var c=accessCase();var paths=java.util.List.of("/api/bookings","/api/bank/requests",bankPath(c.request())+"/refunds","/api/bookings/"+c.booking());
      var anonymous=new Browser();for(String path:paths)assertThat(anonymous.get(path).statusCode()).isIn(401,403);
      jdbc.sql("UPDATE cinenest_identity.account SET eligibility='SUSPENDED' WHERE account_id=:a").param("a",A).update();for(String path:paths)assertThat(c.customer().get(path).statusCode()).isEqualTo(401);
      jdbc.sql("UPDATE cinenest_identity.account SET eligibility='ELIGIBLE' WHERE account_id=:a").param("a",A).update();assertThat(c.customer().get("/api/accounts/me").statusCode()).isEqualTo(401);assertThat(c.customer().login("customer-a").statusCode()).isEqualTo(204);c.customer().csrfToken=null;c.customer().logout();for(String path:paths)assertThat(c.customer().get(path).statusCode()).isIn(401,403);
    }
    @Test void customerRefundDiscoveryRequiresParentOwnershipEvenWithFinanceGrants()throws Exception{
      var c=refundCase(100);String path=bankPath(c.request())+"/refunds";var page=c.customer().get(path);var item=customerItems(page).getFirst();assertThat(item.get("state")).isEqualTo("REQUESTED");assertThat(item.get("realRepayment")).isEqualTo(false);assertThat(c.reviewer().get(path).statusCode()).isEqualTo(404);assertThat(c.executor().get(path).statusCode()).isEqualTo(404);assertThat(c.customer().get("/api/bank/requests/"+UUID.randomUUID()+"/refunds").statusCode()).isEqualTo(404);assertThat(page.body()).doesNotContain("destination","creditId","executor","fixture","approver","manifest","audit");
      var approved=approveRefund(c);assertThat(customerItems(c.customer().get(path)).getFirst().get("state")).isEqualTo("APPROVED");assertThat(customerItems(c.customer().get(path)).getFirst().get("realRepayment")).isEqualTo(false);
      outgoing(c,refundWrite(c.executor(),approved,"/attempts",Map.of()),"SYNTHETIC-UNKNOWN");assertThat(customerItems(c.customer().get(path)).getFirst().get("state")).isEqualTo("UNKNOWN_RECONCILIATION_REQUIRED");
    }
    @Test void customerRequestPagesHaveStableOrderingAndReadsDoNotChangeFinancialHistory()throws Exception{
      var c=accessCase();var original=c.customer().get("/api/bank/requests?page=0&size=1");var first=customerItems(original);assertThat(customerItems(c.customer().get("/api/bank/requests?page=0&size=1"))).isEqualTo(first);assertThat(customerItems(c.customer().get("/api/bank/requests?page=1&size=1"))).isEmpty();
      long allocations=jdbc.sql("SELECT count(*) FROM cinenest_payments.payment_allocation").query(Long.class).single();long revisions=jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_revision").query(Long.class).single();
      for(int i=0;i<3;i++){c.customer().get("/api/bookings");c.customer().get("/api/bank/requests");c.customer().get(bankPath(c.request())+"/refunds");}
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.payment_allocation").query(Long.class).single()).isEqualTo(allocations);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_revision").query(Long.class).single()).isEqualTo(revisions);
    }
    @Test void customerRefundReadsStayConsistentDuringIndependentApproval()throws Exception{
      var c=refundCase(100);String path=bankPath(c.request())+"/refunds";try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){
       var approval=pool.submit(()->approveRefund(c));var read=pool.submit(()->c.customer().get(path));var rows=customerItems(read.get());assertThat(rows.getFirst().get("state")).isIn("REQUESTED","UNDER_REVIEW","APPROVED");assertThat(rows.getFirst().get("realRepayment")).isEqualTo(false);approval.get();
      }assertThat(customerItems(c.customer().get(path)).getFirst().get("state")).isEqualTo("APPROVED");
    }

    @Test void customerRequestPaginationUsesUniqueStableTieBreakAndIgnoresForgedScope()throws Exception{
      var a=signedIn("customer-a");var r=bank(a);var ids=new java.util.ArrayList<String>();ids.add(r.get("id").toString());
      for(int index=1;index<=2;index++){UUID id=UUID.randomUUID();ids.add(id.toString());jdbc.sql("INSERT INTO cinenest_payments.bank_payment_request SELECT (jsonb_populate_record(NULL::cinenest_payments.bank_payment_request,to_jsonb(r)||jsonb_build_object('request_id',CAST(:id AS text),'quote_id',CAST(:q AS text),'hold_id',CAST(:h AS text)))).* FROM cinenest_payments.bank_payment_request r WHERE request_id=:r").param("id",id.toString()).param("q",UUID.randomUUID().toString()).param("h",UUID.randomUUID().toString()).param("r",UUID.fromString(r.get("id").toString())).update();}
      ids.sort(java.util.Comparator.reverseOrder());var actual=new java.util.ArrayList<String>();for(int page=0;page<3;page++){var response=a.get("/api/bank/requests?page="+page+"&size=1");actual.add(customerItems(response).getFirst().get("id").toString());assertThat(customerItems(a.get("/api/bank/requests?page="+page+"&size=1"))).isEqualTo(customerItems(response));assertThat(json(response).get("hasNext")).isEqualTo(page<2);}
      assertThat(actual).containsExactlyElementsOf(ids);assertThat(customerItems(a.get("/api/bank/requests?ownerId="+B+"&venueId="+VB))).hasSize(3);assertThat(customerItems(signedIn("staff").get("/api/bank/requests?ownerId="+A+"&venueId="+VA))).isEmpty();
    }
    @Test void customerCreditProjectionIsVerifiedMatchedSourceNotReceiptOrSpendableBalance()throws Exception{
      var c=refundCase(100);var r=customerItems(c.customer().get("/api/bank/requests")).getFirst();var funding=(Map<?,?>)r.get("funding");assertThat(funding.get("verifiedMatchedMinor")).isEqualTo("50000");assertThat(funding.get("allocatedMinor")).isEqualTo("0");assertThat(funding.get("realPayment")).isEqualTo(false);assertThat(funding.get("bookingStatus")).isEqualTo("NOT_CONFIRMED");
    }

    String amendments(AccessCase c){return "/api/bookings/"+c.booking()+"/amendments";}
    Map<String,Object> amendmentBody(AccessCase c)throws Exception {return amendmentBody(c,4);}
    Map<String,Object> amendmentBody(AccessCase c,int guests)throws Exception {return amendmentBodyAt(c,guests,4);}
    Map<String,Object> amendmentBodyAt(AccessCase c,int guests,int hours)throws Exception {
      var target=request(c.customer(),java.time.LocalDateTime.parse(local()).plusHours(hours).toString());target.put("guests",guests);var h=held(c.customer(),target);
      var pkg=jdbc.sql("SELECT package_id,version_id FROM cinenest_pricing.quotation q JOIN cinenest_pricing.quotation_revision r USING(quote_id) WHERE q.quote_id=(SELECT quote_id FROM cinenest_booking.booking_revision WHERE booking_id=:b AND revision=1)").param("b",c.booking()).query().singleRow();
      var q=quote(c.customer(),new HashMap<>(Map.of("holdId",h.get("holdId"),"packageId",pkg.get("package_id").toString(),"packageVersionId",pkg.get("version_id").toString(),"expectedHoldRevision",h.get("revision"),"optionalServiceIds",java.util.List.of(),"paymentMethod","BANK","idempotencyKey",UUID.randomUUID().toString())));
      return new HashMap<>(Map.of("targetHoldId",h.get("holdId"),"quoteId",q.get("quoteId"),"quoteRevision",q.get("revision"),"quoteHash",q.get("contentHash"),"expectedBookingRevision",1,"expectedAmendmentRevision",0,"commandKey",UUID.randomUUID().toString(),"reason","SYNTHETIC reschedule test"));
    }
    Map<String,Object> amendmentCommand(Map<String,Object> a){return new HashMap<>(Map.of("expectedBookingRevision",1,"expectedAmendmentRevision",a.get("revision"),"proposalHash",a.get("proposalHash"),"commandKey",UUID.randomUUID().toString(),"reason","SYNTHETIC exact proposal acceptance"));}
    @SuppressWarnings("unchecked") Map<String,Object> calendarMinute(Map<String,Object> d,int minute){return (Map<String,Object>)((java.util.List<?>)d.get("items")).get(minute);}
    @Test void calendarSnapshotSeesAtomicAmendmentReplacementAndConsumedBookingBlocks()throws Exception{
      var c=accessCase();var a=proposedAmendment(c);var date=scheduled(c).atZone(java.time.ZoneId.of("Asia/Colombo")).toLocalDate();
      byte[] bytes=CalendarSnapshotSupport.read(context,jdbc,transactions,A,RID,date,()->{try{json(write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/confirm",JSONObjectUtils.toJSONString(amendmentCommand(a))));}catch(Exception e){throw new RuntimeException(e);}});
      var before=JSONObjectUtils.parse(new String(bytes,java.nio.charset.StandardCharsets.UTF_8));assertThat(calendarMinute(before,600).get("reasons").toString()).contains("UNAVAILABLE");assertThat(calendarMinute(before,840).get("reasons").toString()).contains("TEMPORARILY_HELD");
      var after=json(c.customer().get("/api/rooms/"+RID+"/availability/calendar?date="+date+"&durationMinutes=180&guests=4"));assertThat(calendarMinute(after,600).get("available")).isEqualTo(true);assertThat(calendarMinute(after,840).get("reasons").toString()).contains("UNAVAILABLE");
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.reservation_hold WHERE state='CONSUMED'").query(Integer.class).single()).isEqualTo(2);
    }
    @Test void calendarSnapshotSeesConfirmationKindTransitionCoherently()throws Exception{
      financeGrants();var customer=signedIn("customer-a");var staff=signedIn("staff");var allocator=signedIn("customer-b");var r=bank(customer);var credit=credit(staff,"SYNTHETIC-BANK-50000");r=match(allocator,r,credit);final var request=r;var date=java.time.LocalDateTime.parse(local()).toLocalDate();
      byte[] bytes=CalendarSnapshotSupport.read(context,jdbc,transactions,A,RID,date,()->{try{json(allocateCredit(allocator,request,credit,Long.parseLong(request.get("amountMinor").toString())));}catch(Exception e){throw new RuntimeException(e);}});
      assertThat(calendarMinute(JSONObjectUtils.parse(new String(bytes,java.nio.charset.StandardCharsets.UTF_8)),600).get("reasons").toString()).contains("TEMPORARILY_HELD");var after=json(customer.get("/api/rooms/"+RID+"/availability/calendar?date="+date+"&durationMinutes=180&guests=4"));assertThat(calendarMinute(after,600).get("reasons").toString()).contains("UNAVAILABLE");
    }
    @Test void amendmentCommitsOnlySecondRevisionAndAtomicallyReplacesInventory()throws Exception{
      var c=accessCase();var body=amendmentBody(c);var a=json(write(c.customer(),"POST",amendments(c),JSONObjectUtils.toJSONString(body)));
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.inventory_block WHERE blocking").query(Integer.class).single()).isEqualTo(2);
      var cmd=amendmentCommand(a);var result=json(write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/confirm",JSONObjectUtils.toJSONString(cmd)));
      assertThat(result.get("state")).isEqualTo("CONFIRMED");assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_revision").query(Integer.class).single()).isEqualTo(2);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.inventory_block WHERE blocking AND kind='CONFIRMED'").query(Integer.class).single()).isEqualTo(1);
      var detail=json(c.customer().get("/api/bookings/"+c.booking()));assertThat(((Number)detail.get("revision")).intValue()).isEqualTo(2);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_notifications.notification_event WHERE kind='AMENDMENT_CONFIRMED'").query(Integer.class).single()).isEqualTo(1);
      assertThat(json(write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/confirm",JSONObjectUtils.toJSONString(cmd))).get("state")).isEqualTo("CONFIRMED");
      assertThatThrownBy(()->jdbc.sql("UPDATE cinenest_booking.booking_revision SET amount_minor=1").update()).isInstanceOf(DataAccessException.class);
    }
    @Test void amendmentWithdrawalReleasesOnlyReplacementAndRestoresIssuanceEligibility()throws Exception{
      var c=accessCase();var body=amendmentBody(c);var a=json(write(c.customer(),"POST",amendments(c),JSONObjectUtils.toJSONString(body)));
      var issue=accessBody(Map.of());issue.put("mode","ISSUE");assertThat(write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(issue)).statusCode()).isEqualTo(409);
      var withdrawn=json(write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/withdrawals",JSONObjectUtils.toJSONString(amendmentCommand(a))));assertThat(withdrawn.get("state")).isEqualTo("WITHDRAWN");
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.inventory_block WHERE blocking AND kind='CONFIRMED'").query(Integer.class).single()).isEqualTo(1);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.inventory_block WHERE blocking AND kind='HOLD'").query(Integer.class).single()).isZero();issueAccess(c);
    }
    @Test void amendmentWrongOwnerAndCsrfCannotBypassBoundary()throws Exception{
      var c=accessCase();var body=amendmentBody(c);assertThat(write(c.allocator(),"POST",amendments(c),JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(404);
      assertThat(c.customer().call("POST",amendments(c),Map.of()).statusCode()).isEqualTo(403);
      body.put("venueId",VB.toString());assertThat(write(c.customer(),"POST",amendments(c),JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(400);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_amendment").query(Integer.class).single()).isZero();
    }
    @Test void amendmentPriorCredentialHistoryDisqualifiesEvenAfterRevocation()throws Exception{
      var c=accessCase();var credential=issueAccess(c);json(write(c.staff(),"POST",accessAdmin(credential)+"/revocations",JSONObjectUtils.toJSONString(accessBody(credential))));var body=amendmentBody(c);
      assertThat(write(c.customer(),"POST",amendments(c),JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(409);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_revision").query(Integer.class).single()).isEqualTo(1);
    }

    Map<String,Object> proposedAmendment(AccessCase c)throws Exception{return json(write(c.customer(),"POST",amendments(c),JSONObjectUtils.toJSONString(amendmentBody(c))));}
    @org.junit.jupiter.params.ParameterizedTest
    @org.junit.jupiter.params.provider.ValueSource(strings={"SCHEDULED","ACTIVE","REVOKED","EXPIRED","CONSUMED","SUPERSEDED","UNKNOWN"})
    void amendmentRejectsEveryPriorCredentialHistory(String state)throws Exception{
      var c=accessCase();var credential=issueAccess(c);if(state.equals("UNKNOWN"))simulateAccess(c,credential,"SYNTHETIC-UNKNOWN",false);else jdbc.sql("UPDATE cinenest_access.access_credential SET state=:s").param("s",state).update();
      assertThat(write(c.customer(),"POST",amendments(c),JSONObjectUtils.toJSONString(amendmentBody(c))).statusCode()).isEqualTo(409);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_revision").query(Integer.class).single()).isEqualTo(1);
    }
    @Test void amendmentConcurrentCreationAndConfirmationReplayOnlyOnce()throws Exception{
      var c=accessCase();var body=JSONObjectUtils.toJSONString(amendmentBody(c));Map<String,Object> a;
      try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){var one=pool.submit(()->write(c.customer(),"POST",amendments(c),body));var two=pool.submit(()->write(c.customer(),"POST",amendments(c),body));a=json(one.get());assertThat(json(two.get()).get("id")).isEqualTo(a.get("id"));}
      String path=amendments(c)+"/"+a.get("id")+"/confirm",payload=JSONObjectUtils.toJSONString(amendmentCommand(a));
      try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){var one=pool.submit(()->write(c.customer(),"POST",path,payload));var two=pool.submit(()->write(c.customer(),"POST",path,payload));assertThat(one.get().statusCode()).isEqualTo(200);assertThat(two.get().statusCode()).isEqualTo(200);}
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_revision WHERE revision=2").query(Integer.class).single()).isEqualTo(1);
    }
    @Test void amendmentAndIssuanceRaceCannotBothSucceed()throws Exception{
      var c=accessCase();String body=JSONObjectUtils.toJSONString(amendmentBody(c));var issue=accessBody(Map.of());issue.put("mode","ISSUE");
      try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){var one=pool.submit(()->write(c.customer(),"POST",amendments(c),body));var two=pool.submit(()->write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(issue)));assertThat(java.util.List.of(one.get().statusCode(),two.get().statusCode())).containsExactlyInAnyOrder(200,409);}
    }
    @Test void amendmentChangedPayloadAndStaleHashPreserveOriginal()throws Exception{
      var c=accessCase();var body=amendmentBody(c);var a=json(write(c.customer(),"POST",amendments(c),JSONObjectUtils.toJSONString(body)));body.put("reason","Changed payload");assertThat(write(c.customer(),"POST",amendments(c),JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(409);
      var cmd=amendmentCommand(a);cmd.put("proposalHash","0".repeat(64));assertThat(write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/confirm",JSONObjectUtils.toJSONString(cmd)).statusCode()).isEqualTo(409);cmd=amendmentCommand(a);cmd.put("expectedBookingRevision",2);assertThat(write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/confirm",JSONObjectUtils.toJSONString(cmd)).statusCode()).isEqualTo(409);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.inventory_block WHERE blocking").query(Integer.class).single()).isEqualTo(2);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_revision").query(Integer.class).single()).isEqualTo(1);
    }
    @Test void amendmentFundingDisputeAndSuspensionDenyWithoutFinancialMutation()throws Exception{
      var c=accessCase();var a=proposedAmendment(c);String allocations=jdbc.sql("SELECT to_jsonb(a)::text FROM cinenest_payments.payment_allocation a").query(String.class).single();
      var correction=financial(0);correction.put("sourceKey","SYNTHETIC-REVERSAL-"+c.credit().get("id"));json(write(c.allocator(),"POST",ledgerRoot()+"/credits/"+c.credit().get("id")+"/corrections",JSONObjectUtils.toJSONString(correction)));
      assertThat(write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/confirm",JSONObjectUtils.toJSONString(amendmentCommand(a))).statusCode()).isEqualTo(409);
      assertThat(jdbc.sql("SELECT to_jsonb(a)::text FROM cinenest_payments.payment_allocation a").query(String.class).single()).isEqualTo(allocations);
      jdbc.sql("UPDATE cinenest_identity.account SET eligibility='SUSPENDED' WHERE account_id=:a").param("a",A).update();assertThat(c.customer().get(amendments(c)+"/"+a.get("id")).statusCode()).isEqualTo(401);
    }
    @Test void amendmentFailedAuditRollsBackQuoteInventoryAndPurchaseThenRetries()throws Exception{
      var c=accessCase();var a=proposedAmendment(c);String path=amendments(c)+"/"+a.get("id")+"/confirm",body=JSONObjectUtils.toJSONString(amendmentCommand(a));
      jdbc.sql("ALTER TABLE cinenest_booking.booking_amendment_audit RENAME TO amendment_audit_fault").update();try{assertThat(write(c.customer(),"POST",path,body).statusCode()).isEqualTo(503);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_revision").query(Integer.class).single()).isEqualTo(1);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.inventory_block WHERE blocking").query(Integer.class).single()).isEqualTo(2);assertThat(jdbc.sql("SELECT state FROM cinenest_booking.booking_amendment").query(String.class).single()).isEqualTo("PROPOSED");}finally{jdbc.sql("ALTER TABLE cinenest_booking.amendment_audit_fault RENAME TO booking_amendment_audit").update();}assertThat(json(write(c.customer(),"POST",path,body)).get("state")).isEqualTo("CONFIRMED");
    }
    @Test void amendmentRetainsOriginalOnExpiredReplacementAndRoomInvalidation()throws Exception{
      var c=accessCase();var body=amendmentBody(c);var a=json(write(c.customer(),"POST",amendments(c),JSONObjectUtils.toJSONString(body)));expire(Map.of("holdId",body.get("targetHoldId")));
      assertThat(write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/confirm",JSONObjectUtils.toJSONString(amendmentCommand(a))).statusCode()).isEqualTo(409);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.inventory_block WHERE blocking AND kind='CONFIRMED'").query(Integer.class).single()).isEqualTo(1);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_revision").query(Integer.class).single()).isEqualTo(1);
    }

    @Test void amendmentExpiryMaintenanceCommitsReleaseAndOriginalSurvives()throws Exception{
      var c=accessCase();var body=amendmentBody(c);jdbc.sql("UPDATE cinenest_booking.reservation_hold SET expires_at=clock_timestamp()+INTERVAL '2 seconds' WHERE hold_id=:h").param("h",UUID.fromString(body.get("targetHoldId").toString())).update();var a=json(write(c.customer(),"POST",amendments(c),JSONObjectUtils.toJSONString(body)));Thread.sleep(2200);
      var expired=json(c.customer().get(amendments(c)+"/"+a.get("id")));assertThat(expired.get("state")).isEqualTo("EXPIRED");assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.inventory_block WHERE blocking").query(Integer.class).single()).isEqualTo(1);
      assertThat(write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/confirm",JSONObjectUtils.toJSONString(amendmentCommand(a))).statusCode()).isEqualTo(409);issueAccess(c);
    }
    @Test void amendmentCommittedRevisionIsUsedForSubsequentAccessAndCustomerList()throws Exception{
      var c=accessCase();var proposedBody=amendmentBody(c);var a=json(write(c.customer(),"POST",amendments(c),JSONObjectUtils.toJSONString(proposedBody)));json(write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/confirm",JSONObjectUtils.toJSONString(amendmentCommand(a))));var body=accessBody(Map.of());body.put("bookingRevision",2);body.put("mode","ISSUE");var credential=json(write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(body)));assertThat(((Number)credential.get("bookingRevision")).intValue()).isEqualTo(2);assertThat(credential.get("sessionStart")).isEqualTo(((Map<?,?>)a.get("proposed")).get("sessionStart"));
      var page=json(c.customer().get("/api/bookings"));assertThat((java.util.List<?>)page.get("items")).hasSize(1);assertThat(((Number)((Map<?,?>)((java.util.List<?>)page.get("items")).getFirst()).get("revision")).intValue()).isEqualTo(2);
      proposedBody.put("commandKey",UUID.randomUUID().toString());proposedBody.put("expectedBookingRevision",2);assertThat(write(c.customer(),"POST",amendments(c),JSONObjectUtils.toJSONString(proposedBody)).statusCode()).isEqualTo(409);
    }
    @Test void amendmentNoticeFailureAndDedupeCannotUndoConfirmedPurchase()throws Exception{
      notificationGrants();var c=accessCase();var a=proposedAmendment(c);json(write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/confirm",JSONObjectUtils.toJSONString(amendmentCommand(a))));noticeResolve();noticeResolve();UUID intent=jdbc.sql("SELECT i.intent_id FROM cinenest_notifications.notification_intent i JOIN cinenest_notifications.notification_event e USING(event_id) WHERE e.kind='AMENDMENT_CONFIRMED'").query(UUID.class).single();var detail=json(c.staff().get(noticeAdmin(intent)));var body=noticeBody(detail);body.put("fixture","FAILED");json(write(c.staff(),"POST",noticeAdmin(intent)+"/simulations",JSONObjectUtils.toJSONString(body)));noticeTick();assertThat(json(c.staff().get(noticeAdmin(intent))).get("state")).isEqualTo("DELIVERY_FAILED");assertThat(jdbc.sql("SELECT destination FROM cinenest_notifications.notification_intent WHERE intent_id=:i").param("i",intent).query(String.class).single()).isEqualTo("/bookings");assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_revision").query(Integer.class).single()).isEqualTo(2);assertThat(c.allocator().get("/api/notifications/"+intent).statusCode()).isEqualTo(404);
    }
    @Test void amendmentV14UpgradePreservesPurchasedHistoryAndRepeats()throws Exception{
      String url=System.getenv("CINENEST_DB_URL"),user=System.getenv("CINENEST_DB_USER"),password=System.getenv("CINENEST_DB_PASSWORD"),db="amend_upgrade_"+UUID.randomUUID().toString().replace("-","");String target=url.substring(0,url.lastIndexOf('/')+1)+db;
      try(var c=DriverManager.getConnection(url,user,password);var st=c.createStatement()){st.execute("CREATE DATABASE "+db);}try{Flyway.configure().dataSource(target,user,password).target("14").load().migrate();
       try(var c=DriverManager.getConnection(target,user,password);var st=c.createStatement()){
        st.execute("INSERT INTO cinenest_booking.hold_policy VALUES('00000000-0000-4000-8000-000000000001',600,100,60,'SYNTHETIC upgrade',statement_timestamp())");
        st.execute("INSERT INTO cinenest_booking.inventory_block VALUES('00000000-0000-4000-8000-000000000001','00000000-0000-4000-8000-000000000001','00000000-0000-4000-8000-000000000001',statement_timestamp()+INTERVAL '1 day',statement_timestamp()+INTERVAL '1 day 3 hours',0,statement_timestamp()+INTERVAL '1 day 3 hours',true,'CONFIRMED',0)");
        st.execute("INSERT INTO cinenest_booking.reservation_hold VALUES('00000000-0000-4000-8000-000000000001','00000000-0000-4000-8000-000000000001','00000000-0000-4000-8000-000000000001','00000000-0000-4000-8000-000000000001',4,'SYNTHETIC','Asia/Colombo','SYNTHETIC',statement_timestamp(),statement_timestamp()+INTERVAL '10 minutes','CONSUMED',1)");
        st.execute("INSERT INTO cinenest_booking.booking VALUES('00000000-0000-4000-8000-000000000001','00000000-0000-4000-8000-000000000001','00000000-0000-4000-8000-000000000001','00000000-0000-4000-8000-000000000001','00000000-0000-4000-8000-000000000001','SIMULATED_CONFIRMED',true,statement_timestamp())");
        st.execute("INSERT INTO cinenest_booking.booking_revision VALUES('00000000-0000-4000-8000-000000000001',1,'00000000-0000-4000-8000-000000000001',1,repeat('a',64),12352,'LKR','{\"synthetic\":true,\"commercialIssuance\":false}'::jsonb)");
       }
       var f=Flyway.configure().dataSource(target,user,password).target("15").load();assertThat(f.migrate().migrationsExecuted).isEqualTo(1);assertThat(f.migrate().migrationsExecuted).isZero();f.validate();try(var c=DriverManager.getConnection(target,user,password);var st=c.createStatement();var rs=st.executeQuery("SELECT revision,amount_minor,snapshot->>'synthetic' FROM cinenest_booking.booking_revision")){assertThat(rs.next()).isTrue();assertThat(rs.getLong(1)).isEqualTo(1);assertThat(rs.getLong(2)).isEqualTo(12352);assertThat(rs.getString(3)).isEqualTo("true");}
      }finally{try(var c=DriverManager.getConnection(url,user,password);var st=c.createStatement()){st.execute("DROP DATABASE "+db);}}
    }

    @Test void amendmentChangedGuestPriceAndLinesDenyNonzeroDifference()throws Exception{
      var c=accessCase();var body=amendmentBody(c,5);assertThat(write(c.customer(),"POST",amendments(c),JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(409);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_revision").query(Integer.class).single()).isEqualTo(1);assertThatThrownBy(()->jdbc.sql("UPDATE cinenest_pricing.quotation_revision SET total_minor=1").update()).isInstanceOf(DataAccessException.class);
    }
    @Test void amendmentCurrentRoomMinimumFailsClosed()throws Exception{
      var c=accessCase();var a=proposedAmendment(c);jdbc.sql("INSERT INTO cinenest_rooms.minimum_session_policy VALUES(:id,:v,2,240,clock_timestamp(),'SYNTHETIC new minimum',:actor,clock_timestamp())").param("id",UUID.randomUUID()).param("v",VA).param("actor",STAFF).update();assertThat(write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/confirm",JSONObjectUtils.toJSONString(amendmentCommand(a))).statusCode()).isEqualTo(409);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.inventory_block WHERE blocking AND kind='CONFIRMED'").query(Integer.class).single()).isEqualTo(1);
    }
    @Test void amendmentPendingAndConfirmedHistorySurviveFreshProcess()throws Exception{
      var c=accessCase();var a=proposedAmendment(c);Process child=restartedWorker("amend-pending-restart");try{awaitRefundRestart(child,"amend-pending-restart");assertThat(json(c.customer().get(amendments(c)+"/"+a.get("id"))).get("state")).isEqualTo("PROPOSED");assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.inventory_block WHERE blocking").query(Integer.class).single()).isEqualTo(2);}finally{stopWorker(child);}json(write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/confirm",JSONObjectUtils.toJSONString(amendmentCommand(a))));child=restartedWorker("amend-confirmed-restart");try{awaitRefundRestart(child,"amend-confirmed-restart");assertThat(json(c.customer().get(amendments(c)+"/"+a.get("id"))).get("state")).isEqualTo("CONFIRMED");assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_revision").query(Integer.class).single()).isEqualTo(2);}finally{stopWorker(child);}
    }
    @Test void amendmentDeferredConstraintRejectsPartialCommitAndPreservesAuditHistory()throws Exception{
      var c=accessCase();var a=proposedAmendment(c);assertThatThrownBy(()->jdbc.sql("UPDATE cinenest_booking.booking_amendment SET state='CONFIRMED',revision=revision+1,accepted_at=clock_timestamp(),accepted_hash=proposal_hash,committed_revision=2").update()).isInstanceOf(DataAccessException.class);assertThat(jdbc.sql("SELECT state FROM cinenest_booking.booking_amendment").query(String.class).single()).isEqualTo("PROPOSED");assertThatThrownBy(()->jdbc.sql("DELETE FROM cinenest_booking.booking_amendment_audit").update()).isInstanceOf(DataAccessException.class);assertThatThrownBy(()->jdbc.sql("UPDATE cinenest_booking.booking_amendment SET proposal_hash=repeat('b',64),revision=revision+1").update()).isInstanceOf(DataAccessException.class);
    }

    @Test void amendmentWithdrawnPurchasedPublicationDeniesWithoutChangingOriginal()throws Exception{
      var c=accessCase();var a=proposedAmendment(c);grantTo(B,VA,"package.deactivate");var pub=jdbc.sql("SELECT * FROM cinenest_pricing.package_publication").query().singleRow();json(write(c.allocator(),"POST",path((UUID)pub.get("package_id"))+"/publications/"+pub.get("publication_id")+"/deactivate",JSONObjectUtils.toJSONString(Map.of("expectedRevision",pub.get("revision"),"reason","SYNTHETIC withdrawal fixture","idempotencyKey",UUID.randomUUID().toString()))));assertThat(write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/confirm",JSONObjectUtils.toJSONString(amendmentCommand(a))).statusCode()).isEqualTo(409);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_revision").query(Integer.class).single()).isEqualTo(1);
    }
    @Test void amendmentPreservesExistingUnallocatedRefundReservationAndAllocations()throws Exception{
      var c=accessCase();var request=json(c.customer().get(bankPath(c.request())));var refund=financial(((Number)request.get("revision")).longValue());refund.put("creditId",c.credit().get("id"));refund.put("amountMinor","100");refund.put("currency","LKR");json(write(c.customer(),"POST",bankPath(c.request())+"/refunds",JSONObjectUtils.toJSONString(refund)));String original=jdbc.sql("SELECT to_jsonb(r)::text FROM cinenest_payments.refund_obligation r").query(String.class).single();String allocation=jdbc.sql("SELECT to_jsonb(a)::text FROM cinenest_payments.payment_allocation a").query(String.class).single();var a=proposedAmendment(c);json(write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/confirm",JSONObjectUtils.toJSONString(amendmentCommand(a))));assertThat(jdbc.sql("SELECT to_jsonb(r)::text FROM cinenest_payments.refund_obligation r").query(String.class).single()).isEqualTo(original);assertThat(jdbc.sql("SELECT to_jsonb(a)::text FROM cinenest_payments.payment_allocation a").query(String.class).single()).isEqualTo(allocation);
    }
    @Test void amendmentFundingPortRejectsReceiptWithoutAllocation()throws Exception{
      var customer=signedIn("customer-a");var r=bankReady(customer);var request=jdbc.sql("SELECT * FROM cinenest_payments.bank_payment_request WHERE request_id=:r").param("r",UUID.fromString(r.get("id").toString())).query().singleRow();var guard=context.getBean(com.cinenest.booking.AmendmentGuards.Funding.class);var b=new com.cinenest.booking.BookingAccess.Context(UUID.randomUUID(),(UUID)request.get("request_id"),A,VA,RID,(UUID)request.get("quote_id"),1,((Number)request.get("amount_minor")).longValue(),"LKR",java.time.Instant.now().plusSeconds(3600),java.time.Instant.now().plusSeconds(7200),"Asia/Colombo");Boolean funded=new org.springframework.transaction.support.TransactionTemplate(transactions).execute(t->guard.eligible(b));assertThat(funded).isFalse();
    }

    static final UUID LIGHT=id("synthetic-light");
    String iotRoot(){return "/api/admin/venues/"+VA+"/iot/devices/"+LIGHT;}
    void iotGrants(){for(String p:java.util.List.of("read","command","simulate","reconcile"))grantTo(STAFF,VA,"iot.synthetic."+p);}
    java.time.Instant iotTime(AccessCase c){return new org.springframework.transaction.support.TransactionTemplate(transactions).execute(t->context.getBean(com.cinenest.booking.BookingAccess.class).lock(c.booking()).orElseThrow().start().plusSeconds(1));}
    Object iotClock(AccessCase c)throws Exception{return com.cinenest.iot.internal.IotFaults.clock(context.getBean("iotService"),iotTime(c));}
    void iotRestore(Object r)throws Exception{com.cinenest.iot.internal.IotFaults.restore(context.getBean("iotService"),r);}
    AccessCase iotCase()throws Exception{var c=accessCase();simulateAccess(c,issueAccess(c),"SYNTHETIC-INSTALLED",false);iotGrants();new org.springframework.transaction.support.TransactionTemplate(transactions).executeWithoutResult(t->com.cinenest.iot.internal.IotFaults.register(context,LIGHT,VA,RID));return c;}
    Map<String,Object> iotBody(AccessCase c,long expected){return new HashMap<>(Map.of("bookingId",c.booking().toString(),"bookingRevision",1,"expectedRevision",expected,"commandKey",UUID.randomUUID().toString()));}
    Map<String,Object> iotWrite(Browser actor,String suffix,Map<String,Object>b)throws Exception{return json(write(actor,"POST",iotRoot()+suffix,JSONObjectUtils.toJSONString(b)));}
    Map<String,Object> iotCreate(AccessCase c)throws Exception{var b=iotBody(c,1);b.put("desired","ON");return iotWrite(c.staff(),"/commands",b);}
    @SuppressWarnings("unchecked") Map<String,Object> iotCommand(Map<String,Object>d){return ((java.util.List<Map<String,Object>>)d.get("commands")).getFirst();}
    Map<String,Object> iotOutcome(AccessCase c,Map<String,Object>d,String outcome){var cmd=iotCommand(d);var b=iotBody(c,((Number)cmd.get("revision")).longValue());b.put("correlationId",cmd.get("correlation_id"));b.put("outcome",outcome);return b;}
    @Test void iotAckNeverSetsObservationOrPhysicalReadiness()throws Exception{var c=iotCase();Object original=iotClock(c);try{var d=iotCreate(c);var cmd=iotCommand(d);d=iotWrite(c.staff(),"/commands/"+cmd.get("id")+"/simulations",iotOutcome(c,d,"ACKNOWLEDGED"));assertThat(d.get("observed")).isEqualTo("UNKNOWN");assertThat(d.get("physicalOccupancy")).isEqualTo("UNKNOWN");assertThat(d.get("physicalReadiness")).isEqualTo("UNVERIFIED");assertThat(d.get("equipmentControlled")).isEqualTo(false);assertThat(iotCommand(d).get("state")).isEqualTo("ACKNOWLEDGED");assertThat(jdbc.sql("SELECT count(*) FROM cinenest_iot.assignment").query(Integer.class).single()).isEqualTo(1);}finally{iotRestore(original);}}
    @Test void iotIndependentObservationAndOnOffRequestsRemainSeparate()throws Exception{var c=iotCase();Object original=iotClock(c);try{var d=iotCreate(c);var b=iotOutcome(c,d,"ACKNOWLEDGED");b.putAll(Map.of("observed","OFF","observationSequence",1,"observedAt",iotTime(c).toString()));d=iotWrite(c.staff(),"/commands/"+iotCommand(d).get("id")+"/simulations",b);assertThat(d.get("desired")).isEqualTo("ON");assertThat(d.get("observed")).isEqualTo("OFF");var next=iotBody(c,((Number)d.get("revision")).longValue());next.put("desired","OFF");d=iotWrite(c.staff(),"/commands",next);assertThat(d.get("desired")).isEqualTo("OFF");assertThat(d.get("observed")).isEqualTo("OFF");com.cinenest.iot.internal.IotFaults.clock(context.getBean("iotService"),iotTime(c).plusSeconds(70));d=json(c.staff().get(iotRoot()));assertThat(d.get("observed")).isEqualTo("UNKNOWN");assertThat(d.get("observationFresh")).isEqualTo(false);}finally{iotRestore(original);}}
    @Test void iotUnknownRequiresExplicitReconciliationWithoutBlindRetry()throws Exception{var c=iotCase();Object original=iotClock(c);try{var d=iotCreate(c);var id=iotCommand(d).get("id");d=iotWrite(c.staff(),"/commands/"+id+"/simulations",iotOutcome(c,d,"UNKNOWN"));var retry=iotOutcome(c,d,"ACKNOWLEDGED");assertThat(write(c.staff(),"POST",iotRoot()+"/commands/"+id+"/simulations",JSONObjectUtils.toJSONString(retry)).statusCode()).isEqualTo(409);com.cinenest.iot.internal.IotFaults.clock(context.getBean("iotService"),iotTime(c).plusSeconds(70));d=iotWrite(c.staff(),"/commands/"+id+"/reconciliations",retry);assertThat(iotCommand(d).get("state")).isEqualTo("ACKNOWLEDGED");assertThat(d.get("observed")).isEqualTo("UNKNOWN");assertThat(jdbc.sql("SELECT count(*) FROM cinenest_iot.attempt").query(Integer.class).single()).isEqualTo(2);}finally{iotRestore(original);}}
    @Test void iotIdempotencyReplaysButChangedPayloadConflicts()throws Exception{var c=iotCase();Object original=iotClock(c);try{var b=iotBody(c,1);b.put("desired","ON");iotWrite(c.staff(),"/commands",b);iotWrite(c.staff(),"/commands",b);b.put("desired","OFF");assertThat(write(c.staff(),"POST",iotRoot()+"/commands",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_iot.command").query(Integer.class).single()).isEqualTo(1);}finally{iotRestore(original);}}
    @Test void iotConcurrentSameRevisionCommandsHaveOneWinner()throws Exception{var c=iotCase();Object original=iotClock(c);try{var a=iotBody(c,1);a.put("desired","ON");var b=iotBody(c,1);b.put("desired","OFF");try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){var l=pool.submit(()->write(c.staff(),"POST",iotRoot()+"/commands",JSONObjectUtils.toJSONString(a)).statusCode());var r=pool.submit(()->write(c.staff(),"POST",iotRoot()+"/commands",JSONObjectUtils.toJSONString(b)).statusCode());assertThat(java.util.List.of(l.get(),r.get())).containsExactlyInAnyOrder(200,409);}assertThat(jdbc.sql("SELECT count(*) FROM cinenest_iot.command").query(Integer.class).single()).isEqualTo(1);}finally{iotRestore(original);}}
    @Test void iotUnauthorizedWrongVenueRevokedAndStitchedGrantsDenied()throws Exception{var c=iotCase();assertThat(c.customer().get(iotRoot()).statusCode()).isEqualTo(403);assertThat(c.staff().get(iotRoot().replace(VA.toString(),VB.toString())).statusCode()).isEqualTo(403);Object original=iotClock(c);try{var b=iotBody(c,1);b.put("desired","ON");jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE permission='iot.synthetic.command'").update();grantTo(STAFF,VB,"iot.synthetic.command");assertThat(write(c.staff(),"POST",iotRoot()+"/commands",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(403);grantTo(STAFF,VA,"iot.synthetic.command");jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE permission='iot.synthetic.read'").update();assertThat(write(c.staff(),"POST",iotRoot()+"/commands",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(403);}finally{iotRestore(original);}}
    @Test void iotCsrfDirectApiAndInvalidCapabilityCannotBypassBoundary()throws Exception{var c=iotCase();assertThat(c.staff().call("POST",base()+iotRoot()+"/commands",Map.of()).statusCode()).isEqualTo(403);Object original=iotClock(c);try{for(String action:java.util.List.of("UNLOCK","DIM","RESTART","on")){var b=iotBody(c,1);b.put("desired",action);assertThat(write(c.staff(),"POST",iotRoot()+"/commands",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(400);}var b=iotBody(c,1);b.put("desired","ON");b.put("roomId",RID.toString());assertThat(write(c.staff(),"POST",iotRoot()+"/commands",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(400);}finally{iotRestore(original);}}
    @Test void iotOfflineAndDisabledAreNotSuccessfulDispatch()throws Exception{var c=iotCase();Object original=iotClock(c);try{var d=iotCreate(c);jdbc.sql("UPDATE cinenest_iot.device SET online=false,revision=revision+1").update();var b=iotOutcome(c,d,"ACKNOWLEDGED");assertThat(write(c.staff(),"POST",iotRoot()+"/commands/"+iotCommand(d).get("id")+"/simulations",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);assertThat(jdbc.sql("SELECT state FROM cinenest_iot.command").query(String.class).single()).isEqualTo("PENDING");jdbc.sql("UPDATE cinenest_iot.device SET enabled=false,revision=revision+1").update();assertThat(write(c.staff(),"POST",iotRoot()+"/commands/"+iotCommand(d).get("id")+"/simulations",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);}finally{iotRestore(original);}}
    @Test void iotExpiredCommandNeverExecutesAndStaleObservationIsUnknown()throws Exception{var c=iotCase();Object original=iotClock(c);try{var d=iotCreate(c);var b=iotOutcome(c,d,"ACKNOWLEDGED");com.cinenest.iot.internal.IotFaults.clock(context.getBean("iotService"),iotTime(c).plusSeconds(70));assertThat(write(c.staff(),"POST",iotRoot()+"/commands/"+iotCommand(d).get("id")+"/simulations",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_iot.attempt").query(Integer.class).single()).isZero();}finally{iotRestore(original);}}
    @Test void iotOutOfOrderObservationIsRejectedWithoutChangingLatest()throws Exception{var c=iotCase();Object original=iotClock(c);try{var d=iotCreate(c);var b=iotOutcome(c,d,"ACKNOWLEDGED");b.putAll(Map.of("observed","ON","observationSequence",4,"observedAt",iotTime(c).toString()));d=iotWrite(c.staff(),"/commands/"+iotCommand(d).get("id")+"/simulations",b);var next=iotBody(c,((Number)d.get("revision")).longValue());next.put("desired","OFF");d=iotWrite(c.staff(),"/commands",next);b=iotOutcome(c,d,"ACKNOWLEDGED");b.putAll(Map.of("observed","OFF","observationSequence",3,"observedAt",iotTime(c).toString()));assertThat(write(c.staff(),"POST",iotRoot()+"/commands/"+iotCommand(d).get("id")+"/simulations",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);assertThat(jdbc.sql("SELECT observed FROM cinenest_iot.device").query(String.class).single()).isEqualTo("ON");}finally{iotRestore(original);}}
    @Test void iotCurrentBookingAndCredentialEligibilityAreRequired()throws Exception{var c=accessCase();iotGrants();new org.springframework.transaction.support.TransactionTemplate(transactions).executeWithoutResult(t->com.cinenest.iot.internal.IotFaults.register(context,LIGHT,VA,RID));Object original=iotClock(c);try{var b=iotBody(c,1);b.put("desired","ON");assertThat(write(c.staff(),"POST",iotRoot()+"/commands",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);simulateAccess(c,issueAccess(c),"SYNTHETIC-INSTALLED",false);b.put("bookingRevision",2);assertThat(write(c.staff(),"POST",iotRoot()+"/commands",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);b.put("bookingRevision",1);jdbc.sql("UPDATE cinenest_identity.account SET eligibility='SUSPENDED' WHERE account_id=:a").param("a",A).update();assertThat(write(c.staff(),"POST",iotRoot()+"/commands",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);}finally{iotRestore(original);}}
    @Test void iotAuditFailureRollsBackCommandAndDesiredState()throws Exception{var c=iotCase();Object original=iotClock(c);jdbc.sql("CREATE FUNCTION cinenest_iot.test_fail() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'Synthetic audit failure'; END $$").update();jdbc.sql("CREATE TRIGGER test_fail BEFORE INSERT ON cinenest_iot.audit FOR EACH ROW WHEN(NEW.action='COMMAND') EXECUTE FUNCTION cinenest_iot.test_fail()").update();try{var b=iotBody(c,1);b.put("desired","ON");assertThat(write(c.staff(),"POST",iotRoot()+"/commands",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(503);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_iot.command").query(Integer.class).single()).isZero();assertThat(jdbc.sql("SELECT desired FROM cinenest_iot.device").query().singleRow().get("desired")).isNull();}finally{jdbc.sql("DROP TRIGGER test_fail ON cinenest_iot.audit").update();jdbc.sql("DROP FUNCTION cinenest_iot.test_fail()").update();iotRestore(original);}}
    @Test void iotMissingConfigFailsClosedAndRateLimitPersists()throws Exception{var c=iotCase();var env=(org.springframework.core.env.ConfigurableEnvironment)environment;env.getPropertySources().addFirst(new org.springframework.core.env.MapPropertySource("iot-missing",Map.of("cinenest.iot.ttl-seconds","0")));try{assertThat(c.staff().get(iotRoot()).statusCode()).isEqualTo(503);}finally{env.getPropertySources().remove("iot-missing");}env.getPropertySources().addFirst(new org.springframework.core.env.MapPropertySource("iot-rate",Map.of("cinenest.iot.rate-count","2")));try{assertThat(c.staff().get(iotRoot()).statusCode()).isEqualTo(200);assertThat(c.staff().get(iotRoot()).statusCode()).isEqualTo(429);}finally{env.getPropertySources().remove("iot-rate");}}
    @Test void iotHistoryIsAppendOnlyAndRevisionGuarded()throws Exception{var c=iotCase();Object original=iotClock(c);try{iotCreate(c);for(String table:java.util.List.of("command","assignment","receipt","audit"))assertThatThrownBy(()->jdbc.sql("DELETE FROM cinenest_iot."+table).update()).isInstanceOf(DataAccessException.class);assertThatThrownBy(()->jdbc.sql("UPDATE cinenest_iot.device SET room_id=:r,revision=revision+1").param("r",UUID.randomUUID()).update()).isInstanceOf(DataAccessException.class);}finally{iotRestore(original);}}
    @Test void iotV15UpgradePreservesExistingDataAndRepeatMigration()throws Exception{String url=System.getenv("CINENEST_DB_URL"),user=System.getenv("CINENEST_DB_USER"),password=System.getenv("CINENEST_DB_PASSWORD"),db="iot_upgrade_"+UUID.randomUUID().toString().replace("-","");String target=url.substring(0,url.lastIndexOf('/')+1)+db;try(var c=DriverManager.getConnection(url,user,password);var st=c.createStatement()){st.execute("CREATE DATABASE "+db);}try{Flyway.configure().dataSource(target,user,password).target("15").load().migrate();try(var c=DriverManager.getConnection(target,user,password);var st=c.createStatement()){st.execute("INSERT INTO cinenest_rooms.venue(venue_id,code,display_name,timezone) VALUES('00000000-0000-4000-8000-000000000001','KEEP','Retained V15','Asia/Colombo')");}var f=Flyway.configure().dataSource(target,user,password).target("16").load();assertThat(f.migrate().migrationsExecuted).isEqualTo(1);assertThat(f.migrate().migrationsExecuted).isZero();f.validate();try(var c=DriverManager.getConnection(target,user,password);var st=c.createStatement();var rs=st.executeQuery("SELECT display_name FROM cinenest_rooms.venue WHERE code='KEEP'")){assertThat(rs.next()).isTrue();assertThat(rs.getString(1)).isEqualTo("Retained V15");}}finally{try(var c=DriverManager.getConnection(url,user,password);var st=c.createStatement()){st.execute("DROP DATABASE "+db);}}}

 @Test void iotRestartRetainsUnknownAndNeverRetriesIt()throws Exception{var c=iotCase();Object original=iotClock(c);try{var d=iotCreate(c);d=iotWrite(c.staff(),"/commands/"+iotCommand(d).get("id")+"/simulations",iotOutcome(c,d,"UNKNOWN"));Process child=restartedWorker("iot-unknown-restart");try{awaitRefundRestart(child,"iot-unknown-restart");Thread.sleep(300);assertThat(jdbc.sql("SELECT state FROM cinenest_iot.command").query(String.class).single()).isEqualTo("UNKNOWN");assertThat(jdbc.sql("SELECT count(*) FROM cinenest_iot.attempt").query(Integer.class).single()).isEqualTo(1);}finally{stopWorker(child);}}finally{iotRestore(original);}}
 @Test void iotRevocationBetweenAcceptanceAndDispatchStopsWork()throws Exception{var c=iotCase();Object original=iotClock(c);try{var d=iotCreate(c);jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE permission='iot.synthetic.command'").update();assertThat(write(c.staff(),"POST",iotRoot()+"/commands/"+iotCommand(d).get("id")+"/simulations",JSONObjectUtils.toJSONString(iotOutcome(c,d,"ACKNOWLEDGED"))).statusCode()).isEqualTo(403);assertThat(jdbc.sql("SELECT state FROM cinenest_iot.command").query(String.class).single()).isEqualTo("PENDING");}finally{iotRestore(original);}}
 @Test void iotAndAmendmentRaceCannotRetargetPurchasedWindow()throws Exception{var c=iotCase();Object original=iotClock(c);try{var amend=amendmentBody(c);var light=iotBody(c,1);light.put("desired","ON");try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){var a=pool.submit(()->write(c.customer(),"POST",amendments(c),JSONObjectUtils.toJSONString(amend)).statusCode());var b=pool.submit(()->write(c.staff(),"POST",iotRoot()+"/commands",JSONObjectUtils.toJSONString(light)).statusCode());assertThat(a.get()).isEqualTo(409);assertThat(b.get()).isEqualTo(200);}assertThat(jdbc.sql("SELECT booking_revision FROM cinenest_iot.command").query(Long.class).single()).isEqualTo(1);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_revision").query(Integer.class).single()).isEqualTo(1);}finally{iotRestore(original);}}

 @Test void iotWorkerExpiresPendingIntentWithoutDispatchOrReadiness()throws Exception{var c=iotCase();jdbc.sql("INSERT INTO cinenest_iot.command(command_id,device_id,actor_id,venue_id,room_id,booking_id,booking_revision,starts_at,ends_at,timezone,desired,state,correlation_id,expires_at) VALUES(:c,:d,:a,:v,:r,:b,1,clock_timestamp()-INTERVAL '1 minute',clock_timestamp()+INTERVAL '2 minutes','Asia/Colombo','OFF','PENDING',:corr,clock_timestamp()+INTERVAL '1 second')").param("c",UUID.randomUUID()).param("d",LIGHT).param("a",STAFF).param("v",VA).param("r",RID).param("b",c.booking()).param("corr",UUID.randomUUID()).update();Thread.sleep(1100);org.springframework.test.util.ReflectionTestUtils.invokeMethod(context.getBean("iotService"),"expire");assertThat(jdbc.sql("SELECT state FROM cinenest_iot.command").query(String.class).single()).isEqualTo("EXPIRED");assertThat(jdbc.sql("SELECT count(*) FROM cinenest_iot.attempt").query(Integer.class).single()).isZero();var d=json(c.staff().get(iotRoot()));assertThat(d.get("observed")).isEqualTo("UNKNOWN");assertThat(d.get("physicalReadiness")).isEqualTo("UNVERIFIED");}

 @Test void iotAmendedRevisionTwoIsAuthoritativeAndRevisionOneIsRejected()throws Exception{var c=accessCase();var a=proposedAmendment(c);json(write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/confirm",JSONObjectUtils.toJSONString(amendmentCommand(a))));var issue=accessBody(Map.of());issue.put("bookingRevision",2);issue.put("mode","ISSUE");var credential=json(write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(issue)));var sim=accessBody(credential);sim.put("bookingRevision",2);sim.put("operationId",credential.get("operationId"));sim.put("credentialVersion",credential.get("version"));sim.put("fixture","SYNTHETIC-INSTALLED");sim.put("reconcile",false);json(write(c.staff(),"POST",accessAdmin(credential)+"/simulations",JSONObjectUtils.toJSONString(sim)));iotGrants();new org.springframework.transaction.support.TransactionTemplate(transactions).executeWithoutResult(t->com.cinenest.iot.internal.IotFaults.register(context,LIGHT,VA,RID));Object original=iotClock(c);try{var b=iotBody(c,1);b.put("desired","ON");assertThat(write(c.staff(),"POST",iotRoot()+"/commands",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);b.put("bookingRevision",2);var d=iotWrite(c.staff(),"/commands",b);assertThat(((Number)iotCommand(d).get("booking_revision")).intValue()).isEqualTo(2);}finally{iotRestore(original);}}

 String ops(){return "/api/admin/venues/"+VA+"/operations/cases";}
 void opsGrants(){for(String a:java.util.List.of("read","record","assign","review"))grant("operations.synthetic."+a,"VENUE",VA);}
 Browser opsIndependentReviewer() throws Exception {
  grantTo(B,VA,"operations.synthetic.read");
  grantTo(B,VA,"operations.synthetic.review");
  return signedIn("customer-b"); // Synthetic second actor with explicit reviewer grants.
 }
 Map<String,Object> opsBody(Map<String,Object> c){var m=new HashMap<String,Object>();m.put("commandKey",UUID.randomUUID().toString());m.put("expectedVersion",c.getOrDefault("revision",0));return m;}
 Map<String,Object> opsCommand(Browser b,Map<String,Object> c,String action,Map<String,Object> extra)throws Exception{var body=opsBody(c);body.putAll(extra);return json(write(b,"POST",ops()+"/"+c.get("case_id")+"/"+action,JSONObjectUtils.toJSONString(body)));}
 Map<String,Object> opsCreate(Browser b)throws Exception{var body=opsBody(Map.of());body.put("roomId",RID.toString());return json(write(b,"POST",ops(),JSONObjectUtils.toJSONString(body)));}
 Map<String,Object> opsAsserted(Browser b)throws Exception{var c=opsCreate(b);c=opsCommand(b,c,"assignments",Map.of("assigneeId",STAFF.toString()));c=opsCommand(b,c,"acknowledgements",Map.of());for(String item:java.util.List.of("SURFACES","FLOOR"))c=opsCommand(b,c,"checklist",Map.of("item",item,"asserted",true));return opsCommand(b,c,"completion-assertions",Map.of());}
 @Test void operationsQueuePageReadRequiresIndependentCurrentVenueGrant()throws Exception{
  var b=signedIn("staff");String q=ops()+"?page=0";assertThat(new Browser().get(q).statusCode()).isEqualTo(401);
  for(String permission:java.util.List.of("booking.synthetic.read","refund.synthetic.read","access.synthetic.review"))grantTo(STAFF,VA,permission);
  assertThat(b.get(q).statusCode()).isEqualTo(403);grantTo(STAFF,VB,"operations.synthetic.read");assertThat(b.get(q).statusCode()).isEqualTo(403);
  UUID g=grantTo(STAFF,VA,"operations.synthetic.read");assertThat(b.get(q).statusCode()).isEqualTo(200);
  assertThat(b.get(ops().replace(VA.toString(),UUID.randomUUID().toString())+"?page=1").statusCode()).isEqualTo(403);
  jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE grant_id=:g").param("g",g).update();assertThat(b.get(q).statusCode()).isEqualTo(403);
  grantTo(STAFF,VA,"operations.synthetic.read");jdbc.sql("UPDATE cinenest_identity.http_session SET expiry_time=0,last_access_time=0").update();assertThat(b.get(q).statusCode()).isEqualTo(401);
 }
 @Test void operationsQueueFixedPagesAreReadOnlyAndNotPhysicalReadiness()throws Exception{
  opsGrants();var b=signedIn("staff");var first=opsCreate(b);
  for(int i=0;i<25;i++)jdbc.sql("INSERT INTO cinenest_rooms.turnover_case(case_id,venue_id,room_id,state,checklist_version,checklist,created_by) SELECT :id,venue_id,room_id,state,checklist_version,checklist,created_by FROM cinenest_rooms.turnover_case WHERE case_id=:source").param("id",UUID.randomUUID()).param("source",UUID.fromString(first.get("case_id").toString())).update();
  var before=jdbc.sql("SELECT row_to_json(c)::text FROM cinenest_rooms.turnover_case c ORDER BY case_id").query(String.class).list();
  var seen=new java.util.HashSet<Object>();for(int page=0;page<2;page++){var response=b.get(ops()+"?page="+page);var result=json(response);assertThat(response.headers().firstValue("Cache-Control").orElseThrow()).contains("no-store");assertThat(result.get("size")).isEqualTo(25L);assertThat(result).doesNotContainKey("hasNext");var items=(java.util.List<?>)result.get("items");assertThat(items).hasSize(page==0?25:1);for(Object item:items){var c=(Map<?,?>)item;assertThat(seen.add(c.get("case_id"))).isTrue();assertThat(c.get("physicalOccupancy")).isEqualTo("UNKNOWN");assertThat(c.get("physicalReadiness")).isEqualTo("UNVERIFIED");assertThat(c.get("inventoryChanged")).isEqualTo(false);}}
  assertThat(seen).hasSize(26);assertThat((java.util.List<?>)json(b.get(ops()+"?page=100000")).get("items")).isEmpty();
  for(String page:java.util.List.of("-1","100001","abc"))assertThat(b.get(ops()+"?page="+page).statusCode()).isEqualTo(400);
  assertThat(jdbc.sql("SELECT row_to_json(c)::text FROM cinenest_rooms.turnover_case c ORDER BY case_id").query(String.class).list()).isEqualTo(before);
 }
 @Test void operationsLifecycleIsSyntheticAndDoesNotMutateInventory() throws Exception {
  opsGrants();
  var cleaner=signedIn("staff");
  int blocks=jdbc.sql("SELECT count(*) FROM cinenest_booking.inventory_block").query(Integer.class).single();
  var asserted=opsAsserted(cleaner);
  String path=ops()+"/"+asserted.get("case_id")+"/reviews";
  var command=opsBody(asserted);
  String body=JSONObjectUtils.toJSONString(command);
  assertThat(write(cleaner,"POST",path,body).statusCode()).isEqualTo(403);
  assertThat(jdbc.sql("SELECT count(*) FROM cinenest_rooms.turnover_audit WHERE action='REVIEW'")
      .query(Integer.class).single()).isZero();

  var reviewer=opsIndependentReviewer();
  assertThat(reviewer.call("POST",path,Map.of()).statusCode()).isEqualTo(403);
  assertThat(write(reviewer,"POST",path.replace(VA.toString(),VB.toString()),body).statusCode()).isEqualTo(403);
  var resolved=json(write(reviewer,"POST",path,body));
  assertThat(resolved).containsEntry("state","RESOLVED").containsEntry("physicalOccupancy","UNKNOWN")
      .containsEntry("physicalReadiness","UNVERIFIED").containsEntry("inventoryChanged",false);
  assertThat(json(write(reviewer,"POST",path,body))).isEqualTo(resolved);
  command.put("expectedVersion",0);
  assertThat(write(reviewer,"POST",path,JSONObjectUtils.toJSONString(command)).statusCode()).isEqualTo(409);
  assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.inventory_block").query(Integer.class).single()).isEqualTo(blocks);
  assertThat(jdbc.sql("SELECT count(*) FROM cinenest_rooms.turnover_audit").query(Integer.class).single()).isEqualTo(7);
  assertThat(jdbc.sql("SELECT actor_id FROM cinenest_rooms.turnover_audit WHERE action='REVIEW'")
      .query(UUID.class).single()).isEqualTo(B);
  jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE account_id=:id AND permission='operations.synthetic.review'")
      .param("id",B).update();
  assertThat(write(reviewer,"POST",path,body).statusCode()).isEqualTo(403);
 }
 @Test void operationsUnassignedSurvivesAndMissingEvidenceRejectsReview()throws Exception{opsGrants();var b=signedIn("staff");var c=opsCreate(b);assertThat(c.get("assignment")).isEqualTo("UNASSIGNED");assertThat(b.get(ops()).body()).contains("UNASSIGNED");assertThat(write(b,"POST",ops()+"/"+c.get("case_id")+"/reviews",JSONObjectUtils.toJSONString(opsBody(c))).statusCode()).isEqualTo(409);assertThat(write(b,"POST",ops()+"/"+c.get("case_id")+"/acknowledgements",JSONObjectUtils.toJSONString(opsBody(c))).statusCode()).isEqualTo(403);}
 @Test void operationsExceptionsRequireExplicitResolution()throws Exception{opsGrants();var b=signedIn("staff");var reviewer=opsIndependentReviewer();var c=opsAsserted(b);c=opsCommand(b,c,"exceptions",Map.of("category","UNKNOWN_DEVICE"));assertThat(write(reviewer,"POST",ops()+"/"+c.get("case_id")+"/reviews",JSONObjectUtils.toJSONString(opsBody(c))).statusCode()).isEqualTo(409);var entries=(java.util.List<?>)c.get("entries");var e=(Map<?,?>)entries.getLast();c=opsCommand(b,c,"exception-resolutions",Map.of("entryId",e.get("entry_id")));c=opsCommand(reviewer,c,"reviews",Map.of());assertThat(c.get("state")).isEqualTo("RESOLVED");}
 @Test void operationsIdempotencyRevisionAndChangedPayload()throws Exception{opsGrants();var b=signedIn("staff");var body=opsBody(Map.of());body.put("roomId",RID.toString());String payload=JSONObjectUtils.toJSONString(body);var c=json(write(b,"POST",ops(),payload));assertThat(json(write(b,"POST",ops(),payload)).get("case_id")).isEqualTo(c.get("case_id"));body.put("expectedVersion",3);assertThat(write(b,"POST",ops(),JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(409);c=opsCommand(b,c,"assignments",Map.of("assigneeId",STAFF.toString()));var stale=opsBody(c);stale.put("expectedVersion",0);assertThat(write(b,"POST",ops()+"/"+c.get("case_id")+"/acknowledgements",JSONObjectUtils.toJSONString(stale)).statusCode()).isEqualTo(409);}
 @Test void operationsNoPermissionWrongVenueAndWrongRoomDenied()throws Exception{var b=signedIn("staff");assertThat(b.get(ops()).statusCode()).isEqualTo(403);opsGrants();var c=opsCreate(b);assertThat(b.get(ops().replace(VA.toString(),VB.toString())+"/"+c.get("case_id")).statusCode()).isEqualTo(403);var body=opsBody(Map.of());body.put("roomId",UUID.randomUUID().toString());assertThat(write(b,"POST",ops(),JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(404);assertThat(signedIn("customer-a").get(ops()).statusCode()).isEqualTo(403);}
 @Test void operationsRevokedAndStitchedGrantsCannotWrite()throws Exception{grant("operations.synthetic.read","VENUE",VA);grant("operations.synthetic.record","VENUE",VB);var b=signedIn("staff");var body=opsBody(Map.of());body.put("roomId",RID.toString());assertThat(write(b,"POST",ops(),JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(403);var g=grant("operations.synthetic.record","VENUE",VA);var c=opsCreate(b);jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE grant_id=:g").param("g",g).update();assertThat(write(b,"POST",ops()+"/"+c.get("case_id")+"/exceptions",JSONObjectUtils.toJSONString(opsBody(c))).statusCode()).isEqualTo(403);}
 @Test void operationsIneligibleAssigneeAndInvalidChecklistRejected()throws Exception{opsGrants();var b=signedIn("staff");var c=opsCreate(b);var body=opsBody(c);body.put("assigneeId",A.toString());assertThat(write(b,"POST",ops()+"/"+c.get("case_id")+"/assignments",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(409);c=opsCommand(b,c,"assignments",Map.of("assigneeId",STAFF.toString()));c=opsCommand(b,c,"acknowledgements",Map.of());body=opsBody(c);body.put("item","UNAPPROVED");body.put("asserted",true);assertThat(write(b,"POST",ops()+"/"+c.get("case_id")+"/checklist",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(400);assertThat(write(b,"POST",ops()+"/"+c.get("case_id")+"/completion-assertions",JSONObjectUtils.toJSONString(opsBody(c))).statusCode()).isEqualTo(409);}
 @Test void operationsImmutableEvidenceAndAuditFailureRollback()throws Exception{opsGrants();var b=signedIn("staff");var c=opsCreate(b);assertThatThrownBy(()->jdbc.sql("DELETE FROM cinenest_rooms.turnover_entry").update()).isInstanceOf(DataAccessException.class);jdbc.sql("ALTER TABLE cinenest_rooms.turnover_audit ADD CONSTRAINT synthetic_fault CHECK(action<>'ASSIGN')").update();try{var body=opsBody(c);body.put("assigneeId",STAFF.toString());assertThat(write(b,"POST",ops()+"/"+c.get("case_id")+"/assignments",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(503);assertThat(json(b.get(ops()+"/"+c.get("case_id"))).get("assignment")).isEqualTo("UNASSIGNED");}finally{jdbc.sql("ALTER TABLE cinenest_rooms.turnover_audit DROP CONSTRAINT synthetic_fault").update();}}
 @Test void operationsOptionalBookingAndIotReferencesAreRoomBound()throws Exception{opsGrants();var b=signedIn("staff");var body=opsBody(Map.of());body.put("roomId",RID.toString());body.put("bookingId",UUID.randomUUID().toString());assertThat(write(b,"POST",ops(),JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(409);var c=opsCreate(b);body=opsBody(c);body.put("category","UNKNOWN_DEVICE");body.put("source","IOT");body.put("referenceId",UUID.randomUUID().toString());assertThat(write(b,"POST",ops()+"/"+c.get("case_id")+"/exceptions",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(409);}
 @Test void operationsConcurrentDecisionHasOneWinner()throws Exception{opsGrants();var b=signedIn("staff");var c=opsCreate(b);var body=opsBody(c);body.put("assigneeId",STAFF.toString());String payload=JSONObjectUtils.toJSONString(body);var one=java.util.concurrent.CompletableFuture.supplyAsync(()->{try{return write(b,"POST",ops()+"/"+c.get("case_id")+"/assignments",payload).statusCode();}catch(Exception e){throw new RuntimeException(e);}});assertThat(write(b,"POST",ops()+"/"+c.get("case_id")+"/assignments",payload).statusCode()).isEqualTo(200);assertThat(one.get()).isEqualTo(200);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_rooms.turnover_entry WHERE kind='ASSIGN'").query(Integer.class).single()).isEqualTo(1);}

    @Test void operationsV16UpgradePreservesExistingDataAndRepeatMigration()throws Exception{String url=System.getenv("CINENEST_DB_URL"),user=System.getenv("CINENEST_DB_USER"),password=System.getenv("CINENEST_DB_PASSWORD"),db="ops_upgrade_"+UUID.randomUUID().toString().replace("-","");String target=url.substring(0,url.lastIndexOf('/')+1)+db;try(var c=DriverManager.getConnection(url,user,password);var st=c.createStatement()){st.execute("CREATE DATABASE "+db);}try{Flyway.configure().dataSource(target,user,password).target("16").load().migrate();try(var c=DriverManager.getConnection(target,user,password);var st=c.createStatement()){st.execute("INSERT INTO cinenest_rooms.venue(venue_id,code,display_name,timezone) VALUES('00000000-0000-4000-8000-000000000001','KEEP','Retained V16','Asia/Colombo')");}var f=Flyway.configure().dataSource(target,user,password).target("17").load();assertThat(f.migrate().migrationsExecuted).isEqualTo(1);assertThat(f.migrate().migrationsExecuted).isZero();f.validate();try(var c=DriverManager.getConnection(target,user,password);var st=c.createStatement();var rs=st.executeQuery("SELECT display_name FROM cinenest_rooms.venue WHERE code='KEEP'")){assertThat(rs.next()).isTrue();assertThat(rs.getString(1)).isEqualTo("Retained V16");}}finally{try(var c=DriverManager.getConnection(url,user,password);var st=c.createStatement()){st.execute("DROP DATABASE "+db);}}}
 @Test void operationsUnresolvedCaseSurvivesActualProcessRestart()throws Exception{opsGrants();var b=signedIn("staff");var c=opsCreate(b);Process child=restartedWorker("ops-case-restart");try{awaitRefundRestart(child,"ops-case-restart");var retained=json(b.get(ops()+"/"+c.get("case_id")));assertThat(retained.get("assignment")).isEqualTo("UNASSIGNED");assertThat(retained.get("state")).isEqualTo("OPEN");assertThat(retained.get("physicalReadiness")).isEqualTo("UNVERIFIED");}finally{stopWorker(child);}}
 @Test void operationsSuspensionCsrfAndNoAdminBypass()throws Exception{opsGrants();var b=signedIn("staff");var c=opsCreate(b);assertThat(b.call("POST",ops(),Map.of()).statusCode()).isEqualTo(403);jdbc.sql("UPDATE cinenest_identity.account SET eligibility='SUSPENDED' WHERE account_id=:a").param("a",STAFF).update();assertThat(b.get(ops()+"/"+c.get("case_id")).statusCode()).isEqualTo(401);}
 @Test void operationsConcurrentDifferentKeysRejectStaleDecision()throws Exception{opsGrants();var b=signedIn("staff");var c=opsCreate(b);var first=opsBody(c);first.put("assigneeId",STAFF.toString());var second=opsBody(c);second.put("assigneeId",STAFF.toString());var one=java.util.concurrent.CompletableFuture.supplyAsync(()->{try{return write(b,"POST",ops()+"/"+c.get("case_id")+"/assignments",JSONObjectUtils.toJSONString(first)).statusCode();}catch(Exception e){throw new RuntimeException(e);}});int other=write(b,"POST",ops()+"/"+c.get("case_id")+"/assignments",JSONObjectUtils.toJSONString(second)).statusCode();assertThat(java.util.List.of(one.get(),other)).containsExactlyInAnyOrder(200,409);}
 @Test void operationsResolvedCaseCannotReopenOrChangeConfiguredRoom()throws Exception{opsGrants();var b=signedIn("staff");var c=opsCommand(opsIndependentReviewer(),opsAsserted(b),"reviews",Map.of());var input=opsBody(c);input.put("category","MAINTENANCE");assertThat(write(b,"POST",ops()+"/"+c.get("case_id")+"/exceptions",JSONObjectUtils.toJSONString(input)).statusCode()).isEqualTo(409);assertThat(jdbc.sql("SELECT enabled FROM cinenest_rooms.room WHERE room_id=:r").param("r",RID).query(Boolean.class).single()).isTrue();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_access.access_credential").query(Integer.class).single()).isZero();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_iot.command").query(Integer.class).single()).isZero();}
 @Test void operationsPositiveBookingAndUnknownIotReferenceDoNotCertifyReadiness()throws Exception{var c=iotCase();opsGrants();Object clock=iotClock(c);try{var d=iotCreate(c);d=iotWrite(c.staff(),"/commands/"+iotCommand(d).get("id")+"/simulations",iotOutcome(c,d,"UNKNOWN"));var body=opsBody(Map.of());body.put("roomId",RID.toString());body.put("bookingId",c.booking().toString());var op=json(write(c.staff(),"POST",ops(),JSONObjectUtils.toJSONString(body)));op=opsCommand(c.staff(),op,"exceptions",Map.of("category","UNKNOWN_DEVICE","source","IOT","referenceId",iotCommand(d).get("id")));assertThat(op.get("state")).isEqualTo("OPEN");assertThat(op.get("physicalReadiness")).isEqualTo("UNVERIFIED");assertThat(JSONObjectUtils.toJSONString(op)).contains("UNKNOWN","sourceRevision");}finally{iotRestore(clock);}}

 @Test void operationsChecklistVersionAndRoomBindingAreDatabaseEnforced()throws Exception{opsGrants();opsCreate(signedIn("staff"));assertThatThrownBy(()->jdbc.sql("INSERT INTO cinenest_rooms.turnover_case(case_id,venue_id,room_id,state,checklist_version,checklist,created_by) VALUES(:id,:v,:r,'OPEN','SYNTHETIC_V1','[\"DIFFERENT\"]',:a)").param("id",UUID.randomUUID()).param("v",VA).param("r",RID).param("a",STAFF).update()).isInstanceOf(DataAccessException.class);assertThatThrownBy(()->jdbc.sql("INSERT INTO cinenest_rooms.turnover_case(case_id,venue_id,room_id,state,checklist_version,checklist,created_by) VALUES(:id,:v,:r,'OPEN','OTHER','[\"DIFFERENT\"]',:a)").param("id",UUID.randomUUID()).param("v",VB).param("r",RID).param("a",STAFF).update()).isInstanceOf(DataAccessException.class);}

 String report(){return "/api/admin/venues/"+VA+"/reports/synthetic-bank-balances?currency=LKR";}
 void reportGrant(){grant("report.bank.synthetic.read","VENUE",VA);}
 @SuppressWarnings("unchecked") Map<String,Object> snapshot(Map<String,Object> r){return (Map<String,Object>)r.get("snapshot");}
 @SuppressWarnings("unchecked") Map<String,Object> reportSummary(Map<String,Object> r){return (Map<String,Object>)snapshot(r).get("summary");}
 @Test void reportEmptyPopulationUsesExactSyntheticZero()throws Exception{reportGrant();var r=json(signedIn("staff").get(report()));assertThat(reportSummary(r).get("c")).isEqualTo("0");assertThat(r.get("realFinancialReporting")).isEqualTo(false);assertThat(r.get("snapshotPolicy")).isEqualTo("CURRENT_REQUEST_ONLY");}
 @Test void reportCreditPopulationIsNotCurrentPageSum()throws Exception{financeGrants();reportGrant();var b=signedIn("staff");credit(b,"SYNTHETIC-BANK-100");credit(b,"SYNTHETIC-BANK-200");var r=json(b.get(report()+"&size=1"));assertThat(reportSummary(r).get("c")).isEqualTo("300");assertThat(((java.util.List<?>)snapshot(r).get("rows"))).hasSize(1);assertThat(((Number)snapshot(r).get("total")).intValue()).isEqualTo(2);var second=json(b.get(report()+"&size=1&page=1"));assertThat(reportSummary(second)).isEqualTo(reportSummary(r));assertThat(snapshot(second).get("snapshotAt")).isNotEqualTo(snapshot(r).get("snapshotAt"));}
 @Test void reportAllocatedCreditDoesNotCountAllocationAsIncoming()throws Exception{var c=accessCase();reportGrant();var r=json(c.staff().get(report()));long allocated=Long.parseLong(c.request().get("amountMinor").toString());assertThat(reportSummary(r)).containsEntry("c","50000").containsEntry("a",""+allocated).containsEntry("u",""+(50000-allocated));}
 @Test void reportRefundUnknownAndFailedOutcomesStayReserved()throws Exception{for(String outcome:java.util.List.of("SYNTHETIC-UNKNOWN","SYNTHETIC-FAILED")){fixtures();var c=refundCase(100);outgoing(c,refundWrite(c.executor(),approveRefund(c),"/attempts",Map.of()),outcome);reportGrant();var r=json(c.reviewer().get(report()));assertThat(reportSummary(r)).containsEntry("r","100").containsEntry("t","0");}}
 @Test void reportConfirmedSyntheticReturnMovesFromReservationExactlyOnce()throws Exception{var c=refundCase(100);outgoing(c,refundWrite(c.executor(),approveRefund(c),"/attempts",Map.of()),"SYNTHETIC-CONFIRMED");reportGrant();var r=json(c.reviewer().get(report()));assertThat(reportSummary(r)).containsEntry("r","0").containsEntry("t","100").containsEntry("u","49900");}
 @Test void reportRequestedRefundIsNotReservationOrReturn()throws Exception{refundCase(100);reportGrant();var r=json(signedIn("staff").get(report()));assertThat(reportSummary(r)).containsEntry("r","0").containsEntry("t","0");}
 @Test void reportDisputedCreditIsNotAvailableAndContainsNoPrivateEvidence()throws Exception{financeGrants();reportGrant();var b=signedIn("staff");var credit=credit(b,"SYNTHETIC-BANK-100");jdbc.sql("INSERT INTO cinenest_payments.bank_credit_adjustment(adjustment_id,credit_id,source_key,proposer_id,reason) VALUES(:id,:c,'SYNTHETIC-REVERSAL-REPORT',:a,'Synthetic dispute')").param("id",UUID.randomUUID()).param("c",UUID.fromString(credit.get("id").toString())).param("a",STAFF).update();var r=json(b.get(report()));assertThat(reportSummary(r)).containsEntry("available","0").containsEntry("unavailable","100");assertThat(JSONObjectUtils.toJSONString(r)).contains("DISPUTED").doesNotContain("account_identity","movement_identity","manifestHash","destinationReference","owner_id","receipt");}
 @Test void reportMissingWrongVenueSuspendedAndRevokedAuthorityDenied()throws Exception{var b=signedIn("staff");assertThat(b.get(report()).statusCode()).isEqualTo(403);var g=grant("report.bank.synthetic.read","VENUE",VA);assertThat(b.get(report().replace(VA.toString(),VB.toString())).statusCode()).isEqualTo(403);assertThat(b.get(report()).statusCode()).isEqualTo(200);jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE grant_id=:g").param("g",g).update();assertThat(b.get(report()).statusCode()).isEqualTo(403);grant("report.bank.synthetic.read","VENUE",VA);jdbc.sql("UPDATE cinenest_identity.account SET eligibility='SUSPENDED' WHERE account_id=:a").param("a",STAFF).update();assertThat(b.get(report()).statusCode()).isEqualTo(401);}
 @Test void reportGrantDoesNotPermitFinancialMutationsExportsOrDrilldown()throws Exception{reportGrant();var b=signedIn("staff");assertThat(b.get("/api/admin/venues/"+VA+"/bank/credits").statusCode()).isEqualTo(403);assertThat(b.get(report()+"&export=csv").statusCode()).isEqualTo(400);assertThat(write(b,"POST",report(),"{}").statusCode()).isBetween(403,405);var deniedBody=financial(0);deniedBody.put("fixtureKey","SYNTHETIC-BANK-100");assertThat(write(b,"POST","/api/admin/venues/"+VA+"/bank/credits",JSONObjectUtils.toJSONString(deniedBody)).statusCode()).isEqualTo(403);}
 @Test void reportCurrenciesRemainSeparateAndDatesAreValidated()throws Exception{reportGrant();var b=signedIn("staff");assertThat(reportSummary(json(b.get(report().replace("LKR","USD"))))).containsEntry("c","0");for(String suffix:java.util.List.of("&from=2026-01-01","&from=2026-01-02&to=2026-01-01","&from=2020-01-01&to=2026-01-01","&page=-1","&size=101","&asOf=2020-01-01"))assertThat(b.get(report()+suffix).statusCode()).as(suffix).isEqualTo(400);}
 @Test void reportCreditedCohortIncludesLaterVisibleEffects()throws Exception{var c=refundCase(100);approveRefund(c);reportGrant();String date=java.time.Instant.parse(CREDIT_TIME).atZone(java.time.ZoneId.of("Asia/Colombo")).toLocalDate().toString();var r=json(c.reviewer().get(report()+"&from="+date+"&to="+java.time.LocalDate.parse(date).plusDays(1)));assertThat(reportSummary(r)).containsEntry("c","50000").containsEntry("r","100");var empty=json(c.reviewer().get(report()+"&from="+java.time.LocalDate.parse(date).plusDays(1)+"&to="+java.time.LocalDate.parse(date).plusDays(2)));assertThat(reportSummary(empty)).containsEntry("c","0");}
 @Test void reportUsesExistingAuditWithoutMutatingFinancialSources()throws Exception{financeGrants();reportGrant();var b=signedIn("staff");credit(b,"SYNTHETIC-BANK-100");int allocations=jdbc.sql("SELECT count(*) FROM cinenest_payments.payment_allocation").query(Integer.class).single();json(b.get(report()));assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_audit WHERE action='SYNTHETIC_REPORT_READ'").query(Integer.class).single()).isEqualTo(1);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.payment_allocation").query(Integer.class).single()).isEqualTo(allocations);assertThat(jdbc.sql("SELECT max(version::int) FROM flyway_schema_history WHERE success").query(Integer.class).single()).isEqualTo(49);assertThat(jdbc.sql("SELECT script FROM flyway_schema_history WHERE success AND version='43'").query(String.class).single()).isEqualTo("V43__synthetic_extension_funding_requests.sql");}


 @Test void reportSnapshotCannotSplitConcurrentAllocation()throws Exception{financeGrants();reportGrant();var customer=signedIn("customer-a");var staff=signedIn("staff");var allocator=signedIn("customer-b");var request=bank(customer);var credit=credit(staff,"SYNTHETIC-BANK-50000");var matched=match(allocator,request,credit);Object old=com.cinenest.payments.internal.ReportFaults.afterSummary(context,()->{try{json(allocateCredit(allocator,matched,credit,Long.parseLong(matched.get("amountMinor").toString())));}catch(Exception e){throw new IllegalStateException(e);}});try{var report=json(staff.get(report()));assertThat(reportSummary(report).get("a")).isEqualTo("0");var row=(Map<?,?>)((java.util.List<?>)snapshot(report).get("rows")).getFirst();assertThat(((Map<?,?>)row.get("amounts")).get("a")).isEqualTo("0");}finally{com.cinenest.payments.internal.ReportFaults.restore(context,old);}assertThat(reportSummary(json(staff.get(report()))).get("a")).isEqualTo(matched.get("amountMinor").toString());}
 @Test void reportSnapshotCannotSplitConcurrentRefundApproval()throws Exception{var c=refundCase(100);reportGrant();Object old=com.cinenest.payments.internal.ReportFaults.afterSummary(context,()->{try{approveRefund(c);}catch(Exception e){throw new IllegalStateException(e);}});try{var report=json(c.reviewer().get(report()));assertThat(reportSummary(report).get("r")).isEqualTo("0");var row=(Map<?,?>)((java.util.List<?>)snapshot(report).get("rows")).getFirst();assertThat(((Map<?,?>)row.get("amounts")).get("r")).isEqualTo("0");}finally{com.cinenest.payments.internal.ReportFaults.restore(context,old);}assertThat(reportSummary(json(c.reviewer().get(report()))).get("r")).isEqualTo("100");}
 @Test void reportRejectsMissingVerificationAndNegativeSourceInvariant()throws Exception{var c=accessCase();reportGrant();jdbc.sql("ALTER TABLE cinenest_payments.incoming_payment_credit DISABLE TRIGGER USER").update();try{jdbc.sql("UPDATE cinenest_payments.incoming_payment_credit SET amount_minor=1").update();assertThat(c.staff().get(report()).statusCode()).isEqualTo(422);}finally{jdbc.sql("UPDATE cinenest_payments.incoming_payment_credit SET amount_minor=50000").update();jdbc.sql("ALTER TABLE cinenest_payments.incoming_payment_credit ENABLE TRIGGER USER").update();}jdbc.sql("ALTER TABLE cinenest_payments.bank_credit_verification DISABLE TRIGGER USER").update();try{jdbc.sql("DELETE FROM cinenest_payments.bank_credit_verification").update();assertThat(c.staff().get(report()).statusCode()).isEqualTo(422);}finally{jdbc.sql("ALTER TABLE cinenest_payments.bank_credit_verification ENABLE TRIGGER USER").update();}}
 @Test void reportDeniedAuditAndAuditFailureRemainFailClosed()throws Exception{var b=signedIn("staff");assertThat(b.get(report()).statusCode()).isEqualTo(403);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_audit WHERE action='SYNTHETIC_REPORT_DENIED'").query(Integer.class).single()).isEqualTo(1);reportGrant();jdbc.sql("ALTER TABLE cinenest_payments.bank_audit ADD CONSTRAINT report_test_failure CHECK(action<>'SYNTHETIC_REPORT_READ')").update();try{assertThat(b.get(report()).statusCode()).isEqualTo(503);}finally{jdbc.sql("ALTER TABLE cinenest_payments.bank_audit DROP CONSTRAINT report_test_failure").update();}}
 @Test void reportVenueGrantsCannotBeStitchedAndSelfDoesNotAuthorizeStaffReport()throws Exception{grant("report.bank.synthetic.read","VENUE",VB);grant("bank.synthetic.credit.read","VENUE",VA);assertThat(signedIn("staff").get(report()).statusCode()).isEqualTo(403);assertThat(signedIn("customer-a").get(report()).statusCode()).isEqualTo(403);}
 @Test void reportDuplicateSourceMovementNeverAddsMoney()throws Exception{financeGrants();reportGrant();var b=signedIn("staff");credit(b,"SYNTHETIC-BANK-100");var body=financial(0);body.put("fixtureKey","SYNTHETIC-BANK-100");assertThat(write(b,"POST","/api/admin/venues/"+VA+"/bank/credits",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(409);assertThat(reportSummary(json(b.get(report()))).get("c")).isEqualTo("100");}

 @Test void reportRevocationCommittedMidSnapshotPreventsResponse()throws Exception{var grant=grant("report.bank.synthetic.read","VENUE",VA);var b=signedIn("staff");Object old=com.cinenest.payments.internal.ReportFaults.afterSummary(context,()->java.util.concurrent.CompletableFuture.runAsync(()->jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE grant_id=:g").param("g",grant).update()).join());try{assertThat(b.get(report()).statusCode()).isEqualTo(403);}finally{com.cinenest.payments.internal.ReportFaults.restore(context,old);}}

    String roster(UUID booking){return "/api/bookings/"+booking+"/guest-roster";}
    Map<String,Object> guestBody(long revision){return new HashMap<>(Map.of("commandKey",UUID.randomUUID().toString(),"bookingRevision",1,"revision",revision));}
    Map<String,Object> rosterInit(AccessCase c)throws Exception{return json(write(c.customer(),"POST",roster(c.booking()),JSONObjectUtils.toJSONString(guestBody(0))));}
    HttpResponse<String> guestAdd(AccessCase c,Map<String,Object> b)throws Exception{return write(c.customer(),"POST",roster(c.booking())+"/companions",JSONObjectUtils.toJSONString(b));}
    Map<String,Object> companion(long revision,String label){var b=guestBody(revision);b.put("label",label);return b;}
    @Test void guestReadHasNoImplicitCreationAndBindsExactlyOneBooker()throws Exception{
      var c=accessCase();var r=json(c.customer().get(roster(c.booking())));assertThat(r.get("initialized")).isEqualTo(false);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.guest_entry").query(Integer.class).single()).isZero();
      var body=guestBody(0);r=json(write(c.customer(),"POST",roster(c.booking()),JSONObjectUtils.toJSONString(body)));
      assertThat(r).containsEntry("count",1L).containsEntry("status","UNVERIFIED").containsEntry("physicalAdmission",false).containsEntry("ageVerified",false).containsEntry("accessIssued",false);
      json(write(c.customer(),"POST",roster(c.booking()),JSONObjectUtils.toJSONString(body)));rosterInit(c);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.guest_entry WHERE kind='BOOKER' AND booker_account_id=:a").param("a",A).query(Integer.class).single()).isEqualTo(1);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_access.access_credential").query(Integer.class).single()).isZero();
    }
    @Test void guestAddAndReplayDoNotDuplicateEntries()throws Exception{
      var c=accessCase();rosterInit(c);var body=companion(0," synthetic-1 ");var r=json(guestAdd(c,body));assertThat(r.get("count")).isEqualTo(2L);json(guestAdd(c,body));
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.guest_entry").query(Integer.class).single()).isEqualTo(2);
      body.put("label","SYNTHETIC-2");assertThat(guestAdd(c,body).statusCode()).isEqualTo(409);
    }
    @Test void guestDuplicateNormalizedLabelIsRejected()throws Exception{var c=accessCase();rosterInit(c);json(guestAdd(c,companion(0,"SYNTHETIC-1")));assertThat(guestAdd(c,companion(1," synthetic-1 ")).statusCode()).isEqualTo(409);}
    @ParameterizedTest @ValueSource(strings={"","BOOKER","Example Person","a@example.invalid","SYNTHETIC-0","SYNTHETIC-1234567"}) void guestPersonalOrInvalidLabelsRejected(String label)throws Exception{var c=accessCase();rosterInit(c);assertThat(guestAdd(c,companion(0,label)).statusCode()).isEqualTo(400);}
    @Test void guestPurchasedCapacityIncludesBooker()throws Exception{var c=accessCase();rosterInit(c);for(int i=1;i<=3;i++)json(guestAdd(c,companion(i-1,"SYNTHETIC-"+i)));assertThat(guestAdd(c,companion(3,"SYNTHETIC-4")).statusCode()).isEqualTo(409);}
    @Test void guestRoomCapacityIsCurrentAuthoritativeFact()throws Exception{var c=accessCase();rosterInit(c);jdbc.sql("UPDATE cinenest_rooms.room SET capacity=2 WHERE room_id=:r").param("r",RID).update();json(guestAdd(c,companion(0,"SYNTHETIC-1")));assertThat(guestAdd(c,companion(1,"SYNTHETIC-2")).statusCode()).isEqualTo(409);}
    @Test void guestWrongOwnerCannotReadOrWriteEvenWithFinanceGrant()throws Exception{var c=accessCase();assertThat(c.allocator().get(roster(c.booking())).statusCode()).isEqualTo(404);assertThat(write(c.allocator(),"POST",roster(c.booking()),JSONObjectUtils.toJSONString(guestBody(0))).statusCode()).isEqualTo(404);}
    @Test void guestAdmissionRequiresScopedPermissionAndNeverTreatsRosterAsVerification() throws Exception {
      var c=accessCase();
      rosterInit(c);
      String path="/api/admin/venues/"+VA+"/bookings/"+c.booking()+"/guest-admission";
      assertThat(new Browser().get(path).statusCode()).isEqualTo(401);
      grantTo(STAFF,VA,"booking.synthetic.read");
      grantTo(STAFF,VB,"guest.admission.synthetic.read");
      assertThat(c.staff().get(path).statusCode()).isEqualTo(403);
      grantTo(STAFF,VA,"guest.admission.synthetic.read");
      assertThat(c.allocator().get(path).statusCode()).isEqualTo(403);
      assertThat(c.staff().get(path.replace(VA.toString(),VB.toString())).statusCode()).isEqualTo(403);
      var result=json(c.staff().get(path));
      assertThat(result).containsEntry("status","PENDING_VERIFICATION")
          .containsEntry("physicalEntryAuthorized",false);
      assertThat(((Number)result.get("checkedGuestCount")).intValue()).isZero();
      assertThat(result.keySet()).containsExactlyInAnyOrder("bookingId","venueId","roomId","bookingRevision",
          "scheduledStart","scheduledEnd","bookingState","permittedGuestCount","checkedGuestCount",
          "status","synthetic","physicalEntryAuthorized");
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.guest_audit WHERE action='ADMISSION_READ'")
          .query(Integer.class).single()).isEqualTo(1);
      assertThat(write(c.staff(),"POST",path,"{}").statusCode()).isIn(403,405);
      assertThat(c.staff().get(path.replace(c.booking().toString(),UUID.randomUUID().toString()))
          .statusCode()).isEqualTo(404);
      assertThat(cancel(c,cancellationBody()).statusCode()).isEqualTo(200);
      assertThat(json(c.staff().get(path))).containsEntry("status","NOT_CONFIRMED")
          .containsEntry("physicalEntryAuthorized",false);
    }
    @org.springframework.test.context.bean.override.mockito.MockitoBean
    com.cinenest.booking.SyntheticGuestAdmission checkInDecisions;

    @Test
    @org.junit.jupiter.api.condition.EnabledIfEnvironmentVariable(
        named="CINENEST_SYNTHETIC_CHECK_IN_QUALIFICATION",matches="AUTHORIZED_DISPOSABLE")
    void syntheticStaffCheckInIsScopedAndRecordsExactlyOneDecision() throws Exception {
      var c=accessCase();
      UUID booking=UUID.randomUUID();
      staffBookingSeed(c,booking,VA,A,java.time.Instant.now().minusSeconds(30)
          .truncatedTo(java.time.temporal.ChronoUnit.SECONDS));
      int guests=jdbc.sql("""
          SELECT (snapshot->>'guests')::integer FROM cinenest_booking.booking_revision WHERE booking_id=:b
          """).param("b",booking).query(Integer.class).single();
      var entries=new java.util.ArrayList<UUID>();
      new org.springframework.transaction.support.TransactionTemplate(transactions).executeWithoutResult(status -> {
        jdbc.sql("INSERT INTO cinenest_booking.guest_roster(booking_id) VALUES (:b)").param("b",booking).update();
        for(int i=0;i<guests;i++){
          UUID entry=UUID.randomUUID();
          entries.add(entry);
          jdbc.sql("""
              INSERT INTO cinenest_booking.guest_entry(entry_id,booking_id,kind,label,booker_account_id)
              VALUES (:e,:b,:kind,:label,:owner)
              """).param("e",entry).param("b",booking).param("kind",i==0?"BOOKER":"COMPANION")
              .param("label",i==0?"BOOKER":"SYNTHETIC-"+i).param("owner",i==0?A:null,java.sql.Types.OTHER).update();
        }
      });
      String path="/api/admin/venues/"+VA+"/bookings/"+booking+"/guest-check-in";
      long revision=jdbc.sql("SELECT revision FROM cinenest_booking.booking_revision WHERE booking_id=:b")
          .param("b",booking).query(Long.class).single();
      var command=new java.util.HashMap<String,Object>(Map.of("commandKey",UUID.randomUUID().toString(),
          "roomId",RID.toString(),"bookingRevision",revision,"rosterRevision",0));
      assertThat(new Browser().get(path).statusCode()).isEqualTo(401);
      grantTo(STAFF,VA,"booking.synthetic.read");
      grantTo(STAFF,VA,"guest.admission.synthetic.read");
      assertThat(c.staff().get(path).statusCode()).isEqualTo(403);
      UUID grant=grantTo(STAFF,VA,"guest.check-in.synthetic.record");
      assertThat(c.staff().get(path.replace(VA.toString(),VB.toString())).statusCode()).isEqualTo(403);
      assertThat(c.customer().get(path).statusCode()).isEqualTo(403);
      assertThat(c.staff().call("POST",path,Map.of()).statusCode()).isEqualTo(403);
      assertThat(write(c.staff(),"POST",path,JSONObjectUtils.toJSONString(command)).statusCode()).isEqualTo(409);

      org.mockito.Mockito.when(checkInDecisions.currentDecisions(org.mockito.ArgumentMatchers.any())).thenAnswer(call -> {
        com.cinenest.booking.SyntheticGuestAdmission.Scope scope=call.getArgument(0);
        var decisions=new java.util.HashMap<UUID,com.cinenest.booking.SyntheticGuestAdmission.Decision>();
        if(booking.equals(scope.booking())){
          for(UUID entry:entries) decisions.put(entry,new com.cinenest.booking.SyntheticGuestAdmission.Decision(
              scope,com.cinenest.booking.SyntheticGuestAdmission.Outcome.ELIGIBLE,false));
        }
        return decisions;
      });

      assertThat(json(c.staff().get(path))).containsEntry("available",true);
      command.put("rosterRevision",1);
      assertThat(write(c.staff(),"POST",path,JSONObjectUtils.toJSONString(command)).statusCode()).isEqualTo(409);
      command.put("rosterRevision",0);
      command.put("bookingRevision",revision+1);
      assertThat(write(c.staff(),"POST",path,JSONObjectUtils.toJSONString(command)).statusCode()).isEqualTo(409);
      command.put("bookingRevision",revision);
      String original=JSONObjectUtils.toJSONString(command);
      try(var calls=java.util.concurrent.Executors.newFixedThreadPool(2)){
        var first=calls.submit(() -> json(write(c.staff(),"POST",path,original)));
        var second=calls.submit(() -> json(write(c.staff(),"POST",path,original)));
        var receipt=first.get(15,java.util.concurrent.TimeUnit.SECONDS);
        assertThat(second.get(15,java.util.concurrent.TimeUnit.SECONDS)).isEqualTo(receipt);
        assertThat(receipt).containsEntry("actorId",STAFF.toString()).containsEntry("physicalEntryAuthorized",false)
            .containsEntry("outcome","SYNTHETIC_CHECK_IN_RECORDED");
        assertThat(json(c.staff().get(path))).containsEntry("available",false).containsEntry("decision",receipt);
      }
      command.put("roomId",UUID.randomUUID().toString());
      assertThat(write(c.staff(),"POST",path,JSONObjectUtils.toJSONString(command)).statusCode()).isEqualTo(409);
      command.put("roomId",RID.toString());
      command.put("commandKey",UUID.randomUUID().toString());
      assertThat(write(c.staff(),"POST",path,JSONObjectUtils.toJSONString(command)).statusCode()).isEqualTo(409);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.synthetic_staff_check_in")
          .query(Integer.class).single()).isEqualTo(1);

      String session=path.replace("guest-check-in","session");
      assertThat(c.staff().get(session).statusCode()).isEqualTo(403);
      grantTo(STAFF,VA,"booking.session.synthetic.read");
      UUID startGrant=grantTo(STAFF,VA,"booking.session.synthetic.start");
      grantTo(STAFF,VA,"booking.session.synthetic.checkout");
      var observed=json(c.staff().get(session));
      var check=(Map<String,Object>)observed.get("checkIn");
      var startBody=new HashMap<String,Object>(Map.of("commandKey",UUID.randomUUID().toString(),
          "bookingRevision",revision,"rosterRevision",0,"checkInActorId",check.get("actorId"),
          "checkInCommandKey",check.get("commandKey")));
      assertThat(c.staff().call("POST",session+"/starts",Map.of()).statusCode()).isEqualTo(403);
      assertThat(write(c.customer(),"POST",session+"/starts",JSONObjectUtils.toJSONString(startBody)).statusCode()).isEqualTo(403);
      assertThat(write(c.staff(),"POST",session.replace(VA.toString(),VB.toString())+"/starts",JSONObjectUtils.toJSONString(startBody)).statusCode()).isEqualTo(403);
      var missingStart=new HashMap<>(startBody);missingStart.put("startEventId",UUID.randomUUID().toString());
      assertThat(write(c.staff(),"POST",session+"/checkouts",JSONObjectUtils.toJSONString(missingStart)).statusCode()).isEqualTo(409);
      String startJson=JSONObjectUtils.toJSONString(startBody);
      Map<String,Object> started;
      try(var calls=java.util.concurrent.Executors.newFixedThreadPool(2)){
        var one=calls.submit(()->json(write(c.staff(),"POST",session+"/starts",startJson)));
        var two=calls.submit(()->json(write(c.staff(),"POST",session+"/starts",startJson)));
        started=one.get(15,java.util.concurrent.TimeUnit.SECONDS);
        assertThat(two.get(15,java.util.concurrent.TimeUnit.SECONDS)).isEqualTo(started);
      }
      startBody.put("rosterRevision",1);
      assertThat(write(c.staff(),"POST",session+"/starts",JSONObjectUtils.toJSONString(startBody)).statusCode()).isEqualTo(409);
      startBody.put("rosterRevision",0);startBody.put("commandKey",UUID.randomUUID().toString());
      assertThat(write(c.staff(),"POST",session+"/starts",JSONObjectUtils.toJSONString(startBody)).statusCode()).isEqualTo(409);
      startBody.put("startEventId",started.get("eventId"));startBody.put("commandKey",UUID.randomUUID().toString());
      startBody.put("rosterRevision",1);
      assertThat(write(c.staff(),"POST",session+"/checkouts",JSONObjectUtils.toJSONString(startBody)).statusCode()).isEqualTo(409);
      startBody.put("rosterRevision",0);
      String checkoutBody=JSONObjectUtils.toJSONString(startBody);
      Map<String,Object> ended;
      try(var calls=java.util.concurrent.Executors.newFixedThreadPool(2)){
        var one=calls.submit(()->json(write(c.staff(),"POST",session+"/checkouts",checkoutBody)));
        var two=calls.submit(()->json(write(c.staff(),"POST",session+"/checkouts",checkoutBody)));
        ended=one.get(15,java.util.concurrent.TimeUnit.SECONDS);
        assertThat(two.get(15,java.util.concurrent.TimeUnit.SECONDS)).isEqualTo(ended);
      }
      assertThat(json(write(c.staff(),"POST",session+"/checkouts",checkoutBody))).isEqualTo(ended);
      assertThat(ended).containsEntry("eventType","CHECKOUT").containsEntry("lateCheckout",false);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.synthetic_staff_session_event").query(Integer.class).single()).isEqualTo(2);
      grantTo(STAFF,VA,"operations.synthetic.read");grantTo(STAFF,VA,"operations.synthetic.record");
      String handoff=JSONObjectUtils.toJSONString(Map.of("checkoutEventId",ended.get("eventId")));
      assertThat(write(c.staff(),"POST",session+"/cleaning-handoff",handoff).statusCode()).isEqualTo(403);
      grantTo(STAFF,VA,"operations.synthetic.handoff.retry");
      jdbc.sql("CREATE FUNCTION cinenest_rooms.session_handoff_fault() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'SYNTHETIC audit unavailable' USING ERRCODE='58000'; END $$").update();
      jdbc.sql("CREATE TRIGGER session_handoff_fault BEFORE INSERT ON cinenest_rooms.turnover_audit FOR EACH ROW EXECUTE FUNCTION cinenest_rooms.session_handoff_fault()").update();
      try{
        assertThat(write(c.staff(),"POST",session+"/cleaning-handoff",handoff).statusCode()).isEqualTo(503);
        assertThat(jdbc.sql("SELECT count(*) FROM cinenest_rooms.turnover_case WHERE case_id=:id")
            .param("id",UUID.fromString(ended.get("eventId").toString())).query(Integer.class).single()).isZero();
        assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.synthetic_staff_session_event").query(Integer.class).single()).isEqualTo(2);
      }finally{jdbc.sql("DROP TRIGGER session_handoff_fault ON cinenest_rooms.turnover_audit").update();jdbc.sql("DROP FUNCTION cinenest_rooms.session_handoff_fault()").update();}
      var handed=json(write(c.staff(),"POST",session+"/cleaning-handoff",handoff));
      assertThat(handed).containsEntry("status","RECORDED");
      for(String permission:java.util.List.of("booking.session.synthetic.read","operations.synthetic.read","operations.synthetic.record","operations.synthetic.handoff.retry"))grantTo(B,VA,permission);
      assertThat(json(write(c.allocator(),"POST",session+"/cleaning-handoff",handoff))).containsEntry("status","RECORDED");
      jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE grant_id=:id").param("id",startGrant).update();
      assertThat(write(c.staff(),"POST",session+"/starts",startJson).statusCode()).isEqualTo(403);
      assertThat(json(write(c.staff(),"POST",session+"/cleaning-handoff",handoff))).isEqualTo(handed);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_rooms.turnover_case WHERE case_id=:id")
          .param("id",UUID.fromString(ended.get("eventId").toString())).query(Integer.class).single()).isEqualTo(1);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.synthetic_staff_session_event").query(Integer.class).single()).isEqualTo(2);
      jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE grant_id=:g").param("g",grant).update();
      assertThat(write(c.staff(),"POST",path,original).statusCode()).isEqualTo(403);
    }
    @Test void guestStaffRequiresDedicatedSameVenueGrant()throws Exception{
      var c=accessCase();rosterInit(c);String path="/api/admin/venues/"+VA+"/bookings/"+c.booking()+"/guest-roster";
      assertThat(c.staff().get(path).statusCode()).isEqualTo(403);UUID grant=grantTo(STAFF,VB,"guest.synthetic.read");assertThat(c.staff().get(path).statusCode()).isEqualTo(403);
      assertThat(c.staff().get(path.replace(VA.toString(),VB.toString())).statusCode()).isEqualTo(403);
      grantTo(STAFF,VA,"guest.synthetic.read");var r=json(c.staff().get(path));assertThat((java.util.List<?>)r.get("permittedActions")).isEmpty();assertThat(r.toString()).doesNotContain("booker_account_id",A.toString());
      jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE permission='guest.synthetic.read'").update();assertThat(c.staff().get(path).statusCode()).isEqualTo(403);
    }
    @Test void staffBookingPermissionNeverSubstitutesSeparateGuestRead()throws Exception{
      var c=accessCase();rosterInit(c);String booking="/api/admin/venues/"+VA+"/bookings/"+c.booking(),path=booking+"/guest-roster";
      grantTo(STAFF,VA,"booking.synthetic.read");assertThat(c.staff().get(booking).statusCode()).isEqualTo(200);
      assertThat(c.staff().get(path).statusCode()).isEqualTo(403);
      grantTo(STAFF,VB,"guest.synthetic.read");assertThat(c.staff().get(path).statusCode()).isEqualTo(403);
      grantTo(STAFF,VA,"guest.synthetic.read");var result=json(c.staff().get(path));assertThat(result.get("venueId")).isEqualTo(VA.toString());assertThat(result.get("bookingId")).isEqualTo(c.booking().toString());assertThat((java.util.List<?>)result.get("permittedActions")).isEmpty();
      assertThat(c.staff().get(path.replace(VA.toString(),VB.toString())).statusCode()).isEqualTo(403);
      assertThat(c.staff().get(path.replace(c.booking().toString(),UUID.randomUUID().toString())).statusCode()).isEqualTo(404);
      jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE account_id=:a AND permission='guest.synthetic.read'").param("a",STAFF).update();
      assertThat(c.staff().get(path).statusCode()).isEqualTo(403);assertThat(c.staff().get(booking).statusCode()).isEqualTo(200);
    }
    @Test void guestSessionStartBlocksNewWritesButPreservesReads()throws Exception{
      var c=accessCase();rosterInit(c);Object previous=com.cinenest.booking.internal.GuestRosterFaults.at(context,java.time.Instant.now().plus(java.time.Duration.ofDays(4)));
      try{assertThat(guestAdd(c,companion(0,"SYNTHETIC-1")).statusCode()).isEqualTo(409);assertThat((java.util.List<?>)json(c.customer().get(roster(c.booking()))).get("permittedActions")).isEmpty();}finally{com.cinenest.booking.internal.GuestRosterFaults.restore(context,previous);}
    }
    @Test void guestMissingOrNonConfirmedBookingRejected()throws Exception{var a=signedIn("customer-a");var h=held(a,request(a,local()));assertThat(a.get(roster(UUID.fromString(h.get("holdId").toString()))).statusCode()).isEqualTo(404);}
    @Test void guestConcurrentAdditionsSerializeAtPurchasedLimit()throws Exception{
      var c=accessCase();rosterInit(c);json(guestAdd(c,companion(0,"SYNTHETIC-1")));json(guestAdd(c,companion(1,"SYNTHETIC-2")));
      try(var pool=java.util.concurrent.Executors.newFixedThreadPool(2)){
       var a=pool.submit(()->guestAdd(c,companion(2,"SYNTHETIC-3")).statusCode());var b=pool.submit(()->guestAdd(c,companion(2,"SYNTHETIC-4")).statusCode());assertThat(java.util.List.of(a.get(),b.get())).containsExactlyInAnyOrder(200,409);
      }assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.guest_entry").query(Integer.class).single()).isEqualTo(4);
    }
    @Test void guestNoClientCapacityOrExtraIdentityFields()throws Exception{var c=accessCase();rosterInit(c);for(String key:java.util.List.of("capacity","age","name","email","document","admitted")){var b=companion(0,"SYNTHETIC-1");b.put(key,"untrusted");assertThat(guestAdd(c,b).statusCode()).isEqualTo(400);}}
    @Test void guestDeniedForSuspendedOrMissingSessionAndNoCsrf()throws Exception{
      var c=accessCase();rosterInit(c);assertThat(client.send(HttpRequest.newBuilder(java.net.URI.create(base()+roster(c.booking()))).GET().build(),HttpResponse.BodyHandlers.ofString()).statusCode()).isEqualTo(401);
      var noCsrf=client.send(HttpRequest.newBuilder(java.net.URI.create(base()+roster(c.booking())+"/companions")).header("Cookie",c.customer().cookie).header("Content-Type","application/json").POST(HttpRequest.BodyPublishers.ofString(JSONObjectUtils.toJSONString(companion(0,"SYNTHETIC-1")))).build(),HttpResponse.BodyHandlers.ofString());assertThat(noCsrf.statusCode()).isEqualTo(403);
      jdbc.sql("UPDATE cinenest_identity.account SET eligibility='SUSPENDED' WHERE account_id=:a").param("a",A).update();assertThat(c.customer().get(roster(c.booking())).statusCode()).isIn(401,403);
    }

    @Test void guestAuditFailureRollsBackEntryAndReplayReceipt()throws Exception{
      var c=accessCase();rosterInit(c);jdbc.sql("ALTER TABLE cinenest_booking.guest_audit ADD CONSTRAINT test_guest_audit_failure CHECK(action<>'ADD')").update();
      try{assertThat(guestAdd(c,companion(0,"SYNTHETIC-1")).statusCode()).isEqualTo(409);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.guest_entry").query(Integer.class).single()).isEqualTo(1);assertThat(jdbc.sql("SELECT revision FROM cinenest_booking.guest_roster").query(Long.class).single()).isZero();}finally{jdbc.sql("ALTER TABLE cinenest_booking.guest_audit DROP CONSTRAINT test_guest_audit_failure").update();}
    }
    @Test void guestHistoryCannotBeEditedOrBookerRemoved()throws Exception{var c=accessCase();rosterInit(c);assertThatThrownBy(()->jdbc.sql("DELETE FROM cinenest_booking.guest_entry WHERE kind='BOOKER'").update()).isInstanceOf(org.springframework.dao.DataAccessException.class);assertThatThrownBy(()->jdbc.sql("UPDATE cinenest_booking.guest_audit SET action='FORGED'").update()).isInstanceOf(org.springframework.dao.DataAccessException.class);}

    String staffBookings(UUID venue){return "/api/admin/venues/"+venue+"/bookings";}
    String staffBooking(AccessCase c){return staffBookings(VA)+"/"+c.booking();}
    String encoded(Object value){return java.net.URLEncoder.encode(value.toString(),java.nio.charset.StandardCharsets.UTF_8);}
    java.util.List<?> staffItems(HttpResponse<String> response)throws Exception{return (java.util.List<?>)json(response).get("items");}
    java.time.Instant scheduled(AccessCase c){return jdbc.sql("SELECT (snapshot->>'sessionStart')::timestamptz FROM cinenest_booking.booking_revision WHERE booking_id=:b ORDER BY revision DESC LIMIT 1").param("b",c.booking()).query((rs,n)->rs.getTimestamp(1).toInstant()).single();}
    String interval(java.time.Instant from,java.time.Instant to){return "?from="+encoded(from)+"&to="+encoded(to);}
    long readAudits(String outcome){return jdbc.sql("SELECT count(*) FROM cinenest_booking.staff_booking_read_audit WHERE outcome=:o").param("o",outcome).query(Long.class).single();}
    @Test void staffBookingAuthorizedListAndDetailAreMinimalAndCorrelated()throws Exception{
      var c=accessCase();grantTo(STAFF,VA,"booking.synthetic.read");var list=c.staff().get(staffBookings(VA));assertThat(staffItems(list)).hasSize(1);var first=(Map<?,?>)staffItems(list).getFirst();assertThat(first.get("bookingId")).isEqualTo(c.booking().toString());assertThat(first.get("state")).isEqualTo("SIMULATED_CONFIRMED");assertThat(first.get("realBooking")).isEqualTo(false);var detail=c.staff().get(staffBooking(c));assertThat(json(detail).get("booking")).isEqualTo(first);assertThat(detail.headers().firstValue("Cache-Control").orElseThrow()).contains("private","no-store");String correlation=detail.headers().firstValue("X-Correlation-ID").orElseThrow();assertThat(jdbc.sql("SELECT actor_id FROM cinenest_booking.staff_booking_read_audit WHERE correlation_id=:c").param("c",UUID.fromString(correlation)).query(UUID.class).single()).isEqualTo(STAFF);assertThat(readAudits("ALLOW")).isEqualTo(2);
      assertThat(detail.body()).doesNotContain("quoteId","quote_hash","owner_id","requestId","receipt","evidence","token","credential","amountMinor",A.toString());
    }
    @Test void staffBookingFinanceRosterGenericAndOwnershipCannotSubstitutePermission()throws Exception{
      var c=accessCase();grantTo(STAFF,VA,"guest.synthetic.read");for(Browser b:java.util.List.of(c.staff(),c.customer(),c.allocator())){assertThat(b.get(staffBookings(VA)).statusCode()).isEqualTo(403);assertThat(b.get(staffBooking(c)).statusCode()).isEqualTo(403);}assertThat(readAudits("DENY")).isEqualTo(6);assertThat(c.staff().get("/api/bookings/"+c.booking()).statusCode()).isEqualTo(200);
    }
    @Test void staffBookingWrongVenueAndStitchedGrantsAreDenied()throws Exception{
      var c=accessCase();grantTo(STAFF,VB,"booking.synthetic.read");assertThat(c.staff().get(staffBookings(VA)).statusCode()).isEqualTo(403);assertThat(c.staff().get(staffBooking(c)).statusCode()).isEqualTo(403);assertThat(staffItems(c.staff().get(staffBookings(VB)))).isEmpty();var wrong=c.staff().get(staffBookings(VB)+"/"+c.booking());var missing=c.staff().get(staffBookings(VB)+"/"+UUID.randomUUID());assertThat(wrong.statusCode()).isEqualTo(404);assertThat(wrong.body()).isEqualTo(missing.body());
    }
    @Test void staffBookingRevocationAndExpiryApplyOnNextRead()throws Exception{
      var c=accessCase();UUID g=grantTo(STAFF,VA,"booking.synthetic.read");json(c.staff().get(staffBooking(c)));jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE grant_id=:g").param("g",g).update();assertThat(c.staff().get(staffBooking(c)).statusCode()).isEqualTo(403);jdbc.sql("UPDATE cinenest_identity.access_grant SET state='ACTIVE',valid_until=clock_timestamp()-INTERVAL '1 second',valid_from=clock_timestamp()-INTERVAL '1 hour' WHERE grant_id=:g").param("g",g).update();assertThat(c.staff().get(staffBookings(VA)).statusCode()).isEqualTo(403);
    }
    @Test void staffBookingSuspendedAndUnauthenticatedSessionsFail()throws Exception{
      var c=accessCase();grantTo(STAFF,VA,"booking.synthetic.read");assertThat(client.send(HttpRequest.newBuilder(URI.create(base()+staffBookings(VA))).GET().build(),HttpResponse.BodyHandlers.ofString()).statusCode()).isEqualTo(401);jdbc.sql("UPDATE cinenest_identity.account SET eligibility='SUSPENDED' WHERE account_id=:a").param("a",STAFF).update();assertThat(c.staff().get(staffBookings(VA)).statusCode()).isIn(401,403);
    }
    @Test void staffBookingMissingAndMalformedReferencesAreSafeAndAudited()throws Exception{
      var b=signedIn("staff");grantTo(STAFF,VA,"booking.synthetic.read");assertThat(b.get(staffBookings(VA)+"/"+UUID.randomUUID()).statusCode()).isEqualTo(404);assertThat(b.get(staffBookings(VA)+"/not-a-uuid").statusCode()).isEqualTo(400);assertThat(b.get(staffBookings(VA)+"?reference=1-1-1-1-1").statusCode()).isEqualTo(400);assertThat(readAudits("DENY")).isEqualTo(3);
    }
    @Test void staffBookingExactReferenceSearchAndEmptyListAudits()throws Exception{
      var c=accessCase();grantTo(STAFF,VA,"booking.synthetic.read");assertThat(staffItems(c.staff().get(staffBookings(VA)+"?reference="+c.booking()))).hasSize(1);assertThat(staffItems(c.staff().get(staffBookings(VA)+"?reference="+UUID.randomUUID()))).isEmpty();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.staff_booking_read_audit WHERE reason_code='EMPTY' AND actor_id=:a AND venue_id=:v").param("a",STAFF).param("v",VA).query(Integer.class).single()).isEqualTo(1);
    }
    @Test void staffBookingApprovedInclusiveExclusiveElapsedDateBoundaries()throws Exception{
      var c=accessCase();grantTo(STAFF,VA,"booking.synthetic.read");var start=scheduled(c);assertThat(staffItems(c.staff().get(staffBookings(VA)+interval(start,start.plusSeconds(1))))).hasSize(1);assertThat(staffItems(c.staff().get(staffBookings(VA)+interval(start.minusSeconds(1),start)))).isEmpty();assertThat(staffItems(c.staff().get(staffBookings(VA)+interval(start,start.plus(java.time.Duration.ofDays(31)))))).hasSize(1);assertThat(c.staff().get(staffBookings(VA)+interval(start,start.plus(java.time.Duration.ofDays(31)).plusNanos(1))).statusCode()).isEqualTo(400);
      String offset=start.atOffset(java.time.ZoneOffset.ofHoursMinutes(5,30)).toString();assertThat(staffItems(c.staff().get(staffBookings(VA)+"?from="+encoded(offset)+"&to="+encoded(start.plusSeconds(1))))).hasSize(1);
      assertThat(staffItems(c.staff().get(staffBookings(VA)+interval(start.plusNanos(1),start.plusSeconds(1))))).isEmpty();assertThat(staffItems(c.staff().get(staffBookings(VA)+interval(start.minusSeconds(1),start.plusNanos(1))))).hasSize(1);
    }
    @ParameterizedTest @ValueSource(strings={"?from=2026-10-01T00:00:00Z","?to=2026-10-01T00:00:00Z","?from=invalid&to=invalid","?from=2026-10-01T00:00:00&to=2026-10-02T00:00:00Z","?from=2026-10-02T00:00:00Z&to=2026-10-01T00:00:00Z","?from=2026-10-01T00:00:00Z&to=2026-10-01T00:00:00Z","?page=0&page=1","?size=26","?size=0","?page=-1","?page=10001","?sort=owner","?owner=private","?reference=","?size=10&size=10","?from=2026-10-01T00:00:00Z&to=2026-10-02T00:00:00Z&from=2026-10-01T00:00:00Z"})
    void staffBookingInvalidUnknownAndRepeatedFiltersAreRejected(String query)throws Exception{var b=signedIn("staff");grantTo(STAFF,VA,"booking.synthetic.read");assertThat(b.get(staffBookings(VA)+query).statusCode()).isEqualTo(400);assertThat(readAudits("DENY")).isEqualTo(1);}
    @Test void staffBookingEmptyWithoutImplicitDateRangeIsBounded()throws Exception{var b=signedIn("staff");grantTo(STAFF,VA,"booking.synthetic.read");var r=json(b.get(staffBookings(VA)));assertThat((java.util.List<?>)r.get("items")).isEmpty();assertThat(r).containsEntry("page",0L).containsEntry("size",10L).containsEntry("hasNext",false);assertThat(jdbc.sql("SELECT reason_code FROM cinenest_booking.staff_booking_read_audit").query(String.class).single()).isEqualTo("EMPTY");}
    @Test void staffBookingReadAuditIsAppendOnlyAndSchemaConstrained()throws Exception{var b=signedIn("staff");grantTo(STAFF,VA,"booking.synthetic.read");json(b.get(staffBookings(VA)));assertThatThrownBy(()->jdbc.sql("UPDATE cinenest_booking.staff_booking_read_audit SET outcome='DENY'").update()).isInstanceOf(DataAccessException.class);assertThatThrownBy(()->jdbc.sql("DELETE FROM cinenest_booking.staff_booking_read_audit").update()).isInstanceOf(DataAccessException.class);assertThatThrownBy(()->jdbc.sql("INSERT INTO cinenest_booking.staff_booking_read_audit(event_id,action,outcome,reason_code,correlation_id) VALUES(gen_random_uuid(),'LIST','ALLOW','EMPTY',gen_random_uuid())").update()).isInstanceOf(DataAccessException.class);}
    @Test void staffBookingAuditFailureFailsClosedAndDenialSurvivesRollback()throws Exception{
      var b=signedIn("staff");assertThat(b.get(staffBookings(VA)).statusCode()).isEqualTo(403);assertThat(readAudits("DENY")).isEqualTo(1);grantTo(STAFF,VA,"booking.synthetic.read");jdbc.sql("ALTER TABLE cinenest_booking.staff_booking_read_audit ADD CONSTRAINT test_staff_audit_failure CHECK(outcome<>'ALLOW')").update();try{var r=b.get(staffBookings(VA));assertThat(r.statusCode()).isEqualTo(503);assertThat(r.body()).doesNotContain("items");assertThat(readAudits("DENY")).isEqualTo(2);}finally{jdbc.sql("ALTER TABLE cinenest_booking.staff_booking_read_audit DROP CONSTRAINT test_staff_audit_failure").update();}
      jdbc.sql("ALTER TABLE cinenest_booking.staff_booking_read_audit ADD CONSTRAINT test_staff_deny_failure CHECK(reason_code<>'INVALID_REQUEST')").update();try{assertThat(b.get(staffBookings(VA)+"?size=0").statusCode()).isEqualTo(503);}finally{jdbc.sql("ALTER TABLE cinenest_booking.staff_booking_read_audit DROP CONSTRAINT test_staff_deny_failure").update();}
    }
    @Test void staffBookingDoesNotChangeBusinessRecordsOrCustomerFinanceReads()throws Exception{
      var c=accessCase();String before=jdbc.sql("SELECT jsonb_agg(to_jsonb(b))::text FROM cinenest_booking.booking b").query(String.class).single();String funds=jdbc.sql("SELECT jsonb_agg(to_jsonb(a))::text FROM cinenest_payments.payment_allocation a").query(String.class).single();var customer=c.customer().get("/api/bookings").body();var finance=c.staff().get("/api/bookings/"+c.booking()).body();grantTo(STAFF,VA,"booking.synthetic.read");json(c.staff().get(staffBookings(VA)));json(c.staff().get(staffBooking(c)));assertThat(jdbc.sql("SELECT jsonb_agg(to_jsonb(b))::text FROM cinenest_booking.booking b").query(String.class).single()).isEqualTo(before);assertThat(jdbc.sql("SELECT jsonb_agg(to_jsonb(a))::text FROM cinenest_payments.payment_allocation a").query(String.class).single()).isEqualTo(funds);assertThat((java.util.List<?>)json(c.customer().get("/api/bookings")).get("items")).hasSize(1);assertThat(json(c.staff().get("/api/bookings/"+c.booking())).get("purchase")).isEqualTo(JSONObjectUtils.parse(finance).get("purchase"));assertThat(write(c.staff(),"POST",staffBooking(c),"{}").statusCode()).isEqualTo(403);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_access.access_credential").query(Integer.class).single()).isZero();
    }
    void staffBookingSeed(AccessCase c,UUID booking,UUID venue,UUID owner,java.time.Instant start){
      UUID block=UUID.randomUUID(),hold=UUID.randomUUID();
      jdbc.sql("INSERT INTO cinenest_booking.inventory_block SELECT :block,:venue,room_id,:start,:end,0,:end,FALSE,'CONFIRMED',0 FROM cinenest_booking.inventory_block WHERE block_id=(SELECT block_id FROM cinenest_booking.reservation_hold WHERE hold_id=(SELECT hold_id FROM cinenest_booking.booking WHERE booking_id=:b))").param("block",block).param("venue",venue).param("start",start.atOffset(java.time.ZoneOffset.UTC)).param("end",start.plusSeconds(10800).atOffset(java.time.ZoneOffset.UTC)).param("b",c.booking()).update();
      jdbc.sql("INSERT INTO cinenest_booking.reservation_hold SELECT :hold,:owner,:block,policy_id,guests,configuration,timezone,minimum_policy_ids,created_at,expires_at,'RELEASED',revision FROM cinenest_booking.reservation_hold WHERE hold_id=(SELECT hold_id FROM cinenest_booking.booking WHERE booking_id=:b)").param("hold",hold).param("owner",owner).param("block",block).param("b",c.booking()).update();
      jdbc.sql("INSERT INTO cinenest_booking.booking VALUES(:id,:request,:hold,:owner,:venue,'SIMULATED_CONFIRMED',TRUE,clock_timestamp())").param("id",booking).param("request",UUID.randomUUID()).param("hold",hold).param("owner",owner).param("venue",venue).update();
      jdbc.sql("INSERT INTO cinenest_booking.booking_revision SELECT :id,revision,quote_id,quote_revision,quote_hash,amount_minor,currency,snapshot||jsonb_build_object('sessionStart',:start::text,'sessionEnd',:end::text) FROM cinenest_booking.booking_revision WHERE booking_id=:b ORDER BY revision DESC LIMIT 1").param("id",booking).param("start",start.toString()).param("end",start.plusSeconds(10800).toString()).param("b",c.booking()).update();
    }
    @Test void staffBookingPaginationHasStableTieBreakAndNoOtherVenueRows()throws Exception{
      var c=accessCase();grantTo(STAFF,VA,"booking.synthetic.read");var start=scheduled(c);UUID low=UUID.fromString("00000000-0000-0000-0000-000000000000"),high=UUID.fromString("ffffffff-ffff-ffff-ffff-ffffffffffff");staffBookingSeed(c,low,VA,B,start);staffBookingSeed(c,high,VA,B,start);staffBookingSeed(c,UUID.randomUUID(),VB,B,start);
      var p0=json(c.staff().get(staffBookings(VA)+"?size=1&page=0"));var p1=json(c.staff().get(staffBookings(VA)+"?size=1&page=1"));var p2=json(c.staff().get(staffBookings(VA)+"?size=1&page=2"));assertThat(((Map<?,?>)((java.util.List<?>)p0.get("items")).getFirst()).get("bookingId")).isEqualTo(high.toString());assertThat(((Map<?,?>)((java.util.List<?>)p1.get("items")).getFirst()).get("bookingId")).isEqualTo(c.booking().toString());assertThat(((Map<?,?>)((java.util.List<?>)p2.get("items")).getFirst()).get("bookingId")).isEqualTo(low.toString());assertThat(p0.get("hasNext")).isEqualTo(true);assertThat(p2.get("hasNext")).isEqualTo(false);assertThat((java.util.List<?>)json(c.staff().get(staffBookings(VA)+"?size=1&page=3")).get("items")).isEmpty();assertThat((java.util.List<?>)json(c.staff().get(staffBookings(VA)+"?size=1&page=0")).get("items")).isEqualTo(p0.get("items"));
    }
    @Test void staffBookingV18ToV19UpgradePreservesSourceAndRepeats()throws Exception{
      String url=environment.getRequiredProperty("spring.datasource.url"),user=environment.getRequiredProperty("spring.datasource.username"),password=environment.getRequiredProperty("spring.datasource.password"),database="staff_read_upgrade_"+UUID.randomUUID().toString().replace("-","");String target=url.substring(0,url.lastIndexOf('/')+1)+database;
      try(var c=DriverManager.getConnection(url,user,password);var sql=c.createStatement()){sql.execute("CREATE DATABASE "+database);}try{Flyway.configure().dataSource(target,user,password).target("18").load().migrate();try(var c=DriverManager.getConnection(target,user,password);var sql=c.createStatement()){sql.execute("INSERT INTO cinenest_rooms.venue(venue_id,code,display_name,timezone) VALUES('00000000-0000-4000-8000-000000000001','KEEP','Retained V18','Asia/Colombo')");sql.execute("INSERT INTO cinenest_booking.hold_policy VALUES('00000000-0000-4000-8000-000000000002',600,10,60,'SYNTHETIC upgrade',clock_timestamp())");sql.execute("INSERT INTO cinenest_booking.inventory_block VALUES('00000000-0000-4000-8000-000000000003','00000000-0000-4000-8000-000000000001','00000000-0000-4000-8000-000000000004','2026-10-21T00:00:00Z','2026-10-21T03:00:00Z',0,'2026-10-21T03:00:00Z',FALSE,'CONFIRMED',0)");sql.execute("INSERT INTO cinenest_booking.reservation_hold VALUES('00000000-0000-4000-8000-000000000005','00000000-0000-4000-8000-000000000006','00000000-0000-4000-8000-000000000003','00000000-0000-4000-8000-000000000002',4,'SYNTHETIC','Asia/Colombo','SYNTHETIC',clock_timestamp(),clock_timestamp()+INTERVAL '1 hour','RELEASED',0)");sql.execute("INSERT INTO cinenest_booking.booking VALUES('00000000-0000-4000-8000-000000000007','00000000-0000-4000-8000-000000000008','00000000-0000-4000-8000-000000000005','00000000-0000-4000-8000-000000000006','00000000-0000-4000-8000-000000000001','SIMULATED_CONFIRMED',TRUE,clock_timestamp())");sql.execute("INSERT INTO cinenest_booking.booking_revision VALUES('00000000-0000-4000-8000-000000000007',1,'00000000-0000-4000-8000-000000000009',1,repeat('a',64),10000,'LKR','{\"synthetic\":true,\"commercialIssuance\":false,\"marker\":\"SYNTHETIC-RETAINED-V18\"}')");}var f=Flyway.configure().dataSource(target,user,password).target("19").load();assertThat(f.migrate().migrationsExecuted).isEqualTo(1);assertThat(f.migrate().migrationsExecuted).isZero();f.validate();try(var c=DriverManager.getConnection(target,user,password);var sql=c.createStatement();var rows=sql.executeQuery("SELECT display_name FROM cinenest_rooms.venue")){assertThat(rows.next()).isTrue();assertThat(rows.getString(1)).isEqualTo("Retained V18");try(var retained=sql.executeQuery("SELECT snapshot->>'marker' FROM cinenest_booking.booking_revision")){assertThat(retained.next()).isTrue();assertThat(retained.getString(1)).isEqualTo("SYNTHETIC-RETAINED-V18");}}}finally{try(var c=DriverManager.getConnection(url,user,password);var sql=c.createStatement()){sql.execute("DROP DATABASE "+database+" WITH (FORCE)");}}
    }

    String bookingRefunds(AccessCase c){return "/api/admin/venues/"+VA+"/bookings/"+c.booking()+"/refunds";}
    Map<String,Object> bookingRefund(AccessCase c)throws Exception{
      var current=json(c.customer().get(bankPath(c.request())));var b=financial(((Number)current.get("revision")).longValue());
      b.put("creditId",c.credit().get("id"));b.put("amountMinor","100");b.put("currency","LKR");
      return json(write(c.customer(),"POST",bankPath(c.request())+"/refunds",JSONObjectUtils.toJSONString(b)));
    }
    @Test void bookingRefundReadRequiresIndependentPermissionAndReturnsAuthoritativeEmpty()throws Exception{
      var c=accessCase();grantTo(STAFF,VA,"booking.synthetic.read");assertThat(c.staff().get(bookingRefunds(c)).statusCode()).isEqualTo(403);
      grantTo(STAFF,VA,"refund.synthetic.read");var response=c.staff().get(bookingRefunds(c));var d=json(response);
      assertThat(response.headers().firstValue("Cache-Control").orElseThrow()).contains("no-store");
      assertThat(d.get("bookingId")).isEqualTo(c.booking().toString());assertThat(d.get("originatingRequestId")).isEqualTo(c.request().get("id"));
      assertThat(d.get("bookingRevision")).isEqualTo(1L);assertThat(customerItems(response)).isEmpty();assertThat(d.get("realRepayment")).isEqualTo(false);
      assertThat(c.allocator().get(bookingRefunds(c)).statusCode()).isEqualTo(403);
    }
    @Test void bookingRefundReadRejectsOtherVenueAndSelfGrantStitching()throws Exception{
      var c=accessCase();grantTo(STAFF,VB,"refund.synthetic.read");grantTo(STAFF,VA,"booking.synthetic.read");
      grant("refund.synthetic.read","SELF",null);
      assertThat(c.staff().get(bookingRefunds(c)).statusCode()).isEqualTo(403);assertThat(c.customer().get(bookingRefunds(c)).statusCode()).isEqualTo(403);
      assertThat(c.staff().get(bookingRefunds(c).replace(VA.toString(),VB.toString())).statusCode()).isEqualTo(404);
    }
    @Test void bookingRefundReadRevocationExpirySuspensionAndSessions()throws Exception{
      var c=accessCase();UUID g=grantTo(STAFF,VA,"refund.synthetic.read");json(c.staff().get(bookingRefunds(c)));
      jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE grant_id=:g").param("g",g).update();assertThat(c.staff().get(bookingRefunds(c)).statusCode()).isEqualTo(403);
      jdbc.sql("UPDATE cinenest_identity.access_grant SET state='ACTIVE',valid_until=clock_timestamp()-INTERVAL '1 second',valid_from=clock_timestamp()-INTERVAL '1 hour' WHERE grant_id=:g").param("g",g).update();assertThat(c.staff().get(bookingRefunds(c)).statusCode()).isEqualTo(403);
      grantTo(STAFF,VA,"refund.synthetic.read");jdbc.sql("UPDATE cinenest_identity.account SET eligibility='SUSPENDED' WHERE account_id=:a").param("a",STAFF).update();assertThat(c.staff().get(bookingRefunds(c)).statusCode()).isIn(401,403);
      assertThat(new Browser().get(bookingRefunds(c)).statusCode()).isEqualTo(401);
    }
    @Test void bookingRefundReadMissingMalformedAndPageBounds()throws Exception{
      var c=accessCase();grantTo(STAFF,VA,"refund.synthetic.read");
      assertThat(c.staff().get(bookingRefunds(c).replace(c.booking().toString(),UUID.randomUUID().toString())).statusCode()).isEqualTo(404);
      assertThat(c.staff().get(bookingRefunds(c).replace(c.booking().toString(),"invalid")).statusCode()).isEqualTo(400);
      for(String q:java.util.List.of("?page=-1","?size=26","?size=0","?page=x","?page=10001"))assertThat(c.staff().get(bookingRefunds(c)+q).statusCode()).isEqualTo(400);
    }
    @Test void bookingRefundReadUsesExactRequestAndPaginatesBeyondVenueQueueLimit()throws Exception{
      var c=accessCase();grantTo(STAFF,VA,"refund.synthetic.read");var first=bookingRefund(c);
      for(int i=0;i<105;i++)jdbc.sql("INSERT INTO cinenest_payments.refund_obligation SELECT :id,credit_id,request_id,owner_id,venue_id,amount_minor,currency,policy_hash,policy_snapshot,'REQUESTED',0,NULL,clock_timestamp(),true FROM cinenest_payments.refund_obligation WHERE refund_id=:r").param("id",UUID.randomUUID()).param("r",UUID.fromString(first.get("id").toString())).update();
      jdbc.sql("INSERT INTO cinenest_payments.refund_work(refund_id,state) SELECT refund_id,'REVIEW_REQUIRED' FROM cinenest_payments.refund_obligation ON CONFLICT DO NOTHING").update();
      var seen=new java.util.HashSet<String>();for(int p=0;p<5;p++){var response=c.staff().get(bookingRefunds(c)+"?page="+p+"&size=25");var d=json(response);for(var row:customerItems(response))assertThat(seen.add(row.get("id").toString())).isTrue();assertThat(d.get("hasNext")).isEqualTo(p<4);}
      assertThat(seen).hasSize(106);assertThat(customerItems(c.staff().get(bookingRefunds(c)+"?page=5&size=25"))).isEmpty();
    }
    @Test void bookingRefundReadPreservesAmendedFundingLineage()throws Exception{
      var c=accessCase();grantTo(STAFF,VA,"refund.synthetic.read");bookingRefund(c);var a=proposedAmendment(c);
      json(write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/confirm",JSONObjectUtils.toJSONString(amendmentCommand(a))));
      var d=json(c.staff().get(bookingRefunds(c)));assertThat(d.get("bookingRevision")).isEqualTo(2L);assertThat(d.get("originatingRequestId")).isEqualTo(c.request().get("id"));assertThat((java.util.List<?>)d.get("items")).hasSize(1);
    }
    @Test void bookingRefundReadRedactsPrivateDataAndNeverMutatesDomain()throws Exception{
      var c=accessCase();grantTo(STAFF,VA,"refund.synthetic.read");bookingRefund(c);
      String before=jdbc.sql("SELECT jsonb_agg(to_jsonb(r))::text FROM cinenest_payments.refund_obligation r").query(String.class).single();
      String booking=jdbc.sql("SELECT jsonb_agg(to_jsonb(b))::text FROM cinenest_booking.booking b").query(String.class).single();
      String allocations=jdbc.sql("SELECT jsonb_agg(to_jsonb(a))::text FROM cinenest_payments.payment_allocation a").query(String.class).single();
      var response=c.staff().get(bookingRefunds(c));var row=customerItems(response).getFirst();assertThat(row.keySet()).containsExactlyInAnyOrder("id","revision","state","resolution","amountMinor","currency","destinationVerified","attempts");
      assertThat(row.get("amountMinor")).isEqualTo("100");assertThat(response.body()).doesNotContain("destinationReference","fixture","manifest","actor","owner","creditId","availableMinor","actions","snapshot","hash","evidenceId");
      assertThat(jdbc.sql("SELECT jsonb_agg(to_jsonb(r))::text FROM cinenest_payments.refund_obligation r").query(String.class).single()).isEqualTo(before);
      assertThat(jdbc.sql("SELECT jsonb_agg(to_jsonb(b))::text FROM cinenest_booking.booking b").query(String.class).single()).isEqualTo(booking);
      assertThat(jdbc.sql("SELECT jsonb_agg(to_jsonb(a))::text FROM cinenest_payments.payment_allocation a").query(String.class).single()).isEqualTo(allocations);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_access.access_credential").query(Integer.class).single()).isZero();
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_audit WHERE action='REFUND_BOOKING_READ' AND actor_id=:a").param("a",STAFF).query(Integer.class).single()).isEqualTo(1);
    }
    @Test void bookingRefundReadMandatoryAuditFailsClosed()throws Exception{
      var c=accessCase();grantTo(STAFF,VA,"refund.synthetic.read");
      jdbc.sql("ALTER TABLE cinenest_payments.bank_audit ADD CONSTRAINT test_booking_refund_read CHECK(action<>'REFUND_BOOKING_READ')").update();
      try{var r=c.staff().get(bookingRefunds(c));assertThat(r.statusCode()).isEqualTo(503);assertThat(r.body()).doesNotContain(c.booking().toString(),c.request().get("id").toString());}
      finally{jdbc.sql("ALTER TABLE cinenest_payments.bank_audit DROP CONSTRAINT test_booking_refund_read").update();}
    }

    RefundCase bookedRefundCase(AccessCase c)throws Exception{
      for(UUID who:java.util.List.of(STAFF,B))for(String permission:java.util.List.of("refund.synthetic.read","refund.synthetic.review","refund.synthetic.destination.verify","refund.synthetic.approve","refund.synthetic.execute","refund.synthetic.reconcile"))grantTo(who,VA,permission);
      return new RefundCase(c.customer(),c.staff(),c.allocator(),c.request(),c.credit(),bookingRefund(c));
    }
    @Test void bookingRefundReadDistinguishesApprovalUnknownFailureAndSyntheticCompletion()throws Exception{
      var c=accessCase();var f=bookedRefundCase(c);var r=approveRefund(f);
      assertThat(customerItems(c.staff().get(bookingRefunds(c))).getFirst().get("state")).isEqualTo("APPROVED");
      r=refundWrite(f.executor(),r,"/attempts",Map.of());r=outgoing(f,r,"SYNTHETIC-UNKNOWN");
      var observed=customerItems(c.staff().get(bookingRefunds(c))).getFirst();assertThat(observed.get("state")).isEqualTo("UNKNOWN_RECONCILIATION_REQUIRED");assertThat(observed.get("resolution")).isEqualTo("RECONCILIATION_REQUIRED");
      assertThat(write(f.executor(),"POST",refundRoot(r)+"/attempts",JSONObjectUtils.toJSONString(financial(((Number)r.get("revision")).longValue()))).statusCode()).isEqualTo(409);
      r=reconcileRefund(f,r,"SYNTHETIC-FAILED");assertThat(customerItems(c.staff().get(bookingRefunds(c))).getFirst().get("state")).isEqualTo("FAILED_CONFIRMED");
      r=refundWrite(f.executor(),r,"/attempts",Map.of());r=outgoing(f,r,"SYNTHETIC-CONFIRMED");
      observed=customerItems(c.staff().get(bookingRefunds(c))).getFirst();assertThat(observed.get("state")).isEqualTo("SIMULATED_CONFIRMED");assertThat((java.util.List<?>)observed.get("attempts")).hasSize(2);
      assertThat(c.staff().get(bookingRefunds(c)).body()).doesNotContain("SYNTHETIC-PAYER","executor","fixture","manifest","availableMinor","permittedActions");
    }
    @Test void bookingRefundReadConcurrentApprovalAndReconciliationRemainCoherent()throws Exception{
      var c=accessCase();var f=bookedRefundCase(c);
      try(var pool=java.util.concurrent.Executors.newFixedThreadPool(2)){
       var read=pool.submit(()->c.staff().get(bookingRefunds(c)));var approve=pool.submit(()->approveRefund(f));
       var response=read.get(15,java.util.concurrent.TimeUnit.SECONDS);assertThat(response.statusCode()).isIn(200,409,503);
       if(response.statusCode()==200)assertThat(customerItems(response).getFirst().get("state")).isIn("REQUESTED","UNDER_REVIEW","APPROVED");
       var r=approve.get(15,java.util.concurrent.TimeUnit.SECONDS);r=refundWrite(f.executor(),r,"/attempts",Map.of());r=outgoing(f,r,"SYNTHETIC-UNKNOWN");final var unknown=r;
       var again=pool.submit(()->c.staff().get(bookingRefunds(c)));var reconcile=pool.submit(()->reconcileRefund(f,unknown,"SYNTHETIC-CONFIRMED"));
       response=again.get(15,java.util.concurrent.TimeUnit.SECONDS);assertThat(response.statusCode()).isIn(200,409,503);
       if(response.statusCode()==200){var item=customerItems(response).getFirst();assertThat(item.get("state")).isIn("UNKNOWN_RECONCILIATION_REQUIRED","SIMULATED_CONFIRMED");if(item.get("state").equals("SIMULATED_CONFIRMED"))assertThat(item.get("resolution")).isEqualTo("COMPLETE");else assertThat(item.get("resolution")).isIn("RECONCILIATION_REQUIRED","OUTGOING_VERIFICATION_REQUIRED");}
       reconcile.get(15,java.util.concurrent.TimeUnit.SECONDS);
      }
    }
    @Test void bookingRefundReadConcurrentAmendmentRetainsOriginAndObservedRevision()throws Exception{
      var c=accessCase();grantTo(STAFF,VA,"refund.synthetic.read");bookingRefund(c);var a=proposedAmendment(c);
      try(var pool=java.util.concurrent.Executors.newFixedThreadPool(2)){
       var read=pool.submit(()->c.staff().get(bookingRefunds(c)));var confirm=pool.submit(()->write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/confirm",JSONObjectUtils.toJSONString(amendmentCommand(a))));
       var response=read.get(15,java.util.concurrent.TimeUnit.SECONDS);assertThat(response.statusCode()).isIn(200,409,503);if(response.statusCode()==200){var d=json(response);assertThat(d.get("bookingRevision")).isIn(1L,2L);assertThat(d.get("originatingRequestId")).isEqualTo(c.request().get("id"));}
       assertThat(confirm.get(15,java.util.concurrent.TimeUnit.SECONDS).statusCode()).isEqualTo(200);
       assertThat(json(c.staff().get(bookingRefunds(c))).get("bookingRevision")).isEqualTo(2L);
      }
    }
    @Test void bookingRefundReadExpiredSessionDoesNotReturnFinancialContext()throws Exception{
      var c=accessCase();grantTo(STAFF,VA,"refund.synthetic.read");json(c.staff().get(bookingRefunds(c)));
      jdbc.sql("UPDATE cinenest_identity.http_session SET expiry_time=0,last_access_time=0").update();var response=c.staff().get(bookingRefunds(c));assertThat(response.statusCode()).isEqualTo(401);assertThat(response.body()).doesNotContain(c.booking().toString());
    }

    String bookingOperations(AccessCase c){return "/api/admin/venues/"+VA+"/bookings/"+c.booking()+"/operations/cases";}
    Map<String,Object> bookingOperationsCase(AccessCase c)throws Exception{var b=opsBody(Map.of());b.put("roomId",RID.toString());b.put("bookingId",c.booking().toString());return json(write(c.staff(),"POST",ops(),JSONObjectUtils.toJSONString(b)));}
    @Test void bookingOperationsReadNeedsIndependentCurrentVenueGrant()throws Exception{
      var c=accessCase();grantTo(STAFF,VA,"booking.synthetic.read");assertThat(c.staff().get(bookingOperations(c)).statusCode()).isEqualTo(403);
      grantTo(STAFF,VA,"refund.synthetic.read");assertThat(c.staff().get(bookingOperations(c)).statusCode()).isEqualTo(403);
      grantTo(STAFF,VA,"operations.synthetic.read");var response=c.staff().get(bookingOperations(c));var d=json(response);assertThat(response.headers().firstValue("Cache-Control").orElseThrow()).contains("no-store");
      assertThat(d.get("bookingId")).isEqualTo(c.booking().toString());assertThat(d.get("currentBookingRevision")).isEqualTo(1L);assertThat(d.get("occupancy")).isEqualTo("UNKNOWN");assertThat(d.get("readiness")).isEqualTo("UNVERIFIED");assertThat(d.get("inventoryChanged")).isEqualTo(false);assertThat(customerItems(response)).isEmpty();
    }
    @Test void bookingOperationsAccessOnlyOtherVenueSelfAndStitchedGrantsDenied()throws Exception{
      var c=accessCase();grantTo(STAFF,VA,"access.synthetic.review");assertThat(c.staff().get(bookingOperations(c)).statusCode()).isEqualTo(403);
      grantTo(STAFF,VB,"operations.synthetic.read");grantTo(STAFF,VA,"operations.synthetic.record");assertThat(c.staff().get(bookingOperations(c)).statusCode()).isEqualTo(403);
      assertThat(c.staff().get(bookingOperations(c).replace(VA.toString(),VB.toString())).statusCode()).isEqualTo(404);assertThat(c.customer().get(bookingOperations(c)).statusCode()).isEqualTo(403);
    }
    @Test void bookingOperationsRevokedExpiredSuspendedAndMissingSessionFailClosed()throws Exception{
      var c=accessCase();UUID g=grantTo(STAFF,VA,"operations.synthetic.read");json(c.staff().get(bookingOperations(c)));
      jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE grant_id=:g").param("g",g).update();assertThat(c.staff().get(bookingOperations(c)).statusCode()).isEqualTo(403);
      jdbc.sql("UPDATE cinenest_identity.access_grant SET state='ACTIVE',valid_from=clock_timestamp()-INTERVAL '1 hour',valid_until=clock_timestamp()-INTERVAL '1 second' WHERE grant_id=:g").param("g",g).update();assertThat(c.staff().get(bookingOperations(c)).statusCode()).isEqualTo(403);
      grantTo(STAFF,VA,"operations.synthetic.read");jdbc.sql("UPDATE cinenest_identity.account SET eligibility='SUSPENDED' WHERE account_id=:a").param("a",STAFF).update();assertThat(c.staff().get(bookingOperations(c)).statusCode()).isEqualTo(401);
      assertThat(new Browser().get(bookingOperations(c)).statusCode()).isEqualTo(401);
    }
    @Test void bookingOperationsExpiredSessionHidesContext()throws Exception{var c=accessCase();grantTo(STAFF,VA,"operations.synthetic.read");json(c.staff().get(bookingOperations(c)));jdbc.sql("UPDATE cinenest_identity.http_session SET expiry_time=0,last_access_time=0").update();assertThat(c.staff().get(bookingOperations(c)).statusCode()).isEqualTo(401);}
    @Test void bookingOperationsMissingMalformedAndInvalidPagesAreSanitized()throws Exception{
      var c=accessCase();grantTo(STAFF,VA,"operations.synthetic.read");assertThat(c.staff().get(bookingOperations(c).replace(c.booking().toString(),UUID.randomUUID().toString())).statusCode()).isEqualTo(404);
      assertThat(c.staff().get(bookingOperations(c).replace(c.booking().toString(),"bad")).statusCode()).isEqualTo(400);
      for(String query:java.util.List.of("?page=-1","?page=100001","?page=x"))assertThat(c.staff().get(bookingOperations(c)+query).statusCode()).isEqualTo(400);
      assertThat(customerItems(c.staff().get(bookingOperations(c)+"?page=100000"))).isEmpty();
    }
    @Test void bookingOperationsExactAssociationAndCompletePaginationBeyond100()throws Exception{
      var c=accessCase();opsGrants();var first=bookingOperationsCase(c);opsCreate(c.staff());
      for(int i=0;i<105;i++)jdbc.sql("INSERT INTO cinenest_rooms.turnover_case(case_id,venue_id,room_id,booking_id,booking_revision,state,checklist_version,checklist,created_by) SELECT :id,venue_id,room_id,booking_id,booking_revision,'OPEN',checklist_version,checklist,created_by FROM cinenest_rooms.turnover_case WHERE case_id=:source").param("id",UUID.randomUUID()).param("source",UUID.fromString(first.get("case_id").toString())).update();
      jdbc.sql("INSERT INTO cinenest_rooms.turnover_case(case_id,venue_id,room_id,booking_id,booking_revision,state,checklist_version,checklist,created_by) SELECT :id,venue_id,room_id,:other,booking_revision,'OPEN',checklist_version,checklist,created_by FROM cinenest_rooms.turnover_case WHERE case_id=:source").param("id",UUID.randomUUID()).param("other",UUID.randomUUID()).param("source",UUID.fromString(first.get("case_id").toString())).update();
      var seen=new java.util.HashSet<String>();for(int page=0;page<5;page++){var response=c.staff().get(bookingOperations(c)+"?page="+page);for(var row:customerItems(response))assertThat(seen.add(row.get("caseId").toString())).isTrue();var d=json(response);assertThat(d.get("pageSize")).isEqualTo(25L);assertThat(d.get("hasNext")).isEqualTo(page<4);}
      assertThat(seen).hasSize(106);assertThat(customerItems(c.staff().get(bookingOperations(c)+"?page=5"))).isEmpty();
    }
    @Test void bookingOperationsTimestampOverlapAndRoomEqualityNeverCreateAssociation()throws Exception{
      var c=accessCase();opsGrants();var unlinked=opsCreate(c.staff());
      jdbc.sql("INSERT INTO cinenest_rooms.turnover_case(case_id,venue_id,room_id,state,checklist_version,checklist,created_by,created_at,updated_at) SELECT :id,venue_id,room_id,'OPEN',checklist_version,checklist,created_by,:at,:at FROM cinenest_rooms.turnover_case WHERE case_id=:source").param("id",UUID.randomUUID()).param("at",scheduled(c).atOffset(java.time.ZoneOffset.UTC)).param("source",UUID.fromString(unlinked.get("case_id").toString())).update();
      var d=json(c.customer().get("/api/bookings/"+c.booking()));assertThat(customerItems(c.staff().get(bookingOperations(c)))).isEmpty();assertThat(unlinked.get("room_id")).isEqualTo(RID.toString());assertThat(d.get("revision")).isEqualTo(1L);
    }
    @Test void bookingOperationsHistoricalWindowRetainsOriginalPurchasedRevision()throws Exception{
      var c=accessCase();opsGrants();bookingOperationsCase(c);var before=customerItems(c.staff().get(bookingOperations(c))).getFirst();var a=proposedAmendment(c);
      json(write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/confirm",JSONObjectUtils.toJSONString(amendmentCommand(a))));
      var response=c.staff().get(bookingOperations(c));var d=json(response);var row=customerItems(response).getFirst();assertThat(d.get("currentBookingRevision")).isEqualTo(2L);assertThat(row.get("capturedBookingRevision")).isEqualTo(1L);assertThat(row.get("capturedSessionStart")).isEqualTo(before.get("capturedSessionStart"));assertThat(row.get("capturedSessionStart")).isNotEqualTo(d.get("currentSessionStart"));
    }
    @Test void bookingOperationsPrivacyAndAllDomainsRemainUnchanged()throws Exception{
      var c=accessCase();opsGrants();var linked=bookingOperationsCase(c);opsCommand(c.staff(),linked,"exceptions",Map.of("category","MAINTENANCE"));
      var tables=java.util.List.of("cinenest_rooms.turnover_case","cinenest_rooms.turnover_entry","cinenest_rooms.turnover_audit","cinenest_rooms.turnover_receipt","cinenest_booking.booking","cinenest_booking.booking_revision","cinenest_booking.inventory_block","cinenest_access.access_credential","cinenest_iot.command","cinenest_notifications.notification_intent");
      var snapshots=new HashMap<String,String>();for(String table:tables)snapshots.put(table,jdbc.sql("SELECT COALESCE(jsonb_agg(to_jsonb(r))::text,'[]') FROM "+table+" r").query(String.class).single());
      var response=c.staff().get(bookingOperations(c));var row=customerItems(response).getFirst();assertThat(row.keySet()).containsExactlyInAnyOrder("caseId","roomId","capturedBookingRevision","capturedSessionStart","capturedSessionEnd","caseRevision","existingCaseState","assignmentStatus","createdAt","updatedAt","recordedExceptionCategories");assertThat(row.get("recordedExceptionCategories")).isEqualTo(java.util.List.of("MAINTENANCE"));assertThat(response.body()).doesNotContain("actor","assignee_id","created_by","checklist","permittedActions","referenceId","data","secret","credential");
      for(String table:tables)assertThat(jdbc.sql("SELECT COALESCE(jsonb_agg(to_jsonb(r))::text,'[]') FROM "+table+" r").query(String.class).single()).as(table).isEqualTo(snapshots.get(table));
      assertThat(write(c.staff(),"POST",bookingOperations(c),"{}").statusCode()).isEqualTo(403);
    }
    @Test void bookingOperationsMandatoryDeniedAuditFailureIsUnavailable()throws Exception{
      var c=accessCase();jdbc.sql("ALTER TABLE cinenest_rooms.configuration_audit ADD CONSTRAINT test_ops_read_denial CHECK(action<>'DENIED')").update();
      try{var r=c.staff().get(bookingOperations(c));assertThat(r.statusCode()).isEqualTo(503);assertThat(r.body()).doesNotContain(c.booking().toString());assertThat(jdbc.sql("SELECT count(*) FROM cinenest_rooms.configuration_audit WHERE action='DENIED'").query(Integer.class).single()).isZero();}
      finally{jdbc.sql("ALTER TABLE cinenest_rooms.configuration_audit DROP CONSTRAINT test_ops_read_denial").update();}
    }
    @Test void bookingOperationsConcurrentInsertAndUpdateAreCoherent()throws Exception{
      var c=accessCase();opsGrants();var linked=bookingOperationsCase(c);
      try(var pool=java.util.concurrent.Executors.newFixedThreadPool(2)){
       var read=pool.submit(()->c.staff().get(bookingOperations(c)));var update=pool.submit(()->opsCommand(c.staff(),linked,"exceptions",Map.of("category","CLEANING")));
       var observed=read.get(15,java.util.concurrent.TimeUnit.SECONDS);assertThat(observed.statusCode()).isEqualTo(200);var row=customerItems(observed).getFirst();long rev=((Number)row.get("caseRevision")).longValue();assertThat(row.get("recordedExceptionCategories")).isEqualTo(rev==0?java.util.List.of():java.util.List.of("CLEANING"));update.get(15,java.util.concurrent.TimeUnit.SECONDS);
       var again=pool.submit(()->c.staff().get(bookingOperations(c)));var insert=pool.submit(()->bookingOperationsCase(c));assertThat(customerItems(again.get(15,java.util.concurrent.TimeUnit.SECONDS)).size()).isIn(1,2);insert.get(15,java.util.concurrent.TimeUnit.SECONDS);assertThat(customerItems(c.staff().get(bookingOperations(c)))).hasSize(2);
      }
    }
    @Test void bookingOperationsConcurrentExceptionResolutionPreservesRecordedCategory()throws Exception{
      var c=accessCase();opsGrants();var linked=opsCommand(c.staff(),bookingOperationsCase(c),"exceptions",Map.of("category","UNKNOWN_DEVICE"));var entry=(Map<?,?>)((java.util.List<?>)linked.get("entries")).getLast();
      try(var pool=java.util.concurrent.Executors.newFixedThreadPool(2)){
       var read=pool.submit(()->c.staff().get(bookingOperations(c)));var resolve=pool.submit(()->opsCommand(c.staff(),linked,"exception-resolutions",Map.of("entryId",entry.get("entry_id"))));
       var row=customerItems(read.get(15,java.util.concurrent.TimeUnit.SECONDS)).getFirst();assertThat(row.get("recordedExceptionCategories")).isEqualTo(java.util.List.of("UNKNOWN_DEVICE"));assertThat(row.get("caseRevision")).isIn(1L,2L);resolve.get(15,java.util.concurrent.TimeUnit.SECONDS);
      }
    }
    @Test void bookingOperationsConcurrentAmendmentReturnsOldNewOrConflict()throws Exception{
      var c=accessCase();opsGrants();bookingOperationsCase(c);var a=proposedAmendment(c);
      try(var pool=java.util.concurrent.Executors.newFixedThreadPool(2)){
       var read=pool.submit(()->c.staff().get(bookingOperations(c)));var amend=pool.submit(()->write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/confirm",JSONObjectUtils.toJSONString(amendmentCommand(a))));
       var observed=read.get(15,java.util.concurrent.TimeUnit.SECONDS);assertThat(observed.statusCode()).isIn(200,409);if(observed.statusCode()==200){var d=json(observed);assertThat(d.get("currentBookingRevision")).isIn(1L,2L);assertThat(customerItems(observed).getFirst().get("capturedBookingRevision")).isEqualTo(1L);}assertThat(amend.get(15,java.util.concurrent.TimeUnit.SECONDS).statusCode()).isEqualTo(200);
      }
    }
    @Test void bookingOperationsRevocationDuringQueryWaitIsRechecked()throws Exception{
      var c=accessCase();opsGrants();bookingOperationsCase(c);
      try(var connection=DriverManager.getConnection(System.getenv("CINENEST_DB_URL"),System.getenv("CINENEST_DB_USER"),System.getenv("CINENEST_DB_PASSWORD"));var pool=java.util.concurrent.Executors.newSingleThreadExecutor()){
       connection.setAutoCommit(false);try(var statement=connection.createStatement()){statement.execute("LOCK TABLE cinenest_rooms.turnover_case IN ACCESS EXCLUSIVE MODE");}
       var read=pool.submit(()->c.staff().get(bookingOperations(c)));boolean waiting=false;long deadline=System.nanoTime()+java.util.concurrent.TimeUnit.SECONDS.toNanos(5);
       while(System.nanoTime()<deadline){waiting=jdbc.sql("SELECT EXISTS(SELECT 1 FROM pg_stat_activity WHERE wait_event_type='Lock' AND query LIKE '%WITH selected AS%' AND pid<>pg_backend_pid())").query(Boolean.class).single();if(waiting)break;Thread.sleep(10);}
       try{assertThat(waiting).isTrue();jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE account_id=:a AND permission='operations.synthetic.read'").param("a",STAFF).update();connection.commit();assertThat(read.get(15,java.util.concurrent.TimeUnit.SECONDS).statusCode()).isEqualTo(403);}finally{connection.rollback();}
      }
    }

    @Test void bookingOperationsPersistedWrongRoomBindingFailsClosed()throws Exception{
      var c=accessCase();opsGrants();UUID wrongRoom=UUID.randomUUID();
      jdbc.sql("INSERT INTO cinenest_rooms.room(room_id,venue_id,code,name,capacity,enabled) VALUES(:r,:v,'CORRUPT-FIXTURE','Synthetic binding fault',5,TRUE)").param("r",wrongRoom).param("v",VA).update();
      jdbc.sql("INSERT INTO cinenest_rooms.turnover_case(case_id,venue_id,room_id,booking_id,booking_revision,state,checklist_version,checklist,created_by) VALUES(:id,:v,:r,:b,1,'OPEN','SYNTHETIC_V1','[\"SURFACES\",\"FLOOR\"]',:a)").param("id",UUID.randomUUID()).param("v",VA).param("r",wrongRoom).param("b",c.booking()).param("a",STAFF).update();
      var response=c.staff().get(bookingOperations(c));assertThat(response.statusCode()).isEqualTo(409);assertThat(response.body()).doesNotContain(wrongRoom.toString(),c.booking().toString());
    }
    @Test void bookingOperationsPersistedMissingCapturedRevisionFailsClosed()throws Exception{
      var c=accessCase();opsGrants();
      jdbc.sql("INSERT INTO cinenest_rooms.turnover_case(case_id,venue_id,room_id,booking_id,booking_revision,state,checklist_version,checklist,created_by) VALUES(:id,:v,:r,:b,999,'OPEN','SYNTHETIC_V1','[\"SURFACES\",\"FLOOR\"]',:a)").param("id",UUID.randomUUID()).param("v",VA).param("r",RID).param("b",c.booking()).param("a",STAFF).update();
      assertThat(c.staff().get(bookingOperations(c)).statusCode()).isEqualTo(409);
    }

    @Test void maintenanceImpactSnapshotKeepsConfirmationAndAmendmentAtomic()throws Exception{
      financeGrants();grant("inventory.read","VENUE",VA);var customer=signedIn("customer-a");var staff=signedIn("staff");var allocator=signedIn("customer-b");var r=bank(customer);var credit=credit(staff,"SYNTHETIC-BANK-50000");r=match(allocator,r,credit);final var request=r;String end=java.time.LocalDateTime.parse(local()).plusHours(8).toString();
      Object old=MaintenanceSnapshotSupport.body(MaintenanceSnapshotSupport.read(context,jdbc,transactions,STAFF,VA,RID,local(),end,()->{try{json(allocateCredit(allocator,request,credit,Long.parseLong(request.get("amountMinor").toString())));}catch(Exception e){throw new RuntimeException(e);}}));
      assertThat(MaintenanceSnapshotSupport.count(old,"activeHolds")).isEqualTo(1);assertThat(MaintenanceSnapshotSupport.count(old,"confirmedBlocks")).isZero();
      Object current=MaintenanceSnapshotSupport.body(MaintenanceSnapshotSupport.read(context,jdbc,transactions,STAFF,VA,RID,local(),end,()->{}));assertThat(MaintenanceSnapshotSupport.count(current,"confirmedBlocks")).isEqualTo(1);
    }
    @Test void maintenanceImpactSnapshotKeepsAmendmentReplacementCoherent()throws Exception{
      grant("inventory.read","VENUE",VA);var c=accessCase();var a=proposedAmendment(c);String end=java.time.LocalDateTime.parse(local()).plusHours(8).toString();
      Object old=MaintenanceSnapshotSupport.body(MaintenanceSnapshotSupport.read(context,jdbc,transactions,STAFF,VA,RID,local(),end,()->{try{json(write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/confirm",JSONObjectUtils.toJSONString(amendmentCommand(a))));}catch(Exception e){throw new RuntimeException(e);}}));assertThat(MaintenanceSnapshotSupport.count(old,"confirmedBlocks")).isEqualTo(1);assertThat(MaintenanceSnapshotSupport.count(old,"activeHolds")).isEqualTo(1);
      Object current=MaintenanceSnapshotSupport.body(MaintenanceSnapshotSupport.read(context,jdbc,transactions,STAFF,VA,RID,local(),end,()->{}));assertThat(MaintenanceSnapshotSupport.count(current,"confirmedBlocks")).isEqualTo(1);assertThat(MaintenanceSnapshotSupport.count(current,"activeHolds")).isZero();
    }

    String confirmationReport(UUID venue,String from,String to){return "/api/admin/venues/"+venue+"/reports/synthetic-booking-confirmations?from="+from+"&to="+to;}
    UUID confirmationFixture(UUID venue,UUID room,String at){
      UUID policy=id("confirmation-policy"),block=UUID.randomUUID(),hold=UUID.randomUUID(),booking=UUID.randomUUID();
      jdbc.sql("INSERT INTO cinenest_booking.hold_policy VALUES(:id,600,10,60,'SYNTHETIC aggregation fixture',clock_timestamp()) ON CONFLICT DO NOTHING").param("id",policy).update();
      jdbc.sql("INSERT INTO cinenest_booking.inventory_block VALUES(:id,:v,:r,'2020-01-01T00:00:00Z','2020-01-01T03:00:00Z',0,'2020-01-01T03:00:00Z',false,'CONFIRMED',0)").param("id",block).param("v",venue).param("r",room).update();
      jdbc.sql("INSERT INTO cinenest_booking.reservation_hold VALUES(:h,:o,:b,:p,1,'SYNTHETIC','Asia/Colombo','SYNTHETIC','2020-01-01T00:00:00Z','2020-01-01T00:10:00Z','CONSUMED',1)").param("h",hold).param("o",A).param("b",block).param("p",policy).update();
      jdbc.sql("INSERT INTO cinenest_booking.booking VALUES(:b,:request,:hold,:owner,:venue,'SIMULATED_CONFIRMED',true,:at)").param("b",booking).param("request",UUID.randomUUID()).param("hold",hold).param("owner",A).param("venue",venue).param("at",java.sql.Timestamp.from(java.time.Instant.parse(at))).update();
      jdbc.sql("INSERT INTO cinenest_booking.booking_revision VALUES(:b,1,:q,1,repeat('a',64),1,'LKR',CAST(:snapshot AS jsonb))").param("b",booking).param("q",UUID.randomUUID()).param("snapshot",JSONObjectUtils.toJSONString(Map.of("synthetic",true,"commercialIssuance",false,"roomId",room.toString()))).update();return booking;
    }
    @Test void confirmationReportRequiresIndependentExactVenueMembershipAndEligiblePermission()throws Exception{
      var staff=signedIn("staff");String path=confirmationReport(VA,"2026-10-01","2026-10-02");
      assertThat(new Browser().get(path).statusCode()).isEqualTo(401);
      for(String permission:java.util.List.of("booking.synthetic.read","report.bank.synthetic.read")){grant(permission,"VENUE",VA);assertThat(staff.get(path).statusCode()).isEqualTo(403);}
      grant("report.booking.synthetic.read","VENUE",VB);assertThat(staff.get(path).statusCode()).isEqualTo(403);
      UUID g=grant("report.booking.synthetic.read","VENUE",VA);assertThat(staff.get(path).statusCode()).isEqualTo(200);
      jdbc.sql("DELETE FROM cinenest_identity.account_scope WHERE account_id=:a AND venue_id=:v").param("a",STAFF).param("v",VA).update();assertThat(staff.get(path).statusCode()).isEqualTo(403);scope(STAFF,VA);
      jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE grant_id=:g").param("g",g).update();assertThat(staff.get(path).statusCode()).isEqualTo(403);
      grant("report.booking.synthetic.read","VENUE",VA);jdbc.sql("UPDATE cinenest_identity.account SET eligibility='SUSPENDED' WHERE account_id=:a").param("a",STAFF).update();assertThat(staff.get(path).statusCode()).isEqualTo(401);
    }
    @Test void confirmationReportUsesHalfOpenConfirmationCohortAndPrivateAllowlist()throws Exception{
      grant("report.booking.synthetic.read","VENUE",VA);var staff=signedIn("staff");
      confirmationFixture(VA,RID,"2026-09-30T18:29:59Z");confirmationFixture(VA,RID,"2026-09-30T18:30:00Z");confirmationFixture(VA,RID,"2026-10-01T18:29:59Z");confirmationFixture(VA,RID,"2026-10-01T18:30:00Z");confirmationFixture(VB,RID,"2026-10-01T00:00:00Z");
      var response=staff.get(confirmationReport(VA,"2026-10-01","2026-10-02"));assertThat(response.statusCode()).as(response.body()).isEqualTo(200);var data=json(response);
      assertThat(data).containsEntry("total","2").containsEntry("timezone","Asia/Colombo").containsEntry("cohortBasis","confirmed_at").containsEntry("cancellationStatistics","NOT_AVAILABLE");assertThat(response.headers().firstValue("Cache-Control")).contains("no-store");
      assertThat(response.body()).doesNotContain("owner","actor","amount","currency","quote","requestId","hold","revenue","cancellationRate");
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_confirmation_report_read_audit WHERE outcome='ALLOW' AND actor_id=:a AND requested_from='2026-10-01' AND timezone='Asia/Colombo'").param("a",STAFF).query(Integer.class).single()).isEqualTo(1);
      assertThatThrownBy(()->jdbc.sql("UPDATE cinenest_booking.booking_confirmation_report_read_audit SET reason_code='EMPTY'").update()).isInstanceOf(DataAccessException.class);
      assertThatThrownBy(()->jdbc.sql("DELETE FROM cinenest_booking.booking_confirmation_report_read_audit").update()).isInstanceOf(DataAccessException.class);
    }
    @Test void confirmationReportRejectsMalformedDuplicateExcessiveRangesAndUntrustedQueries()throws Exception{
      grant("report.booking.synthetic.read","VENUE",VA);var staff=signedIn("staff");String path=confirmationReport(VA,"2026-10-01","2026-10-02");
      for(String bad:java.util.List.of(path+"&from=2026-10-01",path+"&asOf=2020-01-01",path+"&roomId=bad",confirmationReport(VA,"2026-02-30","2026-03-02"),confirmationReport(VA,"2026-10-01","2026-11-02"),confirmationReport(VA,"2026-10-02","2026-10-02"))){assertThat(staff.get(bad).statusCode()).as(bad).isEqualTo(400);}
      assertThat(staff.get(confirmationReport(VA,"2026-10-01","2026-11-01")).statusCode()).isEqualTo(200);
      assertThat(json(staff.get(path))).containsEntry("total","0");
    }
    @Test void confirmationReportDstFoldAndGapUseLocalDayNot24Hours()throws Exception{
      grant("report.booking.synthetic.read","VENUE",VA);var staff=signedIn("staff");jdbc.sql("UPDATE cinenest_rooms.venue SET timezone='America/New_York' WHERE venue_id=:v").param("v",VA).update();
      for(String at:java.util.List.of("2026-03-08T04:59:59Z","2026-03-08T05:00:00Z","2026-03-09T03:59:59Z","2026-03-09T04:00:00Z","2026-11-01T05:30:00Z","2026-11-01T06:30:00Z"))confirmationFixture(VA,RID,at);
      assertThat(json(staff.get(confirmationReport(VA,"2026-03-08","2026-03-09")))).containsEntry("total","2");
      assertThat(json(staff.get(confirmationReport(VA,"2026-11-01","2026-11-02")))).containsEntry("total","2");
    }
    @Test void confirmationReportAuditInsertAndDeferredCommitFailurePreventDisclosure()throws Exception{
      grant("report.booking.synthetic.read","VENUE",VA);var staff=signedIn("staff");String path=confirmationReport(VA,"2026-10-01","2026-10-02");
      jdbc.sql("CREATE FUNCTION cinenest_booking.confirmation_test_fail() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.outcome='ALLOW' THEN RAISE EXCEPTION 'SYNTHETIC audit failure'; END IF; RETURN NEW; END $$").update();
      for(boolean deferred:java.util.List.of(false,true)){
       jdbc.sql(deferred?"CREATE CONSTRAINT TRIGGER confirmation_test_fail AFTER INSERT ON cinenest_booking.booking_confirmation_report_read_audit DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION cinenest_booking.confirmation_test_fail()":"CREATE TRIGGER confirmation_test_fail BEFORE INSERT ON cinenest_booking.booking_confirmation_report_read_audit FOR EACH ROW EXECUTE FUNCTION cinenest_booking.confirmation_test_fail()").update();
       try{var response=staff.get(path);assertThat(response.statusCode()).isEqualTo(503);assertThat(response.body()).doesNotContain("daily","total");assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_confirmation_report_read_audit WHERE outcome='ALLOW'").query(Integer.class).single()).isZero();}finally{jdbc.sql("DROP TRIGGER confirmation_test_fail ON cinenest_booking.booking_confirmation_report_read_audit").update();}
      }jdbc.sql("DROP FUNCTION cinenest_booking.confirmation_test_fail()").update();assertThat(staff.get(path).statusCode()).isEqualTo(200);
    }
    com.cinenest.booking.BookingConfirmationReport confirmationService(Runnable afterFacts)throws Exception{
      var clocks=context.getBean(com.cinenest.rooms.VenueReportingClock.class);com.cinenest.rooms.VenueReportingClock wrapped=v->{var zone=clocks.timezone(v);afterFacts.run();return zone;};
      var constructor=Class.forName("com.cinenest.booking.internal.BookingConfirmationReportAdapter").getDeclaredConstructors()[0];constructor.setAccessible(true);return (com.cinenest.booking.BookingConfirmationReport)constructor.newInstance(jdbc,scopedAuthorization,wrapped,transactions);
    }
    @Test void confirmationReportSnapshotDoesNotSplitConcurrentInsertionAndFreshAuthRevocationWins()throws Exception{
      UUID grant=grant("report.booking.synthetic.read","VENUE",VA);var tx=new org.springframework.transaction.support.TransactionTemplate(transactions);tx.setPropagationBehavior(org.springframework.transaction.TransactionDefinition.PROPAGATION_REQUIRES_NEW);
      var service=confirmationService(()->tx.executeWithoutResult(s->confirmationFixture(VA,RID,"2026-10-01T00:00:00Z")));
      var data=service.read(STAFF,VA,null,java.time.LocalDate.parse("2026-10-01"),java.time.LocalDate.parse("2026-10-02"),UUID.randomUUID());assertThat(data.total()).isEqualTo("0");
      assertThat(context.getBean(com.cinenest.booking.BookingConfirmationReport.class).read(STAFF,VA,null,data.from(),data.to(),UUID.randomUUID()).total()).isEqualTo("1");
      service=confirmationService(()->tx.executeWithoutResult(s->jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE grant_id=:g").param("g",grant).update()));
      var denied=service;assertThatThrownBy(()->denied.read(STAFF,VA,null,data.from(),data.to(),UUID.randomUUID())).isInstanceOf(com.cinenest.booking.BookingConfirmationReport.Unavailable.class).extracting(e->((com.cinenest.booking.BookingConfirmationReport.Unavailable)e).status).isEqualTo(403);
    }
    @Test void confirmationReportLatestAmendmentRevisionCountsOneBooking()throws Exception{
      var c=accessCase();grant("report.booking.synthetic.read","VENUE",VA);var proposal=proposedAmendment(c);json(write(c.customer(),"POST",amendments(c)+"/"+proposal.get("id")+"/confirm",JSONObjectUtils.toJSONString(amendmentCommand(proposal))));
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_revision").query(Integer.class).single()).isEqualTo(2);
      var date=java.time.LocalDate.now(java.time.ZoneId.of("Asia/Colombo"));var response=c.staff().get(confirmationReport(VA,date.toString(),date.plusDays(1).toString()));assertThat(response.statusCode()).as(response.body()).isEqualTo(200);assertThat(json(response)).containsEntry("total","1");assertThat(((java.util.List<?>)json(response).get("rooms"))).hasSize(1);
    }
    @Test void confirmationReportV21UpgradeIsAdditiveRepeatableAndUnassigned()throws Exception{
      String url=environment.getRequiredProperty("spring.datasource.url"),user=environment.getRequiredProperty("spring.datasource.username"),password=environment.getRequiredProperty("spring.datasource.password"),db="confirmation_upgrade_"+UUID.randomUUID().toString().replace("-","");String target=url.substring(0,url.lastIndexOf('/')+1)+db;
      try(var c=DriverManager.getConnection(url,user,password);var st=c.createStatement()){st.execute("CREATE DATABASE "+db);}try{
       Flyway.configure().dataSource(target,user,password).target("21").load().migrate();var f=Flyway.configure().dataSource(target,user,password).target("22").load();assertThat(f.migrate().migrationsExecuted).isEqualTo(1);f.validate();assertThat(f.migrate().migrationsExecuted).isZero();
       try(var c=DriverManager.getConnection(target,user,password);var st=c.createStatement();var rows=st.executeQuery("SELECT count(*) FROM cinenest_identity.access_grant")){assertThat(rows.next()).isTrue();assertThat(rows.getInt(1)).isZero();}
      }finally{try(var c=DriverManager.getConnection(url,user,password);var st=c.createStatement()){st.execute("DROP DATABASE "+db+" WITH (FORCE)");}}
    }

    String popularReport(UUID venue,String from,String to){return "/api/admin/venues/"+venue+"/reports/synthetic-popular-session-starts?from="+from+"&to="+to;}
    UUID popularFixture(UUID venue,UUID room,String at){
      UUID policy=id("confirmation-policy"),block=UUID.randomUUID(),hold=UUID.randomUUID(),booking=UUID.randomUUID();
      jdbc.sql("INSERT INTO cinenest_booking.hold_policy VALUES(:id,600,10,60,'SYNTHETIC aggregation fixture',clock_timestamp()) ON CONFLICT DO NOTHING").param("id",policy).update();
      jdbc.sql("INSERT INTO cinenest_booking.inventory_block VALUES(:id,:v,:r,'2020-01-01T00:00:00Z','2020-01-01T03:00:00Z',0,'2020-01-01T03:00:00Z',false,'CONFIRMED',0)").param("id",block).param("v",venue).param("r",room).update();
      jdbc.sql("INSERT INTO cinenest_booking.reservation_hold VALUES(:h,:o,:b,:p,1,'SYNTHETIC','Asia/Colombo','SYNTHETIC','2020-01-01T00:00:00Z','2020-01-01T00:10:00Z','CONSUMED',1)").param("h",hold).param("o",A).param("b",block).param("p",policy).update();
      jdbc.sql("INSERT INTO cinenest_booking.booking VALUES(:b,:request,:hold,:owner,:venue,'SIMULATED_CONFIRMED',true,:at)").param("b",booking).param("request",UUID.randomUUID()).param("hold",hold).param("owner",A).param("venue",venue).param("at",java.sql.Timestamp.from(java.time.Instant.parse("2025-01-01T00:00:00Z"))).update();
      jdbc.sql("INSERT INTO cinenest_booking.booking_revision VALUES(:b,1,:q,1,repeat('a',64),1,'LKR',CAST(:snapshot AS jsonb))").param("b",booking).param("q",UUID.randomUUID()).param("snapshot",JSONObjectUtils.toJSONString(Map.of("synthetic",true,"commercialIssuance",false,"roomId",room.toString(),"sessionStart",at))).update();return booking;
    }
    @Test void popularReportRequiresIndependentExactVenueMembershipAndEligiblePermission()throws Exception{
      var staff=signedIn("staff");String path=popularReport(VA,"2026-10-01","2026-10-02");
      assertThat(new Browser().get(path).statusCode()).isEqualTo(401);
      for(String permission:java.util.List.of("booking.synthetic.read","report.bank.synthetic.read")){grant(permission,"VENUE",VA);assertThat(staff.get(path).statusCode()).isEqualTo(403);}
      grant("report.booking.synthetic.read","VENUE",VB);assertThat(staff.get(path).statusCode()).isEqualTo(403);
      UUID g=grant("report.booking.synthetic.read","VENUE",VA);assertThat(staff.get(path).statusCode()).isEqualTo(200);
      jdbc.sql("DELETE FROM cinenest_identity.account_scope WHERE account_id=:a AND venue_id=:v").param("a",STAFF).param("v",VA).update();assertThat(staff.get(path).statusCode()).isEqualTo(403);scope(STAFF,VA);
      jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE grant_id=:g").param("g",g).update();assertThat(staff.get(path).statusCode()).isEqualTo(403);
      grant("report.booking.synthetic.read","VENUE",VA);jdbc.sql("UPDATE cinenest_identity.account SET eligibility='SUSPENDED' WHERE account_id=:a").param("a",STAFF).update();assertThat(staff.get(path).statusCode()).isEqualTo(401);
    }
    @Test void popularReportRejectsMalformedDuplicateExcessiveRangesAndUntrustedQueries()throws Exception{
      grant("report.booking.synthetic.read","VENUE",VA);var staff=signedIn("staff");String path=popularReport(VA,"2026-10-01","2026-10-02");
      for(String bad:java.util.List.of(path+"&from=2026-10-01",path+"&asOf=2020-01-01",path+"&roomId=bad",popularReport(VA,"2026-02-30","2026-03-02"),popularReport(VA,"2026-10-01","2026-11-02"),popularReport(VA,"2026-10-02","2026-10-02"))){assertThat(staff.get(bad).statusCode()).as(bad).isEqualTo(400);}
      assertThat(staff.get(popularReport(VA,"2026-10-01","2026-11-01")).statusCode()).isEqualTo(200);
      assertThat(json(staff.get(path))).containsEntry("total","0");
    }
    @Test void popularReportAuditInsertAndDeferredCommitFailurePreventDisclosure()throws Exception{
      grant("report.booking.synthetic.read","VENUE",VA);var staff=signedIn("staff");String path=popularReport(VA,"2026-10-01","2026-10-02");
      jdbc.sql("CREATE FUNCTION cinenest_booking.popular_test_fail() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.outcome='ALLOW' THEN RAISE EXCEPTION 'SYNTHETIC audit failure'; END IF; RETURN NEW; END $$").update();
      for(boolean deferred:java.util.List.of(false,true)){
       jdbc.sql(deferred?"CREATE CONSTRAINT TRIGGER popular_test_fail AFTER INSERT ON cinenest_booking.popular_session_starts_read_audit DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION cinenest_booking.popular_test_fail()":"CREATE TRIGGER popular_test_fail BEFORE INSERT ON cinenest_booking.popular_session_starts_read_audit FOR EACH ROW EXECUTE FUNCTION cinenest_booking.popular_test_fail()").update();
       try{var response=staff.get(path);assertThat(response.statusCode()).isEqualTo(503);assertThat(response.body()).doesNotContain("buckets","total");assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.popular_session_starts_read_audit WHERE outcome='ALLOW'").query(Integer.class).single()).isZero();}finally{jdbc.sql("DROP TRIGGER popular_test_fail ON cinenest_booking.popular_session_starts_read_audit").update();}
      }jdbc.sql("DROP FUNCTION cinenest_booking.popular_test_fail()").update();assertThat(staff.get(path).statusCode()).isEqualTo(200);
    }

    @Test void popularReportUsesSessionStartHalfOpenAll24BandsAndCurrentRoom()throws Exception{
      grant("report.booking.synthetic.read","VENUE",VA);var staff=signedIn("staff");
      popularFixture(VA,RID,"2026-09-30T18:29:59Z");popularFixture(VA,RID,"2026-10-01T18:30:00Z");
      for(int hour=0;hour<24;hour++)popularFixture(VA,RID,java.time.LocalDateTime.of(2026,10,1,hour,30).atZone(java.time.ZoneId.of("Asia/Colombo")).toInstant().toString());
      String path=popularReport(VA,"2026-10-01","2026-10-02");var response=staff.get(path);assertThat(response.statusCode()).as(response.body()).isEqualTo(200);var data=json(response);
      assertThat(data).containsEntry("total","24").containsEntry("cohortBasis","sessionStart").containsEntry("revisionBasis","LATEST_COMMITTED_PURCHASED_REVISION");var buckets=(java.util.List<Map<String,Object>>)data.get("buckets");assertThat(buckets).hasSize(24);for(int h=0;h<24;h++){assertThat(buckets.get(h)).containsEntry("startHour",(long)h).containsEntry("endHour",(long)h+1).containsEntry("count","1");}
      assertThat(json(staff.get(path+"&roomId="+RID))).containsEntry("total","24");
      UUID other=UUID.randomUUID();jdbc.sql("INSERT INTO cinenest_rooms.room(room_id,venue_id,code,name,capacity,enabled) VALUES(:r,:v,'OTHER','Synthetic',5,true)").param("r",other).param("v",VB).update();assertThat(staff.get(path+"&roomId="+other).statusCode()).isEqualTo(404);
      assertThat(response.headers().firstValue("Cache-Control").orElse("")).contains("private","no-store");assertThat(response.body()).doesNotContain("bookingId","customer","owner","amount","currency","snapshot","confirmed_at");
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.popular_session_starts_read_audit WHERE correlation_id=:id AND actor_id=:a AND outcome='ALLOW'").param("id",UUID.fromString(response.headers().firstValue("X-Correlation-ID").orElseThrow())).param("a",STAFF).query(Integer.class).single()).isEqualTo(1);
      assertThatThrownBy(()->jdbc.sql("DELETE FROM cinenest_booking.popular_session_starts_read_audit").update()).isInstanceOf(DataAccessException.class);
      assertThatThrownBy(()->jdbc.sql("UPDATE cinenest_booking.popular_session_starts_read_audit SET reason_code='EMPTY'").update()).isInstanceOf(DataAccessException.class);
    }
    @Test void popularReportDstFoldsGapsAndTimezoneChangeUseActualInstants()throws Exception{
      grant("report.booking.synthetic.read","VENUE",VA);var staff=signedIn("staff");jdbc.sql("UPDATE cinenest_rooms.venue SET timezone='America/New_York' WHERE venue_id=:v").param("v",VA).update();
      popularFixture(VA,RID,"2026-11-01T05:30:00Z");popularFixture(VA,RID,"2026-11-01T06:30:00Z");
      var fold=json(staff.get(popularReport(VA,"2026-11-01","2026-11-02")));assertThat(fold).containsEntry("total","2");assertThat(((java.util.List<Map<String,Object>>)fold.get("buckets")).get(1)).containsEntry("count","2");
      popularFixture(VA,RID,"2026-03-08T06:30:00Z");popularFixture(VA,RID,"2026-03-08T07:30:00Z");var gap=json(staff.get(popularReport(VA,"2026-03-08","2026-03-09")));assertThat(gap).containsEntry("total","2");assertThat(((java.util.List<Map<String,Object>>)gap.get("buckets")).get(2)).containsEntry("count","0");
      jdbc.sql("UPDATE cinenest_rooms.venue SET timezone='Asia/Colombo' WHERE venue_id=:v").param("v",VA).update();var changed=json(staff.get(popularReport(VA,"2026-11-01","2026-11-02")));assertThat(changed).containsEntry("timezone","Asia/Colombo");assertThat(((java.util.List<Map<String,Object>>)changed.get("buckets")).get(11)).containsEntry("count","1");
    }
    @Test void popularReportInvalidPersistedSourceFailsClosedInsteadOfFabricatedZero()throws Exception{
      grant("report.booking.synthetic.read","VENUE",VA);var staff=signedIn("staff");confirmationFixture(VA,RID,"2026-10-01T00:00:00Z");var response=staff.get(popularReport(VA,"2026-10-01","2026-10-02"));assertThat(response.statusCode()).isEqualTo(503);assertThat(response.body()).doesNotContain("total","buckets");
    }
    com.cinenest.booking.PopularSessionStarts popularService(Runnable afterFacts)throws Exception{
      var clocks=context.getBean(com.cinenest.rooms.VenueReportingClock.class);com.cinenest.rooms.VenueReportingClock wrapped=v->{var zone=clocks.timezone(v);afterFacts.run();return zone;};
      var constructor=Class.forName("com.cinenest.booking.internal.PopularSessionStartsAdapter").getDeclaredConstructors()[0];constructor.setAccessible(true);return (com.cinenest.booking.PopularSessionStarts)constructor.newInstance(jdbc,scopedAuthorization,wrapped,transactions,context.getBean(com.cinenest.rooms.InventoryConstraints.class));
    }
    @Test void popularReportSnapshotKeepsConcurrentConfirmationAndRevocationAtomic()throws Exception{
      UUID grant=grant("report.booking.synthetic.read","VENUE",VA);var tx=new org.springframework.transaction.support.TransactionTemplate(transactions);tx.setPropagationBehavior(org.springframework.transaction.TransactionDefinition.PROPAGATION_REQUIRES_NEW);
      var service=popularService(()->tx.executeWithoutResult(t->popularFixture(VA,RID,"2026-10-01T00:00:00Z")));var from=java.time.LocalDate.parse("2026-10-01");var data=service.read(STAFF,VA,null,from,from.plusDays(1),UUID.randomUUID());assertThat(data.total()).isEqualTo("0");assertThat(context.getBean(com.cinenest.booking.PopularSessionStarts.class).read(STAFF,VA,null,from,from.plusDays(1),UUID.randomUUID()).total()).isEqualTo("1");
      var denied=popularService(()->tx.executeWithoutResult(t->jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE grant_id=:g").param("g",grant).update()));assertThatThrownBy(()->denied.read(STAFF,VA,null,from,from.plusDays(1),UUID.randomUUID())).isInstanceOf(com.cinenest.booking.PopularSessionStarts.Unavailable.class).extracting(e->((com.cinenest.booking.PopularSessionStarts.Unavailable)e).status).isEqualTo(403);
    }
    @Test void popularReportSnapshotKeepsLatestPurchasedAmendmentWithoutCountingProposal()throws Exception{
      var c=accessCase();grant("report.booking.synthetic.read","VENUE",VA);var proposal=proposedAmendment(c);var from=java.time.LocalDateTime.parse(local()).toLocalDate();var actual=context.getBean(com.cinenest.booking.PopularSessionStarts.class);var before=actual.read(STAFF,VA,null,from,from.plusDays(1),UUID.randomUUID());assertThat(before.total()).isEqualTo("1");
      var old=popularService(()->{try{json(write(c.customer(),"POST",amendments(c)+"/"+proposal.get("id")+"/confirm",JSONObjectUtils.toJSONString(amendmentCommand(proposal))));}catch(Exception e){throw new RuntimeException(e);}}).read(STAFF,VA,null,from,from.plusDays(1),UUID.randomUUID());assertThat(old.buckets()).isEqualTo(before.buckets());var now=actual.read(STAFF,VA,null,from,from.plusDays(1),UUID.randomUUID());assertThat(now.total()).isEqualTo("1");assertThat(now.buckets()).isNotEqualTo(before.buckets());assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_revision").query(Integer.class).single()).isEqualTo(2);
    }
    @Test void popularReportV22ToV23UpgradeAndRepeatLeavesGrantsUnassigned()throws Exception{
      String url=environment.getRequiredProperty("spring.datasource.url"),user=environment.getRequiredProperty("spring.datasource.username"),password=environment.getRequiredProperty("spring.datasource.password"),db="popular_upgrade_"+UUID.randomUUID().toString().replace("-","");String target=url.substring(0,url.lastIndexOf('/')+1)+db;
      try(var c=DriverManager.getConnection(url,user,password);var st=c.createStatement()){st.execute("CREATE DATABASE "+db);}try{Flyway.configure().dataSource(target,user,password).target("22").load().migrate();var f=Flyway.configure().dataSource(target,user,password).target("23").load();assertThat(f.migrate().migrationsExecuted).isEqualTo(1);f.validate();assertThat(f.migrate().migrationsExecuted).isZero();try(var c=DriverManager.getConnection(target,user,password);var st=c.createStatement();var rs=st.executeQuery("SELECT count(*) FROM cinenest_identity.access_grant")){assertThat(rs.next()).isTrue();assertThat(rs.getInt(1)).isZero();}}finally{try(var c=DriverManager.getConnection(url,user,password);var st=c.createStatement()){st.execute("DROP DATABASE "+db+" WITH (FORCE)");}}
    }


    @Test void popularReportFiltersAfterLatestRevisionAndDoesNotMutateSources()throws Exception{
      var c=accessCase();grant("report.booking.synthetic.read","VENUE",VA);var from=java.time.LocalDateTime.parse(local()).toLocalDate();
      var target=request(c.customer(),java.time.LocalDateTime.parse(local()).plusDays(1).toString());var h=held(c.customer(),target);
      var pkg=jdbc.sql("SELECT package_id,version_id FROM cinenest_pricing.quotation q JOIN cinenest_pricing.quotation_revision r USING(quote_id) WHERE q.quote_id=(SELECT quote_id FROM cinenest_booking.booking_revision WHERE booking_id=:b AND revision=1)").param("b",c.booking()).query().singleRow();
      var q=quote(c.customer(),new HashMap<>(Map.of("holdId",h.get("holdId"),"packageId",pkg.get("package_id").toString(),"packageVersionId",pkg.get("version_id").toString(),"expectedHoldRevision",h.get("revision"),"optionalServiceIds",java.util.List.of(),"paymentMethod","BANK","idempotencyKey",UUID.randomUUID().toString())));
      var body=new HashMap<>(Map.of("targetHoldId",h.get("holdId"),"quoteId",q.get("quoteId"),"quoteRevision",q.get("revision"),"quoteHash",q.get("contentHash"),"expectedBookingRevision",1,"expectedAmendmentRevision",0,"commandKey",UUID.randomUUID().toString(),"reason","SYNTHETIC next-day attribution"));var a=json(write(c.customer(),"POST",amendments(c),JSONObjectUtils.toJSONString(body)));
      json(write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/confirm",JSONObjectUtils.toJSONString(amendmentCommand(a))));
      String counts="SELECT (SELECT count(*) FROM cinenest_booking.booking) bookings,(SELECT count(*) FROM cinenest_booking.booking_revision) revisions,(SELECT count(*) FROM cinenest_booking.inventory_block) blocks,(SELECT count(*) FROM cinenest_payments.payment_allocation) allocations";var before=jdbc.sql(counts).query().singleRow();
      assertThat(json(c.staff().get(popularReport(VA,from.toString(),from.plusDays(1).toString())+"&roomId="+RID))).containsEntry("total","0");
      assertThat(json(c.staff().get(popularReport(VA,from.plusDays(1).toString(),from.plusDays(2).toString())+"&roomId="+RID))).containsEntry("total","1");assertThat(jdbc.sql(counts).query().singleRow()).isEqualTo(before);
    }

    String cancellation(AccessCase c){return "/api/bookings/"+c.booking()+"/cancellation";}
    Map<String,Object> cancellationBody(){return new HashMap<>(Map.of("commandKey",UUID.randomUUID().toString(),"reason","SYNTHETIC customer cancellation","expectedPurchasedRevision",1,"expectedLifecycleVersion",0));}
    HttpResponse<String> cancel(AccessCase c,Map<String,Object> b)throws Exception{return write(c.customer(),"POST",cancellation(c)+"s",JSONObjectUtils.toJSONString(b));}
    @Test void cancellationAtomicPrincipalReservationReplayAndHistory()throws Exception{
      var c=accessCase();var before=jdbc.sql("SELECT * FROM cinenest_payments.payment_allocation").query().listOfRows();var revisions=jdbc.sql("SELECT * FROM cinenest_booking.booking_revision").query().listOfRows();
      assertThat(json(c.customer().get(cancellation(c)))).containsEntry("eligible",true).containsEntry("policyVersion","SYNTHETIC_PRESTART_CANCEL_V1");var body=cancellationBody();var response=cancel(c,body);assertThat(response.statusCode()).as(response.body()).isEqualTo(200);var result=json(response);assertThat(result).containsEntry("state","SIMULATED_CANCELLED").containsEntry("refundStatus","RESERVED_REVIEW_REQUIRED").containsEntry("realRepayment",false).containsEntry("physicalReadiness","UNVERIFIED");
      assertThat(json(cancel(c,body))).isEqualTo(result);body.put("reason","changed");assertThat(cancel(c,body).statusCode()).isEqualTo(409);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_cancellation").query(Integer.class).single()).isEqualTo(1);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.cancellation_refund_obligation").query(Integer.class).single()).isEqualTo(1);assertThat(jdbc.sql("SELECT sum(amount_minor) FROM cinenest_payments.cancellation_refund_source").query(Long.class).single()).isEqualTo(Long.valueOf(c.request().get("amountMinor").toString()));
      assertThat(jdbc.sql("SELECT * FROM cinenest_payments.payment_allocation").query().listOfRows()).isEqualTo(before);assertThat(jdbc.sql("SELECT * FROM cinenest_booking.booking_revision").query().listOfRows()).isEqualTo(revisions);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.inventory_block WHERE blocking AND kind='CONFIRMED'").query(Integer.class).single()).isZero();
      assertThat(json(c.customer().get("/api/bookings/"+c.booking()))).containsEntry("state","SIMULATED_CANCELLED");assertThat(c.customer().get("/api/bookings").body()).contains("SIMULATED_CANCELLED");assertThat(c.customer().get("/api/bank/requests").body()).contains("SIMULATED_CANCELLED");
      var issue=accessBody(Map.of());issue.put("mode","ISSUE");assertThat(write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(issue)).statusCode()).isEqualTo(409);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_notifications.notification_event WHERE kind='BOOKING_CANCELLED'").query(Integer.class).single()).isEqualTo(1);
      grantTo(STAFF,VA,"booking.synthetic.read");assertThat(c.staff().get("/api/admin/venues/"+VA+"/bookings/"+c.booking()).body()).contains("SIMULATED_CANCELLED");
      grantTo(STAFF,VA,"report.booking.synthetic.read");var d=scheduled(c).atZone(java.time.ZoneId.of("Asia/Colombo")).toLocalDate();assertThat(json(c.staff().get(popularReport(VA,d.toString(),d.plusDays(1).toString())))).containsEntry("total","0");
    }
    @Test void cancellationIndependentVenuePermissionOwnershipAndSession()throws Exception{
      var c=accessCase();String path="/api/admin/venues/"+VA+"/bookings/"+c.booking()+"/cancellation";assertThat(c.allocator().get(cancellation(c)).statusCode()).isEqualTo(404);assertThat(new Browser().get(cancellation(c)).statusCode()).isEqualTo(401);grantTo(STAFF,VA,"booking.synthetic.read");assertThat(c.staff().get(path).statusCode()).isEqualTo(403);grantTo(STAFF,VB,"booking.synthetic.cancel");assertThat(c.staff().get(path).statusCode()).isEqualTo(403);UUID g=grantTo(STAFF,VA,"booking.synthetic.cancel");assertThat(c.staff().get(path).statusCode()).isEqualTo(200);assertThat(c.staff().get(path).body()).doesNotContain("refundPrincipalMinor");assertThat(c.staff().get(path.replace(VA.toString(),VB.toString())).statusCode()).isEqualTo(404);jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE grant_id=:g").param("g",g).update();assertThat(write(c.staff(),"POST",path+"s",JSONObjectUtils.toJSONString(cancellationBody())).statusCode()).isEqualTo(403);jdbc.sql("UPDATE cinenest_identity.http_session SET expiry_time=0,last_access_time=0").update();assertThat(c.customer().get(cancellation(c)).statusCode()).isEqualTo(401);
    }
    @Test void cancellationStaffExplicitAction()throws Exception{var c=accessCase();grantTo(STAFF,VA,"booking.synthetic.cancel");var r=write(c.staff(),"POST","/api/admin/venues/"+VA+"/bookings/"+c.booking()+"/cancellations",JSONObjectUtils.toJSONString(cancellationBody()));assertThat(r.statusCode()).as(r.body()).isEqualTo(200);}
    @Test void cancellationRejectsEverIssuedIncludingRevoked()throws Exception{var c=accessCase();var credential=issueAccess(c);assertThat(json(c.customer().get(cancellation(c)))).containsEntry("eligible",false).containsEntry("reason","CREDENTIAL_EVER_ISSUED");assertThat(cancel(c,cancellationBody()).statusCode()).isEqualTo(409);var b=accessBody(credential);b.put("reason","SYNTHETIC revoke");assertThat(write(c.staff(),"POST",accessAdmin(credential)+"/revocations",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(200);assertThat(cancel(c,cancellationBody()).statusCode()).isEqualTo(409);}
    @Test void cancellationRejectsPendingAmendmentAndStaleRevision()throws Exception{var c=accessCase();var stale=cancellationBody();stale.put("expectedPurchasedRevision",2);assertThat(cancel(c,stale).statusCode()).isEqualTo(409);proposedAmendment(c);assertThat(json(c.customer().get(cancellation(c)))).containsEntry("reason","AMENDMENT_PENDING");assertThat(cancel(c,cancellationBody()).statusCode()).isEqualTo(409);}
    @Test void cancellationReleasesLatestPurchasedBlockAfterAmendment()throws Exception{var c=accessCase();var a=proposedAmendment(c);json(write(c.customer(),"POST",amendments(c)+"/"+a.get("id")+"/confirm",JSONObjectUtils.toJSONString(amendmentCommand(a))));UUID block=jdbc.sql("SELECT block_id FROM cinenest_booking.inventory_block WHERE blocking AND kind='CONFIRMED'").query(UUID.class).single();var b=cancellationBody();b.put("expectedPurchasedRevision",2);var r=cancel(c,b);assertThat(r.statusCode()).as(r.body()).isEqualTo(200);assertThat(jdbc.sql("SELECT blocking FROM cinenest_booking.inventory_block WHERE block_id=:b").param("b",block).query(Boolean.class).single()).isFalse();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_revision").query(Integer.class).single()).isEqualTo(2);}
    @Test void cancellationConcurrentCommandsCommitOnce()throws Exception{var c=accessCase();var b=cancellationBody();try(var pool=java.util.concurrent.Executors.newFixedThreadPool(2)){var x=pool.submit(()->cancel(c,b));var y=pool.submit(()->cancel(c,b));assertThat(x.get().statusCode()).isEqualTo(200);assertThat(y.get().statusCode()).isEqualTo(200);}assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_cancellation").query(Integer.class).single()).isEqualTo(1);}
    @Test void cancellationSerializesCredentialIssuance()throws Exception{var c=accessCase();try(var pool=java.util.concurrent.Executors.newFixedThreadPool(2)){var x=pool.submit(()->cancel(c,cancellationBody()));var y=pool.submit(()->{var b=accessBody(Map.of());b.put("mode","ISSUE");return write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(b));});var statuses=java.util.List.of(x.get().statusCode(),y.get().statusCode());assertThat(statuses).containsExactlyInAnyOrder(200,409);}assertThat(jdbc.sql("SELECT (SELECT count(*) FROM cinenest_booking.booking_cancellation)+(SELECT count(*) FROM cinenest_access.access_credential)").query(Integer.class).single()).isEqualTo(1);}
    @Test void cancellationMandatoryFailuresRollbackWholeTransaction()throws Exception{var c=accessCase();for(String table:java.util.List.of("cinenest_booking.cancellation_audit","cinenest_booking.cancellation_command","cinenest_payments.cancellation_refund_obligation","cinenest_notifications.notification_event")){jdbc.sql("ALTER TABLE "+table+" ADD CONSTRAINT test_cancellation_failure CHECK(false) NOT VALID").update();try{assertThat(cancel(c,cancellationBody()).statusCode()).as(table).isEqualTo(503);assertThat(jdbc.sql("SELECT state FROM cinenest_booking.booking").query(String.class).single()).isEqualTo("SIMULATED_CONFIRMED");assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_cancellation").query(Integer.class).single()).isZero();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.cancellation_refund_obligation").query(Integer.class).single()).isZero();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.inventory_block WHERE blocking AND kind='CONFIRMED'").query(Integer.class).single()).isEqualTo(1);}finally{jdbc.sql("ALTER TABLE "+table+" DROP CONSTRAINT test_cancellation_failure").update();}}}

    @Test void cancellationPastStartFailsBeforeFinancialOrInventoryMutation()throws Exception{var c=accessCase();UUID past=UUID.randomUUID();staffBookingSeed(c,past,VA,A,java.time.Instant.now().minusSeconds(1));String p="/api/bookings/"+past+"/cancellation";assertThat(json(c.customer().get(p))).containsEntry("eligible",false).containsEntry("reason","SESSION_STARTED");assertThat(write(c.customer(),"POST",p+"s",JSONObjectUtils.toJSONString(cancellationBody())).statusCode()).isEqualTo(409);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_cancellation").query(Integer.class).single()).isZero();}
    @Test void cancellationDisputedFundingIsReviewRequired()throws Exception{var c=accessCase();jdbc.sql("INSERT INTO cinenest_payments.bank_credit_adjustment(adjustment_id,credit_id,source_key,proposer_id,reason) VALUES(:id,:c,'SYNTHETIC-REVERSAL-CANCELLATION-DISPUTE',:a,'Synthetic dispute')").param("id",UUID.randomUUID()).param("c",UUID.fromString(c.credit().get("id").toString())).param("a",STAFF).update();assertThat(json(c.customer().get(cancellation(c)))).containsEntry("reason","FINANCIAL_REVIEW_REQUIRED");assertThat(cancel(c,cancellationBody()).statusCode()).isEqualTo(409);assertThat(jdbc.sql("SELECT state FROM cinenest_booking.booking").query(String.class).single()).isEqualTo("SIMULATED_CONFIRMED");}
    @Test void cancellationConcurrentFundingCorrectionPreservesAllocatedPrincipal()throws Exception{var c=accessCase();var before=jdbc.sql("SELECT * FROM cinenest_payments.payment_allocation").query().listOfRows();try(var pool=java.util.concurrent.Executors.newFixedThreadPool(2)){var cancel=pool.submit(()->cancel(c,cancellationBody()));var correction=pool.submit(()->{var b=financial(0);b.put("sourceKey","SYNTHETIC-REVERSAL-"+c.credit().get("id"));return write(c.allocator(),"POST",ledgerRoot()+"/credits/"+c.credit().get("id")+"/corrections",JSONObjectUtils.toJSONString(b));});assertThat(cancel.get().statusCode()).isIn(200,409);assertThat(correction.get().statusCode()).isEqualTo(200);}assertThat(jdbc.sql("SELECT * FROM cinenest_payments.payment_allocation").query().listOfRows()).isEqualTo(before);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.cancellation_refund_obligation").query(Integer.class).single()).isLessThanOrEqualTo(1);}
    @Test void cancellationConcurrentAmendmentHasOneAuthoritativeOutcome()throws Exception{var c=accessCase();var body=amendmentBody(c);try(var pool=java.util.concurrent.Executors.newFixedThreadPool(2)){var cancel=pool.submit(()->cancel(c,cancellationBody()));var amendment=pool.submit(()->write(c.customer(),"POST",amendments(c),JSONObjectUtils.toJSONString(body)));var statuses=java.util.List.of(cancel.get().statusCode(),amendment.get().statusCode());assertThat(statuses.stream().filter(status->status==200).count()).isEqualTo(1);assertThat(statuses).allMatch(status->status==200||status==404||status==409);}assertThat(jdbc.sql("SELECT (SELECT count(*) FROM cinenest_booking.booking_cancellation)+(SELECT count(*) FROM cinenest_booking.booking_amendment WHERE state='PROPOSED')").query(Integer.class).single()).isEqualTo(1);}
    @Test void cancellationNotificationFailureRetryAndRestartPreserveCommittedState()throws Exception{var c=accessCase();notificationGrants();assertThat(cancel(c,cancellationBody()).statusCode()).isEqualTo(200);noticeResolve();var n=jdbc.sql("SELECT i.intent_id AS id,i.revision FROM cinenest_notifications.notification_intent i JOIN cinenest_notifications.notification_event e USING(event_id) WHERE e.kind='BOOKING_CANCELLED'").query().singleRow();var d=json(c.staff().get(noticeAdmin(n.get("id"))));var b=noticeBody(d);b.put("fixture","FAILED");assertThat(write(c.staff(),"POST",noticeAdmin(n.get("id"))+"/simulations",JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(200);noticeTick();d=json(c.staff().get(noticeAdmin(n.get("id"))));assertThat(d.get("state")).isEqualTo("DELIVERY_FAILED");assertThat(jdbc.sql("SELECT state FROM cinenest_booking.booking").query(String.class).single()).isEqualTo("SIMULATED_CANCELLED");assertThat(write(c.staff(),"POST",noticeAdmin(n.get("id"))+"/retries",JSONObjectUtils.toJSONString(noticeBody(d))).statusCode()).isEqualTo(200);jdbc.sql("UPDATE cinenest_notifications.notification_work SET due_at=clock_timestamp()-INTERVAL '1 second',fixture='ACCEPTED' WHERE intent_id=:i").param("i",n.get("id")).update();Process child=restartedWorker("notification-restart");try{awaitRefundRestart(child,"notification-restart");for(int i=0;i<200;i++){if(jdbc.sql("SELECT state FROM cinenest_notifications.notification_work WHERE intent_id=:i").param("i",n.get("id")).query(String.class).single().equals("SIMULATOR_ACCEPTED"))break;Thread.sleep(50);}assertThat(jdbc.sql("SELECT state FROM cinenest_notifications.notification_work WHERE intent_id=:i").param("i",n.get("id")).query(String.class).single()).isEqualTo("SIMULATOR_ACCEPTED");}finally{stopWorker(child);}assertThat(c.customer().get("/api/notifications").body()).contains("BOOKING_CANCELLED");}
    @Test void cancellationV23UpgradeIsAdditiveAndAssignsNoPermission()throws Exception{String schema="cancel_upgrade_"+UUID.randomUUID().toString().replace("-","");try(var connection=DriverManager.getConnection(System.getenv("CINENEST_DB_URL"),System.getenv("CINENEST_DB_USER"),System.getenv("CINENEST_DB_PASSWORD"))){try(var statement=connection.createStatement()){statement.execute("CREATE DATABASE "+schema);}String url=System.getenv("CINENEST_DB_URL").replace("/cinenest_test","/"+schema);var old=Flyway.configure().dataSource(url,System.getenv("CINENEST_DB_USER"),System.getenv("CINENEST_DB_PASSWORD")).target("23").load();old.migrate();var current=Flyway.configure().dataSource(url,System.getenv("CINENEST_DB_USER"),System.getenv("CINENEST_DB_PASSWORD")).target("24").load();assertThat(current.migrate().migrationsExecuted).isEqualTo(1);assertThat(current.migrate().migrationsExecuted).isZero();try(var upgraded=DriverManager.getConnection(url,System.getenv("CINENEST_DB_USER"),System.getenv("CINENEST_DB_PASSWORD"));var statement=upgraded.createStatement();var result=statement.executeQuery("SELECT count(*) FROM cinenest_identity.access_grant WHERE permission='booking.synthetic.cancel'")){result.next();assertThat(result.getInt(1)).isZero();}finally{try(var statement=connection.createStatement()){statement.execute("DROP DATABASE "+schema+" WITH (FORCE)");}}}}


    @Test void cancellationDeferredCommitFailureRollsBackEntitlementAndRelease()throws Exception{var c=accessCase();jdbc.sql("CREATE FUNCTION cinenest_booking.test_cancel_commit_failure() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'Synthetic commit fault';END $$").update();jdbc.sql("CREATE CONSTRAINT TRIGGER test_cancel_commit_failure AFTER INSERT ON cinenest_booking.booking_cancellation DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION cinenest_booking.test_cancel_commit_failure()").update();try{assertThat(cancel(c,cancellationBody()).statusCode()).isEqualTo(503);assertThat(jdbc.sql("SELECT state FROM cinenest_booking.booking").query(String.class).single()).isEqualTo("SIMULATED_CONFIRMED");assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.cancellation_refund_obligation").query(Integer.class).single()).isZero();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.inventory_block WHERE blocking AND kind='CONFIRMED'").query(Integer.class).single()).isEqualTo(1);}finally{jdbc.sql("DROP TRIGGER test_cancel_commit_failure ON cinenest_booking.booking_cancellation").update();jdbc.sql("DROP FUNCTION cinenest_booking.test_cancel_commit_failure()").update();}}
    @Test void cancellationExpiredCredentialStillRejectsAndCsrfIsRequired()throws Exception{var c=accessCase();var credential=issueAccess(c);Object original=accessClock(c,20000);try{c.customer().get(accessPath(c));}finally{restoreAccessClock(original);}assertThat(jdbc.sql("SELECT state FROM cinenest_access.access_credential").query(String.class).single()).isEqualTo("EXPIRED");assertThat(cancel(c,cancellationBody()).statusCode()).isEqualTo(409);assertThat(c.customer().call("POST",cancellation(c)+"s",Map.of()).statusCode()).isEqualTo(403);}

    String extension(AccessCase c){return "/api/bookings/"+c.booking()+"/extension-eligibility";}
    Map<String,Object> extensionBody(){return new HashMap<>(Map.of("additionalMinutes",60,"expectedPurchasedRevision",1,"expectedLifecycleVersion",0));}
    HttpResponse<String> extensionQuote(AccessCase c,Map<String,Object> b)throws Exception{return write(c.customer(),"POST",extension(c).replace("extension-eligibility","extension-quotes"),JSONObjectUtils.toJSONString(b));}
    Map<String,String> extensionDomainFingerprint(){var result=new java.util.TreeMap<String,String>();
      for(var row:jdbc.sql("SELECT table_schema,table_name FROM information_schema.tables WHERE table_type='BASE TABLE' AND table_schema IN ('cinenest_booking','cinenest_payments','cinenest_pricing','cinenest_access','cinenest_notifications','cinenest_rooms') ORDER BY 1,2").query().listOfRows()){
       String table=row.get("table_schema")+"."+row.get("table_name");
       result.put(table,jdbc.sql("SELECT md5(COALESCE(string_agg(to_jsonb(t)::text,',' ORDER BY to_jsonb(t)::text),'')) FROM "+table+" t").query(String.class).single());
      }return result;
    }
    @Test void extensionPreviewFrozenPriceNoMutationOrSensitiveFields()throws Exception{
      var c=accessCase();var before=extensionDomainFingerprint();var eligibility=json(c.customer().get(extension(c)));
      assertThat(eligibility).containsEntry("eligible",true).containsEntry("purchasedRevision",1L).containsEntry("lifecycleVersion",0L).containsEntry("occupancy","UNKNOWN").containsEntry("readiness","UNVERIFIED");
      var response=extensionQuote(c,extensionBody());var q=json(response);
      assertThat(q).containsEntry("additionalMinor","100").containsEntry("currency","LKR").containsEntry("currentDurationMinutes",180L).containsEntry("proposedDurationMinutes",240L).containsEntry("pricingBasis","FROZEN_PURCHASED_TERMS").containsEntry("timeReserved",false).containsEntry("paymentRequested",false).containsEntry("bookingChanged",false);
      assertThat(response.headers().firstValue("Cache-Control").orElse("")).contains("no-store");assertThat(q.get("warning")).isEqualTo("Indicative synthetic extension preview. No additional time is reserved. No payment has been requested. Your booking has not changed.");
      assertThat(response.body()).doesNotContain("holdId","quoteHash","ownerId","credential","evidence","account");assertThat(extensionDomainFingerprint()).isEqualTo(before);
    }
    @Test void extensionOwnerSessionCsrfAndStrictParameters()throws Exception{
      var c=accessCase();assertThat(new Browser().get(extension(c)).statusCode()).isEqualTo(401);assertThat(c.allocator().get(extension(c)).statusCode()).isEqualTo(404);
      assertThat(c.staff().get(extension(c)).statusCode()).isEqualTo(404);assertThat(c.customer().get(extension(c)+"?page=0").statusCode()).isEqualTo(400);
      assertThat(c.customer().get(extension(c)+"?x=1&x=2").statusCode()).isEqualTo(400);
      assertThat(c.customer().call("POST",extension(c).replace("extension-eligibility","extension-quotes"),Map.of()).statusCode()).isEqualTo(403);
      var b=extensionBody();b.put("ownerId",A.toString());assertThat(extensionQuote(c,b).statusCode()).isEqualTo(400);
      assertThat(c.customer().get("/api/bookings/not-an-id/extension-eligibility").statusCode()).isEqualTo(400);
      jdbc.sql("UPDATE cinenest_identity.http_session SET expiry_time=0,last_access_time=0").update();assertThat(c.customer().get(extension(c)).statusCode()).isEqualTo(401);
    }
    @Test void extensionInvalidDurationsAndStaleVersions()throws Exception{
      var c=accessCase();for(Object n:java.util.List.of(0,-1,1.5,"60",2147483648L)) {var b=extensionBody();b.put("additionalMinutes",n);assertThat(extensionQuote(c,b).statusCode()).isEqualTo(400);}
      for(int n:java.util.List.of(30,120)){var b=extensionBody();b.put("additionalMinutes",n);assertThat(extensionQuote(c,b).statusCode()).isEqualTo(409);}
      for(String key:java.util.List.of("expectedPurchasedRevision","expectedLifecycleVersion")){var b=extensionBody();b.put(key,3);assertThat(extensionQuote(c,b).statusCode()).isEqualTo(409);b.remove(key);assertThat(extensionQuote(c,b).statusCode()).isEqualTo(400);}
    }
    @Test void extensionCancelledAndPendingAmendmentAreNotEligible()throws Exception{
      var c=accessCase();var proposal=json(write(c.customer(),"POST",amendments(c),JSONObjectUtils.toJSONString(amendmentBody(c))));
      assertThat(json(c.customer().get(extension(c)))).containsEntry("eligible",false).containsEntry("reason","AMENDMENT_PENDING");assertThat(extensionQuote(c,extensionBody()).statusCode()).isEqualTo(409);
      json(write(c.customer(),"POST",amendments(c)+"/"+proposal.get("id")+"/withdrawals",JSONObjectUtils.toJSONString(amendmentCommand(proposal))));json(cancel(c,cancellationBody()));
      assertThat(json(c.customer().get(extension(c)))).containsEntry("eligible",false).containsEntry("reason","BOOKING_NOT_CONFIRMED");assertThat(extensionQuote(c,extensionBody()).statusCode()).isEqualTo(409);
    }
    @Test void extensionCommittedAmendmentIsUnsupportedRevision()throws Exception{
      var c=accessCase();var proposal=json(write(c.customer(),"POST",amendments(c),JSONObjectUtils.toJSONString(amendmentBody(c))));json(write(c.customer(),"POST",amendments(c)+"/"+proposal.get("id")+"/confirm",JSONObjectUtils.toJSONString(amendmentCommand(proposal))));
      assertThat(json(c.customer().get(extension(c)))).containsEntry("purchasedRevision",2L).containsEntry("reason","PURCHASE_REVISION_UNSUPPORTED");assertThat(extensionQuote(c,extensionBody()).statusCode()).isEqualTo(409);
    }
    @Test void extensionAnyCredentialHistoryIsDenied()throws Exception{
      var c=accessCase();var credential=issueAccess(c);assertThat(json(c.customer().get(extension(c)))).containsEntry("reason","CREDENTIAL_EVER_ISSUED");
      json(write(c.staff(),"POST",accessAdmin(credential)+"/revocations",JSONObjectUtils.toJSONString(accessBody(credential))));assertThat(json(c.customer().get(extension(c)))).containsEntry("reason","CREDENTIAL_EVER_ISSUED");assertThat(extensionQuote(c,extensionBody()).statusCode()).isEqualTo(409);
    }
    @Test void extensionExpiredCredentialHistoryIsDenied()throws Exception{
      var c=accessCase();issueAccess(c);Object original=accessClock(c,20000);try{c.customer().get(accessPath(c));}finally{restoreAccessClock(original);}
      assertThat(jdbc.sql("SELECT state FROM cinenest_access.access_credential").query(String.class).single()).isEqualTo("EXPIRED");assertThat(json(c.customer().get(extension(c)))).containsEntry("reason","CREDENTIAL_EVER_ISSUED");
    }
    @Test void extensionPublicationChangesCannotRepriceFrozenPurchase()throws Exception{
      var c=accessCase();var before=json(extensionQuote(c,extensionBody()));UUID pkg=jdbc.sql("SELECT package_id FROM cinenest_pricing.package_draft").query(UUID.class).single();
      var d=JSONObjectUtils.parse(draft("REVISED"));d.put("expectedRevision",0);d.put("extensionPriceMinor","999");json(write(c.staff(),"PUT",path(pkg)+"/draft",JSONObjectUtils.toJSONString(d)));
      var old=jdbc.sql("SELECT publication_id,revision FROM cinenest_pricing.package_publication WHERE package_id=:p AND state='ACTIVE'").param("p",pkg).query().singleRow();grantTo(B,VA,"package.deactivate");
      var req=request(false);req.put("expectedRevision",1);req.put("replacesPublicationId",old.get("publication_id").toString());req.put("replacesRevision",old.get("revision"));published(c.allocator(),pkg,req);
      assertThat(json(extensionQuote(c,extensionBody())).get("additionalMinor")).isEqualTo(before.get("additionalMinor"));
    }
    @Test void extensionRoomConstraintChangesFailClosedButInventoryIsNotReserved()throws Exception{
      var c=accessCase();jdbc.sql("UPDATE cinenest_rooms.room SET capacity=3,version=version+1 WHERE room_id=:r").param("r",RID).update();assertThat(json(c.customer().get(extension(c)))).containsEntry("eligible",false);assertThat(extensionQuote(c,extensionBody()).statusCode()).isEqualTo(409);
      jdbc.sql("UPDATE cinenest_rooms.room SET capacity=5,version=version+1 WHERE room_id=:r").param("r",RID).update();
      // An independently blocking following booking/maintenance interval does not become an availability promise.
      jdbc.sql("INSERT INTO cinenest_booking.inventory_block(block_id,venue_id,room_id,session_start,session_end,buffer_minutes,blocked_until,blocking,kind) SELECT :id,venue_id,room_id,blocked_until,blocked_until+INTERVAL '1 hour',0,blocked_until+INTERVAL '1 hour',true,'MAINTENANCE' FROM cinenest_booking.inventory_block WHERE kind='CONFIRMED'").param("id",UUID.randomUUID()).update();
      var before=extensionDomainFingerprint();assertThat(json(extensionQuote(c,extensionBody()))).containsEntry("timeReserved",false).doesNotContainKey("available");assertThat(extensionDomainFingerprint()).isEqualTo(before);
    }
    @Test void extensionCancellationRaceIsSerializedObservation()throws Exception{
      var c=accessCase();try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){
       var read=pool.submit(()->extensionQuote(c,extensionBody()));var cancel=pool.submit(()->cancel(c,cancellationBody()));assertThat(read.get().statusCode()).isIn(200,409);assertThat(cancel.get().statusCode()).isEqualTo(200);
      }assertThat(extensionQuote(c,extensionBody()).statusCode()).isEqualTo(409);
    }
    @Test void extensionAmendmentRaceIsSerializedObservation()throws Exception{
      var c=accessCase();var b=amendmentBody(c);try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){
       var read=pool.submit(()->extensionQuote(c,extensionBody()));var change=pool.submit(()->write(c.customer(),"POST",amendments(c),JSONObjectUtils.toJSONString(b)));assertThat(read.get().statusCode()).isIn(200,409);assertThat(change.get().statusCode()).isEqualTo(200);
      }assertThat(extensionQuote(c,extensionBody()).statusCode()).isEqualTo(409);
    }
    @Test void extensionIssuanceRaceIsSerializedObservation()throws Exception{
      var c=accessCase();try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){
       var read=pool.submit(()->extensionQuote(c,extensionBody()));var issue=pool.submit(()->issueAccess(c));assertThat(read.get().statusCode()).isIn(200,409);assertThat(issue.get()).isNotEmpty();
      }assertThat(extensionQuote(c,extensionBody()).statusCode()).isEqualTo(409);
    }
    @Test void extensionDenialAuditFailurePreventsDisclosure()throws Exception{
      var c=accessCase();jdbc.sql("CREATE FUNCTION cinenest_booking.test_extension_denial() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'Synthetic audit failure';END $$").update();jdbc.sql("CREATE TRIGGER test_extension_denial BEFORE INSERT ON cinenest_booking.inventory_audit FOR EACH ROW EXECUTE FUNCTION cinenest_booking.test_extension_denial()").update();
      try{assertThat(c.allocator().get(extension(c)).statusCode()).isEqualTo(503);}finally{jdbc.sql("DROP TRIGGER test_extension_denial ON cinenest_booking.inventory_audit").update();jdbc.sql("DROP FUNCTION cinenest_booking.test_extension_denial()").update();}
    }

    String extensionReservations(AccessCase c){return "/api/bookings/"+c.booking()+"/extension-reservations";}
    Map<String,Object> reservationBody(AccessCase c)throws Exception{
      var price=json(extensionQuote(c,extensionBody()));var configuration=json(c.customer().get("/api/rooms/"+RID+"/availability?sessionStartLocal="+local()+"&durationMinutes=240&guests=4")).get("configuration");
      return new HashMap<>(Map.of("additionalMinutes",60,"expectedPurchasedRevision",1,"expectedLifecycleVersion",0,"expectedPackageVersionId",price.get("packageVersionId"),"expectedAdditionalMinor",price.get("additionalMinor"),"expectedCurrency","LKR","expectedConfiguration",configuration,"commandKey",UUID.randomUUID().toString(),"termsVersion","SYNTHETIC_EXTENSION_RESERVATION_V1","acknowledged",true));
    }
    HttpResponse<String> reserve(AccessCase c,Map<String,Object> body)throws Exception{return write(c.customer(),"POST",extensionReservations(c),JSONObjectUtils.toJSONString(body));}
    Map<String,Object> reservation(AccessCase c)throws Exception{return json(reserve(c,reservationBody(c)));}
    String reservationPath(AccessCase c,Map<String,Object> r){return extensionReservations(c)+"/"+r.get("reservationId");}
    Map<String,Object> withdrawReservation(AccessCase c,Map<String,Object> r)throws Exception{return json(write(c.customer(),"POST",reservationPath(c,r)+"/withdrawals",JSONObjectUtils.toJSONString(Map.of("commandKey",UUID.randomUUID().toString(),"expectedRevision",r.get("proposalRevision")))));}
    void extensionMaintenance(){org.springframework.test.util.ReflectionTestUtils.invokeMethod(context.getBean("extensionReservationService"),"maintenance");}
    long reservationAttempts(){return jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_extension_audit WHERE action='ADMISSION'").query(Long.class).single();}
    Map<String,String> extensionUnchangedSources(){var all=extensionDomainFingerprint();all.keySet().removeIf(k->k.startsWith("cinenest_booking.booking_extension_")||k.equals("cinenest_booking.inventory_block"));return all;}
    Map<String,Object> expiringReservation(AccessCase c)throws Exception{
      var body=reservationBody(c);Object service=context.getBean("extensionReservationService"),clock=org.springframework.test.util.ReflectionTestUtils.getField(service,"clock");
      java.time.Instant fixture=jdbc.sql("SELECT clock_timestamp()-INTERVAL '599 seconds'").query(java.time.OffsetDateTime.class).single().toInstant();
      try{org.springframework.test.util.ReflectionTestUtils.setField(service,"clock",(java.util.function.Supplier<java.time.Instant>)()->fixture);return json(reserve(c,body));}finally{org.springframework.test.util.ReflectionTestUtils.setField(service,"clock",clock);}
    }
    void awaitReservationExpiry(Map<String,Object> r)throws Exception{java.time.Instant expires=java.time.Instant.parse(r.get("expiresAt").toString());for(int n=0;n<150;n++){if(!jdbc.sql("SELECT clock_timestamp()").query(java.time.OffsetDateTime.class).single().toInstant().isBefore(expires))return;Thread.sleep(20);}throw new AssertionError("Synthetic reservation deadline did not elapse");}
    @Test void reservationExactTailFrozenTermsAndOriginalPreserved()throws Exception{
      var c=accessCase();var body=reservationBody(c);var before=extensionUnchangedSources();String original=jdbc.sql("SELECT to_jsonb(i)::text FROM cinenest_booking.inventory_block i WHERE kind='CONFIRMED'").query(String.class).single();var r=json(reserve(c,body));
      assertThat(r).containsEntry("state","ACTIVE").containsEntry("effective",true).containsEntry("additionalMinor","100").containsEntry("bookingChanged",false).containsEntry("paymentRequested",false).containsEntry("occupancy","UNKNOWN").containsEntry("readiness","UNVERIFIED");
      var row=jdbc.sql("SELECT * FROM cinenest_booking.booking_extension_reservation").query().singleRow();var block=jdbc.sql("SELECT * FROM cinenest_booking.inventory_block WHERE kind='EXTENSION_HOLD'").query().singleRow();
      assertThat(block.get("session_start")).isEqualTo(row.get("original_until"));assertThat(block.get("session_end")).isEqualTo(row.get("proposed_until"));assertThat(block.get("blocked_until")).isEqualTo(row.get("proposed_until"));assertThat(block.get("buffer_minutes")).isEqualTo(0);
      assertThat(java.time.Duration.between(java.time.Instant.parse(r.get("createdAt").toString()),java.time.Instant.parse(r.get("expiresAt").toString())).getSeconds()).isEqualTo(600);
      assertThat(jdbc.sql("SELECT to_jsonb(i)::text FROM cinenest_booking.inventory_block i WHERE kind='CONFIRMED'").query(String.class).single()).isEqualTo(original);assertThat(extensionUnchangedSources()).isEqualTo(before);
      assertThat(JSONObjectUtils.toJSONString(r)).doesNotContain("tail_block","original_block","owner_id","evidence","credential");
    }
    @Test void reservationOwnerSessionCsrfAndMalformedAttempts()throws Exception{
      var c=accessCase();assertThat(new Browser().get(extensionReservations(c)+"/"+UUID.randomUUID()).statusCode()).isEqualTo(401);
      assertThat(write(c.allocator(),"POST",extensionReservations(c),JSONObjectUtils.toJSONString(reservationBody(c))).statusCode()).isEqualTo(404);
      assertThat(c.customer().call("POST",extensionReservations(c),Map.of()).statusCode()).isEqualTo(403);
      assertThat(write(c.customer(),"POST",extensionReservations(c),"{malformed").statusCode()).isEqualTo(400);assertThat(reservationAttempts()).isEqualTo(2);
      var body=reservationBody(c);body.put("acknowledged",false);assertThat(reserve(c,body).statusCode()).isEqualTo(400);
      assertThat(write(c.customer(),"POST",extensionReservations(c)+"?page=0",JSONObjectUtils.toJSONString(reservationBody(c))).statusCode()).isEqualTo(400);
      jdbc.sql("UPDATE cinenest_identity.http_session SET expiry_time=0,last_access_time=0").update();assertThat(c.customer().get(extensionReservations(c)+"/"+UUID.randomUUID()).statusCode()).isEqualTo(401);assertThat(reserve(c,reservationBodyWithoutRead()).statusCode()).isEqualTo(403);
    }
    Map<String,Object> reservationBodyWithoutRead(){return new HashMap<>(Map.of("commandKey",UUID.randomUUID().toString()));}
    @Test void reservationFiveAttemptsThenSixth429AndNoInventory()throws Exception{
      var c=accessCase();var before=extensionUnchangedSources();for(int n=0;n<5;n++)assertThat(reserve(c,reservationBodyWithoutRead()).statusCode()).isEqualTo(400);assertThat(reserve(c,reservationBodyWithoutRead()).statusCode()).isEqualTo(429);
      assertThat(reservationAttempts()).isEqualTo(6);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.inventory_block WHERE kind='EXTENSION_HOLD'").query(Integer.class).single()).isZero();assertThat(extensionUnchangedSources()).isEqualTo(before);
    }
    @Test void reservationRollingWindowExcludesOldDurableAttempts()throws Exception{
      var c=accessCase();jdbc.sql("INSERT INTO cinenest_booking.booking_extension_audit(event_id,owner_id,action,outcome,correlation_id,occurred_at) SELECT gen_random_uuid(),:a,'ADMISSION','ALLOW',gen_random_uuid(),clock_timestamp()-INTERVAL '61 seconds' FROM generate_series(1,5)").param("a",A).update();assertThat(reservation(c)).containsEntry("state","ACTIVE");assertThat(reservationAttempts()).isEqualTo(6);
    }
    @Test void reservationCommittedReplayFreeAndChangedPayloadConsumesBudget()throws Exception{
      var c=accessCase();var b=reservationBody(c);var r=json(reserve(c,b));for(int n=0;n<8;n++)assertThat(json(reserve(c,b))).isEqualTo(r);assertThat(reservationAttempts()).isEqualTo(1);
      var changed=new HashMap<>(b);changed.put("additionalMinutes",120);assertThat(reserve(c,changed).statusCode()).isEqualTo(409);assertThat(reservationAttempts()).isEqualTo(2);
      for(int n=0;n<3;n++){var other=new HashMap<>(b);other.put("commandKey",UUID.randomUUID().toString());assertThat(reserve(c,other).statusCode()).isEqualTo(409);}assertThat(reserve(c,reservationBodyWithoutRead()).statusCode()).isEqualTo(429);assertThat(json(reserve(c,b))).isEqualTo(r);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_extension_reservation").query(Integer.class).single()).isEqualTo(1);assertThat(withdrawReservation(c,r)).containsEntry("state","WITHDRAWN");assertThat(json(c.customer().get(reservationPath(c,r)))).containsEntry("state","WITHDRAWN");
    }
    @Test void reservationConcurrentInvalidAttemptsAcrossBookingsAndVenuesShareOwnerBudget()throws Exception{
      var c=accessCase();try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){
       var tasks=new java.util.ArrayList<java.util.concurrent.Future<Integer>>();for(int n=0;n<12;n++){String path="/api/bookings/"+UUID.randomUUID()+"/extension-reservations";tasks.add(pool.submit(()->write(c.customer(),"POST",path,"{}").statusCode()));}
       var counts=new HashMap<Integer,Integer>();for(var t:tasks)counts.merge(t.get(),1,Integer::sum);assertThat(counts).containsEntry(400,5).containsEntry(429,7);
      }assertThat(reservationAttempts()).isEqualTo(12);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_extension_reservation").query(Integer.class).single()).isZero();
      // Venue attributes cannot split this owner-only global budget.
      var b=reservationBodyWithoutRead();b.put("venueId",VB.toString());assertThat(reserve(c,b).statusCode()).isEqualTo(429);
    }
    @Test void reservationConcurrentIdenticalCreateHasSingleBlockAndStableReplay()throws Exception{
      var c=accessCase();var b=reservationBody(c);try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){
       var a=pool.submit(()->reserve(c,b));var z=pool.submit(()->reserve(c,b));var first=json(a.get());var second=json(z.get());assertThat(second).isEqualTo(first);
      }assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_extension_reservation").query(Integer.class).single()).isEqualTo(1);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.inventory_block WHERE kind='EXTENSION_HOLD'").query(Integer.class).single()).isEqualTo(1);
    }
    @Test void reservationMissingConfigurationAndAdmissionWriteFailureFailClosed()throws Exception{
      var c=accessCase();var b=reservationBody(c);Object service=context.getBean("extensionReservationService");Object rate=org.springframework.test.util.ReflectionTestUtils.getField(service,"rate");
      try{org.springframework.test.util.ReflectionTestUtils.setField(service,"rate",0);assertThat(reserve(c,b).statusCode()).isEqualTo(503);}finally{org.springframework.test.util.ReflectionTestUtils.setField(service,"rate",rate);}
      jdbc.sql("CREATE FUNCTION cinenest_booking.test_admission_fail() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.action='ADMISSION' THEN RAISE EXCEPTION 'Synthetic admission failure';END IF;RETURN NEW;END $$").update();jdbc.sql("CREATE TRIGGER test_admission_fail BEFORE INSERT ON cinenest_booking.booking_extension_audit FOR EACH ROW EXECUTE FUNCTION cinenest_booking.test_admission_fail()").update();try{assertThat(reserve(c,b).statusCode()).isEqualTo(503);}finally{jdbc.sql("DROP TRIGGER test_admission_fail ON cinenest_booking.booking_extension_audit").update();jdbc.sql("DROP FUNCTION cinenest_booking.test_admission_fail()").update();}
      assertThat(reservationAttempts()).isZero();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_extension_reservation").query(Integer.class).single()).isZero();
    }
    @Test void reservationStalePriceConfigurationRevisionAndTermsRejected()throws Exception{
      var c=accessCase();var base=reservationBody(c);for(String k:java.util.List.of("expectedAdditionalMinor","expectedPackageVersionId","expectedConfiguration","expectedPurchasedRevision","expectedLifecycleVersion")){
       var b=new HashMap<>(base);b.put("commandKey",UUID.randomUUID().toString());b.put(k,k.contains("Revision")||k.contains("Lifecycle")?99:"wrong");assertThat(reserve(c,b).statusCode()).isEqualTo(409);
      }assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.inventory_block WHERE kind='EXTENSION_HOLD'").query(Integer.class).single()).isZero();
    }
    @Test void reservationPendingAmendmentAndCredentialHistoryReject()throws Exception{
      var c=accessCase();var b=reservationBody(c);var proposal=json(write(c.customer(),"POST",amendments(c),JSONObjectUtils.toJSONString(amendmentBody(c))));assertThat(reserve(c,b).statusCode()).isEqualTo(409);
      json(write(c.customer(),"POST",amendments(c)+"/"+proposal.get("id")+"/withdrawals",JSONObjectUtils.toJSONString(amendmentCommand(proposal))));var credential=issueAccess(c);assertThat(reserve(c,b).statusCode()).isEqualTo(409);
      json(write(c.staff(),"POST",accessAdmin(credential)+"/revocations",JSONObjectUtils.toJSONString(accessBody(credential))));assertThat(reserve(c,b).statusCode()).isEqualTo(409);
    }
    @Test void reservationProtectsAgainstCancellationAmendmentAndIssuanceUntilWithdrawn()throws Exception{
      var c=accessCase();var amend=amendmentBodyAt(c,4,5);var r=reservation(c);assertThat(cancel(c,cancellationBody()).statusCode()).isEqualTo(409);assertThat(write(c.customer(),"POST",amendments(c),JSONObjectUtils.toJSONString(amend)).statusCode()).isEqualTo(409);
      assertThat(write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(Map.of("mode","ISSUE","bookingRevision",1,"expectedRevision",0,"expectedVersion",0,"commandKey",UUID.randomUUID().toString(),"reason","SYNTHETIC pending extension"))).statusCode()).isEqualTo(409);
      assertThat(withdrawReservation(c,r)).containsEntry("state","WITHDRAWN");assertThat(cancel(c,cancellationBody()).statusCode()).isEqualTo(200);
    }
    @Test void reservationCancellationRaceHasExactlyOneWinner()throws Exception{
      var c=accessCase();var b=reservationBody(c);try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){
       var x=pool.submit(()->reserve(c,b));var y=pool.submit(()->cancel(c,cancellationBody()));var statuses=java.util.List.of(x.get().statusCode(),y.get().statusCode());assertThat(statuses).containsExactlyInAnyOrder(200,409);
      }
    }
    @Test void reservationAmendmentRaceHasExactlyOneWinner()throws Exception{
      var c=accessCase();var b=reservationBody(c);var amend=amendmentBodyAt(c,4,5);try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){
       var x=pool.submit(()->reserve(c,b));var y=pool.submit(()->write(c.customer(),"POST",amendments(c),JSONObjectUtils.toJSONString(amend)));assertThat(java.util.List.of(x.get().statusCode(),y.get().statusCode())).containsExactlyInAnyOrder(200,409);
      }
    }
    @Test void reservationCredentialRaceHasExactlyOneWinner()throws Exception{
      var c=accessCase();var b=reservationBody(c);var issue=Map.of("mode","ISSUE","bookingRevision",1,"expectedRevision",0,"expectedVersion",0,"commandKey",UUID.randomUUID().toString(),"reason","SYNTHETIC extension race");try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){
       var x=pool.submit(()->reserve(c,b));var y=pool.submit(()->write(c.customer(),"POST",accessPath(c)+"/credentials",JSONObjectUtils.toJSONString(issue)));assertThat(java.util.List.of(x.get().statusCode(),y.get().statusCode())).containsExactlyInAnyOrder(200,409);
      }
    }
    @Test void reservationCleaningBufferAndAdjacentInventoryProtected()throws Exception{
      var c=accessCase();var b=reservationBody(c);java.time.OffsetDateTime until=jdbc.sql("SELECT blocked_until FROM cinenest_booking.inventory_block WHERE kind='CONFIRMED'").query(java.time.OffsetDateTime.class).single();UUID block=UUID.randomUUID();
      jdbc.sql("INSERT INTO cinenest_booking.inventory_block VALUES(:id,:v,:r,:s,:e,0,:e,true,'MAINTENANCE',0)").param("id",block).param("v",VA).param("r",RID).param("s",until.plusHours(1)).param("e",until.plusHours(2)).update();
      var r=json(reserve(c,b));assertThat(((Map<?,?>)r.get("additionalCoverage")).get("end")).isEqualTo(until.plusHours(1).toInstant().toString());withdrawReservation(c,r);
      jdbc.sql("UPDATE cinenest_booking.inventory_block SET session_start=session_start-INTERVAL '1 minute' WHERE block_id=:b").param("b",block).update();var next=new HashMap<>(b);next.put("commandKey",UUID.randomUUID().toString());assertThat(reserve(c,next).statusCode()).isEqualTo(409);
    }
    @Test void reservationCompetingOrdinaryHoldAndConfirmationTailAreRejected()throws Exception{
      var c=accessCase();var b=reservationBody(c);var until=jdbc.sql("SELECT blocked_until FROM cinenest_booking.inventory_block WHERE kind='CONFIRMED'").query(java.time.OffsetDateTime.class).single();
      // Existing authoritative hold creation protects the same room and tail under the original exclusion constraint.
      var hreq=request(c.allocator(),until.atZoneSameInstant(java.time.ZoneId.of("Asia/Colombo")).toLocalDateTime().toString());held(c.allocator(),hreq);assertThat(reserve(c,b).statusCode()).isEqualTo(409);
    }
    @Test void reservationCalendarAndMaintenanceReadCompatibleWithoutMutation()throws Exception{
      var c=accessCase();var r=reservation(c);var before=extensionUnchangedSources();String date=local().substring(0,10);var calendar=json(c.customer().get("/api/rooms/"+RID+"/availability/calendar?date="+date+"&durationMinutes=180&guests=4"));assertThat(calendar).containsEntry("complete",true);
      assertThat(calendar.get("items").toString()).contains("TEMPORARILY_HELD");grantTo(STAFF,VA,"inventory.read");var impact=json(c.staff().get("/api/admin/venues/"+VA+"/rooms/"+RID+"/maintenance-impact?startLocal="+date+"T00:00&endLocal="+java.time.LocalDate.parse(date).plusDays(1)+"T00:00"));assertThat(((Map<?,?>)impact.get("counts")).get("activeHolds")).isEqualTo(1L);assertThat(impact).containsEntry("complete",true).containsEntry("readiness","UNVERIFIED");
      assertThat(json(c.customer().get(reservationPath(c,r)))).containsEntry("state","ACTIVE");assertThat(extensionUnchangedSources()).containsAllEntriesOf(before.entrySet().stream().filter(e->!e.getKey().equals("cinenest_booking.maintenance_impact_read_audit")).collect(java.util.stream.Collectors.toMap(Map.Entry::getKey,Map.Entry::getValue)));
    }
    @Test void reservationExpiryReadIsObservationalAndWorkerReleasesOnlyTail()throws Exception{
      var c=accessCase();var r=expiringReservation(c);awaitReservationExpiry(r);var observed=json(c.customer().get(reservationPath(c,r)));assertThat(observed).containsEntry("state","ACTIVE").containsEntry("effective",false).containsEntry("pendingReconciliation",true);assertThat(jdbc.sql("SELECT blocking FROM cinenest_booking.inventory_block WHERE kind='EXTENSION_HOLD'").query(Boolean.class).single()).isTrue();
      extensionMaintenance();assertThat(json(c.customer().get(reservationPath(c,r)))).containsEntry("state","EXPIRED");assertThat(jdbc.sql("SELECT blocking FROM cinenest_booking.inventory_block WHERE kind='CONFIRMED'").query(Boolean.class).single()).isTrue();assertThat(jdbc.sql("SELECT blocking FROM cinenest_booking.inventory_block WHERE kind='EXTENSION_HOLD'").query(Boolean.class).single()).isFalse();
    }
    @Test void reservationReconcilesAtExactDeadlineWithoutRoomFacts() throws Exception {
        var c = accessCase();
        var reservation = reservation(c);
        var reservationId = UUID.fromString(reservation.get("reservationId").toString());
        var deadline = java.time.Instant.parse(reservation.get("expiresAt").toString());
        Object service = context.getBean("extensionReservationService");
        Object originalClock = org.springframework.test.util.ReflectionTestUtils.getField(service, "clock");
        var originalRooms = (com.cinenest.rooms.InventoryConstraints) org.springframework.test.util.ReflectionTestUtils.getField(service, "rooms");
        var unavailable = org.mockito.Mockito.mock(com.cinenest.rooms.InventoryConstraints.class);
        org.mockito.Mockito.doAnswer(call -> {
            originalRooms.lock(call.getArgument(0));
            return null;
        }).when(unavailable).lock(VA);
        org.mockito.Mockito.when(unavailable.inspect(RID)).thenReturn(java.util.Optional.empty());
        var unchanged = extensionUnchangedSources();
        String original = jdbc.sql("SELECT to_jsonb(i)::text FROM cinenest_booking.inventory_block i WHERE kind='CONFIRMED'")
                .query(String.class).single();
        try {
            org.springframework.test.util.ReflectionTestUtils.setField(service, "clock", (java.util.function.Supplier<java.time.Instant>) () -> deadline.minusNanos(1_000));
            extensionMaintenance();
            assertThat(jdbc.sql("SELECT state FROM cinenest_booking.booking_extension_reservation").query(String.class).single())
                    .isEqualTo("ACTIVE");
            assertThat(jdbc.sql("SELECT blocking FROM cinenest_booking.inventory_block WHERE kind='EXTENSION_HOLD'")
                    .query(Boolean.class).single()).isTrue();

            org.springframework.test.util.ReflectionTestUtils.setField(service, "rooms", unavailable);
            org.springframework.test.util.ReflectionTestUtils.setField(service, "clock", (java.util.function.Supplier<java.time.Instant>) () -> deadline);
            var start = new java.util.concurrent.CyclicBarrier(2);
            try (var pool = java.util.concurrent.Executors.newFixedThreadPool(2)) {
                java.util.concurrent.Callable<Void> reconcile = () -> {
                    start.await(5, java.util.concurrent.TimeUnit.SECONDS);
                    extensionMaintenance();
                    return null;
                };
                var first = pool.submit(reconcile);
                var second = pool.submit(reconcile);
                first.get(15, java.util.concurrent.TimeUnit.SECONDS);
                second.get(15, java.util.concurrent.TimeUnit.SECONDS);
            }
            extensionMaintenance();
            org.mockito.Mockito.verify(unavailable, org.mockito.Mockito.never()).inspect(RID);
        } finally {
            org.springframework.test.util.ReflectionTestUtils.setField(service, "rooms", originalRooms);
            org.springframework.test.util.ReflectionTestUtils.setField(service, "clock", originalClock);
        }
        assertThat(jdbc.sql("SELECT state,revision FROM cinenest_booking.booking_extension_reservation WHERE reservation_id=:id")
                .param("id", reservationId).query().singleRow()).containsEntry("state", "EXPIRED").containsEntry("revision", 1L);
        assertThat(jdbc.sql("SELECT blocking,revision FROM cinenest_booking.inventory_block WHERE kind='EXTENSION_HOLD'")
                .query().singleRow()).containsEntry("blocking", false).containsEntry("revision", 1L);
        assertThat(jdbc.sql("SELECT to_jsonb(i)::text FROM cinenest_booking.inventory_block i WHERE kind='CONFIRMED'")
                .query(String.class).single()).isEqualTo(original);
        assertThat(jdbc.sql("""
                SELECT booking_id,owner_id,reservation_revision,correlation_id
                FROM cinenest_booking.booking_extension_audit
                WHERE reservation_id=:id AND action='EXPIRED' AND outcome='ALLOW'
                """).param("id", reservationId).query().singleRow())
                .containsEntry("booking_id", c.booking()).containsEntry("owner_id", null)
                .containsEntry("reservation_revision", 1L).hasEntrySatisfying("correlation_id", value -> assertThat(value).isNotNull());
        assertThatThrownBy(() -> jdbc.sql("UPDATE cinenest_booking.booking_extension_reservation SET state='ACTIVE'").update())
                .hasStackTraceContaining("Extension transition invalid");
        assertThat(extensionUnchangedSources()).isEqualTo(unchanged);
    }
    @Test void reservationConfigurationInvalidationIsAuditedAndTailOnly()throws Exception{
      var c=accessCase();var r=reservation(c);jdbc.sql("UPDATE cinenest_rooms.venue SET version=version+1 WHERE venue_id=:v").param("v",VA).update();assertThat(json(c.customer().get(reservationPath(c,r)))).containsEntry("pendingReconciliation",true);extensionMaintenance();assertThat(json(c.customer().get(reservationPath(c,r)))).containsEntry("state","INVALIDATED");assertThat(jdbc.sql("SELECT state FROM cinenest_booking.booking").query(String.class).single()).isEqualTo("SIMULATED_CONFIRMED");
    }
    @Test void reservationAuditFailureRollsBackCreationButRetainsAdmission()throws Exception{
      var c=accessCase();var b=reservationBody(c);jdbc.sql("CREATE FUNCTION cinenest_booking.test_extension_audit_fail() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.action='CREATE' THEN RAISE EXCEPTION 'Synthetic transition audit failure';END IF;RETURN NEW;END $$").update();jdbc.sql("CREATE TRIGGER test_extension_audit_fail BEFORE INSERT ON cinenest_booking.booking_extension_audit FOR EACH ROW EXECUTE FUNCTION cinenest_booking.test_extension_audit_fail()").update();try{assertThat(reserve(c,b).statusCode()).isEqualTo(503);}finally{jdbc.sql("DROP TRIGGER test_extension_audit_fail ON cinenest_booking.booking_extension_audit").update();jdbc.sql("DROP FUNCTION cinenest_booking.test_extension_audit_fail()").update();}
      assertThat(reservationAttempts()).isEqualTo(1);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.inventory_block WHERE kind='EXTENSION_HOLD'").query(Integer.class).single()).isZero();assertThat(json(reserve(c,b))).containsEntry("state","ACTIVE");
    }
    @Test void reservationDeferredAuditFailureAndCleanupPendingRemainBlocking()throws Exception{
      var c=accessCase();var r=expiringReservation(c);awaitReservationExpiry(r);jdbc.sql("CREATE FUNCTION cinenest_booking.test_extension_commit_fail() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.action='EXPIRED' THEN RAISE EXCEPTION 'Synthetic commit audit fault';END IF;RETURN NEW;END $$").update();jdbc.sql("CREATE CONSTRAINT TRIGGER test_extension_commit_fail AFTER INSERT ON cinenest_booking.booking_extension_audit DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION cinenest_booking.test_extension_commit_fail()").update();
      try{assertThatThrownBy(()->extensionMaintenance()).isInstanceOf(RuntimeException.class);assertThat(json(c.customer().get(reservationPath(c,r)))).containsEntry("pendingReconciliation",true);String date=local().substring(0,10);assertThat(json(c.customer().get("/api/rooms/"+RID+"/availability/calendar?date="+date+"&durationMinutes=180&guests=4")).get("items").toString()).contains("PENDING_RECONCILIATION");assertThat(jdbc.sql("SELECT blocking FROM cinenest_booking.inventory_block WHERE kind='EXTENSION_HOLD'").query(Boolean.class).single()).isTrue();}
      finally{jdbc.sql("DROP TRIGGER test_extension_commit_fail ON cinenest_booking.booking_extension_audit").update();jdbc.sql("DROP FUNCTION cinenest_booking.test_extension_commit_fail()").update();}extensionMaintenance();assertThat(json(c.customer().get(reservationPath(c,r)))).containsEntry("state","EXPIRED");
    }
    @Test void reservationWithdrawalReplayNoRenewalAndMandatoryAudit()throws Exception{
      var c=accessCase();var r=reservation(c);var b=new HashMap<>(Map.of("expectedRevision",r.get("proposalRevision"),"commandKey",UUID.randomUUID().toString()));String path=reservationPath(c,r)+"/withdrawals";var result=json(write(c.customer(),"POST",path,JSONObjectUtils.toJSONString(b)));assertThat(result).containsEntry("state","WITHDRAWN").containsEntry("expiresAt",r.get("expiresAt"));assertThat(json(write(c.customer(),"POST",path,JSONObjectUtils.toJSONString(b)))).isEqualTo(result);b.put("expectedRevision",1);assertThat(write(c.customer(),"POST",path,JSONObjectUtils.toJSONString(b)).statusCode()).isEqualTo(409);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_extension_audit WHERE action='WITHDRAWN'").query(Integer.class).single()).isEqualTo(1);
    }
    @Test void reservationRestartRecoveryAndBudgetSurviveSeparateApplication()throws Exception{
      var c=accessCase();var r=expiringReservation(c);Process child=restartedWorker("extension-restart");try{awaitRefundRestart(child,"extension-restart");for(int n=0;n<100;n++){if(jdbc.sql("SELECT state FROM cinenest_booking.booking_extension_reservation").query(String.class).single().equals("EXPIRED"))break;Thread.sleep(20);}assertThat(jdbc.sql("SELECT state FROM cinenest_booking.booking_extension_reservation").query(String.class).single()).isEqualTo("EXPIRED");assertThat(reservationAttempts()).isEqualTo(1);}finally{stopWorker(child);}
      assertThat(jdbc.sql("SELECT blocking FROM cinenest_booking.inventory_block WHERE kind='CONFIRMED'").query(Boolean.class).single()).isTrue();
    }

    String extensionChildOrigin(String name)throws Exception{var matcher=java.util.regex.Pattern.compile("Tomcat started on port ([0-9]+)").matcher(java.nio.file.Files.readString(STORE.resolve(name+".log")));assertThat(matcher.find()).isTrue();return "http://127.0.0.1:"+matcher.group(1);}
    HttpResponse<String> otherInstance(Browser b,String origin,String path,String body)throws Exception{if(b.csrfToken==null)b.csrfToken=JSONObjectUtils.parse(b.get("/api/session/csrf").body()).get("token").toString();return client.send(HttpRequest.newBuilder(URI.create(origin+path)).header("Cookie",b.cookie).header("Content-Type","application/json").header("X-CSRF-TOKEN",b.csrfToken).POST(HttpRequest.BodyPublishers.ofString(body)).build(),HttpResponse.BodyHandlers.ofString());}
    @Test void reservationBudgetSharedAcrossApplicationInstancesAndRestart()throws Exception{
      var c=accessCase();for(int n=0;n<4;n++)assertThat(reserve(c,reservationBodyWithoutRead()).statusCode()).isEqualTo(400);
      Process first=restartedWorker("extension-budget-one");try{awaitRefundRestart(first,"extension-budget-one");String origin=extensionChildOrigin("extension-budget-one");assertThat(c.customer().get(origin+"/api/accounts/me").statusCode()).isEqualTo(200);assertThat(otherInstance(c.customer(),origin,extensionReservations(c),"{}").statusCode()).isEqualTo(400);assertThat(reserve(c,reservationBodyWithoutRead()).statusCode()).isEqualTo(429);}finally{stopWorker(first);}
      Process second=restartedWorker("extension-budget-two");try{awaitRefundRestart(second,"extension-budget-two");assertThat(otherInstance(c.customer(),extensionChildOrigin("extension-budget-two"),extensionReservations(c),"{}").statusCode()).isEqualTo(429);}finally{stopWorker(second);}
      assertThat(reservationAttempts()).isEqualTo(7);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_extension_reservation").query(Integer.class).single()).isZero();
    }
    @Test void reservationOwnerUniqueIndexIndependentOfBookingLimit()throws Exception{
      var c=accessCase();reservation(c);assertThatThrownBy(()->jdbc.sql("INSERT INTO cinenest_booking.booking_extension_reservation SELECT (jsonb_populate_record(NULL::cinenest_booking.booking_extension_reservation,to_jsonb(e)||jsonb_build_object('reservation_id',CAST(:r AS text),'booking_id',CAST(:b AS text),'tail_block',CAST(:t AS text)))).* FROM cinenest_booking.booking_extension_reservation e").param("r",UUID.randomUUID().toString()).param("b",UUID.randomUUID().toString()).param("t",UUID.randomUUID().toString()).update()).hasStackTraceContaining("one_active_extension_owner");
    }
    @Test void reservationChangedJsonValueTypeIsNotACommittedReplay()throws Exception{
      var c=accessCase();var b=reservationBody(c);json(reserve(c,b));var changed=new HashMap<>(b);changed.put("additionalMinutes","60");assertThat(reserve(c,changed).statusCode()).isEqualTo(409);assertThat(reservationAttempts()).isEqualTo(2);
    }

    @Test void reservationCreationCommitAndWithdrawalAuditFailuresRollBackAllDomainEffects()throws Exception{
      var c=accessCase();var body=reservationBody(c);jdbc.sql("CREATE FUNCTION cinenest_booking.test_extension_create_commit() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.action='CREATE' THEN RAISE EXCEPTION 'Synthetic create commit fault';END IF;RETURN NEW;END $$").update();jdbc.sql("CREATE CONSTRAINT TRIGGER test_extension_create_commit AFTER INSERT ON cinenest_booking.booking_extension_audit DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION cinenest_booking.test_extension_create_commit()").update();
      try{assertThat(reserve(c,body).statusCode()).isEqualTo(503);assertThat(reservationAttempts()).isEqualTo(1);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.inventory_block WHERE kind='EXTENSION_HOLD'").query(Integer.class).single()).isZero();}finally{jdbc.sql("DROP TRIGGER test_extension_create_commit ON cinenest_booking.booking_extension_audit").update();jdbc.sql("DROP FUNCTION cinenest_booking.test_extension_create_commit()").update();}
      var r=json(reserve(c,body));jdbc.sql("CREATE FUNCTION cinenest_booking.test_extension_withdraw_audit() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.action='WITHDRAWN' THEN RAISE EXCEPTION 'Synthetic withdrawal audit fault';END IF;RETURN NEW;END $$").update();jdbc.sql("CREATE TRIGGER test_extension_withdraw_audit BEFORE INSERT ON cinenest_booking.booking_extension_audit FOR EACH ROW EXECUTE FUNCTION cinenest_booking.test_extension_withdraw_audit()").update();
      try{assertThat(write(c.customer(),"POST",reservationPath(c,r)+"/withdrawals",JSONObjectUtils.toJSONString(Map.of("commandKey",UUID.randomUUID().toString(),"expectedRevision",0))).statusCode()).isEqualTo(503);assertThat(json(c.customer().get(reservationPath(c,r)))).containsEntry("state","ACTIVE");assertThat(jdbc.sql("SELECT blocking FROM cinenest_booking.inventory_block WHERE kind='EXTENSION_HOLD'").query(Boolean.class).single()).isTrue();}finally{jdbc.sql("DROP TRIGGER test_extension_withdraw_audit ON cinenest_booking.booking_extension_audit").update();jdbc.sql("DROP FUNCTION cinenest_booking.test_extension_withdraw_audit()").update();}
    }
    @Test void reservationV24UpgradeRetainsHistoryAndOverlapConstraint()throws Exception{
      String url=System.getenv("CINENEST_DB_URL"),user=System.getenv("CINENEST_DB_USER"),password=System.getenv("CINENEST_DB_PASSWORD"),db="extension_upgrade_"+UUID.randomUUID().toString().replace("-","");String target=url.substring(0,url.lastIndexOf('/')+1)+db;
      try(var c=DriverManager.getConnection(url,user,password);var st=c.createStatement()){st.execute("CREATE DATABASE "+db);}
      try{Flyway.configure().dataSource(target,user,password).target("24").load().migrate();try(var c=DriverManager.getConnection(target,user,password);var st=c.createStatement()){st.execute("INSERT INTO cinenest_rooms.venue(venue_id,code,display_name,timezone) VALUES('00000000-0000-4000-8000-000000000001','KEEP','Retained V24','Asia/Colombo')");}
       var f=Flyway.configure().dataSource(target,user,password).target("25").load();assertThat(f.migrate().migrationsExecuted).isEqualTo(1);assertThat(f.migrate().migrationsExecuted).isZero();f.validate();
       try(var c=DriverManager.getConnection(target,user,password);var st=c.createStatement();var rs=st.executeQuery("SELECT (SELECT count(*) FROM cinenest_rooms.venue WHERE code='KEEP'),(SELECT count(*) FROM pg_constraint WHERE conrelid='cinenest_booking.inventory_block'::regclass AND contype='x'),(SELECT count(*) FROM cinenest_identity.access_grant)")){rs.next();assertThat(rs.getInt(1)).isEqualTo(1);assertThat(rs.getInt(2)).isEqualTo(1);assertThat(rs.getInt(3)).isZero();}
      }finally{try(var c=DriverManager.getConnection(url,user,password);var st=c.createStatement()){st.execute("DROP DATABASE "+db);}}
    }

    @Test void reservationDatabaseBackstopPreservesOriginalAndRejectsOrphanTail()throws Exception{
      var c=accessCase();reservation(c);assertThatThrownBy(()->jdbc.sql("UPDATE cinenest_booking.inventory_block SET blocking=false,revision=revision+1 WHERE kind='CONFIRMED'").update()).hasStackTraceContaining("Original inventory has pending extension");assertThat(jdbc.sql("SELECT blocking FROM cinenest_booking.inventory_block WHERE kind='CONFIRMED'").query(Boolean.class).single()).isTrue();
      assertThatThrownBy(()->jdbc.sql("INSERT INTO cinenest_booking.inventory_block(block_id,venue_id,room_id,session_start,session_end,buffer_minutes,blocked_until,blocking,kind) VALUES(:id,:v,:r,'2032-01-01T00:00:00Z','2032-01-01T01:00:00Z',0,'2032-01-01T01:00:00Z',true,'EXTENSION_HOLD')").param("id",UUID.randomUUID()).param("v",VA).param("r",RID).update()).hasStackTraceContaining("Orphan or inconsistent extension block");
    }

    @Test void reservationMaximumDurationConfirmedConflictAndSuspensionFailClosed()throws Exception{
      var c=accessCase();var b=reservationBody(c);var excessive=new HashMap<>(b);excessive.put("additionalMinutes",120);assertThat(reserve(c,excessive).statusCode()).isEqualTo(409);
      var until=jdbc.sql("SELECT blocked_until FROM cinenest_booking.inventory_block WHERE kind='CONFIRMED'").query(java.time.OffsetDateTime.class).single();jdbc.sql("INSERT INTO cinenest_booking.inventory_block VALUES(:id,:v,:r,:s,:e,0,:e,true,'CONFIRMED',0)").param("id",UUID.randomUUID()).param("v",VA).param("r",RID).param("s",until).param("e",until.plusHours(3)).update();assertThat(reserve(c,b).statusCode()).isEqualTo(409);
      jdbc.sql("UPDATE cinenest_identity.account SET eligibility='SUSPENDED' WHERE account_id=:a").param("a",A).update();assertThat(reserve(c,b).statusCode()).isEqualTo(401);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.inventory_block WHERE kind='EXTENSION_HOLD'").query(Integer.class).single()).isZero();
    }
    @Test void reservationDeadlineClipsToStartAndCreationDisableDoesNotStrandWithdrawal()throws Exception{
      var c=accessCase();var b=reservationBody(c);Object service=context.getBean("extensionReservationService"),clock=org.springframework.test.util.ReflectionTestUtils.getField(service,"clock");
      java.time.Instant start=jdbc.sql("SELECT session_start FROM cinenest_booking.inventory_block WHERE kind='CONFIRMED'").query(java.time.OffsetDateTime.class).single().toInstant();Map<String,Object> r;
      try{org.springframework.test.util.ReflectionTestUtils.setField(service,"clock",(java.util.function.Supplier<java.time.Instant>)()->start.minusSeconds(30));r=json(reserve(c,b));assertThat(r).containsEntry("expiresAt",start.toString());}finally{org.springframework.test.util.ReflectionTestUtils.setField(service,"clock",clock);}
      Object rate=org.springframework.test.util.ReflectionTestUtils.getField(service,"rate");try{org.springframework.test.util.ReflectionTestUtils.setField(service,"rate",0);assertThat(json(c.customer().get(reservationPath(c,r)))).containsEntry("state","ACTIVE");assertThat(withdrawReservation(c,r)).containsEntry("state","WITHDRAWN");}finally{org.springframework.test.util.ReflectionTestUtils.setField(service,"rate",rate);}
    }
    com.cinenest.booking.ExtensionReservationContext.Observation reservationContext(UUID owner,AccessCase c,Map<String,Object> r){
      return new org.springframework.transaction.support.TransactionTemplate(transactions).execute(t->context.getBean(com.cinenest.booking.ExtensionReservationContext.class).observeOwned(owner,c.booking(),UUID.fromString(r.get("reservationId").toString())));
    }
    @Test void typedReservationContextPreservesHttpContractAndHasNoDomainWrites()throws Exception{
      var c=accessCase();var r=reservation(c);var before=extensionDomainFingerprint();before.remove("cinenest_booking.booking_extension_audit");var o=reservationContext(A,c,r);
      assertThat(o.bookingId()).isEqualTo(c.booking());assertThat(o.venueId()).isEqualTo(VA);assertThat(o.state()).isEqualTo(com.cinenest.booking.ExtensionReservationContext.State.ACTIVE);
      assertThat(o.additionalMinor()).isEqualTo(100);assertThat(o.currency()).isEqualTo("LKR");assertThat(o.purchasedRevision()).isEqualTo(1);assertThat(o.lifecycleVersion()).isZero();assertThat(o.effective()).isTrue();assertThat(o.pendingReconciliation()).isFalse();
      var http=json(c.customer().get(reservationPath(c,r)));assertThat(http).containsEntry("additionalMinor",Long.toString(o.additionalMinor())).containsEntry("effective",o.effective()).containsEntry("state",o.state().name()).containsEntry("paymentRequested",false).containsEntry("bookingChanged",false);
      assertThat(http).doesNotContainKeys("venueId","configuration","lifecycleVersion","ownerId","creditId","canFund","financiallyEligible");
      assertThat(http.get("expiresAt")).isEqualTo(o.expiresAt().toString());assertThat(o.additionalCoverage().start()).isEqualTo(o.originalSession().blockedUntil());
      var after=extensionDomainFingerprint();after.remove("cinenest_booking.booking_extension_audit");assertThat(after).isEqualTo(before);
      assertThatThrownBy(()->o.reasons().add("AVAILABLE")).isInstanceOf(UnsupportedOperationException.class);
    }
    @Test void typedReservationContextRequiresCallerTransaction(){
      assertThatThrownBy(()->context.getBean(com.cinenest.booking.ExtensionReservationContext.class).observeOwned(A,UUID.randomUUID(),UUID.randomUUID())).isInstanceOf(IllegalStateException.class).hasMessage("Caller transaction required");
    }
    @Test void typedReservationContextDeniesWrongOwnerMissingAndMismatchedReservation()throws Exception{
      var c=accessCase();var r=reservation(c);
      for(UUID actor:java.util.List.of(B,STAFF))assertThatThrownBy(()->reservationContext(actor,c,r)).isInstanceOf(com.cinenest.booking.ExtensionReservationContext.Rejected.class).satisfies(e->assertThat(((com.cinenest.booking.ExtensionReservationContext.Rejected)e).status()).isEqualTo(404));
      var missing=new HashMap<>(r);missing.put("reservationId",UUID.randomUUID().toString());assertThatThrownBy(()->reservationContext(A,c,missing)).isInstanceOf(com.cinenest.booking.ExtensionReservationContext.Rejected.class).satisfies(e->assertThat(((com.cinenest.booking.ExtensionReservationContext.Rejected)e).status()).isEqualTo(404));
    }
    @Test void typedReservationContextRechecksCurrentAccountEligibility()throws Exception{
      var c=accessCase();var r=reservation(c);jdbc.sql("UPDATE cinenest_identity.account SET eligibility='SUSPENDED',revision=revision+1 WHERE account_id=:a").param("a",A).update();
      assertThatThrownBy(()->reservationContext(A,c,r)).isInstanceOf(com.cinenest.booking.ExtensionReservationContext.Rejected.class).satisfies(e->assertThat(((com.cinenest.booking.ExtensionReservationContext.Rejected)e).status()).isEqualTo(403));
    }
    @Test void typedReservationContextExpiredObservationDoesNotReconcileOrRenew()throws Exception{
      var c=accessCase();var r=reservation(c);Object service=context.getBean("extensionReservationService"),clock=org.springframework.test.util.ReflectionTestUtils.getField(service,"clock");var before=extensionDomainFingerprint();before.remove("cinenest_booking.booking_extension_audit");
      try{org.springframework.test.util.ReflectionTestUtils.setField(service,"clock",(java.util.function.Supplier<java.time.Instant>)()->java.time.Instant.parse(r.get("expiresAt").toString()));var o=reservationContext(A,c,r);assertThat(o.state()).isEqualTo(com.cinenest.booking.ExtensionReservationContext.State.ACTIVE);assertThat(o.effective()).isFalse();assertThat(o.pendingReconciliation()).isTrue();assertThat(o.reasons()).containsExactly("PENDING_RECONCILIATION");assertThat(o.expiresAt().toString()).isEqualTo(r.get("expiresAt"));}
      finally{org.springframework.test.util.ReflectionTestUtils.setField(service,"clock",clock);}
      var after=extensionDomainFingerprint();after.remove("cinenest_booking.booking_extension_audit");assertThat(after).isEqualTo(before);
    }
    @Test void typedReservationContextPreservesWithdrawnAndInvalidConfiguration()throws Exception{
      var c=accessCase();var r=reservation(c);jdbc.sql("UPDATE cinenest_rooms.room SET enabled=false,version=version+1 WHERE room_id=:r").param("r",RID).update();var invalid=reservationContext(A,c,r);assertThat(invalid.effective()).isFalse();assertThat(invalid.pendingReconciliation()).isTrue();
      var w=withdrawReservation(c,r);var o=reservationContext(A,c,w);assertThat(o.state()).isEqualTo(com.cinenest.booking.ExtensionReservationContext.State.WITHDRAWN);assertThat(o.effective()).isFalse();assertThat(o.pendingReconciliation()).isFalse();
    }
    @Test void typedReservationContextReadAuditParticipatesInCallerRollbackAndFailsClosed()throws Exception{
      var c=accessCase();var r=reservation(c);var tx=new org.springframework.transaction.support.TransactionTemplate(transactions);
      tx.executeWithoutResult(t->{context.getBean(com.cinenest.booking.ExtensionReservationContext.class).observeOwned(A,c.booking(),UUID.fromString(r.get("reservationId").toString()));t.setRollbackOnly();});
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_extension_audit WHERE action='READ'").query(Integer.class).single()).isZero();
      jdbc.sql("ALTER TABLE cinenest_booking.booking_extension_audit ADD CONSTRAINT context_audit_fault CHECK(action<>'READ')").update();
      try{assertThatThrownBy(()->reservationContext(A,c,r)).isInstanceOf(com.cinenest.booking.ExtensionReservationContext.Rejected.class).satisfies(e->{assertThat(((com.cinenest.booking.ExtensionReservationContext.Rejected)e).status()).isEqualTo(503);assertThat(e.getMessage()).doesNotContain("SQL","context_audit_fault");});assertThat(c.customer().get(reservationPath(c,r)).statusCode()).isEqualTo(503);}
      finally{jdbc.sql("ALTER TABLE cinenest_booking.booking_extension_audit DROP CONSTRAINT context_audit_fault").update();}
      assertThat(reservationContext(A,c,r).effective()).isTrue();
    }
    @Test void typedReservationContextConcurrentWithdrawalReturnsCoherentObservation()throws Exception{
      var c=accessCase();var r=reservation(c);try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){
       var read=pool.submit(()->reservationContext(A,c,r));var write=pool.submit(()->withdrawReservation(c,r));var o=read.get();assertThat(write.get()).containsEntry("state","WITHDRAWN");
       assertThat(o.state()).isIn(com.cinenest.booking.ExtensionReservationContext.State.ACTIVE,com.cinenest.booking.ExtensionReservationContext.State.WITHDRAWN);assertThat(o.effective()).isEqualTo(o.state()==com.cinenest.booking.ExtensionReservationContext.State.ACTIVE);
      }assertThat(reservationContext(A,c,r).state()).isEqualTo(com.cinenest.booking.ExtensionReservationContext.State.WITHDRAWN);
    }
    private Map<String,Object> fundingCommand(Map<String,Object> reservation) {
        return new HashMap<>(Map.of(
                "commandKey", UUID.randomUUID().toString(), "venueId", VA.toString(),
                "purchasedRevision", reservation.get("purchasedRevision"),
                "reservationRevision", reservation.get("proposalRevision"),
                "packageVersionId", reservation.get("packageVersionId"),
                "termsVersion", reservation.get("termsVersion"),
                "amountMinor", reservation.get("additionalMinor"),
                "currency", reservation.get("currency"), "acknowledged", true));
    }

    private HttpResponse<String> requestFunding(Browser actor, String path, Map<String,Object> command)
            throws Exception {
        return write(actor, "POST", path, JSONObjectUtils.toJSONString(command));
    }

    private Map<String,String> fundingProtectedDomain() {
        var fingerprint = recoveryDomain();
        fingerprint.remove("cinenest_payments.extension_funding_request");
        fingerprint.remove("cinenest_payments.extension_funding_audit");
        return fingerprint;
    }

    private Map<String,Object> persistedFunding(UUID key) {
        return jdbc.sql("""
                SELECT to_jsonb(r)::text AS request
                FROM cinenest_payments.extension_funding_request r WHERE command_key=:key
                """).param("key", key).query().singleRow();
    }

    @Test
    @org.junit.jupiter.api.condition.EnabledIfEnvironmentVariable(
            named="CINENEST_EXTENSION_FUNDING_QUALIFICATION", matches="AUTHORIZED_DISPOSABLE")
    void v43FundingOwnerHttpRecoversOriginalUnfundedRequestAndDeniesOtherScope() throws Exception {
        var c = accessCase();
        var reservation = reservation(c);
        String path = reservationPath(c, reservation) + "/funding-request";
        var command = fundingCommand(reservation);
        UUID key = UUID.fromString(command.get("commandKey").toString());
        String recovery = path + "/commands/" + key;
        var other = signedIn("customer-b");
        var before = fundingProtectedDomain();

        assertThat(new Browser().get(path).statusCode()).isEqualTo(401);
        assertThat(new Browser().get(recovery).statusCode()).isEqualTo(401);
        assertThat(c.customer().call("POST", path, Map.of()).statusCode()).isEqualTo(403);
        assertThat(requestFunding(other, path, command).statusCode()).isEqualTo(404);
        var wrongVenue = new HashMap<>(command);
        wrongVenue.put("venueId", VB.toString());
        assertThat(requestFunding(c.customer(), path, wrongVenue).statusCode()).isEqualTo(404);
        assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.extension_funding_request WHERE command_key=:key")
                .param("key", key).query(Long.class).single()).isZero();

        // Discard the initial response body and recover the committed request using the original key.
        assertThat(requestFunding(c.customer(), path, command).statusCode()).isEqualTo(200);
        var response = c.customer().get(recovery);
        var recovered = json(response);
        assertThat(response.headers().firstValue("Cache-Control")).hasValueSatisfying(
                value -> assertThat(value.split(", *")).contains("private", "no-store"));
        assertThat(recovered).containsEntry("bookingId", c.booking().toString())
                .containsEntry("reservationId", reservation.get("reservationId")).containsEntry("commandKey", key.toString())
                .containsEntry("venueId", VA.toString()).containsEntry("amountMinor", command.get("amountMinor"))
                .containsEntry("packageVersionId", command.get("packageVersionId"))
                .containsEntry("termsVersion", command.get("termsVersion"))
                .containsEntry("state", "PENDING").containsEntry("synthetic", true).containsEntry("funded", false);
        assertThat(recovered).doesNotContainKeys("ownerId", "commandHash", "paymentInstructions", "creditId");
        var stored = persistedFunding(key);
        assertThat(json(requestFunding(c.customer(), path, command)).get("requestId")).isEqualTo(recovered.get("requestId"));
        assertThat(json(c.customer().get(path)).get("requestId")).isEqualTo(recovered.get("requestId"));
        assertThat(other.get(path).statusCode()).isEqualTo(404);
        assertThat(other.get(recovery).statusCode()).isEqualTo(404);
        assertThat(c.customer().get(path + "/commands/" + UUID.randomUUID()).statusCode()).isEqualTo(404);

        var changed = new HashMap<>(command);
        changed.put("amountMinor", "1");
        assertThat(requestFunding(c.customer(), path, changed).statusCode()).isEqualTo(409);
        assertThat(persistedFunding(key)).isEqualTo(stored);
        assertThat(jdbc.sql("""
                SELECT count(*) FROM cinenest_payments.extension_funding_audit
                WHERE request_id=:request AND actor_id=:actor
                """).param("request", UUID.fromString(recovered.get("requestId").toString()))
                .param("actor", A).query(Long.class).single()).isEqualTo(1L);
        assertThat(fundingProtectedDomain()).isEqualTo(before);
    }

    @Test
    @org.junit.jupiter.api.condition.EnabledIfEnvironmentVariable(
            named="CINENEST_EXTENSION_FUNDING_QUALIFICATION", matches="AUTHORIZED_DISPOSABLE")
    void v43FundingExpiredHttpRetainsImmutableUnfundedRecovery() throws Exception {
        var c = accessCase();
        var reserve = reservationBody(c);
        Object bookingService = context.getBean("extensionReservationService");
        Object clock = org.springframework.test.util.ReflectionTestUtils.getField(bookingService, "clock");
        var fixture = jdbc.sql("SELECT clock_timestamp()-INTERVAL '590 seconds'")
                .query(java.time.OffsetDateTime.class).single().toInstant();
        Map<String,Object> reservation;
        try {
            org.springframework.test.util.ReflectionTestUtils.setField(bookingService, "clock",
                    (java.util.function.Supplier<java.time.Instant>) () -> fixture);
            reservation = json(reserve(c, reserve));
        } finally {
            org.springframework.test.util.ReflectionTestUtils.setField(bookingService, "clock", clock);
        }
        var command = fundingCommand(reservation);
        UUID key = UUID.fromString(command.get("commandKey").toString());
        String path = reservationPath(c, reservation) + "/funding-request";
        var before = fundingProtectedDomain();
        var created = json(requestFunding(c.customer(), path, command));
        var stored = persistedFunding(key);
        var expires = java.time.Instant.parse(reservation.get("expiresAt").toString());
        long expiryWait = System.nanoTime() + java.time.Duration.ofSeconds(20).toNanos();
        while (jdbc.sql("SELECT clock_timestamp()").query(java.time.OffsetDateTime.class).single().toInstant()
                .isBefore(expires) && System.nanoTime() < expiryWait) Thread.sleep(25);
        var freshKey = new HashMap<>(command);
        freshKey.put("commandKey", UUID.randomUUID().toString());
        assertThat(requestFunding(c.customer(), path, freshKey).statusCode()).isEqualTo(409);
        assertThat(json(c.customer().get(path + "/commands/" + key)))
                .containsEntry("requestId", created.get("requestId")).containsEntry("state", "EXPIRED")
                .containsEntry("funded", false);
        assertThat(json(requestFunding(c.customer(), path, command))).containsEntry("state", "EXPIRED");
        assertThatThrownBy(() -> jdbc.sql("""
                UPDATE cinenest_payments.extension_funding_request SET amount_minor=1 WHERE command_key=:key
                """).param("key", key).update()).isInstanceOf(DataAccessException.class);
        assertThat(persistedFunding(key)).isEqualTo(stored);
        assertThat(fundingProtectedDomain()).isEqualTo(before);
    }

    @Test
    @org.junit.jupiter.api.condition.EnabledIfEnvironmentVariable(
            named="CINENEST_EXTENSION_FUNDING_QUALIFICATION", matches="AUTHORIZED_DISPOSABLE")
    void v43FundingHttpAuditDenialRollsBackAndOriginalCommandCanRetry() throws Exception {
        var c = accessCase();
        var reservation = reservation(c);
        var command = fundingCommand(reservation);
        UUID key = UUID.fromString(command.get("commandKey").toString());
        String path = reservationPath(c, reservation) + "/funding-request";
        var before = extensionDomainFingerprint();
        jdbc.sql("""
                CREATE FUNCTION cinenest_payments.test_v43_funding_audit_failure()
                RETURNS trigger LANGUAGE plpgsql AS $$
                BEGIN RAISE EXCEPTION 'Synthetic funding audit fault' USING ERRCODE = '23514'; END; $$
                """).update();
        try {
            jdbc.sql("""
                    CREATE TRIGGER test_v43_funding_audit_failure BEFORE INSERT ON cinenest_payments.extension_funding_audit
                    FOR EACH ROW EXECUTE FUNCTION cinenest_payments.test_v43_funding_audit_failure()
                    """).update();
            try {
                assertThat(requestFunding(c.customer(), path, command).statusCode()).isEqualTo(409);
                assertThat(c.customer().get(path + "/commands/" + key).statusCode()).isEqualTo(404);
                assertThat(extensionDomainFingerprint()).isEqualTo(before);
            } finally {
                jdbc.sql("DROP TRIGGER test_v43_funding_audit_failure ON cinenest_payments.extension_funding_audit").update();
            }
        } finally {
            jdbc.sql("DROP FUNCTION cinenest_payments.test_v43_funding_audit_failure()").update();
        }
        var protectedBefore = fundingProtectedDomain();
        assertThat(json(requestFunding(c.customer(), path, command))).containsEntry("funded", false);
        assertThat(fundingProtectedDomain()).isEqualTo(protectedBefore);
    }

    String recoveryPath(AccessCase c,Object key){return extensionReservations(c)+"/commands/"+key;}
    Map<String,String> recoveryDomain(){var f=extensionDomainFingerprint();f.remove("cinenest_booking.booking_extension_audit");f.remove("cinenest_booking.inventory_audit");return f;}
    @Test void recoveryLostCreateResponseResolvesCommittedReferenceThenFreshStatus()throws Exception{
      var c=accessCase();var body=reservationBody(c);assertThat(reserve(c,body).statusCode()).isEqualTo(200); // Discard the entire CREATE response body.
      var before=recoveryDomain();long attempts=reservationAttempts();var response=c.customer().get(recoveryPath(c,body.get("commandKey")));var recovered=json(response);
      assertThat(recovered.keySet()).containsExactlyInAnyOrder("bookingId","reservationId","commandKey","commandType","recoveryStatus","statusReadRequired");
      assertThat(recovered).containsEntry("bookingId",c.booking().toString()).containsEntry("commandKey",body.get("commandKey")).containsEntry("commandType","CREATE").containsEntry("recoveryStatus","COMMITTED_REFERENCE").containsEntry("statusReadRequired",true);
      assertThat(recovered.get("reservationId")).isEqualTo(jdbc.sql("SELECT reservation_id::text FROM cinenest_booking.booking_extension_command WHERE command_key=:k").param("k",UUID.fromString(body.get("commandKey").toString())).query(String.class).single());
      assertThat(response.headers().firstValue("Cache-Control")).contains("private, no-store");
      assertThat(response.body()).doesNotContain("payload","hash","owner","amount","evidence","credential","PIN","state");
      assertThat(json(c.customer().get(reservationPath(c,recovered)))).containsEntry("state","ACTIVE").containsEntry("bookingChanged",false).containsEntry("paymentRequested",false);
      assertThat(recoveryDomain()).isEqualTo(before);assertThat(reservationAttempts()).isEqualTo(attempts);
    }
    @Test void recoveryRepeatedGetsAuditIndependentlyWithoutReplayOrBudgetConsumption()throws Exception{
      var c=accessCase();var body=reservationBody(c);json(reserve(c,body));var before=recoveryDomain();long attempts=reservationAttempts();
      var a=json(c.customer().get(recoveryPath(c,body.get("commandKey"))));assertThat(json(c.customer().get(recoveryPath(c,body.get("commandKey"))))).isEqualTo(a);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_extension_audit WHERE action='READ'").query(Integer.class).single()).isEqualTo(2);
      assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_extension_audit WHERE action='REPLAY'").query(Integer.class).single()).isZero();assertThat(reservationAttempts()).isEqualTo(attempts);assertThat(recoveryDomain()).isEqualTo(before);
    }
    @Test void recoveryUnknownCommandIsUnresolvedAndNeverCreates()throws Exception{
      var c=accessCase();var before=recoveryDomain();var r=c.customer().get(recoveryPath(c,UUID.randomUUID()));assertThat(r.statusCode()).isEqualTo(404);assertThat(r.body()).contains("outcome remains unknown");assertThat(recoveryDomain()).isEqualTo(before);assertThat(reservationAttempts()).isZero();
    }
    @Test void recoveryWrongOwnerAndPrivilegedStaffCannotDiscoverCommand()throws Exception{
      var c=accessCase();var body=reservationBody(c);json(reserve(c,body));
      for(Browser b:java.util.List.of(c.staff(),c.allocator())){var known=b.get(recoveryPath(c,body.get("commandKey")));var unknown=b.get(recoveryPath(c,UUID.randomUUID()));assertThat(known.statusCode()).isEqualTo(404);assertThat(known.body()).isEqualTo(unknown.body()).doesNotContain(body.get("commandKey").toString());}
    }
    @Test void recoveryCrossBookingReferenceCannotBeDisclosed()throws Exception{
      var c=accessCase();var body=reservationBody(c);json(reserve(c,body));var r=c.customer().get(recoveryPath(c,body.get("commandKey")).replace(c.booking().toString(),UUID.randomUUID().toString()));assertThat(r.statusCode()).isEqualTo(404);assertThat(r.body()).doesNotContain("reservationId",body.get("commandKey").toString());
    }
    @Test void recoveryWithdrawReceiptIsNotACreateReceipt()throws Exception{
      var c=accessCase();var r=reservation(c);var key=UUID.randomUUID();json(write(c.customer(),"POST",reservationPath(c,r)+"/withdrawals",JSONObjectUtils.toJSONString(Map.of("expectedRevision",0,"commandKey",key.toString()))));assertThat(c.customer().get(recoveryPath(c,key)).statusCode()).isEqualTo(404);
    }
    @ParameterizedTest @ValueSource(strings={"ACTIVE_PENDING","EXPIRED","WITHDRAWN","INVALIDATED"})
    void recoveryTerminalOrPendingReferenceNeverReactivates(String state)throws Exception{
      var c=accessCase();var body=reservationBody(c);Map<String,Object> r;
      if(state.equals("ACTIVE_PENDING")||state.equals("EXPIRED")){
       Object service=context.getBean("extensionReservationService"),clock=org.springframework.test.util.ReflectionTestUtils.getField(service,"clock");var time=jdbc.sql("SELECT clock_timestamp()-INTERVAL '599 seconds'").query(java.time.OffsetDateTime.class).single().toInstant();
       try{org.springframework.test.util.ReflectionTestUtils.setField(service,"clock",(java.util.function.Supplier<java.time.Instant>)()->time);r=json(reserve(c,body));}finally{org.springframework.test.util.ReflectionTestUtils.setField(service,"clock",clock);}awaitReservationExpiry(r);if(state.equals("EXPIRED"))extensionMaintenance();
      }else{r=json(reserve(c,body));if(state.equals("WITHDRAWN"))withdrawReservation(c,r);else{jdbc.sql("UPDATE cinenest_rooms.venue SET version=version+1 WHERE venue_id=:v").param("v",VA).update();extensionMaintenance();}}
      var before=recoveryDomain();var recovered=json(c.customer().get(recoveryPath(c,body.get("commandKey"))));assertThat(recovered.get("reservationId")).isEqualTo(r.get("reservationId"));var current=json(c.customer().get(reservationPath(c,recovered)));
      assertThat(current.get("state")).isEqualTo(state.equals("ACTIVE_PENDING")?"ACTIVE":state);assertThat(current.get("effective")).isEqualTo(false);assertThat(current.get("pendingReconciliation")).isEqualTo(state.equals("ACTIVE_PENDING"));assertThat(recoveryDomain()).isEqualTo(before);
    }
    @Test void recoveryCurrentSuspensionDenied()throws Exception{var c=accessCase();var body=reservationBody(c);json(reserve(c,body));jdbc.sql("UPDATE cinenest_identity.account SET eligibility='SUSPENDED',revision=revision+1 WHERE account_id=:a").param("a",A).update();assertThat(c.customer().get(recoveryPath(c,body.get("commandKey"))).statusCode()).isEqualTo(401);}
    @Test void recoveryMissingSessionDenied()throws Exception{var c=accessCase();assertThat(new Browser().get(recoveryPath(c,UUID.randomUUID())).statusCode()).isEqualTo(401);}
    @Test void recoveryInvalidatedSessionDenied()throws Exception{var c=accessCase();var body=reservationBody(c);json(reserve(c,body));jdbc.sql("UPDATE cinenest_identity.http_session SET expiry_time=0,last_access_time=0").update();assertThat(c.customer().get(recoveryPath(c,body.get("commandKey"))).statusCode()).isEqualTo(401);}
    @ParameterizedTest @ValueSource(strings={"invalid","00000000-0000-0000-0000-000000000001?page=0","00000000-0000-0000-0000-000000000001?x=1&x=2"})
    void recoveryMalformedReferencesAndAllQueriesRejected(String suffix)throws Exception{var c=accessCase();assertThat(c.customer().get(recoveryPath(c,suffix)).statusCode()).isEqualTo(400);assertThat(reservationAttempts()).isZero();}
    @Test void recoveryMandatoryReadAuditFailureRollsBackAndFailsClosed()throws Exception{
      var c=accessCase();var body=reservationBody(c);json(reserve(c,body));var before=recoveryDomain();
      jdbc.sql("CREATE FUNCTION cinenest_booking.test_recovery_audit_fail() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.action='READ' THEN RAISE EXCEPTION 'Synthetic recovery audit fault';END IF;RETURN NEW;END $$").update();jdbc.sql("CREATE TRIGGER test_recovery_audit_fail BEFORE INSERT ON cinenest_booking.booking_extension_audit FOR EACH ROW EXECUTE FUNCTION cinenest_booking.test_recovery_audit_fail()").update();
      try{var r=c.customer().get(recoveryPath(c,body.get("commandKey")));assertThat(r.statusCode()).isEqualTo(503);assertThat(r.body()).doesNotContain("reservationId");assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_extension_audit WHERE action='READ'").query(Integer.class).single()).isZero();assertThat(recoveryDomain()).isEqualTo(before);}
      finally{jdbc.sql("DROP TRIGGER test_recovery_audit_fail ON cinenest_booking.booking_extension_audit").update();jdbc.sql("DROP FUNCTION cinenest_booking.test_recovery_audit_fail()").update();}
    }
    @Test void recoveryDatabaseDependencyFailureIsSanitizedUnavailable()throws Exception{
      var c=accessCase();jdbc.sql("ALTER TABLE cinenest_booking.booking_extension_command RENAME TO test_recovery_unavailable").update();
      try{var r=c.customer().get(recoveryPath(c,UUID.randomUUID()));assertThat(r.statusCode()).isEqualTo(503);assertThat(r.body()).doesNotContain("SELECT","booking_extension_command","SQL");}
      finally{jdbc.sql("ALTER TABLE cinenest_booking.test_recovery_unavailable RENAME TO booking_extension_command").update();}
    }
    @ParameterizedTest @ValueSource(booleans={true,false})
    void recoverySerializesWithUncommittedCreateAndNeverCreates(boolean commit)throws Exception{
      var c=accessCase();var body=reservationBody(c);var staged=new java.util.concurrent.CountDownLatch(1);var finish=new java.util.concurrent.CountDownLatch(1);
      try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){
       var create=pool.submit(()->new org.springframework.transaction.support.TransactionTemplate(transactions).execute(t->{var r=org.springframework.test.util.ReflectionTestUtils.invokeMethod(context.getBean("extensionReservationService"),"create",A,c.booking().toString(),JSONObjectUtils.toJSONString(body),false);staged.countDown();try{if(!finish.await(5,java.util.concurrent.TimeUnit.SECONDS))throw new AssertionError("Commit gate unavailable");}catch(InterruptedException e){throw new RuntimeException(e);}if(!commit)t.setRollbackOnly();return r;}));
       assertThat(staged.await(5,java.util.concurrent.TimeUnit.SECONDS)).isTrue();
       assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_extension_command").query(Integer.class).single()).isZero();
       var read=pool.submit(()->c.customer().get(recoveryPath(c,body.get("commandKey"))));
       boolean blocked=false;for(int n=0;n<100;n++){if(jdbc.sql("SELECT EXISTS(SELECT 1 FROM pg_locks WHERE locktype='advisory' AND NOT granted)").query(Boolean.class).single()){blocked=true;break;}Thread.sleep(10);}assertThat(blocked).as("Recovery must wait on the actual PostgreSQL booking advisory lock").isTrue();
       try{assertThatThrownBy(()->read.get(100,java.util.concurrent.TimeUnit.MILLISECONDS)).isInstanceOf(java.util.concurrent.TimeoutException.class);}finally{finish.countDown();}
       create.get(5,java.util.concurrent.TimeUnit.SECONDS);var response=read.get(5,java.util.concurrent.TimeUnit.SECONDS);assertThat(response.statusCode()).isEqualTo(commit?200:404);
       assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_extension_reservation").query(Integer.class).single()).isEqualTo(commit?1:0);
       assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking_extension_command").query(Integer.class).single()).isEqualTo(commit?1:0);
      }finally{finish.countDown();}
    }
    @Test void recoveryAbsenceDoesNotPredictACommandThatStartsLater()throws Exception{var c=accessCase();var body=reservationBody(c);assertThat(c.customer().get(recoveryPath(c,body.get("commandKey"))).statusCode()).isEqualTo(404);assertThat(reservationAttempts()).isZero();json(reserve(c,body));assertThat(c.customer().get(recoveryPath(c,body.get("commandKey"))).statusCode()).isEqualTo(200);}
    @Test void recoverySurvivesSeparateApplicationRestartWithoutEnablingCreation()throws Exception{
      var c=accessCase();var body=reservationBody(c);json(reserve(c,body));Object expected=null;
      for(String name:java.util.List.of("recovery-read-one","recovery-read-two")){Process child=restartedWorker(name);try{awaitRefundRestart(child,name);var result=json(c.customer().get(extensionChildOrigin(name)+recoveryPath(c,body.get("commandKey"))));if(expected==null)expected=result.get("reservationId");else assertThat(result.get("reservationId")).isEqualTo(expected);}finally{stopWorker(child);}}
      assertThat(reservationAttempts()).isEqualTo(1);
    }
    @Test void recoveryRemainsAvailableWhenCreationConfigurationDisabled()throws Exception{var c=accessCase();var body=reservationBody(c);json(reserve(c,body));Object service=context.getBean("extensionReservationService"),enabled=org.springframework.test.util.ReflectionTestUtils.getField(service,"enabled");try{org.springframework.test.util.ReflectionTestUtils.setField(service,"enabled",false);assertThat(c.customer().get(recoveryPath(c,body.get("commandKey"))).statusCode()).isEqualTo(200);}finally{org.springframework.test.util.ReflectionTestUtils.setField(service,"enabled",enabled);}}
    @Test void recoverySameOwnerOtherPersistedBookingCannotResolveOriginalReceipt()throws Exception{
      var c=accessCase();var body=reservationBody(c);json(reserve(c,body));
      // Minimal independently owned persisted read subject; no purchase/financial acceptance is asserted.
      var otherHold=held(c.customer(),request(c.customer(),java.time.LocalDateTime.parse(local()).plusDays(1).toString()));UUID other=UUID.randomUUID();
      jdbc.sql("INSERT INTO cinenest_booking.booking(booking_id,request_id,hold_id,owner_id,venue_id,state,synthetic) VALUES(:b,:request,:hold,:a,:v,'SIMULATED_CONFIRMED',true)").param("b",other).param("request",UUID.randomUUID()).param("hold",UUID.fromString(otherHold.get("holdId").toString())).param("a",A).param("v",VA).update();
      var response=c.customer().get(recoveryPath(c,body.get("commandKey")).replace(c.booking().toString(),other.toString()));assertThat(response.statusCode()).isEqualTo(404);assertThat(response.body()).contains("outcome remains unknown").doesNotContain("reservationId");
    }

    AutoCloseable instructionsEnabled(){var env=(org.springframework.core.env.ConfigurableEnvironment)environment;env.getPropertySources().addFirst(new org.springframework.core.env.MapPropertySource("instruction-test",Map.of("cinenest.bank.instructions.enabled",true,"cinenest.bank.instructions.mode","STAGING_ONLY")));return ()->env.getPropertySources().remove("instruction-test");}
    UUID instructionFixture(String version,String fixtureVersion){UUID next=UUID.randomUUID(),ref=id("CN-R1-BI-NONPAYABLE"),rv=id(fixtureVersion);String digest=hash(("NON-PAYABLE STAGING FIXTURE|NO REAL RECEIVING ACCOUNT|DO NOT TRANSFER MONEY|"+rv).getBytes(java.nio.charset.StandardCharsets.UTF_8));jdbc.sql("INSERT INTO cinenest_payments.bank_instruction_revision VALUES(:i,:v,:ver,'STAGING_ONLY',:ref,:rv,:hash,clock_timestamp()-interval '5 minutes',clock_timestamp()+interval '1 hour',:a,:b,:approval,:hash,clock_timestamp()-interval '10 minutes',clock_timestamp())").param("i",next).param("v",VA).param("ver",version).param("ref",ref).param("rv",rv).param("hash",digest).param("a",A).param("b",STAFF).param("approval",UUID.randomUUID()).update();return next;}
    String instructionPath(UUID id){return "/api/admin/venues/"+VA+"/bank/instructions/"+id;}
    String boundInstructions(Object id){return "/api/admin/venues/"+VA+"/bank/requests/"+id+"/instructions";}
    @Test void instructionProtectedReadAndLegacyBindingStayIndependent()throws Exception{
      var staff=signedIn("staff");var customer=signedIn("customer-a");UUID revision=instructionFixture("SYNTHETIC-BANK1","CN-R1-BI-V1");var legacy=bank(customer);bankGrants();
      assertThat(staff.get(instructionPath(revision)).statusCode()).isEqualTo(404);
      try(var enabled=instructionsEnabled()){
       assertThat(staff.get(instructionPath(revision)).statusCode()).isEqualTo(403);UUID grant=grant("bank.instructions.read","VENUE",VA);
       var before=businessSnapshot();var response=staff.get(instructionPath(revision));assertThat(response.statusCode()).isEqualTo(200);assertThat(response.headers().firstValue("Cache-Control").orElse("")).contains("private","no-store");
       var value=json(response);assertThat(value).containsEntry("mode","STAGING_ONLY").containsEntry("collectionEnabled",false).containsEntry("synthetic",true).containsEntry("requestId",null);assertThat(value.toString()).doesNotContain("reference_id","referenceVersion","proposer","approver","approval_sha256");
       var after=businessSnapshot();before.remove("cinenest_payments.bank_instruction_audit");after.remove("cinenest_payments.bank_instruction_audit");assertThat(after).isEqualTo(before);
       assertThat(staff.get(boundInstructions(legacy.get("id"))).statusCode()).isEqualTo(409);assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_instruction_request_binding").query(Integer.class).single()).isZero();
       assertThat(staff.get(instructionPath(revision)+"?page=0").statusCode()).isEqualTo(400);assertThat(staff.get(instructionPath(revision)+"?page=0&page=1").statusCode()).isEqualTo(400);
       assertThat(staff.get(instructionPath(revision).replace(VA.toString(),VB.toString())).statusCode()).isEqualTo(403);
       assertThat(customer.get(instructionPath(revision)).statusCode()).isEqualTo(403);
       jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE grant_id=:g").param("g",grant).update();assertThat(staff.get(instructionPath(revision)).statusCode()).isEqualTo(403);
      }
    }
    @Test void instructionCreateBindingAndCommandReplayAreAtomicAndVersionPinned()throws Exception{
      UUID revision=instructionFixture("SYNTHETIC-BANK1","CN-R1-BI-V1");var a=signedIn("customer-a");var body=bankBody(a);var staff=signedIn("staff");grant("bank.instructions.read","VENUE",VA);bankGrants();
      try(var enabled=instructionsEnabled()){
       Map<String,Object> created;try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){var attempts=pool.invokeAll(java.util.List.<java.util.concurrent.Callable<HttpResponse<String>>>of(()->write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(body)),()->write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(body))));created=json(attempts.get(0).get());assertThat(json(attempts.get(1).get())).isEqualTo(created);}var replay=json(write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(body)));assertThat(replay).isEqualTo(created);
       assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_instruction_request_binding").query(Integer.class).single()).isEqualTo(1);
       var first=json(staff.get(boundInstructions(created.get("id"))));assertThat(first.get("instructionRevisionId")).isEqualTo(revision.toString());
       instructionFixture("SYNTHETIC-BANK2","CN-R1-BI-V2");assertThat(json(staff.get(boundInstructions(created.get("id")))).get("instructionRevisionId")).isEqualTo(revision.toString());
       var changed=new HashMap<>(body);changed.put("quoteRevision",999);assertThat(write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(changed)).statusCode()).isEqualTo(409);
       assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.incoming_payment_credit").query(Integer.class).single()).isZero();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_booking.booking").query(Integer.class).single()).isZero();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_access.access_credential").query(Integer.class).single()).isZero();
       jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE permission='bank.evidence.read'").update();assertThat(staff.get(boundInstructions(created.get("id"))).statusCode()).isEqualTo(403);assertThat(staff.get(instructionPath(revision)).statusCode()).isEqualTo(200);
       staff.logout();assertThat(staff.get(instructionPath(revision)).statusCode()).isEqualTo(401);
      }
    }
    @Test void instructionAuditFailureRollsBackCreateAndNeverDiscloses()throws Exception{
      UUID revision=instructionFixture("SYNTHETIC-BANK1","CN-R1-BI-V1");var a=signedIn("customer-a");var body=bankBody(a);var staff=signedIn("staff");grant("bank.instructions.read","VENUE",VA);
      jdbc.sql("ALTER TABLE cinenest_payments.bank_instruction_audit ADD CONSTRAINT instruction_fault CHECK(false) NOT VALID").update();
      try(var enabled=instructionsEnabled()){
       assertThat(staff.get(instructionPath(revision)).statusCode()).isEqualTo(503);
       assertThat(write(a,"POST","/api/bank/requests",JSONObjectUtils.toJSONString(body)).statusCode()).isEqualTo(503);
       assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_payment_request").query(Integer.class).single()).isZero();assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_instruction_request_binding").query(Integer.class).single()).isZero();
      }finally{jdbc.sql("ALTER TABLE cinenest_payments.bank_instruction_audit DROP CONSTRAINT instruction_fault").update();}
    }
    @Test void instructionResolverAndSchemaFailClosed()throws Exception{
      var staff=signedIn("staff");grant("bank.instructions.read","VENUE",VA);UUID invalid=instructionFixture("SYNTHETIC-BAD","UNKNOWN-REF-VERSION");
      try(var enabled=instructionsEnabled()){assertThat(staff.get(instructionPath(invalid)).statusCode()).isEqualTo(503);}
      for(String table:java.util.List.of("bank_instruction_revision","bank_instruction_audit"))assertThatThrownBy(()->jdbc.sql("DELETE FROM cinenest_payments."+table).update()).isInstanceOf(DataAccessException.class);
      assertThatThrownBy(()->jdbc.sql("UPDATE cinenest_payments.bank_instruction_revision SET effective_until=effective_until+interval '1 hour'").update()).isInstanceOf(DataAccessException.class);
      assertThatThrownBy(()->jdbc.sql("INSERT INTO cinenest_payments.bank_instruction_revision SELECT gen_random_uuid(),venue_id,instruction_version,mode,reference_id,reference_version,content_sha256,effective_from,effective_until,proposer_id,approver_id,approval_reference,approval_sha256,approved_at,registered_at FROM cinenest_payments.bank_instruction_revision LIMIT 1").update()).isInstanceOf(DataAccessException.class);
    }
    @Test void instructionReadRechecksRevocationAfterSnapshot()throws Exception{
      UUID revision=instructionFixture("SYNTHETIC-BANK1","CN-R1-BI-V1"),g=grant("bank.instructions.read","VENUE",VA);
      try(var enabled=instructionsEnabled()){
       int status=com.cinenest.payments.internal.InstructionSnapshotSupport.read(context,transactions,STAFF,VA,revision,()->{var t=new org.springframework.transaction.support.TransactionTemplate(transactions);t.setPropagationBehavior(org.springframework.transaction.TransactionDefinition.PROPAGATION_REQUIRES_NEW);t.executeWithoutResult(s->jdbc.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED' WHERE grant_id=:g").param("g",g).update());});assertThat(status).isEqualTo(403);
       assertThat(jdbc.sql("SELECT count(*) FROM cinenest_payments.bank_instruction_audit WHERE outcome='ALLOW'").query(Integer.class).single()).isZero();
      }
    }
    @Test void instructionV26UpgradeRetainsPopulatedV25AndNoRuntimeSeeds()throws Exception{
      String url=System.getenv("CINENEST_DB_URL"),user=System.getenv("CINENEST_DB_USER"),password=System.getenv("CINENEST_DB_PASSWORD"),db="instruction_upgrade_"+UUID.randomUUID().toString().replace("-","");String target=url.substring(0,url.lastIndexOf('/')+1)+db;
      try(var c=DriverManager.getConnection(url,user,password);var st=c.createStatement()){st.execute("CREATE DATABASE "+db);}
      try{Flyway.configure().dataSource(target,user,password).target("25").load().migrate();try(var c=DriverManager.getConnection(target,user,password);var st=c.createStatement()){st.execute("INSERT INTO cinenest_rooms.venue(venue_id,code,display_name,timezone) VALUES('00000000-0000-4000-8000-000000000001','KEEP26','Retained V25','Asia/Colombo')");}
       var f=Flyway.configure().dataSource(target,user,password).target("26").load();assertThat(f.migrate().migrationsExecuted).isEqualTo(1);f.validate();assertThat(f.migrate().migrationsExecuted).isZero();try(var c=DriverManager.getConnection(target,user,password);var st=c.createStatement();var rs=st.executeQuery("SELECT (SELECT count(*) FROM cinenest_payments.bank_instruction_revision),(SELECT display_name FROM cinenest_rooms.venue WHERE code='KEEP26'),(SELECT count(*) FROM cinenest_identity.access_grant)")){assertThat(rs.next()).isTrue();assertThat(rs.getInt(1)).isZero();assertThat(rs.getString(2)).isEqualTo("Retained V25");assertThat(rs.getInt(3)).isZero();}
      }finally{try(var c=DriverManager.getConnection(url,user,password);var st=c.createStatement()){st.execute("DROP DATABASE "+db);}}
    }

    @Test void instructionAuthorityMembershipExpiryAndMethodsFailClosed()throws Exception{
      UUID rev=instructionFixture("SYNTHETIC-BANK1","CN-R1-BI-V1");var staff=signedIn("staff");grant("bank.instructions.read","VENUE",VB);
      try(var enabled=instructionsEnabled()){
       assertThat(staff.get(instructionPath(rev)).statusCode()).isEqualTo(403);var g=grant("bank.instructions.read","VENUE",VA);
       jdbc.sql("DELETE FROM cinenest_identity.account_scope WHERE account_id=:a AND venue_id=:v").param("a",STAFF).param("v",VA).update();assertThat(staff.get(instructionPath(rev)).statusCode()).isEqualTo(403);scope(STAFF,VA);
       jdbc.sql("UPDATE cinenest_identity.access_grant SET valid_until=clock_timestamp()-interval '1 second' WHERE grant_id=:g").param("g",g).update();assertThat(staff.get(instructionPath(rev)).statusCode()).isEqualTo(403);grant("bank.instructions.read","VENUE",VA);
       jdbc.sql("UPDATE cinenest_identity.account SET eligibility='SUSPENDED' WHERE account_id=:a").param("a",STAFF).update();assertThat(staff.get(instructionPath(rev)).statusCode()).isEqualTo(401);jdbc.sql("UPDATE cinenest_identity.account SET eligibility='ELIGIBLE' WHERE account_id=:a").param("a",STAFF).update();assertThat(staff.get("/api/accounts/me").statusCode()).isEqualTo(401);assertThat(staff.login("staff").statusCode()).isEqualTo(204);staff.csrfToken=null;
       assertThat(staff.get(instructionPath(UUID.randomUUID())).statusCode()).isEqualTo(404);assertThat(write(staff,"POST",instructionPath(rev),"{}").statusCode()).isEqualTo(403);
      }
    }
    @ParameterizedTest @ValueSource(strings={"self","mode","period"}) void instructionSchemaRejectsUnsupportedApprovalOrMode(String fault){
      instructionFixture("SYNTHETIC-BANK1","CN-R1-BI-V1");String mode=fault.equals("mode")?"'PRODUCTION'":"mode",approver=fault.equals("self")?"proposer_id":"approver_id",until=fault.equals("period")?"effective_from":"effective_until";
      assertThatThrownBy(()->jdbc.sql("INSERT INTO cinenest_payments.bank_instruction_revision SELECT gen_random_uuid(),venue_id,'SYNTHETIC-NEW',"+mode+",reference_id,reference_version,content_sha256,effective_from,"+until+",proposer_id,"+approver+",approval_reference,approval_sha256,approved_at,registered_at FROM cinenest_payments.bank_instruction_revision LIMIT 1").update()).isInstanceOf(DataIntegrityViolationException.class);
    }

 @Test void disposableV48CleanupRestoresGuardsOnSuccessAndFailure(){
  CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_booking.inventory_audit");
  assertV48TruncateGuardsEnabled();
  assertThatThrownBy(()->CinemaFixtureReset.truncate(jdbc,"TRUNCATE cinenest_booking.hold_policy")).isInstanceOf(org.springframework.dao.DataAccessException.class);
  assertV48TruncateGuardsEnabled();
  assertThatThrownBy(()->jdbc.sql("TRUNCATE cinenest_booking.cinema_audit").update()).isInstanceOf(org.springframework.dao.DataIntegrityViolationException.class).satisfies(e->{Throwable root=e;while(root.getCause()!=null)root=root.getCause();assertThat(root).isInstanceOf(java.sql.SQLException.class);assertThat(((java.sql.SQLException)root).getSQLState()).isEqualTo("23514");});
 }
 private void assertV48TruncateGuardsEnabled(){
  assertThat(jdbc.sql("SELECT count(*) FROM pg_catalog.pg_trigger t JOIN pg_catalog.pg_class c ON c.oid=t.tgrelid JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace WHERE (n.nspname='cinenest_booking' AND c.relname IN ('customer_hold_provenance','cinema_guest','cinema_command','cinema_check_in','cinema_session_event','cinema_audit','cinema_roster') OR n.nspname='cinenest_rooms' AND c.relname IN ('cinema_turnover_case','cinema_turnover_entry','cinema_turnover_receipt','cinema_turnover_audit')) AND t.tgname IN ('immutable_truncate','cinema_roster_no_truncate') AND t.tgenabled='O' AND NOT t.tgisinternal").query(Integer.class).single()).isEqualTo(11);
 }
}
