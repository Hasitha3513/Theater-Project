package com.cinenest.booking.internal;

import com.cinenest.foundation.DeferredWakeups;
import java.sql.*;
import java.time.*;
import java.util.*;
import javax.sql.DataSource;
import org.flywaydb.core.Flyway;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.condition.EnabledIfEnvironmentVariable;
import org.postgresql.ds.PGSimpleDataSource;
import org.springframework.beans.factory.ObjectProvider;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.jdbc.datasource.DataSourceTransactionManager;
import org.springframework.transaction.support.TransactionTemplate;
import static org.assertj.core.api.Assertions.*;
import static org.mockito.Mockito.*;

/** Exact-byte disposable fixture. NOT authorized by source admission; never starts a database itself. */
@EnabledIfEnvironmentVariable(named="CINENEST_SERVERLESS_SQL_SESSION",matches="APPROVED_DISPOSABLE_ONLY")
@TestInstance(TestInstance.Lifecycle.PER_CLASS)
class ServerlessDeferredWorkIT {
 static final String ROLE="serverless_fixture_runtime";
 PGSimpleDataSource owner;DataSource runtime;JdbcClient ownerJdbc,jdbc;TransactionTemplate tx;
 boolean roleCreated;
 InventoryService inventory;ExtensionReservationService extensions;DeferredWakeups gateway;BookingDeferredWork worker;
 @BeforeAll void prepare()throws Exception{
  String url=System.getenv("CINENEST_SERVERLESS_FIXTURE_URL");
  assertThat(url).matches("jdbc:postgresql://127\\.0\\.0\\.1:[0-9]{4,5}/cinenest_serverless_qualification\\?sslmode=verify-full&sslrootcert=/[^&]+$");
  owner=new PGSimpleDataSource();owner.setURL(url);owner.setUser("fixture_owner");owner.setPassword(System.getenv("CINENEST_SERVERLESS_FIXTURE_PASSWORD"));
  ownerJdbc=JdbcClient.create(owner);
  assertThat(ownerJdbc.sql("SELECT current_database()||':'||current_user").query(String.class).single()).isEqualTo("cinenest_serverless_qualification:fixture_owner");
  int version=ownerJdbc.sql("SHOW server_version_num").query(Integer.class).single();assertThat(version).isBetween(180000,189999);
  var flyway=Flyway.configure().dataSource(owner).locations("classpath:db/migration").cleanDisabled(true).load();flyway.migrate();
  assertThat(flyway.info().applied()).hasSize(48);assertThat(flyway.info().pending()).isEmpty();
  assertThat(ownerJdbc.sql("SELECT count(*) FROM pg_roles WHERE rolname='serverless_fixture_runtime'").query(Integer.class).single()).isZero();
  ownerJdbc.sql("CREATE ROLE serverless_fixture_runtime NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS").update();roleCreated=true;
  ownerJdbc.sql("GRANT USAGE ON SCHEMA cinenest_booking TO serverless_fixture_runtime").update();
  ownerJdbc.sql("GRANT SELECT,INSERT ON cinenest_booking.deferred_wakeup TO serverless_fixture_runtime").update();
  ownerJdbc.sql("GRANT UPDATE(state,fence,attempts,lease_until,next_delivery_at) ON cinenest_booking.deferred_wakeup TO serverless_fixture_runtime").update();
  runtime=new org.springframework.jdbc.datasource.AbstractDataSource(){
   public Connection getConnection()throws SQLException{Connection c=owner.getConnection();try(var s=c.createStatement()){s.execute("SET ROLE serverless_fixture_runtime");}catch(SQLException failure){c.close();throw failure;}return c;}
   public Connection getConnection(String u,String p)throws SQLException{throw new SQLException("Explicit fixture credentials forbidden");}
  };
  jdbc=JdbcClient.create(runtime);tx=new TransactionTemplate(new DataSourceTransactionManager(runtime));tx.setTimeout(8);
 }
 @BeforeEach @SuppressWarnings("unchecked") void adapters(){
  ownerJdbc.sql("TRUNCATE cinenest_booking.deferred_wakeup").update();
  inventory=mock(InventoryService.class);extensions=mock(ExtensionReservationService.class);gateway=mock(DeferredWakeups.class);
  ObjectProvider<InventoryService> i=mock(ObjectProvider.class);when(i.getObject()).thenReturn(inventory);
  ObjectProvider<ExtensionReservationService> e=mock(ObjectProvider.class);when(e.getObject()).thenReturn(extensions);
  worker=new BookingDeferredWork(jdbc,new DataSourceTransactionManager(runtime),gateway,i,e);
 }
 UUID reserve(){tx.executeWithoutResult(s->worker.schedule(UUID.randomUUID(),Instant.now().plusSeconds(40)));var capture=org.mockito.ArgumentCaptor.forClass(DeferredWakeups.Intent.class);verify(gateway).reserve(capture.capture());return capture.getValue().id();}
 void due(UUID id){ownerJdbc.sql("UPDATE cinenest_booking.deferred_wakeup SET due_at=statement_timestamp()-interval '1 second',next_delivery_at=statement_timestamp()-interval '1 second',deadline=statement_timestamp()+interval '10 minutes' WHERE intent_id=:id").param("id",id).update();}
 @Test void ownerTransactionIsMandatory(){assertThatThrownBy(()->worker.schedule(UUID.randomUUID(),Instant.now().plusSeconds(40))).hasMessage("Owning transaction required");verifyNoInteractions(gateway);}
 @Test void queueFailureRollsBackIntent(){doThrow(new IllegalStateException("SYNTHETIC_QUEUE_UNAVAILABLE")).when(gateway).reserve(any());long before=ownerJdbc.sql("SELECT count(*) FROM cinenest_booking.deferred_wakeup").query(Long.class).single();assertThatThrownBy(()->tx.executeWithoutResult(s->worker.schedule(UUID.randomUUID(),Instant.now().plusSeconds(40)))).isInstanceOf(IllegalStateException.class);assertThat(ownerJdbc.sql("SELECT count(*) FROM cinenest_booking.deferred_wakeup").query(Long.class).single()).isEqualTo(before);}
 @Test void acceptedQueueThenRollbackCannotExecuteBusinessWork(){assertThatThrownBy(()->tx.executeWithoutResult(s->{worker.schedule(UUID.randomUUID(),Instant.now().plusSeconds(40));throw new IllegalStateException("SYNTHETIC_BEFORE_COMMIT");})).isInstanceOf(IllegalStateException.class);var c=org.mockito.ArgumentCaptor.forClass(DeferredWakeups.Intent.class);verify(gateway).reserve(c.capture());assertThat(worker.execute(c.getValue().id())).isEqualTo(DeferredWakeups.Outcome.RETRY);verifyNoInteractions(inventory);}
 @Test void redeliveryDoesNotRepeatCompletedHandler(){UUID id=reserve();due(id);assertThat(worker.execute(id)).isEqualTo(DeferredWakeups.Outcome.COMPLETE);assertThat(worker.execute(id)).isEqualTo(DeferredWakeups.Outcome.COMPLETE);verify(inventory,times(1)).reconcile(any());}
 @Test void missingIntentNeverAcknowledged(){assertThat(worker.execute(UUID.randomUUID())).isEqualTo(DeferredWakeups.Outcome.RETRY);verifyNoInteractions(inventory);}
 @Test void expiredLeaseCanRecover(){UUID id=reserve();due(id);ownerJdbc.sql("UPDATE cinenest_booking.deferred_wakeup SET state='LEASED',fence=2,attempts=2,lease_until=clock_timestamp()-interval '1 second' WHERE intent_id=:id").param("id",id).update();assertThat(worker.execute(id)).isEqualTo(DeferredWakeups.Outcome.COMPLETE);assertThat(ownerJdbc.sql("SELECT fence FROM cinenest_booking.deferred_wakeup WHERE intent_id=:id").param("id",id).query(Long.class).single()).isEqualTo(3);}
 @Test void liveLeaseCannotBeStolen(){UUID id=reserve();due(id);ownerJdbc.sql("UPDATE cinenest_booking.deferred_wakeup SET state='LEASED',fence=1,attempts=1,lease_until=clock_timestamp()+interval '40 seconds' WHERE intent_id=:id").param("id",id).update();assertThat(worker.execute(id)).isEqualTo(DeferredWakeups.Outcome.RETRY);verifyNoInteractions(inventory);}
 @Test void exhaustedWorkIsDurablyQuarantined(){UUID id=reserve();due(id);ownerJdbc.sql("UPDATE cinenest_booking.deferred_wakeup SET attempts=4 WHERE intent_id=:id").param("id",id).update();doThrow(new IllegalStateException("SYNTHETIC_HANDLER_FAILURE")).when(inventory).reconcile(any());assertThat(worker.execute(id)).isEqualTo(DeferredWakeups.Outcome.QUARANTINED);assertThat(ownerJdbc.sql("SELECT state FROM cinenest_booking.deferred_wakeup WHERE intent_id=:id").param("id",id).query(String.class).single()).isEqualTo("QUARANTINED");assertThat(worker.execute(id)).isEqualTo(DeferredWakeups.Outcome.QUARANTINED);verify(inventory,times(1)).reconcile(any());}
 @Test void futureChunkDoesNotActivateEarly(){UUID id=reserve();ownerJdbc.sql("UPDATE cinenest_booking.deferred_wakeup SET due_at=clock_timestamp()+interval '40 days',deadline=clock_timestamp()+interval '40 days 10 minutes',next_delivery_at=clock_timestamp()-interval '1 second' WHERE intent_id=:id").param("id",id).update();clearInvocations(gateway);assertThat(worker.execute(id)).isEqualTo(DeferredWakeups.Outcome.COMPLETE);verify(gateway).reserve(any());verifyNoInteractions(inventory);clearInvocations(gateway);assertThat(worker.execute(id)).isEqualTo(DeferredWakeups.Outcome.COMPLETE);verifyNoInteractions(gateway,inventory);}
 @Test void runtimeCannotChangeAuthorityOrIntentIdentity(){
  assertThat(jdbc.sql("SELECT rolcanlogin OR rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls FROM pg_roles WHERE rolname=current_user").query(Boolean.class).single()).isFalse();
  assertThatThrownBy(()->jdbc.sql("CREATE ROLE forbidden_fixture_role").update()).isInstanceOf(org.springframework.dao.DataAccessException.class);
  assertThatThrownBy(()->jdbc.sql("SELECT * FROM cinenest_identity.customer_outbox").query().listOfRows()).isInstanceOf(org.springframework.dao.DataAccessException.class);
  assertThatThrownBy(()->jdbc.sql("UPDATE cinenest_booking.deferred_wakeup SET target_id=gen_random_uuid()").update()).isInstanceOf(org.springframework.dao.DataAccessException.class);
  assertThatThrownBy(()->jdbc.sql("DELETE FROM cinenest_booking.deferred_wakeup").update()).isInstanceOf(org.springframework.dao.DataAccessException.class);
 }

