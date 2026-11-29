"""One exact admitted local journey;no launch by default and no inherited session reuse."""
from pathlib import Path
import hashlib,importlib.util,json,os,runpy,sys,time,subprocess
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
AUTHORIZATION_SHA='902b2d6039e7823bec67724d788b9e80c72f5adbc7be6024c23f7c3149d05621'
HELPER=ROOT/'scripts/verify-customer-credential.py'
HELPER_SHA='2d370b366653f6f3d806a81017054c860e43e35af0e36fda1e95a4070dc1b798'
MIGRATION=ROOT/'backend/src/main/resources/db/migration/V48__customer_booking_cinema_integration.sql'
SQL_INPUTS=['backend/src/main/resources/db/migration/V48__customer_booking_cinema_integration.sql','backend/src/test/java/com/cinenest/BookingCinemaIntegrationTest.java','backend/src/test/java/com/cinenest/BookingCinemaJourneyIT.java','backend/src/main/java/com/cinenest/pricing/internal/JdbcCommercialPolicyDraftRepository.java','backend/src/main/java/com/cinenest/pricing/internal/JdbcPublicationRepository.java','backend/src/main/java/com/cinenest/pricing/internal/JdbcOperationalCommercialRepository.java']
BROWSER_GROUPS=['configured-real-backend-forms','registration-postgres-and-private-test-mail','verification-single-use-and-pending-login-denial','login-own-account-and-session-security','generic-recovery-request-and-private-test-mail','reset-invalidates-old-sessions-and-password','csrf-command-replay-conflict-and-no-secret-storage','customer-package-availability-owned-hold-quotation','customer-bank-request-and-private-claim','protected-credit-and-independent-review','independent-allocation-and-booking-persistence','bank-replay-cross-venue-and-no-physical-certification','same-booking-guest-roster-capacity-and-ownership','guest-evidence-and-staff-admission','session-start-checkout-and-cleaning-handoff','independent-cleaning-review-and-physical-boundary']
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def source_admission():
    m=runpy.run_path(str(ROOT/'knowledge/execution/validate_execution.py'))
    if m['CINEMA_errors']():raise RuntimeError('Exact READY cinema source/fingerprints required')
    u=json.loads((ROOT/'knowledge/execution/status.json').read_text())['bookingCinemaIntegration']
    if u['authority']['requestSha256']!=AUTHORIZATION_SHA or u['localSessionsAuthorized']!=1 or u['cloudSessions']!=0 or u['productionAuthorization']!='NONE':raise RuntimeError('Cinema runtime authority differs')
    return u

def source_pin():
    u=source_admission();names={p for p in u['orderedPaths'] if not p.startswith('knowledge/') and (ROOT/p).is_file()}|{'scripts/verify-customer-credential.py'}
    return hashlib.sha256(json.dumps({p:digest(ROOT/p) for p in sorted(names)},sort_keys=True).encode()).hexdigest()
APPROVED_SQL_RECEIPT=None

def sql_admission(reference):
    global APPROVED_SQL_RECEIPT
    p=Path(reference)
    if not p.is_absolute() or p.is_symlink() or not p.is_file() or p.stat().st_uid!=os.getuid() or p.stat().st_mode&0o077:raise RuntimeError('Private exact SQL receipt required')
    receipt=json.loads(p.read_text());admitted=source_admission().get('sqlAdmission',{});inputs={n:digest(ROOT/n) for n in SQL_INPUTS}
    if receipt.get('status')!='APPROVED' or not receipt.get('source') or receipt.get('scope')!='DISPOSABLE_LOCAL_QUALIFICATION_ONLY' or receipt.get('cloudExecution') is not False or receipt.get('inputs')!=inputs or admitted.get('status')!='APPROVED' or admitted.get('source')!=receipt.get('source') or admitted.get('inputs')!=inputs or admitted.get('sha256')!=digest(MIGRATION):raise RuntimeError('Exact V48 and fixture admission missing or drifted')
    APPROVED_SQL_RECEIPT=receipt;return receipt

COMPLETION_SHA='80781a9521c9191bacde01e747ad4520aa16b1723ff93a2fb98e7c4fa3480efa'
def consumption_path():return ROOT/'.cache/booking-cinema-sessions'/AUTHORIZATION_SHA/COMPLETION_SHA/'consumed.json'
def consume_session(path):
    u=source_admission()
    if u['localSessionsUsed']!=1 or u.get('denialAuditCompletion',{}).get('requestSha256')!=COMPLETION_SHA or u['denialAuditCompletion'].get('sessionsUsed')!=0 or APPROVED_SQL_RECEIPT is None:raise RuntimeError('Unused session and exact SQL required')
    marker=consumption_path()
    if marker.exists() or marker.is_symlink():raise RuntimeError('Cinema session already consumed')
    marker.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    if marker.parent.is_symlink():raise RuntimeError('Unsafe session marker')
    utility.private_json(marker,{'authoritySha256':COMPLETION_SHA,'originalAuthoritySha256':AUTHORIZATION_SHA,'sourceSha256':source_pin(),'maximumSeconds':1800,'epoch':time.time(),'evidence':str(path)})

