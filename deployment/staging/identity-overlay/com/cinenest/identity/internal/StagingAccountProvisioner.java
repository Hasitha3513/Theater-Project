package com.cinenest.identity.internal;

import java.io.Console;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Arrays;
import java.util.List;
import java.util.UUID;
import com.zaxxer.hikari.HikariConfig;
import com.zaxxer.hikari.HikariDataSource;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.jdbc.support.JdbcTransactionManager;
import org.springframework.transaction.support.TransactionTemplate;
import com.cinenest.staging.StagingBoundary;

/** Separate operator process only; never an HTTP enrollment endpoint or a password receipt. */
public final class StagingAccountProvisioner {
    public static void main(String[] args)throws Exception {
        if(args.length!=0)throw new IllegalStateException("No arguments accepted");
        var env=System.getenv();
        if(!env.getOrDefault("CINENEST_STAGING_OPERATOR_APPROVAL_REF","").matches("[A-Za-z0-9._:/-]{1,160}"))throw new IllegalStateException("Exact operator admission required");
        if(!java.time.Instant.now().isBefore(java.time.Instant.parse(env.get("CINENEST_STAGING_EXPIRY"))))throw new IllegalStateException("Expired");
        Path bindingFile=Path.of("/secrets/staging-binding.properties");
        if(Files.isSymbolicLink(bindingFile)||!Files.isRegularFile(bindingFile)||Files.size(bindingFile)>16384)throw new IllegalStateException("Protected binding required");
        byte[] bindingBytes=Files.readAllBytes(bindingFile);
        if(!java.util.HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(bindingBytes)).equals(env.get("CINENEST_STAGING_BINDING_SHA256")))throw new IllegalStateException("Binding denied");
        var approvedBinding=new java.util.Properties();approvedBinding.load(new java.io.ByteArrayInputStream(bindingBytes));
        for(String key:List.of("CINENEST_STAGING_DB_HOST","CINENEST_STAGING_DB_NAME","CINENEST_STAGING_EXPIRY","CINENEST_STAGING_TESTER_ALIASES","CINENEST_STAGING_VENUE","CINENEST_STAGING_OPERATOR_APPROVAL_REF"))
            if(env.get(key)==null||!env.get(key).equals(approvedBinding.getProperty(key)))throw new IllegalStateException("Operator scope denied");
        StagingBoundary.validateDatabase(env.get("CINENEST_DB_URL"),env.get("CINENEST_DB_USER"),env.get("CINENEST_STAGING_DB_HOST"),env.get("CINENEST_STAGING_DB_NAME"));
        HikariConfig config=new HikariConfig();config.setJdbcUrl(env.get("CINENEST_DB_URL"));config.setUsername(env.get("CINENEST_DB_USER"));config.setPassword(env.get("CINENEST_DB_PASSWORD"));config.setMaximumPoolSize(2);config.setMinimumIdle(0);
        try(var source=new HikariDataSource(config)) {
            StagingBoundary.runtimeRole(source);
            var schema=org.flywaydb.core.Flyway.configure().dataSource(source).locations("classpath:db/migration").createSchemas(false).cleanDisabled(true).ignoreMigrationPatterns(new String[0]).load();
            schema.validate();
            if(schema.info().current()==null||!schema.info().current().getVersion().toString().equals("49")||schema.info().applied().length!=48||schema.info().pending().length!=0)throw new IllegalStateException("Exact V49 schema required");
            var jdbc=JdbcClient.create(source);var tx=new TransactionTemplate(new JdbcTransactionManager(source));
            var identity=new LocalCustomerIdentity(jdbc,tx,new IdentityStore(jdbc),"/tmp/cinenest-staging-enrollment",5,900,900);
        Console console=System.console();if(console==null)throw new IllegalStateException("Owner-controlled terminal required");
        String alias=LocalCustomerIdentity.email(console.readLine("Approved tester alias: "));
        List<String> approved=List.of(env.get("CINENEST_STAGING_TESTER_ALIASES").split(",",-1));
        if(approved.size()>20||approved.stream().distinct().count()!=approved.size()||!approved.contains(alias))throw new IllegalStateException("Tester not admitted");
        if(identity.jdbc.sql("SELECT count(*) FROM cinenest_identity.manual_customer WHERE email=:email").param("email",alias).query(Integer.class).single()!=0)
            throw new IllegalStateException("Existing account preserved; no reset or credential rotation");
        char[] first=console.readPassword("Tester password (private entry): "),second=console.readPassword("Confirm password: ");
        try {
            if(first==null||second==null||!Arrays.equals(first,second)||identity.register(alias,new String(first))!=202)throw new IllegalStateException("Enrollment refused");
            UUID id=identity.jdbc.sql("SELECT account_id FROM cinenest_identity.manual_customer WHERE email=:email").param("email",alias).query(UUID.class).single();
            Path file=identity.outbox.resolve(id+".txt");
            if(Files.isSymbolicLink(file)||!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)
                ||!Files.getPosixFilePermissions(file).equals(PosixFilePermissions.fromString("rw-------")))throw new IllegalStateException("Private enrollment artifact unavailable");
            var lines=Files.readAllLines(file);
            if(lines.size()!=3||!lines.get(1).equals(alias)||identity.verify(lines.get(2))!=204)throw new IllegalStateException("Verification refused");
            Files.delete(file);
            // Only Customer scope; never an access_grant, external identity or Staff authority.
            UUID venue=UUID.fromString(env.get("CINENEST_STAGING_VENUE"));
            identity.tx.executeWithoutResult(status->identity.jdbc.sql("INSERT INTO cinenest_identity.account_scope(account_id,venue_id) VALUES (:id,:venue)").param("id",id).param("venue",venue).update());
            console.printf("Synthetic tester enrollment verified. No Staff grant created.%n");
        } finally {if(first!=null)Arrays.fill(first,'\0');if(second!=null)Arrays.fill(second,'\0');}
        }
    }
}
