"""Bounded trusted-bank qualification;reuses unchanged qualified resource supervision/cleanup.
No runtime starts by default. Exact source and separately admitted SQL are mandatory.
"""
from pathlib import Path
import hashlib,importlib.util,json,os,runpy,sys,time
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
AUTHORIZATION_SHA='63054dfb0810e8e7ca7e41ef47ff41ee49063478699c627c2b563dd57a905877'
HELPER_SHA='2d370b366653f6f3d806a81017054c860e43e35af0e36fda1e95a4070dc1b798'
HELPER=ROOT/'scripts/verify-customer-credential.py'
MIGRATION=ROOT/'backend/src/main/resources/db/migration/V47__trusted_manual_bank_workflow.sql'
SQL_INPUTS=['backend/src/main/resources/db/migration/V47__trusted_manual_bank_workflow.sql','backend/src/test/java/com/cinenest/TrustedBankPostgresTest.java','backend/src/test/java/com/cinenest/TrustedBankJourneyIT.java','backend/src/test/java/com/cinenest/identity/internal/CustomerCredentialPostgresTest.java']
BROWSER_GROUPS=['configured-real-backend-forms','registration-postgres-and-private-test-mail','verification-single-use-and-pending-login-denial','login-own-account-and-session-security','generic-recovery-request-and-private-test-mail','reset-invalidates-old-sessions-and-password','csrf-command-replay-conflict-and-no-secret-storage','customer-bank-request-and-private-claim','protected-credit-and-independent-review','independent-allocation-and-booking-persistence','bank-replay-cross-venue-and-no-physical-certification']
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def source_admission():
    m=runpy.run_path(str(ROOT/'knowledge/execution/validate_execution.py'));guard=m.get('TRUSTED_BANK_errors')
    if guard is None or guard(publication=False):raise RuntimeError('Exact READY bank source admission/fingerprints required')
    u=json.loads((ROOT/'knowledge/execution/status.json').read_text())['trustedManualBankVertical']
    if u.get('authority',{}).get('requestSha256')!=AUTHORIZATION_SHA or u.get('localSessionsAuthorized')!=1 or u.get('productionAuthorization')!='NONE' or u.get('cloudSessions')!=0:raise RuntimeError('Bank execution boundary mismatch')
    if u.get("compatibilityAdmission",{}).get("status")!="APPROVED":raise RuntimeError("Exact Identity/schema compatibility admission is still pending")
    return u

def source_pin():
    u=source_admission();paths={p for p in u['orderedPaths'] if not p.startswith('knowledge/') and (ROOT/p).is_file()}|{'scripts/verify-customer-credential.py'}
    return hashlib.sha256(json.dumps({p:digest(ROOT/p) for p in sorted(paths)},sort_keys=True).encode()).hexdigest()

APPROVED_SQL_RECEIPT=None
def sql_admission(reference):
    global APPROVED_SQL_RECEIPT
    p=Path(reference)
    if not p.is_absolute() or p.is_symlink() or not p.is_file() or p.stat().st_uid!=os.getuid() or p.stat().st_mode&0o077:raise RuntimeError('Private exact SQL admission required')
    u=source_admission();receipt=json.loads(p.read_text());admitted=u.get('sqlAdmission',{})
    hashes={name:digest(ROOT/name) for name in SQL_INPUTS}
    if receipt.get('status')!='APPROVED' or not receipt.get('source') or receipt.get('scope')!='DISPOSABLE_LOCAL_QUALIFICATION_ONLY' or receipt.get('cloudExecution') is not False or receipt.get('inputs')!=hashes or admitted.get('status')!='APPROVED' or admitted.get('source')!=receipt['source'] or admitted.get('inputs')!=hashes or admitted.get('sha256')!=digest(MIGRATION):raise RuntimeError('Exact V47/fixture SQL admission missing or source drifted')
    APPROVED_SQL_RECEIPT=receipt
    return receipt

