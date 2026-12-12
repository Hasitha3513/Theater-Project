package com.cinenest.identity.internal;

import java.time.*;
import java.util.*;
import org.junit.jupiter.api.*;
import static org.assertj.core.api.Assertions.*;
import static org.mockito.Mockito.*;
import static org.mockito.ArgumentMatchers.*;
import static com.cinenest.identity.internal.CustomerCredentialLifecycle.*;

class CustomerCredentialServiceTest {
    static final Instant NOW=Instant.parse("2026-11-27T00:00:00Z");
    static final String PASSWORD="Qualification customer password 2026!";
    static CustomerCredentialConfiguration.Settings settings(){return new CustomerCredentialConfiguration.Settings("TEST_POLICY_V1","TEST_PRIVACY_V1","TEST_DELIVERY_V1","ASCII_CASEFOLD_V1",900,100,60,2,3600,1,true);}
    static CustomerCredentialConfiguration.Keys keys(){byte[] a=new byte[32],b=new byte[32],c=new byte[32];new java.security.SecureRandom().nextBytes(a);new java.security.SecureRandom().nextBytes(b);new java.security.SecureRandom().nextBytes(c);return new CustomerCredentialConfiguration.Keys("TEST_ONLY_KEYS_V1",a,b,c);}
    static CustomerCredentialPorts.CommitReceipt receipt(Plan p){return new CustomerCredentialPorts.CommitReceipt(p.command(),p.account(),p.digest(),p.audit(),p.permit(),p.nextState(),p.capability(),p.nextAccountRevision(),p.nextEpoch(),true,true,true,p.consumeCapability(),p.invalidateSessions());}
    CustomerCredentialRepository repository;CustomerCredentialService service;CustomerCredentialConfiguration.Crypto crypto;
    @BeforeEach void setup(){
        repository=mock(CustomerCredentialRepository.class);crypto=new CustomerCredentialConfiguration.Crypto(keys());
        when(repository.transaction(any())).thenAnswer(x->((java.util.function.Supplier<?>)x.getArgument(0)).get());
        when(repository.deliveryCurrent(any(),any())).thenReturn(true);when(repository.now()).thenReturn(NOW);when(repository.receipt(any())).thenReturn(Optional.empty());when(repository.address(anyString(),anyBoolean())).thenReturn(Optional.empty());
        when(repository.admit(any(),anyString(),anyString(),anyBoolean(),any())).thenReturn(UUID.randomUUID());
        when(repository.permit(any(),any(),any(),any(),anyString())).thenAnswer(x->new Permit(x.getArgument(0),x.getArgument(1),x.getArgument(2),x.getArgument(3),x.getArgument(4),NOW.minusSeconds(1),NOW.plusSeconds(20),true,false,0));
        when(repository.commit(any(),any(),anyString(),any(),any())).thenAnswer(x->receipt(x.getArgument(0)));
        var gateway=mock(CustomerCredentialConfiguration.DeliveryGateway.class);
        service=new CustomerCredentialService(repository,crypto,settings(),new CustomerCredentialDeliveryDispatcher(repository,crypto,gateway,CustomerCredentialServiceTest.settings()));clearInvocations(repository);
    }
    @Test void registrationUsesCoreAndAtomicProtectedOutbox(){
        assertThat(service.register(UUID.randomUUID(),"Customer@Example.org",PASSWORD,"TEST_PRIVACY_V1","loopback").status()).isEqualTo(202);
        verify(repository).commit(argThat(p->p.nextState()==State.PENDING&&p.deliveryRequired()&&p.evidence()==AuditEvidence.ANONYMOUS_REQUEST),any(),anyString(),any(),argThat(i->{String clear=crypto.open(i.outbox(),i.sealedPayload(),i.keyVersion());return clear.startsWith("customer@example.org\n")&&clear.split("\n")[1].matches("[0-9a-f]{64}");}));
        verify(repository).release(any());
    }
    @Test void missingPrivacyDeniesBeforeAbuseOrHash(){assertThatThrownBy(()->service.register(UUID.randomUUID(),"a@example.org",PASSWORD,"wrong","loopback")).isInstanceOf(CustomerCredentialService.Refused.class);verifyNoInteractions(repository);}
    @Test void durableAbuseRefusalPrecedesCredentialTransaction(){when(repository.admit(any(),anyString(),anyString(),anyBoolean(),any())).thenReturn(null);assertThatThrownBy(()->service.login(UUID.randomUUID(),"a@example.org",PASSWORD,"loopback")).isInstanceOf(CustomerCredentialService.Refused.class);verify(repository,never()).transaction(any());}
    @Test void unknownLoginIsDeniedAndNeverCreatesSession(){when(repository.neutral(any(),anyString(),anyString(),anyInt())).thenAnswer(x->new CustomerCredentialRepository.Receipt(x.getArgument(0),x.getArgument(1),null,x.getArgument(2),x.getArgument(3),0));assertThat(service.login(UUID.randomUUID(),"unknown@example.org",PASSWORD,"loopback").status()).isEqualTo(401);verify(repository,never()).commit(any(),any(),anyString(),any(),any());}
    @Test void changedCommandConflictsBeforeAddressLookup(){when(repository.receipt(any())).thenReturn(Optional.of(new CustomerCredentialRepository.Receipt(UUID.randomUUID(),"0".repeat(64),null,"REGISTER",202,0)));assertThatThrownBy(()->service.register(UUID.randomUUID(),"a@example.org",PASSWORD,"TEST_PRIVACY_V1","loopback")).isInstanceOf(CustomerCredentialService.Refused.class);verify(repository,never()).address(anyString(),anyBoolean());}
    @Test void missingAtomicReceiptCannotReportSuccess(){doReturn(null).when(repository).commit(any(),any(),anyString(),any(),any());assertThatThrownBy(()->service.register(UUID.randomUUID(),"a@example.org",PASSWORD,"TEST_PRIVACY_V1","loopback")).isInstanceOf(CustomerCredentialService.Refused.class);verify(repository).release(any());}
    @Test void recoveryUnknownAddressHasGenericAcceptedOutcome(){assertThat(service.requestRecovery(UUID.randomUUID(),"unknown@example.org","loopback").status()).isEqualTo(202);verify(repository,never()).commit(any(),any(),anyString(),any(),any());}
    @Test void addressPolicyDoesNotApplyProviderAliases(){assertThat(CustomerCredentialService.email("A+tag@Example.ORG")).isEqualTo("a+tag@example.org");assertThat(CustomerCredentialService.email("a.tag@example.org")).isNotEqualTo(CustomerCredentialService.email("atag@example.org"));}
    @Test void malformedAddressesDenied(){for(String value:List.of(" a@example.org","a@example.org ","a..b@example.org","a@localhost","a@-example.org","a\n@example.org"))assertThatThrownBy(()->CustomerCredentialService.email(value)).isInstanceOf(CustomerCredentialService.Refused.class);}
    @Test void sealedPayloadCannotOpenUnderAnotherReferenceOrVersion(){UUID id=UUID.randomUUID();byte[] sealed=crypto.seal(id,"private-address\nprivate-token");assertThat(crypto.open(id,sealed,crypto.keys.version())).isEqualTo("private-address\nprivate-token");assertThatThrownBy(()->crypto.open(UUID.randomUUID(),sealed,crypto.keys.version())).isInstanceOf(IllegalStateException.class);assertThatThrownBy(()->crypto.open(id,sealed,"wrong-version")).isInstanceOf(IllegalStateException.class);}
    @Test void addressAndCommandFingerprintsAreKeyedAndDomainSeparated(){assertThat(crypto.mac("ADDRESS","a@example.org")).isNotEqualTo(crypto.mac("COMMAND","a@example.org"));assertThat(crypto.mac("ADDRESS","a@example.org")).hasSize(64);}
    @Test void keyAndPayloadRepresentationsAreRedacted(){assertThat(keys().toString()).isEqualTo("CustomerCredentialKeys[REDACTED]");assertThat(new CustomerCredentialConfiguration.DeliveryMessage(UUID.randomUUID(),"a@example.org","a".repeat(64),"VERIFY",NOW).toString()).doesNotContain("example.org","aaaa");}
    @Test void unknownDeliveryIsNeverAutomaticallyResent(){UUID id=UUID.randomUUID();when(repository.claim(eq(id),any())).thenReturn(Optional.of(new CustomerCredentialRepository.Outbox(id,UUID.randomUUID(),UUID.randomUUID(),UUID.randomUUID(),"VERIFY",crypto.seal(id,"a@example.org\n"+"a".repeat(64)),crypto.keys.version(),"TEST_POLICY_V1",NOW.plusSeconds(20),"SENDING")),Optional.empty());var gateway=mock(CustomerCredentialConfiguration.DeliveryGateway.class);when(gateway.send(any())).thenThrow(new IllegalStateException("secret provider response"));var dispatcher=new CustomerCredentialDeliveryDispatcher(repository,crypto,gateway,CustomerCredentialServiceTest.settings());dispatcher.dispatch(id);dispatcher.dispatch(id);verify(gateway,times(1)).send(any());verify(repository).deliveryResult(id,"UNKNOWN");}    @Test void malformedSurrogatesDenyBeforeAbuseOrHash(){for(String password:List.of("Qualification password \ud800 2026!","Qualification password \udc00 2026!"))assertThatThrownBy(()->service.register(UUID.randomUUID(),"a@example.org",password,"TEST_PRIVACY_V1","loopback")).isInstanceOf(CustomerCredentialService.Refused.class);verifyNoInteractions(repository);}
    @Test void explicitAddressPolicyIsRequired(){assertThatThrownBy(()->new CustomerCredentialConfiguration.Settings("TEST_POLICY_V1","TEST_PRIVACY_V1","TEST_DELIVERY_V1",null,900,100,60,2,3600,1,true)).isInstanceOf(IllegalStateException.class);}
    @Test void enabledCustomerConfigurationRequiresNoRuntimeMigrations(){var env=new org.springframework.mock.env.MockEnvironment();var gateway=mock(CustomerCredentialConfiguration.DeliveryGateway.class);assertThatThrownBy(()->new CustomerCredentialConfiguration().customerCredentialSettings(env,gateway)).isInstanceOf(IllegalStateException.class);}