 @Test void concurrentDeliveryCannotStealLiveWork()throws Exception{
  UUID id=reserve();due(id);var entered=new java.util.concurrent.CountDownLatch(1);var release=new java.util.concurrent.CountDownLatch(1);
  doAnswer(call->{entered.countDown();if(!release.await(10,java.util.concurrent.TimeUnit.SECONDS))throw new IllegalStateException("SYNTHETIC_TEST_TIMEOUT");return null;}).when(inventory).reconcile(any());
  try(var pool=java.util.concurrent.Executors.newVirtualThreadPerTaskExecutor()){
   var first=pool.submit(()->worker.execute(id));
   try{assertThat(entered.await(10,java.util.concurrent.TimeUnit.SECONDS)).isTrue();assertThat(worker.execute(id)).isEqualTo(DeferredWakeups.Outcome.RETRY);}finally{release.countDown();}
   assertThat(first.get(10,java.util.concurrent.TimeUnit.SECONDS)).isEqualTo(DeferredWakeups.Outcome.COMPLETE);
  }
  verify(inventory,times(1)).reconcile(any());
 }
 @Test void staleCompletionCannotOverwriteNewFence(){
  UUID id=reserve();due(id);
  doAnswer(call->{ownerJdbc.sql("UPDATE cinenest_booking.deferred_wakeup SET fence=fence+1 WHERE intent_id=:id").param("id",id).update();return null;}).when(inventory).reconcile(any());
  assertThat(worker.execute(id)).isEqualTo(DeferredWakeups.Outcome.RETRY);
  assertThat(ownerJdbc.sql("SELECT state||':'||fence FROM cinenest_booking.deferred_wakeup WHERE intent_id=:id").param("id",id).query(String.class).single()).isEqualTo("LEASED:2");
 }
 @Test void deadlineExhaustionDoesNotExecuteBusinessWork(){
  UUID id=reserve();ownerJdbc.sql("UPDATE cinenest_booking.deferred_wakeup SET due_at=statement_timestamp()-interval '10 minutes',next_delivery_at=statement_timestamp()-interval '10 minutes',deadline=statement_timestamp()-interval '1 second' WHERE intent_id=:id").param("id",id).update();
  assertThat(worker.execute(id)).isEqualTo(DeferredWakeups.Outcome.QUARANTINED);verifyNoInteractions(inventory);
 }