def consumption_path():return ROOT/'.cache/trusted-bank-sessions'/AUTHORIZATION_SHA/'consumed.json'
def completion_marker(unit):
    approval=unit.get('completionSession',{});now=time.time()
    request=Path(approval.get('requestPath','/nonexistent'))
    at=approval.get('recordedAtEpoch',0);expires=approval.get('launchExpiresEpoch',0)
    if (approval.get('status')!='APPROVED' or not approval.get('source')
            or approval.get('id')!='TRUSTED_BANK_SESSION_REAUTH_COMPLETION_10'
            or approval.get('sessions')!=1 or approval.get('maximumSecondsIncludingCleanup')!=900
            or approval.get('cloudExecution') is not False
            or approval.get('runtimeSourceSha256')!=source_pin()
            or approval.get('sqlSha256')!=digest(MIGRATION)
            or not request.is_absolute() or request.is_symlink() or not request.is_file()
            or digest(request)!=approval.get('requestSha256')
            or not isinstance(at,(int,float)) or not isinstance(expires,(int,float))
            or not 0<=now-at<=86400 or not now<expires<=at+86400):
        raise RuntimeError('Fresh exact local completion admission missing, expired or drifted')
    packet=json.loads(request.read_text())
    if (packet.get('id')!=approval['id'] or packet.get('runtime',{}).get('newSessions')!=1
            or packet['runtime'].get('maximumSecondsIncludingCleanup')!=900
            or packet.get('sqlInputs')!={name:digest(ROOT/name) for name in SQL_INPUTS}):
        raise RuntimeError('Completion package scope or SQL inputs differ')
    original=consumption_path()
    if original.is_symlink() or not original.is_file():raise RuntimeError('Original consumed marker must remain intact')
    prior=json.loads(original.read_text())
    if prior.get('authoritySha256')!=AUTHORIZATION_SHA or prior.get('maximumSeconds')!=1800:
        raise RuntimeError('Original consumed marker authority differs')
    previous=original.parent/'completion-1cb9cd906114d1725e9e8ec3ff1db8bf05a4ace1e0a31f74ed47d5306bba40c0'/'consumed.json'
    if previous.is_symlink() or not previous.is_file():raise RuntimeError('Prior completion consumption evidence missing')
    consumed=json.loads(previous.read_text())
    if consumed.get('authoritySha256')!='1cb9cd906114d1725e9e8ec3ff1db8bf05a4ace1e0a31f74ed47d5306bba40c0' or consumed.get('maximumSeconds')!=1800:raise RuntimeError('Prior completion authority differs')
    previous=original.parent/'completion-ac2f04661442dae9480116bd3baa897087d04b1439abe7fc4968758b37e9bfbc'/'consumed.json'
    if previous.is_symlink() or not previous.is_file():raise RuntimeError('Datasource completion evidence missing')
    consumed=json.loads(previous.read_text())
    if consumed.get('authoritySha256')!='ac2f04661442dae9480116bd3baa897087d04b1439abe7fc4968758b37e9bfbc' or consumed.get('maximumSeconds')!=1800:raise RuntimeError('Datasource completion authority differs')
    previous=original.parent/'completion-9ed4a558a6923c48726fadbd016bfc9ae86e4af5f2d609a3e614abc0835a85bd'/'consumed.json'
    if previous.is_symlink() or not previous.is_file():raise RuntimeError('Staff completion evidence missing')
    consumed=json.loads(previous.read_text())
    if consumed.get('authoritySha256')!='9ed4a558a6923c48726fadbd016bfc9ae86e4af5f2d609a3e614abc0835a85bd' or consumed.get('maximumSeconds')!=900:raise RuntimeError('Staff completion authority differs')
    previous=original.parent/'completion-a7d7c687ef914ee3fa47f2762b751ce9e38e747f3561a8349e0f40f7370a20b6'/'consumed.json'
    if previous.is_symlink() or not previous.is_file():raise RuntimeError('Venue completion evidence missing')
    consumed=json.loads(previous.read_text())
    if consumed.get('authoritySha256')!='a7d7c687ef914ee3fa47f2762b751ce9e38e747f3561a8349e0f40f7370a20b6' or consumed.get('maximumSeconds')!=900:raise RuntimeError('Venue completion authority differs')
    previous=original.parent/'completion-a16381274f4b0c634f5ba76cc9dece26f844ea13195dc6c741de79f18e5a92a0'/'consumed.json'
    if previous.is_symlink() or not previous.is_file():raise RuntimeError('Callback completion evidence missing')
    consumed=json.loads(previous.read_text())
    if consumed.get('authoritySha256')!='a16381274f4b0c634f5ba76cc9dece26f844ea13195dc6c741de79f18e5a92a0' or consumed.get('maximumSeconds')!=900:raise RuntimeError('Callback completion authority differs')
    previous=original.parent/'completion-e6851e0f29e8f33cf74c0ca7ec85f99a0aa30471f44b68bad4653271cb5cd965'/'consumed.json'
    if previous.is_symlink() or not previous.is_file():raise RuntimeError('Allocation diagnostic evidence missing')
    consumed=json.loads(previous.read_text())
    if consumed.get('authoritySha256')!='e6851e0f29e8f33cf74c0ca7ec85f99a0aa30471f44b68bad4653271cb5cd965' or consumed.get('maximumSeconds')!=900:raise RuntimeError('Allocation diagnostic authority differs')
    previous=original.parent/'completion-d68c0f937760eec4748b00a9746d23df039a4264c4bde296f4a80f0b5b1277bb'/'consumed.json'
    if previous.is_symlink() or not previous.is_file():raise RuntimeError('Query attribution consumption evidence missing')
    consumed=json.loads(previous.read_text())
    if consumed.get('authoritySha256')!='d68c0f937760eec4748b00a9746d23df039a4264c4bde296f4a80f0b5b1277bb' or consumed.get('maximumSeconds')!=900:raise RuntimeError('Query attribution authority differs')
    previous=original.parent/'completion-525e48f09767fdb03b7dcc0d7ffcaaa7632a11d86aa99c4b39ea271045b6ed40'/'consumed.json'
    if previous.is_symlink() or not previous.is_file():raise RuntimeError('Extension guard consumption evidence missing')
    consumed=json.loads(previous.read_text())
    if consumed.get('authoritySha256')!='525e48f09767fdb03b7dcc0d7ffcaaa7632a11d86aa99c4b39ea271045b6ed40' or consumed.get('maximumSeconds')!=900:raise RuntimeError('Extension guard authority differs')
    previous=original.parent/'completion-a6d912fa16abf11d8b39472d296047cb1ee56316653224b340453da1ebfcefb1'/'consumed.json'
    if previous.is_symlink() or not previous.is_file():raise RuntimeError('Staff realm consumption evidence missing')
    consumed=json.loads(previous.read_text())
    if consumed.get('authoritySha256')!='a6d912fa16abf11d8b39472d296047cb1ee56316653224b340453da1ebfcefb1' or consumed.get('maximumSeconds')!=900:raise RuntimeError('Staff realm authority differs')
    return original.parent/('completion-'+approval['requestSha256'])/'consumed.json'
