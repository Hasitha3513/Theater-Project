package com.cinenest.booking.internal;
import java.util.*;
import java.time.*;
import com.cinenest.identity.ScopedAuthorization;
import com.cinenest.rooms.InventoryConstraints;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.support.SimpleTransactionStatus;
import static org.mockito.Mockito.*;
import static org.mockito.ArgumentMatchers.*;
import org.junit.jupiter.api.Test;
import static org.assertj.core.api.Assertions.*;
class InventoryCalendarTest {
 @Test void serializedCeilingCountsActualUtf8BytesAndNeverTruncates(){assertThat(InventoryCalendar.encode(Map.of("x","a".repeat(512*1024-8)))).hasSize(512*1024);assertThatThrownBy(()->InventoryCalendar.encode(Map.of("x","a".repeat(512*1024-7)))).isInstanceOfSatisfying(InventoryFailure.class,e->assertThat(e.status).isEqualTo(503));assertThatThrownBy(()->InventoryCalendar.encode(Map.of("x","ආ".repeat(200000)))).isInstanceOf(InventoryFailure.class);}
 static final class Scenario {
  final UUID actor=UUID.randomUUID(),venue=UUID.randomUUID(),room=UUID.randomUUID();
  final ScopedAuthorization auth=mock(ScopedAuthorization.class);final InventoryConstraints rooms=mock(InventoryConstraints.class);final JdbcClient jdbc=mock(JdbcClient.class);final PlatformTransactionManager manager=mock(PlatformTransactionManager.class);
  final InventoryCalendar calendar;
  Scenario(){
   when(manager.getTransaction(any())).thenReturn(new SimpleTransactionStatus());var statement=mock(JdbcClient.StatementSpec.class,RETURNS_DEEP_STUBS);when(jdbc.sql(anyString())).thenReturn(statement);when(statement.param(anyString(),any())).thenReturn(statement);when(statement.query(OffsetDateTime.class).single()).thenReturn(OffsetDateTime.parse("2030-01-01T00:00:00Z"));when(statement.query().listOfRows()).thenReturn(List.of());
   when(rooms.venue(room)).thenReturn(Optional.of(venue));when(rooms.observe(room)).thenReturn(Optional.of(facts(venue)));calendar=new InventoryCalendar(jdbc,rooms,auth,manager);
  }
  InventoryConstraints.Facts facts(UUID v){return new InventoryConstraints.Facts(v,room,"UTC",true,4,0,false,"synthetic",java.util.stream.IntStream.rangeClosed(1,7).mapToObj(d->new InventoryConstraints.Window(d,0,1440)).toList(),List.of(new InventoryConstraints.Minimum(UUID.randomUUID(),60,Instant.parse("2029-01-01T00:00:00Z"))));}
  ScopedAuthorization.MatchedGrant grant(UUID a,UUID v,String permission){return new ScopedAuthorization.MatchedGrant(a,1,0,v,UUID.randomUUID(),1,permission);}
  void staff(){when(auth.operationalPrincipal(actor,false)).thenReturn(true);when(auth.matchedOperationalGrant(actor,venue,"inventory.read",false)).thenReturn(Optional.of(grant(actor,venue,"inventory.read")));}
  byte[] read(){return calendar.read(actor,room,LocalDate.parse("2030-01-03"),60,1);}
  void denied(){assertThatThrownBy(this::read).isInstanceOfSatisfying(InventoryFailure.class,e->assertThat(e.status).isEqualTo(403));}
 }
 @Test void validScopedStaffObservesWithoutDomainLocks(){var s=new Scenario();s.staff();assertThat(s.read()).isNotEmpty();verify(s.auth,times(3)).matchedOperationalGrant(s.actor,s.venue,"inventory.read",false);verify(s.rooms,never()).lock(any());verify(s.manager).getTransaction(argThat(t->t.isReadOnly()&&t.getIsolationLevel()==org.springframework.transaction.TransactionDefinition.ISOLATION_REPEATABLE_READ));}
 @Test void missingStaffGrantDeniedBeforeObservation(){var s=new Scenario();when(s.auth.operationalPrincipal(s.actor,false)).thenReturn(true);s.denied();verify(s.rooms,never()).observe(any());}
 @Test void wrongActorGrantDenied(){var s=new Scenario();s.staff();when(s.auth.matchedOperationalGrant(s.actor,s.venue,"inventory.read",false)).thenReturn(Optional.of(s.grant(UUID.randomUUID(),s.venue,"inventory.read")));s.denied();}
 @Test void wrongVenueGrantDenied(){var s=new Scenario();s.staff();when(s.auth.matchedOperationalGrant(s.actor,s.venue,"inventory.read",false)).thenReturn(Optional.of(s.grant(s.actor,UUID.randomUUID(),"inventory.read")));s.denied();}
 @Test void wrongPermissionGrantDenied(){var s=new Scenario();s.staff();when(s.auth.matchedOperationalGrant(s.actor,s.venue,"inventory.read",false)).thenReturn(Optional.of(s.grant(s.actor,s.venue,"inventory.block.create")));s.denied();}
 @Test void postSnapshotGrantRevocationDeniesReturnedData(){var s=new Scenario();s.staff();var grant=Optional.of(s.grant(s.actor,s.venue,"inventory.read"));when(s.auth.matchedOperationalGrant(s.actor,s.venue,"inventory.read",false)).thenReturn(grant,grant,Optional.empty());s.denied();verify(s.auth,times(3)).matchedOperationalGrant(s.actor,s.venue,"inventory.read",false);}
 @Test void roomVenueChangeInsideSnapshotDenied(){var s=new Scenario();s.staff();when(s.rooms.observe(s.room)).thenReturn(Optional.of(s.facts(UUID.randomUUID())));s.denied();}
 @Test void legacySyntheticEligibilityIsPreserved(){var s=new Scenario();when(s.auth.eligible(s.actor,false)).thenReturn(true);assertThat(s.read()).isNotEmpty();verify(s.auth,times(2)).eligible(s.actor,false);verify(s.auth,never()).matchedOperationalGrant(any(),any(),anyString(),anyBoolean());}

}