 @Test void repairReservesOverdueFutureChunkWithoutActivatingPublicationEarly(){
  UUID id=reserve();ownerJdbc.sql("UPDATE cinenest_booking.deferred_wakeup SET due_at=clock_timestamp()+interval '40 days',deadline=clock_timestamp()+interval '40 days 10 minutes',next_delivery_at=clock_timestamp()-interval '1 second' WHERE intent_id=:id").param("id",id).update();
  clearInvocations(gateway);assertThat(worker.reconcile()).isEqualTo(DeferredWakeups.Outcome.COMPLETE);verify(gateway).reserve(argThat(intent->intent.id().equals(id)));verifyNoInteractions(inventory);
 }
 @AfterAll void cleanup(){if(ownerJdbc!=null&&roleCreated){ownerJdbc.sql("REVOKE UPDATE(state,fence,attempts,lease_until,next_delivery_at) ON cinenest_booking.deferred_wakeup FROM serverless_fixture_runtime").update();ownerJdbc.sql("REVOKE ALL ON cinenest_booking.deferred_wakeup FROM serverless_fixture_runtime").update();ownerJdbc.sql("REVOKE USAGE ON SCHEMA cinenest_booking FROM serverless_fixture_runtime").update();ownerJdbc.sql("DROP ROLE serverless_fixture_runtime").update();}}
}