def consume_session(path):
    unit=source_admission();authority=AUTHORIZATION_SHA
    if unit.get('localSessionsConsumed')==0:marker=consumption_path()
    elif unit.get('localSessionsConsumed')==10:
        marker=completion_marker(unit);authority=unit['completionSession']['requestSha256']
    else:raise RuntimeError('Bank sessions already consumed')
    marker.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    if marker.parent.is_symlink() or marker.parent.resolve()!=marker.parent:raise RuntimeError('Unsafe bank session custody')
    try:utility.private_json(marker,{'authoritySha256':authority,'maximumSeconds':1800 if authority==AUTHORIZATION_SHA else 900,'evidence':str(path),'epoch':time.time()})
    except FileExistsError:raise RuntimeError('Approved bank session already consumed') from None

if digest(HELPER)!=HELPER_SHA:raise RuntimeError('Qualified resource/cleanup helper changed')
spec=importlib.util.spec_from_file_location('qualified_customer_resource_controls',HELPER);utility=importlib.util.module_from_spec(spec);spec.loader.exec_module(utility)
original_stage=utility.stage

def stage(name,args,cwd,env,evidence,deadline):
    env=dict(env)
    if name=='postgres-http-chromium':
        if APPROVED_SQL_RECEIPT is None:raise RuntimeError('Exact SQL receipt not verified')
        utility.private_json(evidence/'bank-sql-admission.json',APPROVED_SQL_RECEIPT)
        env.update(CINENEST_TRUSTED_BANK_RUN=str(evidence),CINENEST_TRUSTED_BANK_SQL_SHA256=digest(MIGRATION),CINENEST_CUSTOMER_SQL_SHA256=digest(ROOT/'backend/src/main/resources/db/migration/V46__customer_credential_lifecycle.sql'))
    if args[0]=='./mvnw' and 'test' in args:
        agent=Path.home()/'.m2/repository/org/mockito/mockito-core/5.23.0/mockito-core-5.23.0.jar'
        if not agent.is_file():raise RuntimeError('Pinned Mockito test agent unavailable')
        args=[*args[:-1],'-DargLine=-javaagent:'+str(agent),args[-1]]
    return original_stage(name,args,cwd,env,evidence,deadline)

