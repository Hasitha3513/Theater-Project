package com.cinenest.staging;

import com.cinenest.CineNestApplication;
import jakarta.servlet.Filter;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.net.URI;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.time.Instant;
import java.util.*;
import javax.sql.DataSource;
import org.flywaydb.core.Flyway;
import org.springframework.beans.factory.SmartInitializingSingleton;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.web.servlet.FilterRegistrationBean;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.env.ConfigurableEnvironment;
import org.springframework.core.env.EnumerablePropertySource;

/** Present only in the separately built staging image. Never a production-profile exception. */
@Configuration(proxyBeanMethods=false)
public class StagingBoundary {
    public static final String DENIED="Isolated staging configuration unavailable or denied";
    private static final Set<String> ENABLED=Set.of("cinenest.identity.enabled", "cinenest.identity.manual.enabled",
        "cinenest.booking.holds.enabled", "cinenest.pricing.synthetic.quotes.enabled", "cinenest.bank.enabled");
    private static final List<String> POLLING=List.of("cinenest.pricing.publication-worker.enabled",
        "cinenest.booking.worker.enabled", "cinenest.booking.extension-reservations.worker-enabled",
        "cinenest.verification.worker-enabled", "cinenest.identity.customer.delivery-worker.enabled",
        "cinenest.notifications.worker-enabled", "cinenest.bank.worker-enabled", "cinenest.bank.ledger.worker-enabled",
        "cinenest.access.worker-enabled", "cinenest.iot.worker-enabled");
    private final ConfigurableEnvironment env;
    private final Instant expiry;
    public StagingBoundary(ConfigurableEnvironment env) {
        this.env=env;
        try {
            if(!Set.copyOf(Arrays.asList(env.getActiveProfiles())).equals(Set.of("local-synthetic","synthetic-quotation"))) deny();
            expiry=Instant.parse(required(env,"CINENEST_STAGING_EXPIRY"));
            if(!Instant.now().isBefore(expiry)) deny();
            if(!required(env,"CINENEST_STAGING_APPROVAL_REF").matches("[A-Za-z0-9._:/-]{1,160}")) deny();
            Path binding=Path.of("/secrets/staging-binding.properties");
            if(Files.isSymbolicLink(binding)||!Files.isRegularFile(binding)||Files.size(binding)>16384) deny();
            if(Files.getPosixFilePermissions(binding).stream().anyMatch(p->p.name().endsWith("WRITE")))deny();
            byte[] bytes=Files.readAllBytes(binding);
            if(!HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes)).equals(required(env,"CINENEST_STAGING_BINDING_SHA256"))) deny();
            Properties approved=new Properties();approved.load(new java.io.ByteArrayInputStream(bytes));
            for(String key:List.of("CINENEST_STAGING_APPROVAL_REF","CINENEST_STAGING_EXPIRY","CINENEST_STAGING_DB_HOST","CINENEST_STAGING_DB_NAME","CINENEST_STAGING_RUNTIME_IDENTITY","CINENEST_STAGING_GRANTS_SHA256"))
                if(!required(env,key).equals(approved.getProperty(key))) deny();
            if(!required(env,"GOOGLE_CLOUD_PROJECT").equals("project-f903a5f6-f535-4016-aae")
                || !required(env,"K_SERVICE").equals("cinenest-customer-serverless-qualification")) deny();
            if(!required(env,"CINENEST_STAGING_RUNTIME_IDENTITY").equals("cn-run-customer-backend@project-f903a5f6-f535-4016-aae.iam.gserviceaccount.com")) deny();
            for(String key:POLLING) if(!"false".equals(required(env,key))) deny();
            if(env.getProperty("cinenest.deferred.enabled",Boolean.class,true)
                || env.getProperty("spring.flyway.enabled",Boolean.class,true)
                || !env.getProperty("spring.flyway.clean-disabled",Boolean.class,false)
                || !required(env,"spring.sql.init.mode").equals("never")
                || env.getProperty("spring.datasource.hikari.maximum-pool-size",Integer.class,0)!=2) deny();
            for(var source:env.getPropertySources()) if(source instanceof EnumerablePropertySource<?> values)
                for(String raw:values.getPropertyNames()) {
                    String key=raw.toLowerCase(Locale.ROOT).replace('_','.').replace('-','.');
                    if(key.startsWith("cinenest.") && (key.endsWith(".enabled")||key.endsWith(".execution"))
                        && "true".equalsIgnoreCase(String.valueOf(values.getProperty(raw))) && !ENABLED.contains(key)) deny();
                }
            for(String key:List.of("cinenest.identity.enabled","cinenest.identity.manual.enabled","cinenest.booking.holds.enabled","cinenest.pricing.synthetic-quotes.enabled"))
                if(!env.getProperty(key,Boolean.class,false)) deny();
            validateDatabase(required(env,"spring.datasource.url"),required(env,"spring.datasource.username"),
                required(env,"CINENEST_STAGING_DB_HOST"),required(env,"CINENEST_STAGING_DB_NAME"));
            required(env,"spring.datasource.password");
        } catch(Exception failure) {throw new IllegalStateException(DENIED);}
    }
    private static String required(ConfigurableEnvironment e,String k){String v=e.getRequiredProperty(k);if(v.isBlank())deny();return v;}
    private static void deny(){throw new IllegalStateException(DENIED);}
    public static void validateDatabase(String url,String user,String host,String name) {
        databaseAddress(url,user,host,name);
        Path ca=Path.of("/secrets/staging-db-ca");
        if(Files.isSymbolicLink(ca)||!Files.isRegularFile(ca)||!Files.isReadable(ca)) deny();
    }
    public static void databaseAddress(String url,String user,String host,String name) {
        try {
            if(!user.equals("cn_staging_runtime") || !name.matches("cinenest_staging_[a-z0-9_]{1,40}")
                || !host.matches("[a-z0-9][a-z0-9.-]+") || !url.startsWith("jdbc:postgresql://")) deny();
            URI u=URI.create(url.substring(5));
            if(!host.equals(u.getHost())||u.getPort()!=5432||!u.getPath().equals("/"+name)
                ||u.getUserInfo()!=null||u.getFragment()!=null
                ||!"sslmode=verify-full&sslrootcert=/secrets/staging-db-ca".equals(u.getRawQuery())) deny();
        } catch(RuntimeException e){throw new IllegalStateException(DENIED);}
    }
    public static boolean allowed(String method,String path) {
        if(path.contains("%")||path.contains(";")||path.contains("\\")||path.contains("//")) return false;
        if(method.equals("GET")) return path.matches("/health/(live|ready)|/api/auth/csrf|/api/session/csrf|/api/bank/requests(?:/(?:[0-9a-fA-F-]{36}|readiness))?|/api/accounts/me|/api/catalog/(?:venues|banners|rooms(?:/[0-9a-fA-F-]{36})?)|/api/venues/[0-9a-fA-F-]{36}/packages(?:/[0-9a-fA-F-]{36})?|/api/rooms(?:/[0-9a-fA-F-]{36}(?:/availability(?:/calendar)?)?)?|/api/packages(?:/[0-9a-fA-F-]{36})?|/api/holds/[0-9a-fA-F-]{36}|/api/quotes/[0-9a-fA-F-]{36}");
        return method.equals("POST") && path.matches("/api/auth/login|/api/session/logout|/api/holds|/api/holds/[0-9a-fA-F-]{36}/release|/api/quotes|/api/quotes/[0-9a-fA-F-]{36}/(?:revise|accept)");
    }
    @Bean FilterRegistrationBean<Filter> stagingRoutes() {
        Filter f=(request,response,chain)-> {
            var req=(HttpServletRequest)request;var res=(HttpServletResponse)response;
            res.setHeader("Cache-Control","private, no-store");
            res.setHeader("X-CineNest-Environment","isolated-staging");
            if(!Instant.now().isBefore(expiry)||!allowed(req.getMethod(),req.getRequestURI())) {res.setStatus(403);return;}
            chain.doFilter(request,response);
        };
        var registration=new FilterRegistrationBean<>(f);registration.setOrder(Integer.MIN_VALUE);return registration;
    }
    @Bean Flyway stagingSchema(DataSource source) {
        return Flyway.configure().dataSource(source).locations("classpath:db/migration").createSchemas(false)
            .cleanDisabled(true).ignoreMigrationPatterns(new String[0]).load();
    }
    @Bean org.springframework.session.config.SessionRepositoryCustomizer<org.springframework.session.jdbc.JdbcIndexedSessionRepository> stagingSessionCleanup() {
        return repository->repository.setCleanupCron("-");
    }
    @Bean SmartInitializingSingleton stagingAdmission(Flyway schema,DataSource source) {return ()->{
        // Existing security checks reused unchanged; additionally require exact V49, not legacy V48.
        schema.validate();
        if(schema.info().current()==null||!schema.info().current().getVersion().toString().equals("49")||schema.info().applied().length!=48||schema.info().pending().length!=0) deny();
        runtimeRole(source);
        try(var c=source.getConnection();var s=c.createStatement()) {
            s.setQueryTimeout(5);
            var rows=s.executeQuery("SELECT current_user,session_user,current_database(),(SELECT rolconnlimit FROM pg_roles WHERE rolname=current_user),EXISTS(SELECT 1 FROM pg_auth_members WHERE member=(SELECT oid FROM pg_roles WHERE rolname=current_user))");
            if(!rows.next()||!rows.getString(1).equals("cn_staging_runtime")||!rows.getString(1).equals(rows.getString(2))
                ||!rows.getString(3).equals(required(env,"CINENEST_STAGING_DB_NAME"))||rows.getInt(4)!=2||rows.getBoolean(5)) deny();
            // Exact effective object/column/function/sequence permission manifest, including PUBLIC paths.
            var grants=s.executeQuery("SELECT entry FROM (SELECT 'COLUMN|'||table_schema||'|'||table_name||'|'||column_name||'|'||privilege_type AS entry FROM information_schema.column_privileges WHERE grantee IN (current_user,'PUBLIC') AND left(table_schema,9)='cinenest_' UNION ALL SELECT 'FUNCTION|'||p.oid::regprocedure::text FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE left(n.nspname,9)='cinenest_' AND has_function_privilege(current_user,p.oid,'EXECUTE') UNION ALL SELECT 'SEQUENCE|'||n.nspname||'|'||c.relname||'|'||v.p FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace CROSS JOIN (VALUES ('USAGE'),('SELECT'),('UPDATE')) AS v(p) WHERE c.relkind='S' AND left(n.nspname,9)='cinenest_' AND has_sequence_privilege(current_user,c.oid,v.p) UNION ALL SELECT 'TABLE|'||n.nspname||'|'||c.relname||'|'||v.p FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace CROSS JOIN (VALUES ('SELECT'),('INSERT'),('UPDATE'),('DELETE'),('TRUNCATE'),('REFERENCES'),('TRIGGER'),('MAINTAIN')) AS v(p) WHERE c.relkind IN ('r','p','v','m','f') AND left(n.nspname,9)='cinenest_' AND has_table_privilege(current_user,c.oid,v.p)) permissions ORDER BY entry");
            var entries=new ArrayList<String>();
            while(grants.next()){if(entries.size()>=20000)deny();entries.add(grants.getString(1));}
            if(!permissionDigest(entries).equals(required(env,"CINENEST_STAGING_GRANTS_SHA256"))) deny();
            var options=s.executeQuery("SELECT EXISTS(SELECT 1 FROM information_schema.table_privileges WHERE grantee IN (current_user,'PUBLIC') AND left(table_schema,9)='cinenest_' AND (is_grantable='YES' OR privilege_type IN ('TRUNCATE','TRIGGER','REFERENCES','MAINTAIN'))) OR EXISTS(SELECT 1 FROM information_schema.column_privileges WHERE grantee IN (current_user,'PUBLIC') AND left(table_schema,9)='cinenest_' AND is_grantable='YES') OR EXISTS(SELECT 1 FROM information_schema.routine_privileges WHERE grantee IN (current_user,'PUBLIC') AND left(routine_schema,9)='cinenest_' AND is_grantable='YES')");
            if(!options.next()||options.getBoolean(1))deny();
            var clean=s.executeQuery("SELECT EXISTS(SELECT 1 FROM cinenest_identity.account WHERE NOT synthetic),EXISTS(SELECT 1 FROM cinenest_identity.access_grant),EXISTS(SELECT 1 FROM cinenest_identity.external_identity)");
            if(!clean.next()||clean.getBoolean(1)||clean.getBoolean(2)||clean.getBoolean(3))deny();
        }catch(Exception failure){throw new IllegalStateException(DENIED);}
    };}
    @Bean @org.springframework.core.annotation.Order(-100)
    org.springframework.security.web.SecurityFilterChain stagingHealth(org.springframework.security.config.annotation.web.builders.HttpSecurity http)throws Exception {
        return http.securityMatcher("/health/live","/health/ready").authorizeHttpRequests(a->a
            .requestMatchers(org.springframework.http.HttpMethod.GET,"/health/live","/health/ready").permitAll().anyRequest().denyAll()).build();
    }
    @org.springframework.web.bind.annotation.RestController
    static class Health {
        final SmartInitializingSingleton admission;
        Health(@org.springframework.beans.factory.annotation.Qualifier("stagingAdmission") SmartInitializingSingleton admission){this.admission=admission;}
        @org.springframework.web.bind.annotation.GetMapping("/health/live")
        Map<String,String> health(){return Map.of("status","UP","environment","ISOLATED_SYNTHETIC_STAGING");}
        @org.springframework.web.bind.annotation.GetMapping("/health/ready")
        org.springframework.http.ResponseEntity<?> ready(){
            try {admission.afterSingletonsInstantiated();return org.springframework.http.ResponseEntity.ok(health());}
            catch(RuntimeException denied){return org.springframework.http.ResponseEntity.status(503).body(Map.of("status","DOWN"));}
        }
    }
    public static String permissionDigest(List<String> entries) {
        try {
            if(entries.size()>20000)deny();
            var digest=MessageDigest.getInstance("SHA-256");
            for(String entry:entries.stream().sorted().toList())digest.update((entry+"\n").getBytes(java.nio.charset.StandardCharsets.UTF_8));
            return HexFormat.of().formatHex(digest.digest());
        }catch(Exception failure){throw new IllegalStateException(DENIED);}
    }
    public static void runtimeRole(DataSource source) {
        try(var c=source.getConnection();var statement=c.createStatement()) {
            statement.setQueryTimeout(5);
            var result=statement.executeQuery("SELECT r.rolsuper OR r.rolcreatedb OR r.rolcreaterole OR r.rolreplication OR r.rolbypassrls OR has_database_privilege(current_user,current_database(),'CREATE') OR EXISTS(SELECT 1 FROM pg_namespace n WHERE left(n.nspname,3)<>'pg_' AND n.nspname<>'information_schema' AND has_schema_privilege(current_user,n.oid,'CREATE')) OR current_user<>session_user OR EXISTS(SELECT 1 FROM pg_roles elevated WHERE pg_has_role(current_user,elevated.oid,'SET') AND (elevated.rolsuper OR elevated.rolcreatedb OR elevated.rolcreaterole OR elevated.rolreplication OR elevated.rolbypassrls OR has_database_privilege(elevated.oid,current_database(),'CREATE') OR EXISTS(SELECT 1 FROM pg_namespace owned WHERE left(owned.nspname,3)<>'pg_' AND owned.nspname<>'information_schema' AND has_schema_privilege(elevated.oid,owned.oid,'CREATE')) OR elevated.rolname IN ('cloudsqlsuperuser','neon_superuser','pg_read_all_data','pg_write_all_data','pg_signal_backend'))), (SELECT ssl FROM pg_stat_ssl WHERE pid=pg_backend_pid()) FROM pg_roles r WHERE r.rolname=current_user");
            if(!result.next()||result.getBoolean(1)||!result.getBoolean(2)||result.next()) deny();
        }catch(Exception failure){throw new IllegalStateException(DENIED);}
    }
    public static void main(String[] args) {
        if(args.length!=0) deny();
        SpringApplication.run(CineNestApplication.class);
    }
}