    @Test void customerSchemaInspectionRejectsMissingFuturePendingAndIncompleteHistoryWithoutMigration(){
        var flyway=mock(org.flywaydb.core.Flyway.class);var info=mock(org.flywaydb.core.api.MigrationInfoService.class);
        when(flyway.info()).thenReturn(info);when(info.pending()).thenReturn(new org.flywaydb.core.api.MigrationInfo[0]);
        when(info.applied()).thenReturn(new org.flywaydb.core.api.MigrationInfo[47]);
        assertThatThrownBy(()->CustomerCredentialConfiguration.validateExistingSchema(flyway)).isInstanceOf(IllegalStateException.class);
        var current=mock(org.flywaydb.core.api.MigrationInfo.class);when(info.current()).thenReturn(current);
        when(current.getVersion()).thenReturn(org.flywaydb.core.api.MigrationVersion.fromVersion("49"));
        assertThatThrownBy(()->CustomerCredentialConfiguration.validateExistingSchema(flyway)).isInstanceOf(IllegalStateException.class);
        when(current.getVersion()).thenReturn(org.flywaydb.core.api.MigrationVersion.fromVersion("48"));
        when(info.pending()).thenReturn(new org.flywaydb.core.api.MigrationInfo[]{mock(org.flywaydb.core.api.MigrationInfo.class)});
        assertThatThrownBy(()->CustomerCredentialConfiguration.validateExistingSchema(flyway)).isInstanceOf(IllegalStateException.class);
        when(info.pending()).thenReturn(new org.flywaydb.core.api.MigrationInfo[0]);when(info.applied()).thenReturn(new org.flywaydb.core.api.MigrationInfo[45]);
        assertThatThrownBy(()->CustomerCredentialConfiguration.validateExistingSchema(flyway)).isInstanceOf(IllegalStateException.class);
        when(info.applied()).thenReturn(new org.flywaydb.core.api.MigrationInfo[47]);CustomerCredentialConfiguration.validateExistingSchema(flyway);
        verify(flyway,times(5)).validate();verify(flyway,never()).migrate();verify(flyway,never()).clean();verify(flyway,never()).repair();
    }
    @Test void schemaInspectorDoesNotIgnoreFutureMigrationsOrCreateSchemas(){
        var ds=mock(javax.sql.DataSource.class);var config=CustomerCredentialConfiguration.schemaInspector(ds).getConfiguration();
        assertThat(config.getIgnoreMigrationPatterns()).isEmpty();assertThat(config.isCreateSchemas()).isFalse();assertThat(config.isCleanDisabled()).isTrue();verifyNoInteractions(ds);
    }
    @Test void stalePolicyLoginAndRecoveryHaveTheSamePublicOutcomesAsUnknownAddresses(){
        var id=UUID.randomUUID();var ref=UUID.randomUUID();var head=new CustomerCredentialRepository.Head(id,ref,crypto.mac("ADDRESS","stale@example.org"),crypto.seal(ref,"stale@example.org"),crypto.keys.version(),State.VERIFIED,1,0,CustomerCredentialSecurity.encode(PASSWORD),"OLD_PRIVACY","OLD_POLICY","OLD_DELIVERY",NOW.plusSeconds(3600));
        when(repository.address(anyString(),anyBoolean())).thenReturn(Optional.of(head));
        assertThat(service.login(UUID.randomUUID(),"stale@example.org",PASSWORD,"loopback").status()).isEqualTo(401);
        assertThat(service.requestRecovery(UUID.randomUUID(),"stale@example.org","loopback").status()).isEqualTo(202);
        when(repository.address(anyString(),anyBoolean())).thenReturn(Optional.empty());
        assertThat(service.login(UUID.randomUUID(),"unknown@example.org",PASSWORD,"loopback").status()).isEqualTo(401);
        assertThat(service.requestRecovery(UUID.randomUUID(),"unknown@example.org","loopback").status()).isEqualTo(202);
        verify(repository,never()).commit(any(),any(),anyString(),any(),any());
    }