def lint_context(path):
    target=utility.lint_context(path)
    unit=json.loads((ROOT/'knowledge/execution/status.json').read_text())['trustedManualBankVertical']
    for name in unit['orderedPaths']:
        if not name.startswith('frontend/') or not (ROOT/name).is_file():continue
        original=ROOT/name
        if original.is_symlink() or not original.resolve().is_relative_to(ROOT.resolve()):raise RuntimeError('Unsafe admitted lint input')
        destination=target.parent/name;destination.parent.mkdir(parents=True,exist_ok=True)
        import shutil
        shutil.copyfile(original,destination)
        if digest(original)!=digest(destination):raise RuntimeError('New bank lint source mismatch')
    return target

def prepare(path):
    utility.bounded_group();utility.supervision_group(path,'prepare');source_admission();tools=utility.toolchain();pin=source_pin();deadline=time.monotonic()+utility.ACTIVE_SECONDS;env=utility.runtime_environment()
    stage('backend-compile',['./mvnw','-o','-B','test-compile'],ROOT/'backend',env,path,deadline)
    stage('backend-offline',['./mvnw','-o','-B','-Dtest=TrustedBankServiceTest,TrustedBankConfigurationTest,TrustedBankRefundServiceTest,TrustedBankArchitectureTest,BankCreditProvenanceTest','test'],ROOT/'backend',env,path,deadline)
    stage('frontend-bank-tests',['node','--import','./tests/tsx-loader.mjs','tests/trusted-bank.test.mjs'],ROOT/'frontend',env,path,deadline)
    for task in ['build','typecheck','lint','test']:
        cwd=lint_context(path) if task=='lint' else ROOT/'frontend';stage('frontend-'+task,['npm','run',task],cwd,env,path,deadline)
    if pin!=source_pin():raise RuntimeError('Bank source changed during preparation')
    utility.private_json(path/'prepared.json',{'sourceSha256':pin,'classification':'SYNTHETIC_TEST_ONLY','postgresOrChromiumStarted':False,'toolchain':tools})

utility.MAX_SECONDS=900;utility.ACTIVE_SECONDS=810
utility.__file__=str(Path(__file__).resolve())
utility.MIGRATION=MIGRATION;utility.AUTHORIZATION_SHA=AUTHORIZATION_SHA
utility.PG_TESTS='CustomerCredentialPostgresTest,TrustedBankPostgresTest,TrustedBankHttpSecurityTest,TrustedBankJourneyIT';utility.BROWSER_GROUPS=BROWSER_GROUPS
utility.source_admission=source_admission;utility.source_pin=source_pin;utility.sql_admission=sql_admission;utility.consumption_path=consumption_path;utility.consume_session=consume_session;utility.stage=stage;utility.prepare=prepare

def main(argv=None):return utility.main(argv)
if __name__=='__main__':raise SystemExit(main())
