package com.cinenest;

import com.nimbusds.jose.*;
import com.nimbusds.jose.crypto.RSASSASigner;
import com.nimbusds.jose.jwk.RSAKey;
import com.nimbusds.jose.util.JSONObjectUtils;
import com.nimbusds.jwt.*;
import com.sun.net.httpserver.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.security.interfaces.*;
import java.time.Instant;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import org.flywaydb.core.Flyway;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.condition.EnabledIfEnvironmentVariable;
import org.springframework.boot.builder.SpringApplicationBuilder;
import org.springframework.context.ConfigurableApplicationContext;
import org.springframework.core.env.MapPropertySource;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.jdbc.datasource.DriverManagerDataSource;
import static org.assertj.core.api.Assertions.*;

/** Disposable, exact-byte admitted SQL and real OIDC protocol; no live staff/provider appointment. */
@EnabledIfEnvironmentVariable(named="CINENEST_STAFF_OIDC_RUN",matches="/tmp/cinenest-customer-credential-[^/]+")
class StaffOidcJourneyIT {
    static final UUID STAFF=UUID.randomUUID(),CUSTOMER=UUID.randomUUID(),VENUE_A=UUID.randomUUID(),VENUE_B=UUID.randomUUID(),GRANT=UUID.randomUUID();
    static final UUID ROOM_A=UUID.randomUUID(),ROOM_B=UUID.randomUUID(),PACKAGE=UUID.randomUUID(),VERSION=UUID.randomUUID(),POLICY=UUID.randomUUID(),PENDING_HOLD=UUID.randomUUID(),PENDING_BLOCK=UUID.randomUUID(),PENDING_REQUEST=UUID.randomUUID(),PURCHASE=UUID.randomUUID();
    static final Map<UUID,UUID> MINIMUMS=new HashMap<>();
    static final java.time.LocalDate TEST_DAY=java.time.LocalDate.now(java.time.ZoneOffset.UTC).plusDays(2);
    static String point(int hour){return TEST_DAY.atTime(hour,0).atOffset(java.time.ZoneOffset.UTC).toString();}
    /** Owner bootstrap only: non-payable fixtures, not verified money or production admission. */
    static void seedStaffWorkflows(JdbcClient db){
        for(UUID venue:List.of(VENUE_A,VENUE_B)){
            MINIMUMS.put(venue,UUID.randomUUID());
            db.sql("INSERT INTO cinenest_rooms.venue(venue_id,code,display_name,timezone,cleaning_buffer_minutes,enabled) VALUES(:v,:c,'Synthetic Staff test venue','UTC',0,true)").param("v",venue).param("c","S"+venue.toString().replace("-","").toUpperCase(java.util.Locale.ROOT)).update();
            db.sql("INSERT INTO cinenest_rooms.venue_operating_window SELECT :v,d,0,1440 FROM generate_series(1,7)d").param("v",venue).update();
            db.sql("INSERT INTO cinenest_rooms.minimum_session_policy(policy_id,venue_id,revision,minimum_minutes,effective_from,approval_reference,approved_by) VALUES(:p,:v,1,60,clock_timestamp()-interval '1 hour','SYNTHETIC_TEST_ONLY',:a)").param("p",MINIMUMS.get(venue)).param("v",venue).param("a",STAFF).update();
        }
        for(var pair:Map.of(ROOM_A,VENUE_A,ROOM_B,VENUE_B).entrySet())db.sql("INSERT INTO cinenest_rooms.room(room_id,venue_id,code,name,capacity,enabled) VALUES(:r,:v,'ROOM','Synthetic test room',4,true)").param("r",pair.getKey()).param("v",pair.getValue()).update();
        db.sql("INSERT INTO cinenest_pricing.package(package_id,venue_id,code) VALUES(:p,:v,'STAFF_TEST')").param("p",PACKAGE).param("v",VENUE_A).update();
        db.sql("INSERT INTO cinenest_pricing.package_version(version_id,package_id,version_no,source_revision,content_hash,snapshot,policy_refs,author_id,publisher_id,reason) VALUES(:v,:p,1,0,:h,CAST(:s AS jsonb),'{}',:a,:b,'SYNTHETIC_TEST_ONLY')").param("v",VERSION).param("p",PACKAGE).param("h","a".repeat(64)).param("s","{\"name\":\"Synthetic Staff package\",\"synthetic\":true}").param("a",CUSTOMER).param("b",STAFF).update();
        db.sql("INSERT INTO cinenest_pricing.package_version_room VALUES(:p,:r)").param("p",VERSION).param("r",ROOM_A).update();
        db.sql("INSERT INTO cinenest_booking.hold_policy(policy_id,ttl_seconds,rate_count,rate_seconds,approval_reference) VALUES(:p,1800,20,60,'SYNTHETIC_TEST_ONLY')").param("p",POLICY).update();
        UUID purchasedHold=UUID.randomUUID(),purchasedBlock=UUID.randomUUID();
        for(boolean pending:List.of(true,false)){
            UUID block=pending?PENDING_BLOCK:purchasedBlock,hold=pending?PENDING_HOLD:purchasedHold;
            db.sql("INSERT INTO cinenest_booking.inventory_block VALUES(:b,:v,:r,CAST(:s AS timestamptz),CAST(:e AS timestamptz),0,CAST(:e AS timestamptz),true,:k,0)").param("b",block).param("v",VENUE_A).param("r",ROOM_A).param("s",point(pending?15:18)).param("e",point(pending?16:19)).param("k",pending?"HOLD":"CONFIRMED").update();
            db.sql("INSERT INTO cinenest_booking.reservation_hold(hold_id,owner_id,block_id,policy_id,guests,configuration,timezone,minimum_policy_ids,created_at,expires_at,state) VALUES(:h,:a,:b,:p,1,:cfg,'UTC',:minimum,clock_timestamp(),clock_timestamp()+interval '30 minutes',:s)").param("h",hold).param("a",CUSTOMER).param("b",block).param("p",POLICY).param("cfg","0:0:,"+MINIMUMS.get(VENUE_A)).param("minimum",MINIMUMS.get(VENUE_A).toString()).param("s",pending?"ACTIVE":"CONSUMED").update();
        }
        // Separate pending request: no credit/allocation/booking is attached to it.
        db.sql("INSERT INTO cinenest_payments.trusted_bank_request(request_id,owner_id,venue_id,terms_id,hold_id,quote_id,terms_hash,amount_minor,currency,account_ref,source_ref,account_revision,source_revision,policy_ref,privacy_ref,qualification_only,expires_at) VALUES(:r,:a,:v,:t,:h,:q,:hash,100,'LKR',:ar,:sr,0,0,:pr,:pv,true,clock_timestamp()+interval '30 minutes')").param("r",PENDING_REQUEST).param("a",CUSTOMER).param("v",VENUE_A).param("t",UUID.randomUUID()).param("h",PENDING_HOLD).param("q",UUID.randomUUID()).param("hash","b".repeat(64)).param("ar",UUID.randomUUID()).param("sr",UUID.randomUUID()).param("pr",UUID.randomUUID()).param("pv",UUID.randomUUID()).update();
        // Read-only purchased-history fixture, explicitly qualification_only; no settlement execution.
        db.sql("INSERT INTO cinenest_booking.trusted_bank_booking(booking_id,request_id,owner_id,venue_id,hold_id,terms_id,quote_id,quote_revision,terms_hash,amount_minor,currency,snapshot,qualification_only,command_id) VALUES(:b,:r,:a,:v,:h,:t,:q,1,:hash,100,'LKR',CAST(:s AS jsonb),true,:c)").param("b",PURCHASE).param("r",UUID.randomUUID()).param("a",CUSTOMER).param("v",VENUE_A).param("h",purchasedHold).param("t",UUID.randomUUID()).param("q",UUID.randomUUID()).param("hash","c".repeat(64)).param("s","{\"package\":{\"name\":\"Synthetic seeded history; no real payment\"}}").param("c",UUID.randomUUID()).update();
        for(String permission:List.of("booking.cinema.read","inventory.read","inventory.block.create"))db.sql("INSERT INTO cinenest_identity.access_grant VALUES(:g,:a,:p,'VENUE',:v,'ACTIVE',clock_timestamp()-interval '1 minute',clock_timestamp()+interval '1 hour',0)").param("g",UUID.randomUUID()).param("a",STAFF).param("p",permission).param("v",VENUE_A).update();
        // Exact object/column grant manifest. No blanket schemas, memberships, DDL, or history UPDATE/DELETE.
        db.sql("GRANT USAGE ON SCHEMA cinenest_booking TO staff_oidc_runtime").update();
        for(String grant:List.of(
            "SELECT(venue_id,timezone,enabled,cleaning_buffer_minutes,post_close_cleaning_approved,operational_approval_reference,version) ON cinenest_rooms.venue",
            "UPDATE(venue_id) ON cinenest_rooms.venue",
            "SELECT(room_id,venue_id,enabled,capacity,version) ON cinenest_rooms.room",
            "SELECT(venue_id,weekday,opening_minute,closing_minute) ON cinenest_rooms.venue_operating_window",
            "SELECT(policy_id,venue_id,minimum_minutes,effective_from) ON cinenest_rooms.minimum_session_policy",
            "SELECT(block_id,venue_id,room_id,session_start,session_end,buffer_minutes,blocked_until,blocking,kind,revision) ON cinenest_booking.inventory_block",
            "INSERT(block_id,venue_id,room_id,session_start,session_end,buffer_minutes,blocked_until,blocking,kind,revision) ON cinenest_booking.inventory_block",
            "UPDATE(blocking,revision) ON cinenest_booking.inventory_block",
            "SELECT(hold_id,owner_id,block_id,policy_id,guests,configuration,timezone,minimum_policy_ids,created_at,expires_at,state,revision) ON cinenest_booking.reservation_hold",
            "UPDATE(state,revision) ON cinenest_booking.reservation_hold",
            "SELECT(event_id,actor_id,hold_id,action,old_state,new_state,occurred_at,correlation_id) ON cinenest_booking.inventory_audit",
            "INSERT(event_id,actor_id,hold_id,action,old_state,new_state,correlation_id) ON cinenest_booking.inventory_audit",
            "SELECT(owner_id,command_key,request_hash,hold_id,action,recorded_at) ON cinenest_booking.inventory_command",
            "SELECT(reservation_id,booking_id,owner_id,venue_id,room_id,purchased_revision,lifecycle_version,original_block,tail_block,purchase_snapshot,quotation,configuration,timezone,guests,buffer_minutes,original_start,original_end,original_until,proposed_end,proposed_until,created_at,expires_at,policy_version,approval_reference,state,revision) ON cinenest_booking.booking_extension_reservation",
            "SELECT(hold_id,package_id,version_id,grant_id,grant_revision,credential_epoch) ON cinenest_booking.operational_hold_provenance",
            "SELECT(hold_id,package_id,version_id,credential_epoch,account_revision) ON cinenest_booking.customer_hold_provenance",
            "SELECT(booking_id,request_id,owner_id,venue_id,hold_id,terms_id,quote_id,quote_revision,terms_hash,amount_minor,currency,snapshot,qualification_only,confirmed_at,command_id) ON cinenest_booking.trusted_bank_booking",
            "INSERT(event_id,actor_id,venue_id,requested_booking_id,action,outcome,reason_code,correlation_id) ON cinenest_booking.staff_booking_read_audit",
            "SELECT(actor_id,command_key,request_hash,block_id,venue_id,room_id,start_at,end_at,expected_configuration,buffer_minutes,blocked_until,blocking,kind,inventory_revision,audit_event_id,recorded_at) ON cinenest_booking.room_block_command",
            "INSERT(actor_id,command_key,request_hash,block_id,venue_id,room_id,start_at,end_at,expected_configuration,blocked_until,audit_event_id,recorded_at) ON cinenest_booking.room_block_command",
            "INSERT(event_id,actor_id,venue_id,room_id,block_id,command_key,action,correlation_id) ON cinenest_booking.room_block_audit"))db.sql("GRANT "+grant+" TO staff_oidc_runtime").update();
    }
    static Map<String,String> params(String raw){var m=new HashMap<String,String>();if(raw!=null)for(String pair:raw.split("&")){var p=pair.split("=",2);if(m.put(URLDecoder.decode(p[0],StandardCharsets.UTF_8),p.length==2?URLDecoder.decode(p[1],StandardCharsets.UTF_8):"")!=null)throw new IllegalArgumentException();}return m;}
    static String query(Map<String,String> m){return m.entrySet().stream().map(e->URLEncoder.encode(e.getKey(),StandardCharsets.UTF_8)+"="+URLEncoder.encode(e.getValue(),StandardCharsets.UTF_8)).collect(java.util.stream.Collectors.joining("&"));}
    static void send(HttpExchange e,int status,String content,String type)throws java.io.IOException{byte[] b=content.getBytes(StandardCharsets.UTF_8);e.getResponseHeaders().set("Content-Type",type);e.getResponseHeaders().set("Cache-Control","no-store");e.sendResponseHeaders(status,b.length);e.getResponseBody().write(b);e.close();}
    static void json(HttpExchange e,int status,Map<String,?> body)throws java.io.IOException{send(e,status,JSONObjectUtils.toJSONString(body),"application/json");}
    static int port()throws Exception{try(var s=new java.net.ServerSocket(0,0,InetAddress.getByName("127.0.0.1"))){return s.getLocalPort();}}
    static final class Issuer implements AutoCloseable {
        final HttpServer http;final RSAKey key;final String client="staff-contract-only",secret=UUID.randomUUID().toString();final Map<String,Map<String,String>> codes=new ConcurrentHashMap<>();volatile String mode="VALID";volatile int exchanges;volatile boolean pkceVerified;
        Issuer()throws Exception{
            var gen=KeyPairGenerator.getInstance("RSA");gen.initialize(2048);var pair=gen.generateKeyPair();key=new RSAKey.Builder((RSAPublicKey)pair.getPublic()).privateKey((RSAPrivateKey)pair.getPrivate()).keyID(UUID.randomUUID().toString()).build();
            http=HttpServer.create(new InetSocketAddress("127.0.0.1",0),0);
            http.createContext("/authorize",e->{try{
                var p=params(e.getRequestURI().getRawQuery());if(!"S256".equals(p.get("code_challenge_method"))||p.get("nonce")==null||p.get("state")==null){json(e,400,Map.of("error","invalid_request"));return;}
                if(e.getRequestMethod().equals("GET")){send(e,200,"<!doctype html><title>Isolated staff protocol fixture</title><h1>Test staff provider</h1><p>Synthetic protocol only. No real appointment.</p><form method='post'><button>Continue as test staff</button></form>","text/html");return;}
                if(!e.getRequestMethod().equals("POST")){json(e,405,Map.of());return;}
                String code=UUID.randomUUID().toString();p.put("subject",mode.equals("CUSTOMER")?"customer-contract":"staff-contract");p.put("mode",mode);codes.put(code,p);
                String state=mode.equals("STATE")?"invalid-state":p.get("state");e.getResponseHeaders().set("Location",p.get("redirect_uri")+"?code="+code+"&state="+URLEncoder.encode(state,StandardCharsets.UTF_8));e.sendResponseHeaders(303,-1);e.close();
            }catch(Exception failure){json(e,400,Map.of("error","invalid_request"));}});
            http.createContext("/token",e->{try{
                String basic="Basic "+Base64.getEncoder().encodeToString((client+":"+secret).getBytes(StandardCharsets.UTF_8));if(!basic.equals(e.getRequestHeaders().getFirst("Authorization"))){json(e,401,Map.of("error","invalid_client"));return;}
                var body=params(new String(e.getRequestBody().readAllBytes(),StandardCharsets.UTF_8));var original=codes.remove(body.get("code"));exchanges++;
                if(original==null||!Objects.equals(original.get("redirect_uri"),body.get("redirect_uri"))||body.get("code_verifier")==null){json(e,400,Map.of("error","invalid_grant"));return;}
                String challenge=Base64.getUrlEncoder().withoutPadding().encodeToString(MessageDigest.getInstance("SHA-256").digest(body.get("code_verifier").getBytes(StandardCharsets.US_ASCII)));if(!challenge.equals(original.get("code_challenge"))){json(e,400,Map.of("error","invalid_grant"));return;}pkceVerified=true;
                String scenario=original.get("mode");var now=Instant.now();var claims=new JWTClaimsSet.Builder().issuer(scenario.equals("ISSUER")?issuer()+"/wrong":issuer()).subject(original.get("subject")).audience(scenario.equals("AUDIENCE")?"wrong-client":client).issueTime(Date.from(now.minusSeconds(1))).expirationTime(Date.from(scenario.equals("EXPIRED")?now.minusSeconds(600):now.plusSeconds(120))).claim("nonce",scenario.equals("NONCE")?"wrong-nonce":original.get("nonce")).build();
                var jwt=new SignedJWT(new JWSHeader.Builder(JWSAlgorithm.RS256).keyID(key.getKeyID()).build(),claims);RSAKey signer=key;
                if(scenario.equals("SIGNATURE")){var g=KeyPairGenerator.getInstance("RSA");g.initialize(2048);var signingPair=g.generateKeyPair();signer=new RSAKey.Builder((RSAPublicKey)signingPair.getPublic()).privateKey((RSAPrivateKey)signingPair.getPrivate()).build();}
                jwt.sign(new RSASSASigner(signer));json(e,200,Map.of("access_token",UUID.randomUUID().toString(),"token_type","Bearer","expires_in",120,"id_token",jwt.serialize()));
            }catch(Exception failure){json(e,400,Map.of("error","invalid_grant"));}});
            http.createContext("/jwks",e->json(e,200,Map.of("keys",List.of(key.toPublicJWK().toJSONObject()))));http.start();
        }
        String issuer(){return "http://127.0.0.1:"+http.getAddress().getPort();}
        public void close(){http.stop(0);}
    }
    @org.springframework.boot.test.context.TestConfiguration(proxyBeanMethods=false)
    public static class InspectionConfiguration {
        @org.springframework.context.annotation.Bean
        Flyway staffReadOnlyInspection(javax.sql.DataSource source){return Flyway.configure().dataSource(source).createSchemas(false).cleanDisabled(true).ignoreMigrationPatterns(new String[0]).load();}
    }
    @Test void staffBrowserUsesNativeProtocolAndRestrictedDatabase()throws Exception{
        Path evidence=Path.of(System.getenv("CINENEST_STAFF_OIDC_RUN"));assertThat(evidence.getParent()).isEqualTo(Path.of("/tmp"));assertThat(Files.isSymbolicLink(evidence)).isFalse();
        String url=System.getenv("CINENEST_DB_URL");assertThat(url).startsWith("jdbc:postgresql://127.0.0.1:").contains("/cinenest_test?sslmode=verify-full&sslrootcert=/tmp/");
        String ownerUser=System.getenv("CINENEST_DB_USER"),ownerPassword=System.getenv("CINENEST_DB_PASSWORD"),password=System.getenv("CINENEST_STAFF_RUNTIME_PASSWORD");assertThat(ownerUser).isEqualTo("cinenest_test");assertThat(password).matches("[a-f0-9]{48}");
        var ownerSource=new DriverManagerDataSource(url,ownerUser,ownerPassword);var owner=JdbcClient.create(ownerSource);var flyway=Flyway.configure().dataSource(ownerSource).cleanDisabled(true).load();assertThat(flyway.migrate().migrationsExecuted).isEqualTo(48);assertThat(flyway.info().current().getVersion().toString()).isEqualTo("49");
        owner.sql("CREATE ROLE staff_oidc_runtime LOGIN NOINHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS PASSWORD '"+password+"'").update();
        owner.sql("REVOKE ALL ON DATABASE cinenest_test FROM PUBLIC").update();owner.sql("GRANT CONNECT ON DATABASE cinenest_test TO staff_oidc_runtime").update();
        owner.sql("GRANT USAGE ON SCHEMA cinenest_identity,cinenest_rooms,public TO staff_oidc_runtime").update();
        owner.sql("GRANT SELECT ON cinenest_identity.account,cinenest_identity.operational_credential,cinenest_identity.account_scope,cinenest_identity.access_grant,cinenest_rooms.turnover_case,public.flyway_schema_history TO staff_oidc_runtime").update();
        owner.sql("GRANT UPDATE(account_id) ON cinenest_identity.account,cinenest_identity.operational_credential TO staff_oidc_runtime").update();
        owner.sql("GRANT SELECT,INSERT,UPDATE,DELETE ON cinenest_identity.http_session,cinenest_identity.http_session_attributes TO staff_oidc_runtime").update();
        owner.sql("GRANT INSERT ON cinenest_identity.security_audit,cinenest_rooms.configuration_audit TO staff_oidc_runtime").update();
        owner.sql("GRANT UPDATE(account_id) ON cinenest_identity.account_scope TO staff_oidc_runtime").update();
        owner.sql("GRANT UPDATE(grant_id) ON cinenest_identity.access_grant TO staff_oidc_runtime").update();
        var restricted=new DriverManagerDataSource(url,"staff_oidc_runtime",password);var runtime=JdbcClient.create(restricted);
        assertThat(runtime.sql("SELECT has_column_privilege(current_user,'cinenest_identity.account_scope','account_id','UPDATE') AND has_column_privilege(current_user,'cinenest_identity.access_grant','grant_id','UPDATE') AND NOT has_column_privilege(current_user,'cinenest_identity.account_scope','venue_id','UPDATE') AND NOT has_column_privilege(current_user,'cinenest_identity.access_grant','account_id','UPDATE') AND NOT has_column_privilege(current_user,'cinenest_identity.access_grant','permission','UPDATE') AND NOT has_column_privilege(current_user,'cinenest_identity.access_grant','scope_kind','UPDATE') AND NOT has_column_privilege(current_user,'cinenest_identity.access_grant','venue_id','UPDATE') AND NOT has_column_privilege(current_user,'cinenest_identity.access_grant','state','UPDATE') AND NOT has_column_privilege(current_user,'cinenest_identity.access_grant','valid_from','UPDATE') AND NOT has_column_privilege(current_user,'cinenest_identity.access_grant','valid_until','UPDATE') AND NOT has_column_privilege(current_user,'cinenest_identity.access_grant','revision','UPDATE')").query(Boolean.class).single()).isTrue();
        assertThat(runtime.sql("SELECT NOT rolsuper AND NOT rolcreatedb AND NOT rolcreaterole AND NOT rolreplication AND NOT rolbypassrls AND NOT has_database_privilege(current_user,current_database(),'CREATE') AND NOT has_database_privilege(current_user,current_database(),'TEMP') FROM pg_roles WHERE rolname=current_user").query(Boolean.class).single()).isTrue();
        assertThat(runtime.sql("SELECT NOT has_column_privilege(current_user,'cinenest_identity.account','eligibility','UPDATE') AND NOT has_column_privilege(current_user,'cinenest_identity.operational_credential','epoch','UPDATE') AND NOT has_table_privilege(current_user,'cinenest_identity.access_grant','UPDATE') AND NOT has_table_privilege(current_user,'cinenest_identity.security_audit','DELETE')").query(Boolean.class).single()).isTrue();
        try(var issuer=new Issuer()){
            for(var pair:Map.of(STAFF,"STAFF",CUSTOMER,"CUSTOMER").entrySet()){
                owner.sql("INSERT INTO cinenest_identity.account VALUES (:a,false,'ELIGIBLE',0)").param("a",pair.getKey()).update();
                owner.sql("INSERT INTO cinenest_identity.operational_credential(account_id,issuer,subject,account_class,epoch,provenance_hash,verified_at,expires_at) VALUES(:a,:i,:s,:c,0,:h,clock_timestamp()-interval '1 second',clock_timestamp()+interval '1 hour')").param("a",pair.getKey()).param("i",issuer.issuer()).param("s",pair.getKey().equals(STAFF)?"staff-contract":"customer-contract").param("c",pair.getValue()).param("h","a".repeat(64)).update();
            }
            owner.sql("INSERT INTO cinenest_identity.account_scope VALUES(:a,:v)").param("a",STAFF).param("v",VENUE_A).update();
            owner.sql("INSERT INTO cinenest_identity.access_grant VALUES(:g,:a,'operations.synthetic.read','VENUE',:v,'ACTIVE',clock_timestamp()-interval '1 minute',clock_timestamp()+interval '1 hour',0)").param("g",GRANT).param("a",STAFF).param("v",VENUE_A).update();
            seedStaffWorkflows(owner);
            assertThat(runtime.sql("SELECT has_column_privilege(current_user,'cinenest_booking.booking_extension_reservation','tail_block','SELECT') AND has_column_privilege(current_user,'cinenest_booking.booking_extension_reservation','purchase_snapshot','SELECT') AND has_column_privilege(current_user,'cinenest_booking.booking_extension_reservation','quotation','SELECT') AND NOT has_table_privilege(current_user,'cinenest_booking.booking_extension_reservation','INSERT') AND NOT has_table_privilege(current_user,'cinenest_booking.booking_extension_reservation','UPDATE') AND NOT has_table_privilege(current_user,'cinenest_booking.booking_extension_reservation','DELETE')").query(Boolean.class).single()).isTrue();
            int frontendPort=port();String publicOrigin="https://localhost:"+frontendPort;var p=new HashMap<String,Object>();
            p.put("server.port",0);p.put("server.address","127.0.0.1");p.put("server.ssl.enabled",true);p.put("server.ssl.key-store",Path.of(System.getenv("CINENEST_CUSTOMER_TLS_P12")).toUri().toString());p.put("server.ssl.key-store-type","PKCS12");p.put("server.ssl.key-store-password",System.getenv("CINENEST_CUSTOMER_TLS_PASSWORD"));
            p.put("spring.datasource.url",url);p.put("spring.datasource.username","staff_oidc_runtime");p.put("spring.datasource.password",password);p.put("spring.datasource.hikari.maximum-pool-size",2);p.put("spring.datasource.hikari.minimum-idle",0);p.put("spring.flyway.enabled",false);p.put("spring.sql.init.mode","never");
            p.put("cinenest.deferred.enabled",false);
            for(String flag:List.of("cinenest.pricing.publication-worker.enabled","cinenest.booking.worker.enabled","cinenest.booking.extension-reservations.worker-enabled","cinenest.verification.worker-enabled","cinenest.identity.customer.delivery-worker.enabled","cinenest.notifications.worker-enabled","cinenest.bank.worker-enabled","cinenest.bank.ledger.worker-enabled","cinenest.access.worker-enabled","cinenest.iot.worker-enabled"))p.put(flag,false);
            p.put("cinenest.booking.holds.enabled",true);p.put("cinenest.booking.holds.ttl-seconds",600);p.put("cinenest.booking.holds.rate-count",20);p.put("cinenest.booking.holds.rate-seconds",60);p.put("cinenest.booking.holds.approval-reference","SYNTHETIC_TEST_ONLY");
            p.put("cinenest.booking.staff-read.enabled",true);p.put("cinenest.booking.room-blocks.enabled",true);p.put("cinenest.booking.room-blocks.mode","LOCAL_SYNTHETIC_ONLY");
            p.put("cinenest.identity.enabled",true);p.put("cinenest.identity.operational-enabled",true);p.put("cinenest.identity.customer.enabled",false);p.put("cinenest.identity.session-timeout-seconds",120);p.put("cinenest.identity.staff-oidc.enabled",true);p.put("cinenest.identity.staff-oidc.mode","CONTRACT_TEST");p.put("cinenest.identity.staff-oidc.approval-reference","SYNTHETIC_PROTOCOL_ONLY");p.put("cinenest.identity.staff-oidc.public-origin",publicOrigin);
            p.put("cinenest.identity.issuer",issuer.issuer());p.put("cinenest.identity.authorization-uri",issuer.issuer()+"/authorize");p.put("cinenest.identity.token-uri",issuer.issuer()+"/token");p.put("cinenest.identity.jwk-set-uri",issuer.issuer()+"/jwks");p.put("cinenest.identity.client-id",issuer.client);p.put("cinenest.identity.client-secret",issuer.secret);
            ConfigurableApplicationContext context=new SpringApplicationBuilder(CineNestApplication.class,InspectionConfiguration.class).profiles("local-synthetic","synthetic-quotation","staff-oidc-qualification").initializers(c->c.getEnvironment().getPropertySources().addFirst(new MapPropertySource("isolated-staff-protocol",p))).run();
            var control=HttpServer.create(new InetSocketAddress("127.0.0.1",0),0);String key=System.getenv("CINENEST_CUSTOMER_CONTROL_KEY");
            control.createContext("/control",e->{try{
                if(!"POST".equals(e.getRequestMethod())||!key.equals(e.getRequestHeaders().getFirst("X-Test-Control"))){json(e,403,Map.of());return;}
                var q=JSONObjectUtils.parse(new String(e.getRequestBody().readAllBytes(),StandardCharsets.UTF_8));if(q.size()!=1||!(q.get("op") instanceof String op)){json(e,400,Map.of());return;}
                switch(op){
                    case "VALID","STATE","NONCE","ISSUER","AUDIENCE","EXPIRED","SIGNATURE","CUSTOMER" -> {issuer.mode=op;}
                    case "revoke-grant" -> owner.sql("UPDATE cinenest_identity.access_grant SET state='REVOKED',revision=revision+1 WHERE grant_id=:g").param("g",GRANT).update();
                    case "expire-sessions" -> owner.sql("UPDATE cinenest_identity.http_session SET last_access_time=0,expiry_time=0").update();
                    case "revoke-credential" -> owner.sql("UPDATE cinenest_identity.operational_credential SET revoked_at=clock_timestamp(),epoch=epoch+1 WHERE account_id=:a").param("a",STAFF).update();

                    case "assert-rollback" -> {
                        UUID block=UUID.randomUUID();
                        var tx=new org.springframework.transaction.support.TransactionTemplate(new org.springframework.jdbc.support.JdbcTransactionManager(ownerSource));
                        assertThatThrownBy(()->tx.executeWithoutResult(status->{
                            owner.sql("INSERT INTO cinenest_booking.inventory_block VALUES(:b,:v,:r,CAST(:s AS timestamptz),CAST(:e AS timestamptz),0,CAST(:e AS timestamptz),true,'MAINTENANCE',0)").param("b",block).param("v",VENUE_A).param("r",ROOM_A).param("s",point(20)).param("e",point(21)).update();
                            owner.sql("INSERT INTO cinenest_booking.room_block_command(actor_id,command_key,request_hash,block_id,venue_id,room_id,start_at,end_at,expected_configuration,blocked_until,audit_event_id) VALUES(:a,:k,:hash,:b,:v,:r,CAST(:s AS timestamptz),CAST(:e AS timestamptz),'SYNTHETIC_ROLLBACK',CAST(:e AS timestamptz),:event)").param("a",STAFF).param("k",UUID.randomUUID()).param("hash","e".repeat(64)).param("b",block).param("v",VENUE_A).param("r",ROOM_A).param("s",point(20)).param("e",point(21)).param("event",UUID.randomUUID()).update();
                        })).isInstanceOf(org.springframework.dao.DataIntegrityViolationException.class);
                        assertThat(owner.sql("SELECT count(*) FROM cinenest_booking.inventory_block WHERE block_id=:b").param("b",block).query(Long.class).single()).isZero();
                        assertThat(owner.sql("SELECT count(*) FROM cinenest_booking.room_block_command WHERE block_id=:b").param("b",block).query(Long.class).single()).isZero();
                    }
                    case "assert-workflows" -> {
                        assertThat(owner.sql("SELECT count(*) FROM cinenest_payments.trusted_bank_request WHERE request_id=:r AND qualification_only").param("r",PENDING_REQUEST).query(Long.class).single()).isEqualTo(1);
                        assertThat(owner.sql("SELECT count(*) FROM cinenest_booking.reservation_hold WHERE hold_id=:h AND state='ACTIVE'").param("h",PENDING_HOLD).query(Long.class).single()).isEqualTo(1);
                        assertThat(owner.sql("SELECT count(*) FROM cinenest_booking.inventory_block WHERE block_id=:b AND blocking").param("b",PENDING_BLOCK).query(Long.class).single()).isEqualTo(1);
                        assertThat(owner.sql("SELECT count(*) FROM cinenest_booking.trusted_bank_booking WHERE request_id=:r").param("r",PENDING_REQUEST).query(Long.class).single()).isZero();
                        assertThat(owner.sql("SELECT count(*) FROM cinenest_payments.trusted_bank_allocation WHERE request_id=:r").param("r",PENDING_REQUEST).query(Long.class).single()).isZero();
                        assertThat(owner.sql("SELECT count(*) FROM cinenest_payments.trusted_bank_credit").query(Long.class).single()).isZero();
                        assertThat(owner.sql("SELECT count(*) FROM cinenest_booking.room_block_audit WHERE action='CREATE'").query(Long.class).single()).isEqualTo(1);
                    }
                    case "assert-protocol" -> {assertThat(issuer.pkceVerified).isTrue();assertThat(issuer.exchanges).isPositive();assertThat(owner.sql("SELECT count(*) FROM cinenest_identity.http_session_attributes WHERE encode(attribute_bytes,'escape') LIKE '%id_token%' OR encode(attribute_bytes,'escape') LIKE '%access_token%'").query(Long.class).single()).isZero();}
                    default -> {json(e,400,Map.of());return;}
                }json(e,200,Map.of("status","PASS"));
            }catch(Throwable failure){json(e,500,Map.of("error","FIXTURE_ASSERTION"));}});control.start();
            try{
                var config=new LinkedHashMap<String,Object>();config.put("publicOrigin",publicOrigin);config.put("backendOrigin","https://localhost:"+context.getEnvironment().getRequiredProperty("local.server.port"));config.put("issuer",issuer.issuer());config.put("authorization",issuer.issuer()+"/authorize");config.put("control","http://127.0.0.1:"+control.getAddress().getPort()+"/control");config.put("venueA",VENUE_A.toString());config.put("venueB",VENUE_B.toString());config.put("roomA",ROOM_A.toString());config.put("roomB",ROOM_B.toString());config.put("purchase",PURCHASE.toString());config.put("testDate",TEST_DAY.toString());config.put("pendingRequest",PENDING_REQUEST.toString());
                if("OWNER_LOCAL".equals(System.getenv("CINENEST_STAFF_BROWSER_PLACEMENT"))){
                    config.put("ownerUid",Integer.parseInt(Files.getOwner(evidence).getName().equals(System.getProperty("user.name"))?System.getenv("CINENEST_STAFF_OWNER_UID"):"-1"));
                    String group=Files.readString(Path.of("/proc/self/cgroup")).trim();
                    if(!group.startsWith("0::/user.slice/"))throw new IllegalStateException("Owner-local bounded user cgroup required");
                    config.put("ownerLocalCgroup",group.substring(3));
                }
                Path file=evidence.resolve("staff-browser-config.json");Files.writeString(file,JSONObjectUtils.toJSONString(config));Files.setPosixFilePermissions(file,java.nio.file.attribute.PosixFilePermissions.fromString("rw-------"));
                var process=new ProcessBuilder(System.getenv("CINENEST_NODE"),"tests/staff-oidc-e2e.mjs").directory(Path.of("../frontend").toFile()).redirectErrorStream(true).redirectOutput(evidence.resolve("staff-browser.log").toFile());process.environment().put("CINENEST_STAFF_BROWSER_CONFIG",file.toString());process.environment().put("CINENEST_STAFF_OIDC_RUN",evidence.toString());process.environment().put("NODE_EXTRA_CA_CERTS",System.getenv("CINENEST_CUSTOMER_CA"));var child=process.start();
                try{assertThat(child.waitFor(240,java.util.concurrent.TimeUnit.SECONDS)).isTrue();assertThat(child.exitValue()).isZero();}finally{if(child.isAlive()){child.destroy();if(!child.waitFor(5,java.util.concurrent.TimeUnit.SECONDS))child.destroyForcibly();}}
            }finally{control.stop(0);context.close();}
        }
        flyway.validate();assertThat(flyway.info().applied()).hasSize(48);assertThat(runtime.sql("SELECT count(*) FROM cinenest_identity.http_session WHERE principal_name IS NOT NULL AND expiry_time>floor(extract(epoch FROM clock_timestamp())*1000)").query(Long.class).single()).isZero();
    }
}
