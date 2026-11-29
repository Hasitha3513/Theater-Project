package com.cinenest;
import org.junit.jupiter.api.Test;
import java.util.*;
import java.nio.file.*;
import org.springframework.test.util.ReflectionTestUtils;
import static org.assertj.core.api.Assertions.*;
class BookingCinemaArchitectureTest {
 @Test void customerRouteBoundaryConnectsOnlyOwnJourney()throws Exception{
  Class<?> c=Class.forName("com.cinenest.identity.internal.CredentialEpochSessions");UUID account=UUID.randomUUID();Object auth=ReflectionTestUtils.invokeMethod(c,"customerAuthentication",account,0L);String id=UUID.randomUUID().toString();
  for(String path:List.of("/api/catalog/venues","/api/catalog/rooms/"+id,"/api/venues/"+id+"/packages","/api/rooms/"+id+"/availability","/api/holds/"+id,"/api/bookings","/api/bookings/"+id,"/api/bookings/"+id+"/guest-roster"))assertThat((Boolean)ReflectionTestUtils.invokeMethod(c,"customerRoute","GET",path,auth)).as(path).isTrue();
  for(String path:List.of("/api/holds","/api/commercial-quotes","/api/holds/"+id+"/release","/api/bookings/"+id+"/guest-roster/companions"))assertThat((Boolean)ReflectionTestUtils.invokeMethod(c,"customerRoute","POST",path,auth)).as(path).isTrue();
  for(String path:List.of("/api/admin/venues/"+id+"/bookings","/api/admin/venues/"+id+"/bookings/"+id+"/guest-decisions","/api/accounts/"+id,"/api/bookings/"+id+"/guest-roster/../../admin","/api/bookings/invalid","/api/bookings/"+id+"/access/credentials"))for(String method:List.of("GET","POST","DELETE","PUT"))assertThat((Boolean)ReflectionTestUtils.invokeMethod(c,"customerRoute",method,path,auth)).as(method+path).isFalse();
 }
 @Test void staffPathsRemainExactMethodAndResourceScoped()throws Exception{Class<?> c=Class.forName("com.cinenest.identity.internal.CredentialEpochSessions");String id=UUID.randomUUID().toString(),base="/api/admin/venues/"+id+"/bookings/"+id;for(String path:List.of(base,base+"/guest-roster",base+"/guest-decisions",base+"/session"))assertThat((Boolean)ReflectionTestUtils.invokeMethod(c,"staffCinemaRoute","GET",path)).isTrue();for(String path:List.of(base+"/session/starts",base+"/guest-decisions"))assertThat((Boolean)ReflectionTestUtils.invokeMethod(c,"staffCinemaRoute","POST",path)).isTrue();for(String path:List.of(base+"/access",base+"/guest-decisions/extra","/api/admin/venues/"+id+"/accounts"))assertThat((Boolean)ReflectionTestUtils.invokeMethod(c,"staffCinemaRoute","POST",path)).isFalse();}
 @Test void newModuleIntegrationHasNoInternalOrReverseVerificationDependency()throws Exception{
  String owner=Files.readString(Path.of("src/main/java/com/cinenest/booking/internal/CustomerBookingService.java"));assertThat(owner).contains("GuestEvidence").doesNotContain("com.cinenest.verification.internal","cinenest_payments.","CREATE ROLE","physicalReadiness\",\"VERIFIED");
  String verification=Files.readString(Path.of("src/main/java/com/cinenest/verification/internal/GuestAdmissionEvidenceService.java"));assertThat(verification).doesNotContain("com.cinenest.booking","cinenest_booking.").contains("guestReviewGrant","Trust","validUntil");
  String sql=Files.readString(Path.of("src/main/resources/db/migration/V48__customer_booking_cinema_integration.sql"));assertThat(sql).contains("REFERENCES cinenest_booking.trusted_bank_booking","cinema_session_scope","cinema_booker_required").doesNotContain("ALTER ROLE","SUPERUSER","DISABLE TRIGGER","SECURITY DEFINER");
 }
 @Test void fullModuleGraphStillRespectsApprovedBoundaries(){org.springframework.modulith.core.ApplicationModules.of(CineNestApplication.class).verify();}
 @Test void missingGuestSourceCannotQualifyEligibility()throws Exception{
  var jdbc=org.mockito.Mockito.mock(org.springframework.jdbc.core.simple.JdbcClient.class);var auth=org.mockito.Mockito.mock(com.cinenest.identity.ScopedAuthorization.class);var provider=org.mockito.Mockito.mock(org.springframework.beans.factory.ObjectProvider.class);
  var type=Class.forName("com.cinenest.verification.internal.GuestAdmissionEvidenceService");var ctor=type.getDeclaredConstructors()[0];ctor.setAccessible(true);Object service=ctor.newInstance(jdbc,auth,provider,true);
  var scope=new com.cinenest.identity.ScopedAuthorization.GuestEvidence.Scope(UUID.randomUUID(),UUID.randomUUID(),UUID.randomUUID(),UUID.randomUUID(),1,0,Set.of(UUID.randomUUID()),true);
  assertThat((Map<?,?>)ReflectionTestUtils.invokeMethod(service,"current",scope)).isEmpty();org.mockito.Mockito.verifyNoInteractions(jdbc);
 }
 @Test void guestDecisionRejectsDecimalRevisionsBeforeEvidenceOrPersistence()throws Exception{
  var jdbc=org.mockito.Mockito.mock(org.springframework.jdbc.core.simple.JdbcClient.class);var auth=org.mockito.Mockito.mock(com.cinenest.identity.ScopedAuthorization.class);var provider=org.mockito.Mockito.mock(org.springframework.beans.factory.ObjectProvider.class);UUID actor=UUID.randomUUID(),venue=UUID.randomUUID(),guest=UUID.randomUUID();
  var grant=new com.cinenest.identity.ScopedAuthorization.MatchedGrant(actor,0,0,venue,UUID.randomUUID(),0,"guest.eligibility.review");org.mockito.Mockito.when(auth.matchedOperationalGrant(actor,venue,"guest.eligibility.review",true)).thenReturn(Optional.of(grant));
  var type=Class.forName("com.cinenest.verification.internal.GuestAdmissionEvidenceService");var ctor=type.getDeclaredConstructors()[0];ctor.setAccessible(true);Object service=ctor.newInstance(jdbc,auth,provider,true);
  var scope=new com.cinenest.identity.ScopedAuthorization.GuestEvidence.Scope(UUID.randomUUID(),UUID.randomUUID(),venue,UUID.randomUUID(),1,0,Set.of(guest),true);
  var body=Map.<String,Object>of("commandKey",UUID.randomUUID().toString(),"guestId",guest.toString(),"bookingRevision",1.5,"rosterRevision",0,"sourceReference","SYNTHETIC_TEST_ONLY","outcome","ELIGIBLE");
  assertThatThrownBy(()->ReflectionTestUtils.invokeMethod(service,"review",actor,scope,body)).isInstanceOf(IllegalArgumentException.class);org.mockito.Mockito.verifyNoInteractions(jdbc,provider);
 }