if digest(HELPER)!=HELPER_SHA:raise RuntimeError('Qualified resource helper changed')
spec=importlib.util.spec_from_file_location('cinema_qualified_resource_controls',HELPER);utility=importlib.util.module_from_spec(spec);spec.loader.exec_module(utility)
original_stage=utility.stage

def stage(name,args,cwd,env,evidence,deadline):
    env=dict(env)
    if name=='postgres-http-chromium':
        if APPROVED_SQL_RECEIPT is None:raise RuntimeError('SQL admission required')
        utility.private_json(evidence/'cinema-sql-admission.json',APPROVED_SQL_RECEIPT)
        old=json.loads((ROOT/'knowledge/execution/status.json').read_text())['trustedManualBankVertical']['sqlAdmission']
        utility.private_json(evidence/'bank-sql-admission.json',dict(old,scope='DISPOSABLE_LOCAL_QUALIFICATION_ONLY',cloudExecution=False))
        env.update(CINENEST_CINEMA_RUN=str(evidence),CINENEST_TRUSTED_BANK_RUN=str(evidence),CINENEST_TRUSTED_BANK_SQL_SHA256=digest(ROOT/'backend/src/main/resources/db/migration/V47__trusted_manual_bank_workflow.sql'),CINENEST_CUSTOMER_SQL_SHA256=digest(ROOT/'backend/src/main/resources/db/migration/V46__customer_credential_lifecycle.sql'))
    if args[0]=='./mvnw' and 'test' in args:
        agent=Path.home()/'.m2/repository/org/mockito/mockito-core/5.23.0/mockito-core-5.23.0.jar'
        if not agent.is_file():raise RuntimeError('Pinned test agent unavailable')
        args=[*args[:-1],'-DargLine=-javaagent:'+str(agent),args[-1]]
    return original_stage(name,args,cwd,env,evidence,deadline)

def lint_context(path):
    target=utility.lint_context(path)
    for name in source_admission()['orderedPaths']:
        original=ROOT/name
        if not name.startswith('frontend/') or not original.is_file():continue
        if original.is_symlink() or not original.resolve().is_relative_to(ROOT.resolve()):raise RuntimeError('Unsafe admitted lint input')
        destination=target.parent/name;destination.parent.mkdir(parents=True,exist_ok=True)
        import shutil
        shutil.copyfile(original,destination)
        if digest(original)!=digest(destination):raise RuntimeError('Lint source drift')
    return target

def prepare(path):
    utility.bounded_group();utility.supervision_group(path,'prepare');source_admission();tools=utility.toolchain();pin=source_pin();deadline=time.monotonic()+utility.ACTIVE_SECONDS;env=utility.runtime_environment()
    stage('backend-compile',['./mvnw','-o','-B','test-compile'],ROOT/'backend',env,path,deadline)
    stage('backend-offline',['./mvnw','-o','-B','-Dtest=BookingCinemaArchitectureTest,CredentialEpochSessionsTest,GuestAdmissionServiceTest,SyntheticSessionServiceTest,TurnoverServiceTest,TrustedBankServiceTest,TrustedBankRefundServiceTest,CustomerCredentialServiceTest,FoundationArchitectureTest','test'],ROOT/'backend',env,path,deadline)
    stage('frontend-cinema-tests',['node','--import','./tests/tsx-loader.mjs','tests/booking-cinema-journey.test.mjs'],ROOT/'frontend',env,path,deadline)
    for task in ['build','typecheck','lint','test']:
        stage('frontend-'+task,['npm','run',task],lint_context(path) if task=='lint' else ROOT/'frontend',env,path,deadline)
    if pin!=source_pin():raise RuntimeError('Cinema source changed during preparation')
    utility.private_json(path/'prepared.json',{'sourceSha256':pin,'classification':'SYNTHETIC_TEST_ONLY','postgresOrChromiumStarted':False,'toolchain':tools})

utility.__file__=str(Path(__file__).resolve());utility.MAX_SECONDS=1800;utility.ACTIVE_SECONDS=1680
utility.MIGRATION=MIGRATION;utility.AUTHORIZATION_SHA=AUTHORIZATION_SHA
utility.PG_TESTS='BookingCinemaIntegrationTest,BookingCinemaJourneyIT';utility.BROWSER_GROUPS=BROWSER_GROUPS
utility.source_admission=source_admission;utility.source_pin=source_pin;utility.sql_admission=sql_admission;utility.consumption_path=consumption_path;utility.consume_session=consume_session;utility.stage=stage;utility.prepare=prepare

def main(argv=None):return utility.main(argv)
if __name__=='__main__':raise SystemExit(main())
