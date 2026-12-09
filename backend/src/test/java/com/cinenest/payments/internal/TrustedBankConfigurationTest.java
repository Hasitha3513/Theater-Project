package com.cinenest.payments.internal;
import java.util.*;import org.junit.jupiter.api.Test;import org.springframework.mock.env.MockEnvironment;import static org.assertj.core.api.Assertions.*;import static org.mockito.Mockito.*;
class TrustedBankConfigurationTest {
 @Test void disabledOrUnqualifiedSourceCannotActivate(){var g=mock(TrustedBankEvidenceGateway.class);assertThatThrownBy(()->TrustedBankConfiguration.validate(new MockEnvironment(),g)).isInstanceOf(IllegalStateException.class);}
 @Test void testSourceRequiresExactQualificationProfile(){var g=mock(TrustedBankEvidenceGateway.class);when(g.qualified()).thenReturn(true);when(g.qualificationOnly()).thenReturn(true);var e=new MockEnvironment().withProperty("spring.flyway.enabled","false").withProperty("spring.sql.init.mode","never").withProperty("cinenest.identity.enabled","true");assertThatThrownBy(()->TrustedBankConfiguration.validate(e,g)).isInstanceOf(IllegalStateException.class);e.setActiveProfiles("trusted-bank-qualification");assertThatCode(()->TrustedBankConfiguration.validate(e,g)).doesNotThrowAnyException();e.setActiveProfiles("trusted-bank-qualification","local-synthetic");assertThatThrownBy(()->TrustedBankConfiguration.validate(e,g)).isInstanceOf(IllegalStateException.class);}
 @Test void runtimeCannotMigrateOrSeedSchema(){var g=mock(TrustedBankEvidenceGateway.class);when(g.qualified()).thenReturn(true);var e=new MockEnvironment().withProperty("cinenest.identity.enabled","true").withProperty("spring.sql.init.mode","never");assertThatThrownBy(()->TrustedBankConfiguration.validate(e,g)).isInstanceOf(IllegalStateException.class);e.setProperty("spring.flyway.enabled","false");assertThatCode(()->TrustedBankConfiguration.validate(e,g)).doesNotThrowAnyException();e.setProperty("spring.sql.init.mode","always");assertThatThrownBy(()->TrustedBankConfiguration.validate(e,g)).isInstanceOf(IllegalStateException.class);}
 @Test void staffOnlyInspectorDoesNotConnectOrMutateSchema(){var ds=mock(javax.sql.DataSource.class);var inspector=new TrustedBankConfiguration().trustedBankReadOnlyInspector(ds);assertThat(inspector.getConfiguration().getDataSource()).isSameAs(ds);assertThat(inspector.getConfiguration().isCreateSchemas()).isFalse();assertThat(inspector.getConfiguration().isCleanDisabled()).isTrue();verifyNoInteractions(ds);}
 static TrustedBankConfiguration.Protection protection(){return new TrustedBankConfiguration.Protection(new TrustedBankConfiguration.KeySource(){public String version(){return "SYNTHETIC_TEST_ONLY_V1";}public byte[] key(){var k=new byte[32];Arrays.fill(k,(byte)42);return k;}});}
 @Test void receiptsAreEncryptedAndBoundToPrivateReference(){var p=protection();var id=UUID.randomUUID();byte[] clear="private synthetic receipt".getBytes(java.nio.charset.StandardCharsets.UTF_8),one=p.seal(id,clear),two=p.seal(id,clear);assertThat(one).isNotEqualTo(two);assertThat(p.open(id,one,p.version)).isEqualTo(clear);assertThatThrownBy(()->p.open(UUID.randomUUID(),one,p.version)).isInstanceOf(IllegalStateException.class);one[one.length-1]^=1;assertThatThrownBy(()->p.open(id,one,p.version)).isInstanceOf(IllegalStateException.class);assertThatThrownBy(()->p.open(id,two,"STALE")).isInstanceOf(IllegalStateException.class);}
 static org.flywaydb.core.Flyway exactSchema(String version,int applied,int pending){
  var f=mock(org.flywaydb.core.Flyway.class);var info=mock(org.flywaydb.core.api.MigrationInfoService.class);when(f.info()).thenReturn(info);
  if(version!=null){var current=mock(org.flywaydb.core.api.MigrationInfo.class);when(current.getVersion()).thenReturn(org.flywaydb.core.api.MigrationVersion.fromVersion(version));when(info.current()).thenReturn(current);}
  when(info.applied()).thenReturn(new org.flywaydb.core.api.MigrationInfo[applied]);when(info.pending()).thenReturn(new org.flywaydb.core.api.MigrationInfo[pending]);return f;
 }
 static void inspectSchema(org.flywaydb.core.Flyway f,boolean deferred){
  var ds=mock(javax.sql.DataSource.class);var config=mock(org.flywaydb.core.api.configuration.FluentConfiguration.class,RETURNS_SELF);when(config.load()).thenReturn(f);
  try(var factories=mockStatic(org.flywaydb.core.Flyway.class)){
   factories.when(org.flywaydb.core.Flyway::configure).thenReturn(config);
   assertThat(new TrustedBankConfiguration().trustedBankSchema(ds,new MockEnvironment().withProperty("cinenest.deferred.enabled",Boolean.toString(deferred)))).isEqualTo("VALIDATED_NO_SCHEMA_MUTATION");
  }finally{verifyNoInteractions(ds);verify(f,never()).migrate();verify(f,never()).clean();verify(f,never()).repair();}
 }
 @Test void inactiveV49SchemaIsValidWithoutWorkerActivation(){var f=exactSchema("49",48,0);inspectSchema(f,false);verify(f).validate();}
 @Test void schemaRetainsLegacyActiveAndInvalidHistoryBoundaries(){
  inspectSchema(exactSchema("48",47,0),false);inspectSchema(exactSchema("49",48,0),true);
  assertThatThrownBy(()->inspectSchema(exactSchema("48",47,0),true)).isInstanceOf(IllegalStateException.class);
  for(boolean deferred:List.of(false,true))for(var bad:List.of(exactSchema(null,0,0),exactSchema("49",47,0),exactSchema("49",48,1),exactSchema("50",49,0)))assertThatThrownBy(()->inspectSchema(bad,deferred)).isInstanceOf(IllegalStateException.class);
  var broken=exactSchema("49",48,0);doThrow(new IllegalStateException("CHECKSUM_SENTINEL")).when(broken).validate();assertThatThrownBy(()->inspectSchema(broken,false)).hasMessage("CHECKSUM_SENTINEL");
 }

}
