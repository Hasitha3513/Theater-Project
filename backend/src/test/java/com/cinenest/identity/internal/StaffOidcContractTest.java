package com.cinenest.identity.internal;
import org.junit.jupiter.api.Test;
import org.springframework.mock.env.MockEnvironment;
import static org.assertj.core.api.Assertions.*;
class StaffOidcContractTest {
    MockEnvironment configured(){
        return new MockEnvironment().withProperty("cinenest.identity.staff-oidc.enabled","true")
            .withProperty("cinenest.identity.operational-enabled","true").withProperty("cinenest.identity.staff-oidc.mode","CONFIGURED")
            .withProperty("cinenest.identity.staff-oidc.approval-reference","TEST_REFERENCE_NOT_REAL_APPROVAL")
            .withProperty("cinenest.identity.staff-oidc.public-origin","https://admin.pixoralounge.lk")
            .withProperty("cinenest.identity.client-id","TEST_CLIENT")
            .withProperty("cinenest.identity.client-secret","SYNTHETIC_NOT_REAL")
            .withProperty("cinenest.identity.staff-oidc.client-secret-reference","projects/123/secrets/test-only/versions/1")
            .withProperty("cinenest.identity.issuer","https://issuer.example.invalid")
            .withProperty("cinenest.identity.authorization-uri","https://issuer.example.invalid/authorize")
            .withProperty("cinenest.identity.token-uri","https://issuer.example.invalid/token")
            .withProperty("cinenest.identity.jwk-set-uri","https://issuer.example.invalid/jwks");
    }
    void denied(MockEnvironment e){assertThatThrownBy(()->StaffOidcContract.redirect(e)).hasMessage(StaffOidcContract.DENIED).hasNoCause();}
    @Test void exactPublicCallbackIsIndependentOfPrivateOrForwardedRequestBase(){assertThat(StaffOidcContract.redirect(configured())).isEqualTo("https://admin.pixoralounge.lk/login/oauth2/code/cinenest");}
    @Test void defaultDisabled(){assertThat(StaffOidcContract.enabled(new MockEnvironment())).isFalse();denied(new MockEnvironment());}
    @Test void customerManualAndSocialModesCannotMix(){for(String key:new String[]{"cinenest.identity.customer.enabled","cinenest.identity.manual.enabled","cinenest.identity.google.enabled","cinenest.identity.facebook.enabled"})denied(configured().withProperty(key,"true"));}
    @Test void insecureOrAmbiguousOriginsDenied(){for(String s:new String[]{"http://admin.pixoralounge.lk","https://user:secret@admin.pixoralounge.lk","https://admin.pixoralounge.lk:8443","https://admin.pixoralounge.lk/elsewhere","https://admin.pixoralounge.lk?redirect=evil","https://admin.pixoralounge.lk#x","https://localhost"})denied(configured().withProperty("cinenest.identity.staff-oidc.public-origin",s));}
    @Test void issuerAndEndpointMetadataCannotDrift(){for(String s:new String[]{"http://issuer.example.invalid/token","https://other.invalid/token","https://issuer.example.invalid/token?x=y","https://user:secret@issuer.example.invalid/token"})denied(configured().withProperty("cinenest.identity.token-uri",s));}
    @Test void contractModeOnlyAllowsIsolatedProfileAndLoopback(){var e=configured().withProperty("cinenest.identity.staff-oidc.mode","CONTRACT_TEST").withProperty("cinenest.identity.staff-oidc.public-origin","https://localhost:4443");denied(e);e.setActiveProfiles("staff-oidc-qualification");assertThat(StaffOidcContract.redirect(e)).isEqualTo("https://localhost:4443/login/oauth2/code/cinenest");e.setActiveProfiles("staff-oidc-qualification","production");denied(e);}
    @Test void missingOrUnpinnedClientCredentialsDenied(){denied(configured().withProperty("cinenest.identity.client-secret",""));for(String value:new String[]{"latest","projects/123/secrets/test-only/versions/latest",""})denied(configured().withProperty("cinenest.identity.staff-oidc.client-secret-reference",value));}
    @Test void unknownModeAndMissingReferencesFailWithoutSensitiveCause(){denied(configured().withProperty("cinenest.identity.staff-oidc.mode","anything"));denied(configured().withProperty("cinenest.identity.staff-oidc.approval-reference",""));denied(configured().withProperty("cinenest.identity.issuer","SECRET_INVALID_VALUE"));}
    @Test void staffFixtureProvidesReadOnlyFlywayInspectionWithoutConnectingOrMigrating()throws Exception {
        var source=org.mockito.Mockito.mock(javax.sql.DataSource.class);
        try(var context=new org.springframework.context.annotation.AnnotationConfigApplicationContext()){
            context.registerBean(javax.sql.DataSource.class,()->source);
            context.register(Class.forName("com.cinenest.StaffOidcJourneyIT$InspectionConfiguration"),Class.forName("com.cinenest.foundation.internal.FlywayMigrationStatus"));
            context.refresh();var flyway=context.getBean(org.flywaydb.core.Flyway.class);
            assertThat(flyway.getConfiguration().isCleanDisabled()).isTrue();
            assertThat(flyway.getConfiguration().isCreateSchemas()).isFalse();
            assertThat(context.getBean(com.cinenest.foundation.MigrationStatus.class)).isNotNull();
            org.mockito.Mockito.verifyNoInteractions(source);
        }
    }
}