 @Test @SuppressWarnings({"rawtypes","unchecked"}) void customerReadControllerDoesNotActivateLegacyLedger()throws Exception{
  Class controller=Class.forName("com.cinenest.booking.internal.CustomerBookingController$CustomerReadsController");Class service=Class.forName("com.cinenest.booking.internal.CustomerBookingService");
  var runner=new org.springframework.boot.test.context.runner.ApplicationContextRunner().withBean("cinema",service,()->org.mockito.Mockito.mock(service)).withUserConfiguration(controller);
  runner.withPropertyValues("cinenest.booking.journey.enabled=true","cinenest.bank.ledger.enabled=false").run(context->assertThat(context.getBeansOfType(controller)).hasSize(1));
  runner.withPropertyValues("cinenest.booking.journey.enabled=true","cinenest.bank.ledger.enabled=true").run(context->assertThat(context.getBeansOfType(controller)).isEmpty());
  runner.withPropertyValues("cinenest.booking.journey.enabled=false","cinenest.bank.ledger.enabled=false").run(context->assertThat(context.getBeansOfType(controller)).isEmpty());
 }

 @Test void repositoryClientAccessUsesProxyTargetRatherThanUninitializedProxyFields()throws Exception{
  var jdbc=org.mockito.Mockito.mock(org.springframework.jdbc.core.simple.JdbcClient.class);Class<?> type=Class.forName("com.cinenest.booking.internal.JdbcCinemaJourneyRepository");var constructor=type.getDeclaredConstructors()[0];constructor.setAccessible(true);Object target=constructor.newInstance(jdbc);var factory=new org.springframework.aop.framework.ProxyFactory(target);factory.setProxyTargetClass(true);Object proxy=factory.getProxy();var field=type.getDeclaredField("jdbc");field.setAccessible(true);
  assertThat(field.get(proxy)).isNull();var method=type.getMethod("client");method.setAccessible(true);assertThat(method.invoke(proxy)).isSameAs(jdbc);
  assertThat(Files.readString(Path.of("src/main/java/com/cinenest/booking/internal/CustomerBookingService.java"))).doesNotContain("db.jdbc.");
 }

 @Test void qualificationCompanionLabelsRespectTheExistingNoPersonalInformationGuard()throws Exception{
  Class<?> rules=Class.forName("com.cinenest.booking.internal.GuestRules");
  for(int i=1;i<=5;i++)assertThat((String)ReflectionTestUtils.invokeMethod(rules,"label","SYNTHETIC-"+i)).isEqualTo("SYNTHETIC-"+i);
  for(String invalid:List.of("SYNTHETIC_TEST_ONLY guest 1","SIXTH","SYNTHETIC-0","SYNTHETIC-1000000"))assertThatThrownBy(()->ReflectionTestUtils.invokeMethod(rules,"label",invalid)).isInstanceOf(RuntimeException.class);
 }

 @Test @SuppressWarnings({"rawtypes","unchecked"}) void staffBookingReadRemainsExplicitlyConfigured()throws Exception{
  Class controller=Class.forName("com.cinenest.booking.internal.StaffBookingReadController");Class service=Class.forName("com.cinenest.booking.internal.StaffBookingReadService");
  var runner=new org.springframework.boot.test.context.runner.ApplicationContextRunner().withBean("staffRead",service,()->org.mockito.Mockito.mock(service)).withUserConfiguration(controller);
  runner.withPropertyValues("cinenest.booking.staff-read.enabled=true").run(context->assertThat(context.getBeansOfType(controller)).hasSize(1));
  runner.withPropertyValues("cinenest.booking.staff-read.enabled=false").run(context->assertThat(context.getBeansOfType(controller)).isEmpty());
 }
}
