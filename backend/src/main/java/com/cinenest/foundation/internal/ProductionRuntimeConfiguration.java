package com.cinenest.foundation.internal;

import java.net.URI;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import javax.sql.DataSource;
import org.flywaydb.core.Flyway;
import org.springframework.beans.factory.SmartInitializingSingleton;
import org.springframework.boot.autoconfigure.condition.ConditionalOnMissingBean;
import org.springframework.context.annotation.*;
import org.springframework.core.annotation.Order;
import org.springframework.core.env.*;
import org.springframework.http.ResponseEntity;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.web.bind.annotation.*;

/** Explicit production configuration, not release authority or a provider adapter.
 * Owning modules must still supply qualified delivery/evidence/key beans.
 * The historical health-only cloud-run profile is deliberately unchanged.
 */
@Configuration(proxyBeanMethods=false)
@Profile("production")
public class ProductionRuntimeConfiguration {
    public static final String DENIED="Production configuration unavailable or denied";
    private static final Set<String> ALLOWED=Set.of("cinenest.identity.enabled","cinenest.identity.customer.enabled",
        "cinenest.identity.customer.delivery.worker.enabled","cinenest.identity.operational.enabled","cinenest.identity.staff.oidc.enabled",
        "cinenest.deferred.enabled","cinenest.bank.trusted.enabled","cinenest.booking.journey.enabled","cinenest.booking.staff.read.enabled",
        "cinenest.booking.room.blocks.enabled","cinenest.verification.enabled","cinenest.booking.holds.enabled",
        "cinenest.commercial.operational.enabled","cinenest.commercial.operational.issuance.enabled",
        "cinenest.commercial.operational.bundle.enabled","cinenest.rooms.turnover.enabled",
        "cinenest.pricing.publication.worker.enabled","cinenest.booking.worker.enabled",
        "cinenest.booking.extension.reservations.worker.enabled","cinenest.verification.worker.enabled");
    public ProductionRuntimeConfiguration(ConfigurableEnvironment environment){validate(environment);}
    private static String required(Environment env,String key){String value=env.getRequiredProperty(key);if(value.isBlank())throw new IllegalArgumentException();return value;}
    public static void validate(ConfigurableEnvironment env){
        try {
            if(!Set.copyOf(Arrays.asList(env.getActiveProfiles())).equals(Set.of("production")))throw new IllegalArgumentException();
            String realm=required(env,"CINENEST_PRODUCTION_REALM");
            if(!Set.of("customer","staff").contains(realm))throw new IllegalArgumentException();
            int port=Integer.parseInt(required(env,"PORT")),pool=Integer.parseInt(required(env,"CINENEST_DB_POOL_MAX"));
            if(port<1024||port>65535||pool<1||pool>32||!Set.of("127.0.0.1","0.0.0.0").contains(required(env,"CINENEST_BIND_ADDRESS")))throw new IllegalArgumentException();
            if(env.getProperty("spring.flyway.enabled",Boolean.class,true)||!env.getProperty("spring.flyway.clean-disabled",Boolean.class,false)
                ||!"never".equals(required(env,"spring.sql.init.mode")))throw new IllegalArgumentException();
            if(!env.getProperty("cinenest.identity.enabled",Boolean.class,false)
                ||env.getProperty("cinenest.identity.customer.enabled",Boolean.class,false)!=realm.equals("customer")
                ||env.getProperty("cinenest.identity.operational-enabled",Boolean.class,false)!=realm.equals("staff"))throw new IllegalArgumentException();
            if(env.getProperty("cinenest.identity.staff-oidc.enabled",Boolean.class,false)!=realm.equals("staff"))throw new IllegalArgumentException();
            for(var source:env.getPropertySources())if(source instanceof EnumerablePropertySource<?> values)for(String raw:values.getPropertyNames()){
                String key=raw.toLowerCase(Locale.ROOT).replace('_','.').replace('-','.');
                if(key.startsWith("cinenest.")&&"true".equalsIgnoreCase(String.valueOf(values.getProperty(raw)))
                    &&(key.contains("synthetic")||key.contains("qualification")))throw new IllegalArgumentException();
                if(key.startsWith("cinenest.")&&(key.endsWith(".enabled")||key.endsWith(".execution"))
                    &&"true".equalsIgnoreCase(String.valueOf(values.getProperty(raw)))&&!ALLOWED.contains(key))throw new IllegalArgumentException();
            }
            // Request CPU may process only authenticated durable work; polling beans stay disabled.
            String workers=required(env,"CINENEST_WORKER_MODEL");
            if(!Set.of("INSTANCE_CPU","NO_BACKGROUND_WORKERS","EVENT_DRIVEN").contains(workers))throw new IllegalArgumentException();
            boolean deferred=env.getProperty("cinenest.deferred.enabled",Boolean.class,false);
            if(deferred!=workers.equals("EVENT_DRIVEN"))throw new IllegalArgumentException();
            if(deferred){
                if(pool>2)throw new IllegalArgumentException();
                for(String flag:List.of("cinenest.pricing.publication-worker.enabled","cinenest.booking.worker.enabled","cinenest.booking.extension-reservations.worker-enabled","cinenest.verification.worker-enabled","cinenest.identity.customer.delivery-worker.enabled","cinenest.notifications.worker-enabled","cinenest.bank.worker-enabled","cinenest.bank.ledger.worker-enabled","cinenest.access.worker-enabled","cinenest.iot.worker-enabled"))
                    if(!"false".equals(required(env,flag)))throw new IllegalArgumentException();
                for(String ref:List.of("CINENEST_SERVERLESS_QUALIFICATION_REF","CINENEST_DB_NETWORK_APPROVAL_REF","CINENEST_ORIGIN_SECURITY_APPROVAL_REF"))
                    if(!required(env,ref).matches("[A-Za-z0-9._:/-]{1,160}"))throw new IllegalArgumentException();
                // Validate exact target/identity contracts without issuing any metadata or provider request.
                new GoogleTaskWakeupGateway(java.net.http.HttpClient.newHttpClient(),java.time.Clock.systemUTC(),required(env,"CINENEST_TASK_QUEUE"),required(env,"CINENEST_TASK_ORIGIN"),required(env,"CINENEST_TASK_IDENTITY"));
            }
            if(workers.equals("NO_BACKGROUND_WORKERS")){
                if(!realm.equals("staff"))throw new IllegalArgumentException();
                for(String flag:List.of("cinenest.pricing.publication-worker.enabled","cinenest.booking.worker.enabled","cinenest.booking.extension-reservations.worker-enabled","cinenest.verification.worker-enabled","cinenest.identity.customer.delivery-worker.enabled"))
                    if(!"false".equals(required(env,flag)))throw new IllegalArgumentException();
            }
            for(String key:List.of("CINENEST_DEPLOYMENT_APPROVAL_REF","CINENEST_PRIVACY_APPROVAL_REF","CINENEST_RETENTION_APPROVAL_REF","CINENEST_WORKER_APPROVAL_REF"))
                if(!required(env,key).matches("[A-Za-z0-9._:/-]{1,160}"))throw new IllegalArgumentException();
            for(String key:List.of("CINENEST_DB_USER_REF","CINENEST_DB_PASSWORD_REF","CINENEST_DB_CA_REF"))
                if(!required(env,key).matches("projects/[0-9]+/secrets/[A-Za-z0-9_-]+/versions/[1-9][0-9]*"))throw new IllegalArgumentException();
            String user=required(env,"CINENEST_DB_USER");required(env,"CINENEST_DB_PASSWORD");
            if(Set.of("postgres","fixture_owner","cine-nest-2026","cinenest_qualification_migrator").contains(user))throw new IllegalArgumentException();
            URI origin=URI.create(required(env,"CINENEST_PUBLIC_ORIGIN"));
            if(!"https".equals(origin.getScheme())||origin.getHost()==null||origin.getUserInfo()!=null||origin.getRawQuery()!=null||origin.getFragment()!=null
                ||origin.getPort()!=-1||!(origin.getPath().isEmpty()||origin.getPath().equals("/")))throw new IllegalArgumentException();
            String raw=required(env,"CINENEST_DB_URL");if(!raw.startsWith("jdbc:postgresql://"))throw new IllegalArgumentException();
            URI db=URI.create(raw.substring(5));
            if(db.getHost()==null||!db.getHost().equals(required(env,"CINENEST_DB_HOST"))||db.getUserInfo()!=null||db.getFragment()!=null
                ||db.getPort()!=5432||!db.getPath().matches("/[A-Za-z0-9_-]+")||Set.of("/postgres","/template0","/template1").contains(db.getPath()))throw new IllegalArgumentException();
            var options=Arrays.stream(db.getRawQuery().split("&")).map(v->v.split("=",2)).collect(java.util.stream.Collectors.toMap(v->v[0],v->v[1]));
            if(!options.keySet().equals(Set.of("sslmode","sslrootcert"))||!"verify-full".equals(options.get("sslmode")))throw new IllegalArgumentException();
            Path ca=Path.of(URLDecoder.decode(options.get("sslrootcert"),StandardCharsets.UTF_8));
            if(!ca.isAbsolute()||Files.isSymbolicLink(ca)||!Files.isRegularFile(ca)||!Files.isReadable(ca))throw new IllegalArgumentException();
        }catch(RuntimeException failure){throw new IllegalStateException(DENIED);}
    }
    @Bean
    @ConditionalOnMissingBean(Flyway.class)
    Flyway productionReadOnlySchema(DataSource dataSource){
        return Flyway.configure().dataSource(dataSource).locations("classpath:db/migration").ignoreMigrationPatterns(new String[0]).createSchemas(false).cleanDisabled(true).load();
    }
    public static void schema(Flyway flyway){schema(flyway,false);}
    public static void schema(Flyway flyway,boolean deferred){
        flyway.validate();var info=flyway.info();
        var current=info.current()==null?null:info.current().getVersion();
        boolean exactV49=org.flywaydb.core.api.MigrationVersion.fromVersion("49").equals(current)&&info.applied().length==48;
        boolean inactiveLegacyV48=!deferred&&org.flywaydb.core.api.MigrationVersion.fromVersion("48").equals(current)&&info.applied().length==47;
        if((!exactV49&&!inactiveLegacyV48)||info.pending().length!=0)throw new IllegalStateException(DENIED);
    }
    public static void runtimeRole(DataSource source){
        try(var connection=source.getConnection();var statement=connection.createStatement()){
            statement.setQueryTimeout(5);
            var result=statement.executeQuery("SELECT r.rolsuper OR r.rolcreatedb OR r.rolcreaterole OR r.rolreplication OR r.rolbypassrls OR has_database_privilege(current_user,current_database(),'CREATE') OR EXISTS(SELECT 1 FROM pg_namespace n WHERE left(n.nspname,3)<>'pg_' AND n.nspname<>'information_schema' AND has_schema_privilege(current_user,n.oid,'CREATE')) OR current_user<>session_user OR EXISTS(SELECT 1 FROM pg_roles elevated WHERE pg_has_role(current_user,elevated.oid,'SET') AND (elevated.rolsuper OR elevated.rolcreatedb OR elevated.rolcreaterole OR elevated.rolreplication OR elevated.rolbypassrls OR has_database_privilege(elevated.oid,current_database(),'CREATE') OR EXISTS(SELECT 1 FROM pg_namespace owned WHERE left(owned.nspname,3)<>'pg_' AND owned.nspname<>'information_schema' AND has_schema_privilege(elevated.oid,owned.oid,'CREATE')) OR elevated.rolname IN ('cloudsqlsuperuser','neon_superuser','pg_read_all_data','pg_write_all_data','pg_signal_backend'))), (SELECT ssl FROM pg_stat_ssl WHERE pid=pg_backend_pid()) FROM pg_roles r WHERE r.rolname=current_user");
            if(!result.next()||result.getBoolean(1)||!result.getBoolean(2)||result.next())throw new IllegalStateException(DENIED);
        }catch(Exception failure){throw new IllegalStateException(DENIED);}
    }
    @Bean SmartInitializingSingleton productionSchemaAdmission(Flyway schema,DataSource source,Environment env){return ()->{schema(schema,env.getProperty("cinenest.deferred.enabled",Boolean.class,false));runtimeRole(source);};}
    @Bean @Order(0)
    SecurityFilterChain productionHealthBoundary(HttpSecurity http)throws Exception{
        return http.securityMatcher("/health/live","/health/ready").authorizeHttpRequests(r->r
            .requestMatchers(org.springframework.http.HttpMethod.GET,"/health/live","/health/ready").permitAll().anyRequest().denyAll()).build();
    }
    @RestController @Profile("production")
    static class ProductionHealth {
        final Flyway flyway;final DataSource source;
        @org.springframework.beans.factory.annotation.Value("${cinenest.deferred.enabled:false}") boolean deferred;
        ProductionHealth(Flyway flyway,DataSource source){this.flyway=flyway;this.source=source;}
        @GetMapping("/health/live") ResponseEntity<?> live(){return response(true);}
        @GetMapping("/health/ready") ResponseEntity<?> ready(){try{schema(flyway,deferred);runtimeRole(source);return response(true);}catch(RuntimeException denied){return response(false);}}
        static ResponseEntity<?> response(boolean ready){return ResponseEntity.status(ready?200:503).header("Cache-Control","no-store").body(Map.of("status",ready?"UP":"DOWN"));}
    }
}