    @Test void inactiveAndUnknownLoginAllPerformTheSameDummyPasswordWork(){
        String dummy=(String)org.springframework.test.util.ReflectionTestUtils.getField(service,"dummy");
        for(State state:List.of(State.PENDING,State.SUSPENDED)){
            var id=UUID.randomUUID();var address=UUID.randomUUID();var head=new CustomerCredentialRepository.Head(id,address,"lookup",new byte[32],crypto.keys.version(),state,1,0,CustomerCredentialSecurity.encode(PASSWORD),"TEST_PRIVACY_V1","TEST_POLICY_V1","TEST_DELIVERY_V1",NOW.plusSeconds(3600));
            when(repository.address(anyString(),anyBoolean())).thenReturn(Optional.of(head));
            try(var hashes=mockStatic(CustomerCredentialSecurity.class,CALLS_REAL_METHODS)){
                assertThat(service.login(UUID.randomUUID(),"inactive@example.org",PASSWORD,"loopback").status()).isEqualTo(401);
                hashes.verify(()->CustomerCredentialSecurity.matches(PASSWORD,dummy),times(1));
            }
        }
        when(repository.address(anyString(),anyBoolean())).thenReturn(Optional.empty());
        try(var hashes=mockStatic(CustomerCredentialSecurity.class,CALLS_REAL_METHODS)){
            assertThat(service.login(UUID.randomUUID(),"unknown@example.org",PASSWORD,"loopback").status()).isEqualTo(401);
            hashes.verify(()->CustomerCredentialSecurity.matches(PASSWORD,dummy),times(1));
        }
        verify(repository,never()).commit(any(),any(),anyString(),any(),any());
    }

