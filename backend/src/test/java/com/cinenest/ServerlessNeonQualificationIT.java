package com.cinenest;

import java.nio.file.*;
import org.flywaydb.core.Flyway;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.condition.EnabledIfEnvironmentVariable;
import org.postgresql.ds.PGSimpleDataSource;
import org.springframework.jdbc.core.simple.JdbcClient;
import com.cinenest.foundation.internal.ProductionRuntimeConfiguration;
import static org.assertj.core.api.Assertions.*;

/** Read-only provider qualification; an environment variable is not Owner authority.
 * The execution controller must first verify the separate exact request, source pins and isolated resource.
 * No provider test is run by source-only CI or ordinary Maven test selection.
 */
@EnabledIfEnvironmentVariable(named="CINENEST_NEON_READONLY_SESSION",matches="APPROVED_ISOLATED_ONLY")
class ServerlessNeonQualificationIT {
 @Test void exactIsolatedDirectEndpointTlsSchemaAndRuntimeAuthority()throws Exception{
  String url=System.getenv("CINENEST_NEON_QUALIFICATION_URL"),user=System.getenv("CINENEST_NEON_RUNTIME_USER");
  assertThat(url).matches("jdbc:postgresql://ep-[a-z0-9.-]+\\.neon\\.tech:5432/cinenest_serverless_qualification\\?sslmode=verify-full&sslrootcert=/[^&]+$");
  assertThat(url).doesNotContain("-pooler.","password=","user=","sslmode=require");
  assertThat(user).isEqualTo("cinenest_serverless_runtime");
  Path ca=Path.of(url.substring(url.indexOf("sslrootcert=")+12));assertThat(ca.isAbsolute()&&!Files.isSymbolicLink(ca)&&Files.isRegularFile(ca)).isTrue();
  var source=new PGSimpleDataSource();source.setURL(url);source.setUser(user);source.setPassword(System.getenv("CINENEST_NEON_RUNTIME_PASSWORD"));
  var jdbc=JdbcClient.create(source);
  assertThat(jdbc.sql("SHOW server_version_num").query(Integer.class).single()).isBetween(180000,189999);
  assertThat(jdbc.sql("SELECT current_database()").query(String.class).single()).isEqualTo("cinenest_serverless_qualification");
  assertThat(jdbc.sql("SELECT count(*) FROM pg_extension WHERE extname='btree_gist'").query(Integer.class).single()).isEqualTo(1);
  ProductionRuntimeConfiguration.runtimeRole(source); // Retains pg_stat_ssl; proxy TLS is not silently equated with backend TLS.
  var flyway=Flyway.configure().dataSource(source).locations("classpath:db/migration").ignoreMigrationPatterns(new String[0]).createSchemas(false).cleanDisabled(true).load();
  ProductionRuntimeConfiguration.schema(flyway,true); // validate/info only; no migrate/clean/repair/provider DDL.
 }
}
