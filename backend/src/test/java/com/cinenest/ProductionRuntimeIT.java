package com.cinenest;
import com.cinenest.foundation.internal.ProductionRuntimeConfiguration;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.condition.EnabledIfEnvironmentVariable;
import static org.assertj.core.api.Assertions.*;

/** Read-only probe of the existing packaging fixture; no new fixture DDL or grant. */
class ProductionRuntimeIT {
    @Test @EnabledIfEnvironmentVariable(named="CINENEST_PRODUCTION_DB_TEST",matches="true")
    void inspectExistingRestrictedRole(){
        String url=System.getenv("CINENEST_PACKAGING_DB_URL");
        assertThat(url).startsWith("jdbc:postgresql://127.0.0.1:").contains("/cloudrun_qualification?sslmode=verify-full&sslrootcert=/tmp/");
        var source=new org.springframework.jdbc.datasource.DriverManagerDataSource(url,"cloudrun_runtime",System.getenv("CINENEST_PACKAGING_RUNTIME_PASSWORD"));
        ProductionRuntimeConfiguration.runtimeRole(source);
        var flyway=org.flywaydb.core.Flyway.configure().dataSource(source).ignoreMigrationPatterns(new String[0]).createSchemas(false).cleanDisabled(true).load();
        ProductionRuntimeConfiguration.schema(flyway,true);
    }
}