    static org.flywaydb.core.Flyway exactSchema(String version,int applied,int pending){
        var f=mock(org.flywaydb.core.Flyway.class);var info=mock(org.flywaydb.core.api.MigrationInfoService.class);when(f.info()).thenReturn(info);
        if(version!=null){var current=mock(org.flywaydb.core.api.MigrationInfo.class);when(current.getVersion()).thenReturn(org.flywaydb.core.api.MigrationVersion.fromVersion(version));when(info.current()).thenReturn(current);}
        when(info.applied()).thenReturn(new org.flywaydb.core.api.MigrationInfo[applied]);when(info.pending()).thenReturn(new org.flywaydb.core.api.MigrationInfo[pending]);return f;
    }
    @Test void inactiveV49SchemaIsValidWithoutActivatingDeliveryWorkers(){
        var f=exactSchema("49",48,0);CustomerCredentialConfiguration.validateExistingSchema(f,false);
        verify(f).validate();verify(f,never()).migrate();verify(f,never()).clean();verify(f,never()).repair();
    }
    @Test void ownerSchemaKeepsLegacyActiveAndInvalidHistoryBoundaries(){
        CustomerCredentialConfiguration.validateExistingSchema(exactSchema("48",47,0),false);
        CustomerCredentialConfiguration.validateExistingSchema(exactSchema("49",48,0),true);
        assertThatThrownBy(()->CustomerCredentialConfiguration.validateExistingSchema(exactSchema("48",47,0),true)).isInstanceOf(IllegalStateException.class);
        for(boolean deferred:List.of(false,true))for(var bad:List.of(exactSchema(null,0,0),exactSchema("49",47,0),exactSchema("49",48,1),exactSchema("50",49,0)))assertThatThrownBy(()->CustomerCredentialConfiguration.validateExistingSchema(bad,deferred)).isInstanceOf(IllegalStateException.class);
        var broken=exactSchema("49",48,0);doThrow(new IllegalStateException("CHECKSUM_SENTINEL")).when(broken).validate();
        assertThatThrownBy(()->CustomerCredentialConfiguration.validateExistingSchema(broken,false)).hasMessage("CHECKSUM_SENTINEL");verify(broken,never()).migrate();verify(broken,never()).clean();verify(broken,never()).repair();
    }


