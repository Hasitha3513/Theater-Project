package com.cinenest.payments.internal;
import java.util.*;import javax.crypto.*;import javax.crypto.spec.*;import java.security.*;import java.nio.charset.StandardCharsets;
import org.springframework.context.annotation.*;import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;import org.springframework.core.env.Environment;import org.springframework.jdbc.core.simple.JdbcClient;import org.springframework.transaction.PlatformTransactionManager;
@Configuration(proxyBeanMethods=false)
@ConditionalOnProperty(name="cinenest.bank.trusted.enabled",havingValue="true")
public class TrustedBankConfiguration {
 public interface KeySource{String version();byte[] key();default byte[] key(String requestedVersion){if(!version().equals(requestedVersion))throw new IllegalStateException("Protected historical key unavailable");return key();}}
 static final class Protection{
  final KeySource source;final String version;final byte[] key;final SecureRandom random=new SecureRandom();Protection(KeySource source){this.source=source;version=source.version();key=source.key().clone();if(version==null||!version.matches("[A-Za-z0-9._:/-]{1,128}")||key.length!=32)throw new IllegalStateException("Protected bank key required");}
  byte[] seal(UUID reference,byte[] bytes){try{byte[] nonce=new byte[12];random.nextBytes(nonce);var c=Cipher.getInstance("AES/GCM/NoPadding");c.init(Cipher.ENCRYPT_MODE,new SecretKeySpec(key,"AES"),new GCMParameterSpec(128,nonce));c.updateAAD(reference.toString().getBytes(StandardCharsets.US_ASCII));byte[] body=c.doFinal(bytes),out=new byte[nonce.length+body.length];System.arraycopy(nonce,0,out,0,12);System.arraycopy(body,0,out,12,body.length);return out;}catch(GeneralSecurityException e){throw new IllegalStateException("Protected evidence unavailable");}}
  byte[] open(UUID reference,byte[] bytes,String v){try{if(bytes.length<29)throw new GeneralSecurityException();byte[] previous=source.key(v);if(previous==null||previous.length!=32)throw new GeneralSecurityException();var c=Cipher.getInstance("AES/GCM/NoPadding");c.init(Cipher.DECRYPT_MODE,new SecretKeySpec(previous,"AES"),new GCMParameterSpec(128,Arrays.copyOf(bytes,12)));c.updateAAD(reference.toString().getBytes(StandardCharsets.US_ASCII));return c.doFinal(Arrays.copyOfRange(bytes,12,bytes.length));}catch(GeneralSecurityException e){throw new IllegalStateException("Protected evidence unavailable");}}
 }
 static void validate(Environment env,TrustedBankEvidenceGateway gateway){
  if(!gateway.qualified()||env.getProperty("spring.flyway.enabled",Boolean.class,true)||!"never".equals(env.getProperty("spring.sql.init.mode"))||!env.getProperty("cinenest.identity.enabled",Boolean.class,false))throw new IllegalStateException("Qualified pre-migrated isolated bank configuration required");
  if(gateway.qualificationOnly()!=env.acceptsProfiles(org.springframework.core.env.Profiles.of("trusted-bank-qualification"))||env.acceptsProfiles(org.springframework.core.env.Profiles.of("synthetic-quotation","local-synthetic")))throw new IllegalStateException("Bank qualification mode isolation required");
 }
 /** Supply foundation readiness with an inspection-only Flyway handle in staff-only mode. */
 @Bean
 @org.springframework.boot.autoconfigure.condition.ConditionalOnMissingBean(org.flywaydb.core.Flyway.class)
 org.flywaydb.core.Flyway trustedBankReadOnlyInspector(javax.sql.DataSource dataSource){
  return org.flywaydb.core.Flyway.configure().dataSource(dataSource).locations("classpath:db/migration").ignoreMigrationPatterns(new String[0]).createSchemas(false).cleanDisabled(true).load();
 }
 @Bean("trustedBankSchema") String trustedBankSchema(javax.sql.DataSource dataSource,Environment env){
  boolean deferred=env.getProperty("cinenest.deferred.enabled",Boolean.class,false);
  var inspector=org.flywaydb.core.Flyway.configure().dataSource(dataSource).locations("classpath:db/migration").ignoreMigrationPatterns(new String[0]).createSchemas(false).cleanDisabled(true).load();inspector.validate();var info=inspector.info();
  var current=info.current()==null?null:info.current().getVersion();
  boolean exactV49=org.flywaydb.core.api.MigrationVersion.fromVersion("49").equals(current)&&info.applied().length==48;
  boolean inactiveLegacyV48=!deferred&&org.flywaydb.core.api.MigrationVersion.fromVersion("48").equals(current)&&info.applied().length==47;
  if((!exactV49&&!inactiveLegacyV48)||info.pending().length!=0)throw new IllegalStateException("Exact pre-migrated trusted-bank schema required");
  return "VALIDATED_NO_SCHEMA_MUTATION";
 }
 @Bean TrustedBankRepository trustedBankRepository(JdbcClient jdbc,PlatformTransactionManager manager){return new JdbcTrustedBankRepository(jdbc,manager);}
 @Bean Protection trustedBankProtection(KeySource source){return new Protection(source);}
 @Bean TrustedBankEvidenceDispatcher trustedBankDispatcher(Environment env,TrustedBankEvidenceGateway gateway){validate(env,gateway);return new TrustedBankEvidenceDispatcher(gateway);}
 @Bean TrustedBankService trustedBankService(TrustedBankRepository db,com.cinenest.identity.ScopedAuthorization auth,com.cinenest.pricing.AcceptedCommercialBankTerms terms,com.cinenest.verification.CommercialBookingEligibility eligibility,com.cinenest.booking.BankFundingConfirmation bookings,TrustedBankEvidenceDispatcher dispatcher,Protection protection){return new TrustedBankService(db,auth,terms,eligibility,bookings,dispatcher,protection);}
 @Bean TrustedBankRefundService trustedBankRefundService(TrustedBankService service){return new TrustedBankRefundService(service);}
}