    @Test void jdbcCommitRejectsMixedAccountAndLeaseFacts(){RepositoryBindingChecks.main(new String[0]);}
    static final class RepositoryBindingChecks {
 static int cases;
 static void ok(String name,Runnable test){test.run();cases++;System.out.println("PASS "+name);}
 static void denied(Runnable test){try{test.run();}catch(CustomerCredentialService.Refused e){if(e.status==409)return;throw new AssertionError("wrong status");}throw new AssertionError("unexpected acceptance");}
 static CustomerCredentialRepository.Head head(Plan p,UUID account,UUID address,State state,long revision,long epoch,String policy,String privacy,String delivery){return new CustomerCredentialRepository.Head(account,address,"synthetic-lookup",new byte[0],"TEST_ONLY",state,revision,epoch,null,privacy,policy,delivery,Instant.parse("2026-12-12T12:30:00Z"));}
 public static void main(String[] args){
  Instant now=Instant.parse("2026-12-12T12:00:00Z");UUID a=UUID.randomUUID(),b=UUID.randomUUID(),ref=UUID.randomUUID(),cmd=UUID.randomUUID(),lease=UUID.randomUUID();
  var policy=new Policy(true,"POLICY","PRIVACY","DELIVERY",Duration.ofMinutes(15),2);
  var core=new Account(a,State.ABSENT,0,0,ref,"PRIVACY",null);var permit=new Permit(lease,cmd,a,Action.REGISTER,"POLICY",now.minusSeconds(1),now.plusSeconds(20),true,false,0);
  var p=new CustomerCredentialLifecycle(policy,()->now).prepare(new Command(cmd,a,Action.REGISTER,0,0,"Synthetic qualification password 2026!",null),new Snapshot(core,null,permit,"POLICY"));
  var h=head(p,a,ref,State.ABSENT,0,0,"POLICY","PRIVACY","DELIVERY");
  ok("valid matching lifecycle plan",()->JdbcCustomerCredentialRepository.requireCommitBinding(p,h,lease));
  ok("different target account rejected",()->denied(()->JdbcCustomerCredentialRepository.requireCommitBinding(p,head(p,b,ref,State.ABSENT,0,0,"POLICY","PRIVACY","DELIVERY"),lease)));
  ok("different lease rejected",()->denied(()->JdbcCustomerCredentialRepository.requireCommitBinding(p,h,UUID.randomUUID())));
  ok("different address reference rejected",()->denied(()->JdbcCustomerCredentialRepository.requireCommitBinding(p,head(p,a,UUID.randomUUID(),State.ABSENT,0,0,"POLICY","PRIVACY","DELIVERY"),lease)));
  ok("stale revision rejected",()->denied(()->JdbcCustomerCredentialRepository.requireCommitBinding(p,head(p,a,ref,State.ABSENT,1,0,"POLICY","PRIVACY","DELIVERY"),lease)));
  ok("stale epoch rejected",()->denied(()->JdbcCustomerCredentialRepository.requireCommitBinding(p,head(p,a,ref,State.ABSENT,0,1,"POLICY","PRIVACY","DELIVERY"),lease)));
  ok("different lifecycle state rejected",()->denied(()->JdbcCustomerCredentialRepository.requireCommitBinding(p,head(p,a,ref,State.PENDING,0,0,"POLICY","PRIVACY","DELIVERY"),lease)));
  ok("different policy rejected",()->denied(()->JdbcCustomerCredentialRepository.requireCommitBinding(p,head(p,a,ref,State.ABSENT,0,0,"OTHER","PRIVACY","DELIVERY"),lease)));
  ok("different privacy rejected",()->denied(()->JdbcCustomerCredentialRepository.requireCommitBinding(p,head(p,a,ref,State.ABSENT,0,0,"POLICY","OTHER","DELIVERY"),lease)));
  ok("different delivery rejected",()->denied(()->JdbcCustomerCredentialRepository.requireCommitBinding(p,head(p,a,ref,State.ABSENT,0,0,"POLICY","PRIVACY","OTHER"),lease)));
  ok("missing plan rejected",()->denied(()->JdbcCustomerCredentialRepository.requireCommitBinding(null,h,lease)));
  ok("missing snapshot rejected",()->denied(()->JdbcCustomerCredentialRepository.requireCommitBinding(p,null,lease)));
  ok("missing lease rejected",()->denied(()->JdbcCustomerCredentialRepository.requireCommitBinding(p,h,null)));
  System.out.println("RESULT "+cases+"/"+cases+" PASS; candidate consistency only; no database or HTTP qualification");
 }
}

}
