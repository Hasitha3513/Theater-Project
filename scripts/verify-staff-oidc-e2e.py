"""Opt-in bounded local staff OIDC qualification; default performs no runtime action."""
from pathlib import Path
import hashlib,importlib.util,json,os,runpy,sys,time,shutil,subprocess,gc
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
REQUEST='3f7e57d16593cf5efbe6c92d62c5bfdbf6d7cdb867cfe2231311e82fe47e944e'
HELPER=ROOT/'scripts/verify-customer-credential.py'
HELPER_SHA='2d370b366653f6f3d806a81017054c860e43e35af0e36fda1e95a4070dc1b798'
SQL_INPUT='backend/src/test/java/com/cinenest/StaffOidcJourneyIT.java'
GROUPS=['configured-realm-and-unauthenticated-denial','native-login-pkce-session-fixation','session-csrf-and-ui-logout','oidc-negative-protocol-and-customer-denial','callback-replay-denial','venue-scope-and-revoked-grant','session-expiry-and-credential-revocation','customer-host-isolation-and-no-secret-storage']
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
if digest(HELPER)!=HELPER_SHA:raise RuntimeError('Qualified local resource helper changed')
spec=importlib.util.spec_from_file_location('staff_qualified_local_resources',HELPER);utility=importlib.util.module_from_spec(spec);spec.loader.exec_module(utility)
SQL_RECEIPT=None

def source_admission():
    v=runpy.run_path(str(ROOT/'knowledge/execution/validate_execution.py'));errors=v['STAFF_errors']();del v;gc.collect()
    if errors:raise RuntimeError('Staff exact READY source admission unavailable')
    u=json.loads((ROOT/'knowledge/execution/status.json').read_text())['staffOidcVertical']
    if u['authority']['requestSha256']!=REQUEST or len(u['orderedPaths'])!=28 or u['cloudSessions'] or u['cloudMutations'] or u['additionalSpending'] or u['productionAuthorization']!='NONE':raise RuntimeError('Staff authority differs')
    return u

def source_pin():
    u=source_admission();names=[n for n in u['orderedPaths']+u.get('hostedQualification',{}).get('additionalPaths',[]) if not n.startswith('knowledge/')]
    return hashlib.sha256(json.dumps({n:digest(ROOT/n) for n in names},sort_keys=True).encode()).hexdigest()

def sql_admission(reference):
    global SQL_RECEIPT
    p=Path(reference)
    if not p.is_absolute() or p.is_symlink() or not p.is_file() or p.stat().st_uid!=os.getuid() or p.stat().st_mode&0o077:raise RuntimeError('Private exact staff SQL receipt required')
    a=json.loads(p.read_text());u=source_admission();admitted=u['sqlAdmission'];inputs={SQL_INPUT:digest(ROOT/SQL_INPUT)}
    if a.get('status')!='APPROVED' or not a.get('source') or a.get('scope')!='DISPOSABLE_LOCAL_ONLY' or a.get('cloudExecution') is not False or a.get('inputs')!=inputs or a.get('migrations')!=u['preservation']['migrations'] or admitted.get('status')!='APPROVED' or admitted.get('inputs')!=inputs or admitted.get('requestSha256')!=a.get('requestSha256') or admitted.get('source')!=a.get('source'):raise RuntimeError('Staff exact disposable SQL not admitted')
    SQL_RECEIPT=a;return a

def session_authority(unit=None):
    u=source_admission() if unit is None else unit
    if u.get('hostedQualification',{}).get('status')=='APPROVED' and not hosted_mode():raise RuntimeError('Conditional staff session transferred; local runtime denied')
    if hosted_mode():return hosted_session_authority(u)
    if u['runtime']['sessionsConsumed']==0:
        if 'completionSession' in u or 'firstLocalAttempt' in u.get('qualification',{}):raise RuntimeError('Consumed staff history cannot be erased')
        return {'requestSha256':REQUEST,'maximumSeconds':1800}
    if u['runtime']['sessionsConsumed']!=1:raise RuntimeError('Staff original session count invalid')
    c=u.get('completionSession',{});prior=u.get('qualification',{}).get('lastLocalAttempt') or u.get('qualification',{}).get('firstLocalAttempt',{})
    if c.get('status')!='APPROVED' or not c.get('source') or c.get('parentSourceRequestSha256')!=REQUEST or c.get('sessionsAuthorized')!=1 or c.get('sessionsConsumed')!=0 or c.get('maximumSecondsIncludingCleanup')!=900:raise RuntimeError('Exact fresh staff completion authority required')
    if c.get('cloudSessions')!=0 or c.get('additionalSpending')!=0 or c.get('productionAuthorization')!='NONE' or prior.get('cleanup')!='PASS' or c.get('previousRuntimeReceiptSha256')!=prior.get('receiptSha256'):raise RuntimeError('Staff completion authority/cleanup drift')
    request=c.get('requestSha256','')
    if not __import__('re').fullmatch('[a-f0-9]{64}',request) or request==REQUEST:raise RuntimeError('Distinct exact completion request required')
    return {'requestSha256':request,'maximumSeconds':900}

def consumption_path(request=None):
    value=request or session_authority()['requestSha256']
    if not __import__('re').fullmatch('[a-f0-9]{64}',value):raise RuntimeError('Exact session reference required')
    return ROOT/'.cache/staff-oidc-sessions'/value/'consumed.json'
def consume_session(path):
    u=source_admission();session=session_authority(u);marker=consumption_path(session['requestSha256'])
    if SQL_RECEIPT is None or marker.exists():raise RuntimeError('Unused staff session and exact SQL required')
    marker.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    if marker.parent.is_symlink():raise RuntimeError('Unsafe session marker')
    if hosted_mode():
        state=hosted_state();state['staffConsumed']=True;hosted_save(state)
    utility.private_json(marker,{'approvalSha256':session['requestSha256'],'parentSourceRequestSha256':REQUEST,'maximumSeconds':session['maximumSeconds'],'evidence':str(path),'epoch':time.time(),'sourceSha256':source_pin()})

original_cleanup=utility.cleanup
original_runtime_environment=utility.runtime_environment
original_supervise=utility.supervise

def runtime_environment():
    e=original_runtime_environment();e.update({k:os.environ[k] for k in HOSTED_PUBLIC_ENV if os.environ.get(k)});e['CINENEST_STAFF_RUNTIME_PASSWORD']=__import__('secrets').token_hex(24);return e

def certificates(path,env):
    tls=path/'tls';tls.mkdir(mode=0o700)
    utility.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','1','-sha256','-subj','/CN=CineNest disposable staff CA','-addext','basicConstraints=critical,CA:TRUE','-addext','keyUsage=critical,keyCertSign,cRLSign','-keyout',str(tls/'ca.key'),'-out',str(tls/'ca.crt')])
    utility.run(['openssl','req','-newkey','rsa:2048','-nodes','-subj','/CN=localhost','-keyout',str(tls/'server.key'),'-out',str(tls/'server.csr')])
    (tls/'extensions').write_text('basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\nsubjectAltName=DNS:localhost,IP:127.0.0.1\nsubjectKeyIdentifier=hash\nauthorityKeyIdentifier=keyid,issuer\n')
    utility.run(['openssl','x509','-req','-days','1','-sha256','-in',str(tls/'server.csr'),'-CA',str(tls/'ca.crt'),'-CAkey',str(tls/'ca.key'),'-CAcreateserial','-extfile',str(tls/'extensions'),'-out',str(tls/'server.crt')])
    utility.run(['openssl','verify','-x509_strict','-purpose','sslserver','-verify_hostname','localhost','-CAfile',str(tls/'ca.crt'),str(tls/'server.crt')])
    utility.run(['openssl','pkcs12','-export','-name','cinenest-staff','-inkey',str(tls/'server.key'),'-in',str(tls/'server.crt'),'-certfile',str(tls/'ca.crt'),'-out',str(tls/'server.p12'),'-passout','env:CINENEST_CUSTOMER_TLS_PASSWORD'],env=env)
    for p in tls.iterdir():p.chmod(0o600)
    env.update(CINENEST_CUSTOMER_TLS_P12=str(tls/'server.p12'),CINENEST_CUSTOMER_CA=str(tls/'ca.crt'),CINENEST_CUSTOMER_TLS_CERT=str(tls/'server.crt'),CINENEST_CUSTOMER_TLS_KEY=str(tls/'server.key'))
    return tls

def tls_readiness(evidence,deadline):
    import socket,ssl,struct
    config=json.loads((evidence/'database-ownership.json').read_text());port=int(config['port'])
    if not 1<=port<=65535:raise RuntimeError('Owned database port invalid')
    trust=ssl.create_default_context(cafile=str(evidence/'tls/ca.crt'))
    trust.minimum_version=ssl.TLSVersion.TLSv1_2
    stop=min(deadline,time.monotonic()+30);last='UNAVAILABLE'
    while time.monotonic()<stop:
        try:
            with socket.create_connection(('127.0.0.1',port),timeout=2) as plain:
                plain.sendall(struct.pack('!II',8,80877103))
                if plain.recv(1)!=b'S':raise OSError('TLS not ready')
                with trust.wrap_socket(plain,server_hostname='localhost') as encrypted:
                    if encrypted.version() not in ('TLSv1.2','TLSv1.3'):raise OSError('TLS protocol denied')
                    utility.private_json(evidence/'tls-readiness.json',{'status':'PASS','certificateAndHostnameVerified':True,'protocol':encrypted.version(),'sqlExecuted':False,'plaintextFallback':False});return
        except (OSError,ssl.SSLError) as failure:
            last={'category':'CERTIFICATE_VERIFICATION','verifyCode':failure.verify_code,'verifyReason':failure.verify_message} if isinstance(failure,ssl.SSLCertVerificationError) else {'category':'TLS_PROCESS_TIMING'}
            time.sleep(.25)
    utility.private_json(evidence/'tls-readiness.json',{'status':'FAIL','category':last,'plaintextFallback':False,'sqlExecuted':False})
    raise RuntimeError('PostgreSQL verified TLS readiness timeout; no plaintext fallback')

def staff_result_diagnostics(path):
    import re,xml.etree.ElementTree as ET
    summary={'browser':'UNKNOWN','groups':[],'junit':'UNKNOWN','rawTextIncluded':False}
    ref=path/'browser-results.json'
    if ref.is_file() and not ref.is_symlink() and ref.stat().st_size<=65536:
        try:
            a=json.loads(ref.read_text());summary['browser']=a.get('status') if a.get('status') in ['PASS','FAIL'] else'UNKNOWN'
            groups=a.get('groups',[])
            if isinstance(groups,list) and len(groups)<=len(GROUPS):
                for index,g in enumerate(groups):
                    if not isinstance(g,dict) or g.get('id')!=GROUPS[index] or g.get('status')!='PASS':break
                    summary['groups'].append({'id':g['id'],'status':'PASS'})
            summary['failedGroup']=a.get('failedGroup') if a.get('failedGroup') in GROUPS+['cleanup'] else'UNKNOWN'
            operations=['STAFF_FRONTEND_START','PRIVATE_TRUST_PREPARATION','SANDBOXED_BROWSER_LAUNCH','FIRST_BROWSER_CONTEXT','FIRST_HTTPS_NAVIGATION','UNAUTHENTICATED_SESSION_REQUEST']
            summary['operation']=a.get('operation') if a.get('operation') in operations else'UNKNOWN'
            codes=['ERR_CERT_AUTHORITY_INVALID','ERR_CERT_COMMON_NAME_INVALID','ERR_CONNECTION_REFUSED','ERR_NAME_NOT_RESOLVED','ERR_SSL_PROTOCOL_ERROR','SANDBOX_UNAVAILABLE','NAMESPACE_UNAVAILABLE','BROWSER_LAUNCH_FAILED','UNCLASSIFIED']
            summary['failureCode']=a.get('failureCode') if a.get('failureCode') in codes else'UNKNOWN'
            for key in ['actualStatus','expectedStatus']:
                value=a.get(key);summary[key]=value if type(value)is int and 0<=value<=599 else None
            summary['protocolStatuses']={k:v for k,v in a.get('protocolStatuses',{}).items() if re.fullmatch(r'(staff-start|staff-callback|session|logout|venue-read):[1-5][0-9]{2}',k) and type(v)is int and 0<=v<=1000}
        except (ValueError,TypeError,AttributeError):summary['browser']='UNKNOWN'
    report=ROOT/'backend/target/surefire-reports/TEST-com.cinenest.StaffOidcJourneyIT.xml'
    if report.is_file() and not report.is_symlink() and report.stat().st_size<=8*1024**2:
        try:
            root=ET.parse(report).getroot();summary['junit']={k:int(root.get(k,'0')) for k in ['tests','failures','errors','skipped']}
            frames=[];assertions=[]
            for failure in list(root.iter('failure'))+list(root.iter('error')):
                message=failure.get('message','');hit=re.search(r'expected:\s*(true|false|-?[0-9]{1,9}).*?(?:but was|was):\s*(true|false|-?[0-9]{1,9})',message,re.S)
                if hit:
                    def value(raw):return raw=='true' if raw in ('true','false') else int(raw)
                    assertions.append({'expected':value(hit[1]),'actual':value(hit[2])})
                frames.extend({'method':hit[0],'line':int(hit[1])} for hit in re.findall(r'com\.cinenest\.StaffOidcJourneyIT\.([A-Za-z0-9_]+)\(StaffOidcJourneyIT\.java:([0-9]{1,5})\)',failure.text or '') if hit[0]=='staffBrowserUsesNativeProtocolAndRestrictedDatabase')
            summary['fixtureFrames']=frames[:4];summary['junitAssertions']=assertions[:4]
        except (ValueError,ET.ParseError):summary['junit']='UNKNOWN'
    unit_result=path/'native-browser-unit-result.json'
    if unit_result.is_file() and not unit_result.is_symlink() and unit_result.stat().st_size<=4096:
        try:
            a=json.loads(unit_result.read_text());code=a.get('exitCode');summary['browserUnit']={'status':a.get('status') if a.get('status') in ['EXITED','TIMED_OUT'] else'UNKNOWN','exitCode':code if type(code)is int and -128<=code<=255 else None}
        except (ValueError,TypeError):summary['browserUnit']={'status':'UNKNOWN'}
    browser_log=path/'staff-browser.log'
    if browser_log.is_file() and not browser_log.is_symlink() and browser_log.stat().st_size<=2*1024**2:
        text=browser_log.read_text(errors='replace')[-65536:]
        codes=['ERR_MODULE_NOT_FOUND','MODULE_NOT_FOUND','ENOENT','EACCES','ENOEXEC','EPERM','ECONNREFUSED','ERR_CERT_AUTHORITY_INVALID','ERR_CERT_COMMON_NAME_INVALID','AssertionError','TypeError','SyntaxError']
        summary['browserProcessCodes']=[code for code in codes if re.search(r'\b'+code+r'\b',text)]
        summary['browserFrames']=[{'line':int(line),'column':int(col)} for line,col in re.findall(r'/tests/staff-oidc-e2e\.mjs:([0-9]{1,5}):([0-9]{1,5})',text)][:4]
    return summary

def stage_failure_diagnostics(log,code):
    # Fixed categories only: no raw build lines, URLs, environment values or paths.
    text=log.read_text(errors='replace')[-262144:]
    patterns={'MAVEN_DISTRIBUTION_FETCH':'Failed to fetch','MAVEN_DISTRIBUTION_CHECKSUM':'SHA-256 validation failed','JAVA_HOME_INVALID':'JAVA_HOME is not defined correctly','JAVA_NOT_FOUND':'java/javac command does not exist','DEPENDENCY_RESOLUTION':'DependencyResolutionException','PLUGIN_RESOLUTION':'PluginResolutionException','MAVEN_EXECUTION':'MojoExecutionException','TEST_FAILURE':'MojoFailureException','COMPILATION':'COMPILATION ERROR','COMPILER_MISSING':'No compiler is provided','PERMISSION_DENIED':'Permission denied','SYSTEMD_UNIT_FAILURE':'Failed to start transient service unit','SYSTEMD_ACCESS_DENIED':'Access denied','OUT_OF_MEMORY':'OutOfMemoryError','CONNECTION_TIMEOUT':'Connection timed out','NAME_RESOLUTION':'Could not resolve host','ARTIFACT_TRANSFER':'Could not transfer artifact','NO_TESTS':'No tests were executed','MAVEN_WRAPPER_CHECKSUM':'distributionSha256Sum','MAVEN_POM':'Non-resolvable parent POM','UNSUPPORTED_JAVA':'invalid target release','NETWORK_UNREACHABLE':'Network is unreachable'}
    events=[]
    for number,line in enumerate(text.splitlines(),1):
        codes=[key for key,value in patterns.items() if value in line]
        if codes:events.append({'line':number,'codes':codes})
    return {'exitCode':code,'signal':-code if code<0 else None,'events':events[-24:],'classification':'ATTRIBUTED_FIXED_CODES' if events else'UNKNOWN','rawTextIncluded':False}

def stage(name,args,cwd,env,evidence,deadline):
    if name=='postgres-http-chromium':
        tls_readiness(evidence,deadline)
        if hosted_mode():hosted_runtime_browser(evidence,env)
    remaining=int(deadline-time.monotonic())
    if remaining<=0:raise RuntimeError('Staff active deadline exhausted; cleanup required')
    env=dict(env);env.update(XDG_RUNTIME_DIR='/run/user/'+str(os.getuid()),DBUS_SESSION_BUS_ADDRESS='unix:path=/run/user/'+str(os.getuid())+'/bus');env.update(MAVEN_OPTS='-Xmx384m -XX:ActiveProcessorCount=2',CINENEST_STAFF_OIDC_RUN=str(evidence))
    if args[0] in ('node','npm'):
        executable=shutil.which(args[0],path=env.get('PATH'))
        if not executable:raise RuntimeError('Pinned stage executable missing')
        args=[executable,*args[1:]]
    if args[0]=='./mvnw':args=[str(ROOT/'backend/mvnw'),'-Dmaven.repo.local='+str(Path.home()/'.m2/repository'),'-DargLine=-Xmx1024m -XX:ActiveProcessorCount=2',*args[1:]]
    unit=evidence.name+'-worker-'+name
    if not __import__('re').fullmatch(r'cinenest-customer-credential-[A-Za-z0-9_-]+-worker-[a-z-]+',unit):raise RuntimeError('Unsafe worker unit name')
    (evidence/'active-worker.json').write_text(json.dumps({'unit':unit}))
    leader=(['sudo','-n','systemd-run','--uid='+str(os.getuid()),'--gid='+str(os.getgid()),'--property=SupplementaryGroups=docker'] if hosted_mode() else ['systemd-run','--user'])
    command=leader+['--wait','--pipe','--collect','--unit='+unit,'--working-directory='+str(cwd),'--property=CPUQuota=150%','--property=MemoryMax=5G','--property=MemorySwapMax=0','--property=TasksMax=768','--property=RuntimeMaxSec='+str(remaining),'--property=TimeoutStopSec=5','--property=KillMode=control-group']
    if hosted_mode() and name=='postgres-http-chromium':command=[x.replace('CPUQuota=150%','CPUQuota=50%').replace('MemoryMax=5G','MemoryMax=3G').replace('TasksMax=768','TasksMax=512') for x in command]
    if hosted_mode():command.insert(2,'--preserve-env='+','.join(k for k in env if __import__('re').fullmatch(r'[A-Z][A-Z0-9_]*',k)))
    command += unit_environment(env)
    command += [sys.executable,str(Path(__file__).resolve()),'--unit-env-exec',*args]
    log=evidence/(name+'.log')
    try:
        with os.fdopen(os.open(log,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'w') as out:
            result=subprocess.run(command,env=env,input=json.dumps(env).encode(),cwd=cwd,stdout=out,stderr=subprocess.STDOUT,timeout=remaining+10)
        if result.returncode:
            diagnostics=stage_failure_diagnostics(log,result.returncode)
            if name=='postgres-http-chromium':diagnostics['staffResult']=staff_result_diagnostics(evidence)
            utility.private_json(evidence/(name+'-failure.json'),diagnostics);print(json.dumps({'failedStage':name,'diagnostics':diagnostics}),flush=True)
            raise RuntimeError(name+' failed; private evidence retained')
    finally:
        subprocess.run((['sudo','-n','systemctl'] if hosted_mode() else ['systemctl','--user'])+['stop',unit],capture_output=True,timeout=15)
        result=subprocess.run((['sudo','-n','systemctl'] if hosted_mode() else ['systemctl','--user'])+['show',unit,'--property=ActiveState','--value'],capture_output=True,text=True,timeout=10)
        if result.returncode==0 and result.stdout.strip() not in ('inactive','failed',''):raise RuntimeError('Staff worker termination unverified')
        (evidence/'active-worker.json').unlink(missing_ok=True)

def cleanup(path):
    p=utility.owned_path(path)
    if hosted_mode():hosted_browser_cleanup(p)
    ref=p/'active-worker.json'
    if ref.exists():
        unit=json.loads(ref.read_text())['unit']
        if not unit.startswith(p.name+'-worker-') or not __import__('re').fullmatch(r'[a-zA-Z0-9_-]+',unit):raise RuntimeError('Worker cleanup scope invalid')
        subprocess.run((['sudo','-n','systemctl'] if hosted_mode() else ['systemctl','--user'])+['stop',unit],capture_output=True,timeout=15);ref.unlink()
    for name in ['browser-nss','chromium-private-trust','staff-browser-config.json']:
        owned=p/name
        if owned.is_symlink():raise RuntimeError('Refusing unsafe staff cleanup path')
        if owned.is_dir():shutil.rmtree(owned)
        elif owned.is_file():owned.unlink()
    original_cleanup(p)

def lint_context(path):
    target=path/'lint-context';target.mkdir(mode=0o700);u=source_admission();names=sorted(set(utility.run(['git','ls-files','frontend']).splitlines())|{n for n in u['orderedPaths'] if n.startswith('frontend/')})
    for n in names:
        p=ROOT/n
        if not p.is_file() or p.is_symlink() or not p.resolve().is_relative_to(ROOT.resolve()):raise RuntimeError('Unsafe lint input')
        out=target/n;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,out)
        if digest(p)!=digest(out):raise RuntimeError('Lint context drift')
    shutil.copyfile(ROOT/'.gitignore',target/'.gitignore');(target/'frontend/node_modules').symlink_to(ROOT/'frontend/node_modules',target_is_directory=True);utility.run(['git','init','--quiet',str(target)]);return target/'frontend'

def prepare(path):
    utility.bounded_group();utility.supervision_group(path,'prepare');source_admission();tools=(hosted_toolchain() if hosted_mode() else utility.toolchain());pin=source_pin();deadline=time.monotonic()+1560;env=runtime_environment()
    stage('backend-offline',['./mvnw',*([] if hosted_mode() else ['-o']),'-B','-Dtest=StaffOidcContractTest,ProductionRuntimeConfigurationTest,FoundationArchitectureTest,CredentialEpochSessionsTest,LocalIdentityBoundaryTest','test'],ROOT/'backend',env,path,deadline)
    stage('frontend-staff-tests',['node','--import','./tests/tsx-loader.mjs','tests/staff-oidc.test.mjs'],ROOT/'frontend',env,path,deadline)
    for task in ['build','typecheck','lint','test']:stage('frontend-'+task,['npm','run',task],lint_context(path) if task=='lint' else ROOT/'frontend',env,path,deadline)
    if source_pin()!=pin:raise RuntimeError('Staff preparation source drift')
    utility.private_json(path/'prepared.json',{'sourceSha256':pin,'classification':'SYNTHETIC_TEST_ONLY','postgresOrChromiumStarted':False,'toolchain':tools})

def supervise(mode,path,reference):
    leader=(['sudo','-n','systemd-run','--uid='+str(os.getuid()),'--gid='+str(os.getgid()),'--property=SupplementaryGroups=docker'] if hosted_mode() else ['systemd-run','--user'])
    command=leader+['--wait','--pipe','--collect','--unit='+path.name+'-'+mode,'--working-directory='+str(ROOT),'--property=CPUQuota=50%','--property=MemoryMax=1G','--property=MemorySwapMax=0','--property=TasksMax=256','--property=RuntimeMaxSec='+str(utility.ACTIVE_SECONDS),'--property=TimeoutStopSec=240','--property=KillMode=control-group']
    if mode=='execute':command.append('--property=ExecStopPost='+sys.executable+' "'+str(Path(__file__).resolve())+'" --cleanup "'+str(path)+'"')
    if hosted_mode():command.insert(2,'--preserve-env='+','.join(k for k in ['JAVA_HOME','PATH','HOME','PLAYWRIGHT_MODULE_PATH','DOCKER_HOST']+HOSTED_PUBLIC_ENV if os.environ.get(k)))
    command+=unit_environment({k:os.environ[k] for k in ['JAVA_HOME','PATH','HOME','PLAYWRIGHT_MODULE_PATH','DOCKER_HOST']+HOSTED_PUBLIC_ENV if os.environ.get(k)})
    command += [sys.executable,str(Path(__file__).resolve()),'--inside',mode,'--evidence',str(path)]
    if reference:command+=['--sql-admission',reference]
    result=subprocess.run(command,timeout=utility.MAX_SECONDS)
    if result.returncode:raise RuntimeError('Bounded staff '+mode+' failed; no PASS inferred')

# Owner-approved opt-in placement on the existing public-repository hosted runner.
HOSTED_REQUEST='37ee4f951c787e709396c16cf2eb12ee1d836cfe791c4606cfdf6271d812872f'
HOSTED_IMAGE='mcr.microsoft.com/playwright:v1.62.1-noble@sha256:c091b21d9fae78c76e85cd4356431e9b018402f172a214fc7d7a5e9a7e29d8ac'
HOSTED_POLICY='deployment/testing/playwright-seccomp-1.62.1.json'
HOSTED_POLICY_SHA='cc3e61cabda6bbc1e53e54d27ba4d55a9d3be829b6dd1a596f4a7b31b1cc7849'
HOSTED_STATE=ROOT/'.cache/staff-hosted-state.json'
HOSTED_PUBLIC_ENV=['GITHUB_ACTIONS','GITHUB_REPOSITORY','GITHUB_EVENT_NAME','GITHUB_SHA','GITHUB_REF','GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_ACTOR','GITHUB_TRIGGERING_ACTOR','RUNNER_ENVIRONMENT','GITHUB_STEP_SUMMARY','CINENEST_STAFF_HOSTED','CINENEST_STAFF_EXPECTED_SHA','CINENEST_STAFF_CONFLICTING_MODE','CINENEST_STAFF_NATIVE']
HOSTED_PACKAGES={
 'playwright':('https://registry.npmjs.org/playwright/-/playwright-1.62.1.tgz','sha512-0M+L3LAD8/nm554LOla9Ayx0j0tmFZ0FBcoQ7F1VuVHpM/XpiC8RcDzBQB8W5+hA8L22THxELzeF+2WcUzvcLg=='),
 'playwright-core':('https://registry.npmjs.org/playwright-core/-/playwright-core-1.62.1.tgz','sha512-wPYSwEBJY9GHraISXqyqtx0na0LpO3XEX7jNDhntbex7tzUS7kLnZsOlFruFJB4Hi/rhDMjXGqHewDZ68nYZVw==')}

def unit_environment(env):
    public=set(HOSTED_PUBLIC_ENV+['PATH','HOME','JAVA_HOME','PLAYWRIGHT_MODULE_PATH','DOCKER_HOST'])
    # sudo secure_path must not replace the pinned Node PATH. Secret values stay out of argv.
    return ['--setenv='+k+'='+v for k,v in env.items() if k in public and __import__('re').fullmatch('[A-Z][A-Z0-9_]*',k)]

def hosted_mode():return os.environ.get('CINENEST_STAFF_HOSTED')=='true'

def hosted_context(env=None,head=None,unit=None):
    e=os.environ if env is None else env
    import re
    expected=e.get('CINENEST_STAFF_EXPECTED_SHA','')
    if (e.get('GITHUB_ACTIONS')!='true' or e.get('RUNNER_ENVIRONMENT')!='github-hosted'
        or e.get('GITHUB_REPOSITORY')!='Hasitha3513/Theater-Project' or e.get('GITHUB_EVENT_NAME')!='workflow_dispatch'
        or e.get('GITHUB_RUN_ATTEMPT')!='1' or e.get('GITHUB_ACTOR')!='Hasitha3513'
        or e.get('GITHUB_TRIGGERING_ACTOR','Hasitha3513')!='Hasitha3513' or e.get('CINENEST_STAFF_CONFLICTING_MODE','false')!='false'
        or e.get('GITHUB_REF')!='refs/heads/codex/complete-staff-oidc' or not re.fullmatch('[a-f0-9]{40}',expected)
        or expected!=e.get('GITHUB_SHA') or not re.fullmatch('[0-9]+',e.get('GITHUB_RUN_ID',''))):raise RuntimeError('Exact opt-in hosted identity/source required')
    if head is None:head=utility.run(['git','rev-parse','HEAD'])
    if head!=expected:raise RuntimeError('Hosted checkout SHA differs')
    u=source_admission() if unit is None else unit;h=u.get('hostedQualification',{})
    if (h.get('status')!='APPROVED' or not h.get('source') or h.get('requestSha256')!=HOSTED_REQUEST
        or h.get('smokeSessionsAuthorized')!=1 or h.get('conditionalStaffSessionTransferred')!=1
        or h.get('additionalStaffSessions')!=0 or h.get('cloudSessions')!=0 or h.get('additionalSpending')!=0
        or h.get('productionAuthorization')!='NONE' or h.get('sameSqlHostedPlacementApproved') is not True):raise RuntimeError('Hosted exact placement authority missing')
    if e.get('CINENEST_STAFF_NATIVE')=='true':
        native_staff_admission(u)
        return h
    if h.get('conditionalStaffSessionsConsumed',0)!=0:raise RuntimeError('Transferred Staff session already consumed')
    if h.get('smokeSessionsConsumed',0)==1:
        c=h.get('smokeCompletion',{})
        if (c.get('status')!='APPROVED' or not c.get('source') or c.get('parentRequestSha256')!=HOSTED_REQUEST
            or c.get('sessionsAuthorized')!=1 or c.get('sessionsConsumed')!=0 or c.get('maximumSecondsIncludingCleanup')!=600
            or c.get('additionalStaffSessions')!=0 or c.get('cloudSessions')!=0 or c.get('additionalSpending')!=0
            or not re.fullmatch('[a-f0-9]{64}',c.get('requestSha256',''))):raise RuntimeError('Fresh exact hosted smoke completion required; original consumed')
    elif h.get('smokeSessionsConsumed',0)!=0 or h.get('runHistory'):raise RuntimeError('Hosted consumed history cannot be rearmed')
    return h

def hosted_save(value):
    HOSTED_STATE.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    if HOSTED_STATE.is_symlink():raise RuntimeError('Unsafe hosted state')
    temp=HOSTED_STATE.with_suffix('.new');temp.write_text(json.dumps(value,indent=2)+'\n');temp.chmod(0o600);os.replace(temp,HOSTED_STATE)

def hosted_state():
    p=HOSTED_STATE
    if p.is_symlink() or not p.is_file() or p.stat().st_uid!=os.getuid() or p.stat().st_mode&0o077:raise RuntimeError('Private hosted state required')
    s=json.loads(p.read_text());hosted_context()
    if s.get('runId')!=os.environ['GITHUB_RUN_ID'] or s.get('sha')!=os.environ['GITHUB_SHA'] or s.get('requestSha256')!=HOSTED_REQUEST:raise RuntimeError('Hosted run state drift')
    return s

def hosted_staff_allowed(unit):
    if native_staff_mode():native_staff_admission(unit);return True
    return unit.get('hostedQualification',{}).get('smokeCompletion',{}).get('staffExecutionAllowed',True) is True

def hosted_session_authority(unit):
    if not hosted_staff_allowed(unit):raise RuntimeError('Browser-only completion cannot consume reserved Staff session')
    hosted_context(unit=unit);s=hosted_state()
    if s.get('smoke')!='PASS' or s.get('staffConsumed') is not False:raise RuntimeError('Passing smoke and unused transferred Staff session required')
    completion=native_staff_completion(unit) if native_staff_mode() and unit.get('hostedQualification',{}).get('nativeStaffCompletion') else None
    return {'requestSha256':completion['requestSha256'] if completion else HOSTED_REQUEST,'maximumSeconds':900}

def hosted_resource_gate(minimum_disk=4.5):
    data={line.split(':')[0]:int(line.split()[1]) for line in Path('/proc/meminfo').read_text().splitlines() if len(line.split())>=2}
    disk=shutil.disk_usage(ROOT).free;swap=data.get('SwapTotal',0)-data.get('SwapFree',0)
    if os.getuid()==0 or (os.cpu_count() or 0)<3 or disk<int(minimum_disk*1024**3) or data.get('MemAvailable',0)<8*1024**2 or swap>64*1024:raise RuntimeError('Hosted CPU/disk/memory/swap admission failed; no unrelated cleanup permitted')
    release=Path('/etc/os-release').read_text()
    if 'ID=ubuntu' not in release or 'VERSION_ID="24.04"' not in release:raise RuntimeError('Approved Ubuntu24.04 runner required')
    if utility.run(['docker','info','--format','{{.CgroupVersion}}'])!='2':raise RuntimeError('Hosted Docker cgroupv2 required')
    return {'uid':os.getuid(),'cpus':os.cpu_count(),'diskFreeBytes':disk,'memAvailableKiB':data['MemAvailable'],'swapUsedKiB':swap,'cgroupVersion':2}

def hosted_image_present(reference):return subprocess.run(['docker','image','inspect',reference],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env=utility.local_docker_environment(),timeout=15).returncode==0

def hosted_pull(reference,deadline):
    if not hosted_image_present(reference):utility.run(['docker','pull','--quiet',reference],timeout=max(1,min(180,int(deadline-time.monotonic()))))
    info=json.loads(utility.run(['docker','image','inspect',reference]))[0]
    expected_digest=reference.rsplit('@',1)[1]
    if not any(x.endswith('@'+expected_digest) for x in info.get('RepoDigests',[])):raise RuntimeError('Hosted pinned image digest absent')
    if reference==HOSTED_IMAGE and info['Id']!='sha256:fee853fafa59550d162cef52bca02d907694b44ebf6ef9fb075bcc0c65d8dedb':raise RuntimeError('Hosted reference image config differs')
    return info['Id']

def hosted_packages(root=None):
    import urllib.request,base64,io,tarfile
    root=ROOT/'.cache/staff-hosted-tools/node_modules' if root is None else root;root.mkdir(parents=True,exist_ok=True)
    for name,(url,sri) in HOSTED_PACKAGES.items():
        with urllib.request.urlopen(url,timeout=30) as response:
            b=response.read(16*1024**2+1)
        if len(b)>16*1024**2 or 'sha512-'+base64.b64encode(hashlib.sha512(b).digest()).decode()!=sri:raise RuntimeError('Pinned Playwright package integrity differs')
        target=root/name;target.mkdir(exist_ok=True)
        with tarfile.open(fileobj=io.BytesIO(b),mode='r:gz') as archive:
            for entry in archive:
                parts=Path(entry.name).parts
                if not parts or parts[0]!='package' or '..' in parts or entry.issym() or entry.islnk():raise RuntimeError('Unsafe pinned package archive')
                path=target.joinpath(*parts[1:])
                if entry.isdir():path.mkdir(parents=True,exist_ok=True)
                elif entry.isfile():
                    path.parent.mkdir(parents=True,exist_ok=True)
                    with archive.extractfile(entry) as src,path.open('wb') as out:shutil.copyfileobj(src,out)
        if json.loads((target/'package.json').read_text())['version']!='1.62.1':raise RuntimeError('Pinned package version differs')
    return root/'playwright'

def hosted_nss(path,ca):
    home=path/'browser-home'
    if home.exists() or home.is_symlink():raise RuntimeError('Fresh private browser trust home required')
    db=home/'.pki/nssdb';db.mkdir(parents=True,mode=0o700)
    utility.run(['certutil','-N','--empty-password','-d','sql:'+str(db)])
    utility.run(['certutil','-A','-d','sql:'+str(db),'-n','CineNest owned test CA','-t','C,,','-i',str(ca)])
    for p in db.rglob('*'):
        if p.is_file():p.chmod(0o600)
    return home

def hosted_browser_command(path,script,args,network,env,home):
    if os.getuid()==0:raise RuntimeError('Non-root browser owner required')
    if network not in ('none','host') or digest(ROOT/HOSTED_POLICY)!=HOSTED_POLICY_SHA:raise RuntimeError('Hosted browser placement/policy drift')
    owner=json.loads((path/'ownership.json').read_text())['owner'] if (path/'ownership.json').is_file() else os.environ['GITHUB_RUN_ID']
    name=path.name+'-browser';ref=path/'browser-container.json'
    if ref.exists():raise RuntimeError('Browser launch already consumed')
    utility.private_json(ref,{'name':name,'owner':owner})
    module=Path(os.environ['PLAYWRIGHT_MODULE_PATH']).parent
    command=['docker','run','--rm','--init','--pull=never','--name',name,'--label','cinenest.staff-browser-owner='+owner,'--network='+network,'--read-only','--user='+str(os.getuid())+':'+str(os.getgid()),'--cap-drop=ALL','--security-opt=no-new-privileges:true','--security-opt=apparmor=docker-default','--security-opt=seccomp='+str(ROOT/HOSTED_POLICY),'--cpus=1','--memory=2g','--memory-swap=2g','--pids-limit=256','--tmpfs','/tmp:rw,nosuid,nodev,size=512m','--tmpfs','/dev/shm:rw,nosuid,nodev,size=128m','--mount','type=bind,src='+str(home)+',dst=/home/pwuser','--mount','type=bind,src='+str(home)+',dst=/home/ubuntu','--mount','type=bind,src='+str(path)+',dst='+str(path),'--mount','type=bind,src='+str(ROOT/'frontend')+',dst=/work/frontend,readonly','--mount','type=bind,src='+str(module)+',dst='+str(module)+',readonly','--mount','type=bind,src='+shutil.which('node')+',dst=/opt/cinenest/node,readonly','--workdir=/work/frontend','--entrypoint=/opt/cinenest/node']
    allowed=['CINENEST_CUSTOMER_CONTROL_KEY','CINENEST_CUSTOMER_CA','CINENEST_CUSTOMER_TLS_CERT','CINENEST_CUSTOMER_TLS_KEY','CINENEST_STAFF_BROWSER_CONFIG','CINENEST_STAFF_OIDC_RUN','PLAYWRIGHT_MODULE_PATH','NODE_EXTRA_CA_CERTS','CINENEST_STAFF_BROWSER_PLACEMENT']
    for key in allowed:
        if env.get(key):command+=['--env',key]
    return command+[HOSTED_IMAGE,script,*args]

def hosted_browser_security(info,network,uid=None,gid=None):
    uid=os.getuid() if uid is None else uid;gid=os.getgid() if gid is None else gid;h=info['HostConfig'];options=h.get('SecurityOpt',[])
    policies=[x.split('=',1)[1] for x in options if x.startswith('seccomp=')]
    valid_policy=False
    for policy in policies:
        try:valid_policy=json.loads(policy)==json.loads((ROOT/HOSTED_POLICY).read_text())
        except ValueError:pass
    if (uid==0 or info['Config'].get('User')!=str(uid)+':'+str(gid) or info['Config'].get('Image')!=HOSTED_IMAGE
        or h.get('Privileged') is not False or h.get('ReadonlyRootfs') is not True or h.get('NanoCpus')!=10**9
        or h.get('Memory')!=2*1024**3 or h.get('MemorySwap')!=2*1024**3 or h.get('PidsLimit')!=256
        or h.get('CapDrop')!=['ALL'] or h.get('CapAdd') or h.get('NetworkMode')!=network or h.get('IpcMode') not in ('private','')
        or not any(x in options for x in ['no-new-privileges:true','no-new-privileges'])
        or info.get('AppArmorProfile')!='docker-default' or not valid_policy):raise RuntimeError('Actual browser container security/resource drift')
    return {'uid':uid,'cpus':1,'memoryBytes':h['Memory'],'pids':256,'rootReadonly':True,'allCapabilitiesDropped':True,'noNewPrivileges':True,'apparmor':'docker-default','exactSeccompPolicy':True,'network':network}

def hosted_run_browser(command,env,path,timeout,log=None):
    sink=log.open('w') if log is not None else None
    try:
        child=subprocess.Popen(command,env=env,stdout=sink,stderr=subprocess.STDOUT if sink else None)
        stop=time.monotonic()+min(10,timeout);observed=False;name=json.loads((path/'browser-container.json').read_text())['name']
        while time.monotonic()<stop and child.poll() is None:
            check=subprocess.run(['docker','container','inspect',name],capture_output=True,text=True,timeout=3,env=utility.local_docker_environment())
            if check.returncode==0:
                info=json.loads(check.stdout)[0];security=hosted_browser_security(info,'none' if '--network=none' in command else 'host');utility.private_json(path/'browser-security.json',security);observed=True;break
            time.sleep(.1)
        if not observed:raise RuntimeError('Actual browser container security not observed')
        return child.wait(timeout=max(1,timeout))
    finally:
        if 'child' in locals() and child.poll() is None:child.terminate();child.wait(timeout=5)
        if sink:sink.close()

def hosted_browser_cleanup(path):
    if native_staff_mode():native_staff_browser_cleanup(path)
    ref=path/'browser-container.json'
    if ref.is_file():
        a=json.loads(ref.read_text());r=subprocess.run(['docker','container','inspect',a['name']],capture_output=True,text=True,env=utility.local_docker_environment(),timeout=15)
        if r.returncode==0:
            j=json.loads(r.stdout)[0]
            if j['Name']!='/'+a['name'] or j['Config']['Labels'].get('cinenest.staff-browser-owner')!=a['owner']:raise RuntimeError('Unrelated browser cleanup refused')
            utility.run(['docker','rm','-f',j['Id']],timeout=20)
        elif 'No such' not in r.stderr:raise RuntimeError('Browser absence unverified')
        ref.unlink()
    home=path/'browser-home'
    if home.is_symlink():raise RuntimeError('Unsafe private browser trust path')
    if home.exists():shutil.rmtree(home)

HOSTED_SMOKE_JS=r'''
import assert from 'node:assert/strict';import{readFile,readdir,writeFile,open}from'node:fs/promises';import{execFileSync,spawnSync}from'node:child_process';import{existsSync,createReadStream}from'node:fs';import{createHash}from'node:crypto';import{release}from'node:os';import https from'node:https';import{once}from'node:events';import{pathToFileURL}from'node:url';
const cfg=JSON.parse(await readFile(process.argv[2],'utf8'));const binary='/ms-playwright/chromium-1234/chrome-linux64/chrome';const groups=[];let browser;const servers=[];let stage='identity';let environment={},libraries={status:'UNKNOWN'},namespaceProbe={status:'NOT_RUN'};
function status(s){return Object.fromEntries(s.split('\n').filter(x=>x.includes(':')).map(x=>[x.slice(0,x.indexOf(':')),x.slice(x.indexOf(':')+1).trim()]));}
function safeDiagnostic(error,context={}){
 const stages=['library-resolution','loader-list','namespace-preflight','sandbox-launch','identity','trusted-ca-navigation','renderer-sandbox-proof','invalid-hostname','invalid-chain','browser-cleanup'];
 const signals=['SIGABRT','SIGSEGV','SIGTRAP','SIGKILL','SIGTERM','SIGINT','SIGBUS','SIGILL','SIGSYS'];const errnos=['ENOENT','EACCES','EPERM','EAGAIN','ENOEXEC','ENOMEM','ETIMEDOUT'];
 const files=['zygote_host_impl_linux.cc','zygote_main_linux.cc','zygote_linux.cc','sandbox_linux.cc','namespace_sandbox.cc','credentials.cc','launch_posix.cc','launch_linux.cc'];
 const raw=String(error?.message??'');const bounded=raw.slice(0,262144);const lines=bounded.split(/\r?\n/);const events=[];let omitted=0;
 const number=x=>/^\d{1,10}$/.test(x??'')&&Number(x)<=2147483647?Number(x):null;
 for(let i=0;i<lines.length;i++){
  const text=lines[i];const wrapper=text.match(/\[pid=(\d+)\]/);const emitter=text.match(/\[(\d+):(\d+):[^\]\r\n]*\]/);const launch=text.match(/<launched>\s+pid=(\d+)/);
  let file='UNKNOWN',line=null;for(const name of files){const hit=text.match(new RegExp('\\b'+name.replaceAll('.','\\.')+':(\\d{1,5})\\b'));if(hit){file=name;line=Number(hit[1]);break;}}
  let errno='UNKNOWN';for(const [word,code]of [['Operation not permitted','EPERM'],['Permission denied','EACCES'],['No such file or directory','ENOENT'],['Resource temporarily unavailable','EAGAIN'],['Exec format error','ENOEXEC'],['Cannot allocate memory','ENOMEM']])if(text.includes(word))errno=code;
  for(const code of errnos)if(new RegExp('\\b'+code+'\\b').test(text))errno=code;
  const sig=text.match(/\bsignal[=:]\s*(SIG[A-Z]+)\b/);const numeric=text.match(/\bReceived signal (6|7|9|11|15|31)\b/);const numericSignals={'6':'SIGABRT','7':'SIGBUS','9':'SIGKILL','11':'SIGSEGV','15':'SIGTERM','31':'SIGSYS'};const signal=sig&&signals.includes(sig[1])?sig[1]:numeric?numericSignals[numeric[1]]:'UNKNOWN';const level=text.match(/:(FATAL|ERROR|WARNING|INFO):/);const severity=level?level[1]:'UNKNOWN';
  const exit=text.match(/\bexitCode=(-?\d{1,3}|null)\b/);const exitCode=exit&&exit[1]!=='null'&&Number(exit[1])>=-128&&Number(exit[1])<=255?Number(exit[1]):null;
  let category='UNKNOWN';
  if(/error while loading shared libraries|(?:execve?|execvp)\b.*\b(?:ENOENT|No such file or directory)\b/i.test(text))category='MISSING_EXECUTABLE_OR_LIBRARY';
  else if(/GLIBC_[0-9.]+.*not found|wrong ELF class|Exec format error|ELFCLASS(?:32|64)/.test(text))category='HOST_CONTAINER_COMPATIBILITY';
  else if(/Failed to (?:move to|create|enter).*namespace|(?:unshare|clone|setns).*failed/i.test(text))category='NAMESPACE_SETUP_FAILURE';
  else if(/No usable sandbox|(?:InitializeSandbox|sandbox initialization).*fail/i.test(text))category='SANDBOX_INITIALIZATION_FAILURE';
  else if(/(?:NSS_Init|NSS initialization|NSS_Initialize).*fail|SEC_ERROR_(?:LIBRARY_FAILURE|BAD_DATABASE|NO_MEMORY)/i.test(text))category='NSS_INITIALIZATION_FAILURE';
  else if(/(?:spawn(?:Sync)?|execFileSync|posix_spawn).*\b(?:ENOENT|EACCES|EPERM|EAGAIN|ENOEXEC|ENOMEM|ETIMEDOUT)\b|Failed to launch (?:zygote|process)/i.test(text))category='PROCESS_SPAWN_FAILURE';
  const childRole=/--type=zygote\b/.test(text)?'ZYGOTE_ARGUMENT':/--type=renderer\b/.test(text)?'RENDERER_ARGUMENT':launch?'BROWSER_LAUNCH':'UNKNOWN';
  if(file==='UNKNOWN'&&errno==='UNKNOWN'&&signal==='UNKNOWN'&&!exit&&!launch&&category==='UNKNOWN')continue;
  if(events.length>=64){omitted++;continue;}
  events.push({index:i+1,wrapperPid:number(wrapper?.[1]),emitterPid:number(emitter?.[1]),emitterTid:number(emitter?.[2]),launchedPid:number(launch?.[1]),childRole,file,line,errno,signal,exitCode,category,severity});
 }
 const primary=events.find(x=>x.severity==='FATAL'&&x.file!=='UNKNOWN')??events.find(x=>x.severity==='ERROR'&&x.file!=='UNKNOWN')??events.find(x=>x.file!=='UNKNOWN')??events[0];
 return{file:primary?.file??'UNKNOWN',line:primary?.line??null,errno:primary?.errno??'UNKNOWN',signal:primary?.signal??'UNKNOWN',attribution:{status:events.length?'EVIDENCE_ONLY_CAUSE_UNVERIFIED':'UNKNOWN',stage:stages.includes(context.stage)?context.stage:'UNKNOWN',uid:Number.isInteger(context.uid)&&context.uid>=0?context.uid:null,events,inputTruncated:raw.length>bounded.length,eventsOmitted:omitted,structuredSignal:signals.includes(error?.signal)?error.signal:'UNKNOWN',structuredErrorCode:errnos.includes(error?.code)?error.code:'UNKNOWN',structuredExitCode:Number.isInteger(error?.exitCode)&&error.exitCode>=-128&&error.exitCode<=255?error.exitCode:null,parentChildRelationship:'UNKNOWN_UNLESS_EXPLICITLY_RECORDED',rawTextIncluded:false}};
}
async function elfInterpreter(file){const f=await open(file,'r');try{const b=Buffer.alloc(65536);const{bytesRead}=await f.read(b,0,b.length,0);assert.ok(bytesRead>=64&&b.subarray(0,4).equals(Buffer.from([127,69,76,70])));assert.equal(b[4],2);assert.equal(b[5],1);const offset=Number(b.readBigUInt64LE(32)),size=b.readUInt16LE(54),count=b.readUInt16LE(56);assert.ok(size>=56&&offset+size*count<=bytesRead);for(let i=0;i<count;i++){const p=offset+i*size;if(b.readUInt32LE(p)===3){const at=Number(b.readBigUInt64LE(p+8)),n=Number(b.readBigUInt64LE(p+32));assert.ok(n>0&&at+n<=bytesRead);return b.subarray(at,at+n).toString().replace(/\0.*$/s,'');}}return null;}finally{await f.close();}}
function resolutionSummary(result){const raw=String(result.stdout??'')+'\n'+String(result.stderr??'');const missing=[...new Set([...raw.matchAll(/\b([A-Za-z0-9_+.-]+\.so(?:\.[0-9]+)*)\s*=>\s*not found/g)].map(x=>x[1]))].sort();const resolved=[...new Set([...raw.matchAll(/\b([A-Za-z0-9_+.-]+\.so(?:\.[0-9]+)*)\s*=>\s*\//g)].map(x=>x[1]))].sort();return{status:result.error?'UNKNOWN':result.status===0&&missing.length===0?(resolved.length?'PASS':'UNKNOWN'):'FAIL',exitCode:result.status,missing,resolved,diagnostic:safeDiagnostic({message:raw,signal:result.signal,code:result.error?.code,exitCode:result.status},{stage:'loader-list'})};}
async function fileSha256(file){const hash=createHash('sha256');for await(const chunk of createReadStream(file))hash.update(chunk);return hash.digest('hex');}
function nssModulePath(name,exists=existsSync){assert.ok(['libnss3.so','libnssutil3.so','libnspr4.so','libsmime3.so','libsoftokn3.so','libfreeblpriv3.so','libnssckbi.so'].includes(name));for(const [base,location]of [['/usr/lib/x86_64-linux-gnu/','MULTIARCH_ROOT'],['/usr/lib/x86_64-linux-gnu/nss/','MULTIARCH_NSS']])if(exists(base+name))return{file:base+name,location};return{file:null,location:'UNKNOWN'};}
async function libraryDiagnostics(binary){const result={scope:'CURRENT_FILESYSTEM_ONLY_NOT_OTHER_IMAGE',browserEntryPointExecuted:false,elf:{status:'UNKNOWN'},dependencies:{status:'UNKNOWN'},nssModules:[],bundledLibraries:[],nssDlopenInitialization:'UNKNOWN_NOT_EXECUTED',sandboxInitialization:'UNKNOWN_NOT_EXECUTED'};let interpreter;try{result.binarySha256=await fileSha256(binary);interpreter=await elfInterpreter(binary);result.elf={status:interpreter==='/lib64/ld-linux-x86-64.so.2'&&existsSync(interpreter)?'PASS':'FAIL',interpreter:interpreter==='/lib64/ld-linux-x86-64.so.2'?interpreter:'UNKNOWN'};}catch{result.elf={status:'UNKNOWN'};}if(result.elf.status!=='PASS')return result;const run=file=>resolutionSummary(spawnSync(interpreter,['--list',file],{encoding:'utf8',timeout:5000,maxBuffer:262144,env:{PATH:'/usr/bin:/bin',LANG:'C',LC_ALL:'C'}}));result.interpreterSha256=await fileSha256(interpreter);result.dependencies=run(binary);for(const name of ['libnss3.so','libnssutil3.so','libnspr4.so','libsmime3.so','libsoftokn3.so','libfreeblpriv3.so','libnssckbi.so']){const selected=nssModulePath(name),file=selected.file;result.nssModules.push({name,location:selected.location,availability:file?'PRESENT':'UNKNOWN',resolution:file?run(file):{status:'UNKNOWN'}});}const dir=binary.slice(0,binary.lastIndexOf('/'));for(const name of ['libEGL.so','libGLESv2.so','libvk_swiftshader.so','libvulkan.so.1','chrome_sandbox']){const file=dir+'/'+name;result.bundledLibraries.push({name,availability:existsSync(file)?'PRESENT':'UNKNOWN',resolution:existsSync(file)?run(file):{status:'UNKNOWN'}});}return result;}
async function renderers(){const out=[];for(const p of await readdir('/proc')){if(!/^\d+$/.test(p))continue;try{const c=await readFile('/proc/'+p+'/cmdline','utf8');if(c.includes('--type=renderer'))out.push(status(await readFile('/proc/'+p+'/status','utf8')));}catch{}}return out;}
async function server(cert,key){const s=https.createServer({cert:await readFile(cert),key:await readFile(key)},(_q,r)=>{r.writeHead(200,{'Content-Type':'text/html','Cache-Control':'no-store'});r.end('<title>Owned browser smoke</title><p>OWNED_LOCAL_ONLY</p>');}).listen(0,'127.0.0.1');await once(s,'listening');servers.push(s);return s.address().port;}
try{stage='library-resolution';libraries=await libraryDiagnostics(binary);assert.equal(libraries.elf.status,'PASS');assert.equal(libraries.dependencies.status,'PASS');for(const item of libraries.nssModules){assert.equal(item.availability,'PRESENT');assert.equal(item.resolution.status,'PASS');}stage='identity';assert.equal(process.getuid(),cfg.uid);assert.ok(cfg.uid>0);assert.ok(['/home/pwuser','/home/ubuntu'].includes(process.env.HOME));assert.equal(process.version,'v24.22.0');assert.match(execFileSync(binary,['--version'],{encoding:'utf8'}),/151\.0\.7922\.34/);const{chromium}=await import(pathToFileURL(cfg.playwrightModule+'/index.mjs').href);const parent=status(await readFile('/proc/self/status','utf8'));environment={kernel:release(),uid:process.getuid(),noNewPrivileges:parent.NoNewPrivs,seccomp:parent.Seccomp,seccompFilters:parent.Seccomp_filters,effectiveCapabilities:parent.CapEff};assert.equal(chromium.executablePath(),binary);stage='namespace-preflight';if(existsSync('/usr/bin/unshare')){const probe=spawnSync('/usr/bin/unshare',['--user','--map-current-user','--pid','--net','--fork','/usr/bin/id','-u'],{encoding:'utf8',timeout:3000});const value=(probe.stdout??'').trim();namespaceProbe={status:probe.status===0?'PASS':'FAIL',exitCode:probe.status,uid:/^\d+$/.test(value)?Number(value):null,errno:safeDiagnostic({message:probe.stderr}).errno,diagnostic:safeDiagnostic({message:probe.stderr,signal:probe.signal,code:probe.error?.code,exitCode:probe.status},{stage:'namespace-preflight',uid:cfg.uid})};assert.equal(probe.status,0);assert.equal(namespaceProbe.uid,cfg.uid);}else namespaceProbe={status:'UNAVAILABLE'};stage='sandbox-launch';browser=await chromium.launch({channel:'chromium',headless:true,chromiumSandbox:true,args:['--disable-dev-shm-usage','--renderer-process-limit=2']});groups.push({id:'non-root-sandboxed-launch',status:'PASS'});const c=await browser.newContext({ignoreHTTPSErrors:false}),p=await c.newPage();const good=await server(cfg.validCert,cfg.validKey),bad=await server(cfg.untrustedCert,cfg.untrustedKey);stage='trusted-ca-navigation';assert.equal((await p.goto('https://localhost:'+good)).status(),200);await p.getByText('OWNED_LOCAL_ONLY',{exact:true}).waitFor();groups.push({id:'trusted-ca-navigation',status:'PASS'});stage='renderer-sandbox-proof';const rs=await renderers();assert.ok(rs.length>0);const depth=x=>(x.NSpid??'').split(/\s+/).filter(Boolean).length;assert.ok(rs.every(x=>x.Seccomp==='2'&&x.NoNewPrivs==='1'&&/^0+$/.test(x.CapEff)&&Number(x.Seccomp_filters)>Number(parent.Seccomp_filters)&&depth(x)>depth(parent)));groups.push({id:'renderer-pid-and-seccomp-sandbox',status:'PASS'});async function denied(url,code){let rejected=false;try{await p.goto(url);}catch(e){rejected=String(e.message).includes(code);}assert.equal(rejected,true);}stage='invalid-hostname';await denied('https://127.0.0.1:'+good,'ERR_CERT_COMMON_NAME_INVALID');groups.push({id:'invalid-hostname-rejected',status:'PASS'});stage='invalid-chain';await denied('https://localhost:'+bad,'ERR_CERT_AUTHORITY_INVALID');groups.push({id:'untrusted-chain-rejected',status:'PASS'});await c.close();await browser.close();browser=null;stage='browser-cleanup';assert.equal((await renderers()).length,0);groups.push({id:'browser-process-cleanup',status:'PASS'});await writeFile(cfg.result,JSON.stringify({status:'PASS',groups,environment,libraries,namespaceProbe,uid:cfg.uid,chromium:'151.0.7922.34',node:process.version,certificateBypass:false,sandboxDisabled:false},null,2),{mode:0o600});
}catch(e){let code='UNCLASSIFIED';for(const x of ['ERR_CERT_AUTHORITY_INVALID','ERR_CERT_COMMON_NAME_INVALID','No usable sandbox','zygote_host_impl_linux.cc','libsoftokn3.so'])if(String(e.message).includes(x))code=x;await writeFile(cfg.result,JSON.stringify({status:'FAIL',stage,code,environment,libraries,namespaceProbe,diagnostic:safeDiagnostic(e,{stage,uid:process.getuid()}),browserFlavor:'chromium-new-headless',kind:e.name==='AssertionError'?'AssertionError':'BROWSER_SMOKE_FAILED',groups},null,2),{mode:0o600});process.exitCode=1;}finally{if(browser)await browser.close();for(const s of servers){s.closeAllConnections();await new Promise(r=>s.close(r));}}
'''

def hosted_duplicate_run(rows,sha,run_id):
    return any(x.get('head_sha')==sha and x.get('event')=='workflow_dispatch' and str(x.get('id'))!=str(run_id) for x in rows)

def hosted_source():
    import urllib.request
    hosted_context()
    if HOSTED_STATE.exists():raise RuntimeError('Hosted run source already admitted')
    token=os.environ.get('GH_TOKEN','')
    if not token:raise RuntimeError('Read-only hosted run guard credential missing')
    request=__import__('urllib.request',fromlist=['Request']).Request('https://api.github.com/repos/Hasitha3513/Theater-Project/actions/runs?event=workflow_dispatch&head_sha='+os.environ['GITHUB_SHA']+'&per_page=100',headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json'})
    if native_staff_mode():
        meta=__import__('urllib.request',fromlist=['Request']).Request('https://api.github.com/repos/Hasitha3513/Theater-Project',headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json'})
        with urllib.request.urlopen(meta,timeout=20) as response:repo=json.load(response)
        if repo.get('private') is not False:raise RuntimeError('Free public repository required')
    with urllib.request.urlopen(request,timeout=20) as response:prior=json.load(response)
    if hosted_duplicate_run(prior.get('workflow_runs',[]),os.environ['GITHUB_SHA'],os.environ['GITHUB_RUN_ID']):raise RuntimeError('Prior dispatch for this exact source exists; no automatic retry')
    created=time.time();sessionRequest=HOSTED_REQUEST
    if native_staff_mode() and source_admission()['hostedQualification'].get('nativeStaffCompletion'):
        fresh=native_staff_completion(source_admission());sessionRequest=fresh['requestSha256']
        if not 0<=created-fresh['acceptedAtEpoch']<=86400:raise RuntimeError('Fresh prospective launch window expired or not started')
    elif native_staff_mode():created=source_admission()['hostedQualification']['nativeStaffPlacement'].get('preparationStartedAtEpoch',created)
    hosted_save({'sessionRequestSha256':sessionRequest,'requestSha256':HOSTED_REQUEST,'runId':os.environ['GITHUB_RUN_ID'],'sha':os.environ['GITHUB_SHA'],'createdAtEpoch':created,'smoke':'NOT_RUN','smokeConsumed':False,'staffConsumed':False,'initialImages':{n:hosted_image_present(n) for n in ([utility.IMAGE] if native_staff_mode() else [HOSTED_IMAGE,utility.IMAGE])}})
    print('PASS exact hosted source/run admission; sandbox/capacity NOT_RUN')

def hosted_smoke_inside():
    import tempfile,secrets,signal
    def terminate(_signum,_frame):raise RuntimeError('Hosted smoke active deadline; cleanup reserve required')
    signal.signal(signal.SIGTERM,terminate)
    s=hosted_state()
    if s['smokeConsumed']:raise RuntimeError('Hosted smoke already consumed')
    s['smokeConsumed']=True;s['smoke']='IN_PROGRESS';path=Path(tempfile.mkdtemp(prefix='cinenest-staff-smoke-',dir='/tmp'));path.chmod(0o700);s['smokeEvidence']=str(path);s['smokeStartedEpoch']=time.time();hosted_save(s)
    deadline=time.monotonic()+480;before=utility.inventory();utility.private_json(path/'inventory-before.json',before);result={'status':'ERROR','stage':'preflight'}
    try:
        gate=hosted_resource_gate();result['resources']=gate;image=hosted_pull(HOSTED_IMAGE,deadline);result['imageId']=image
        result['browserFlavor']='chromium-new-headless'
        if not shutil.which('certutil'):
            utility.run(['sudo','-n','apt-get','update','-qq'],timeout=min(60,int(deadline-time.monotonic())))
            utility.run(['sudo','-n','apt-get','install','-y','--no-install-recommends','libnss3-tools'],timeout=min(90,int(deadline-time.monotonic())))
        gate['nssPackageVersions']=utility.run(['dpkg-query','-W','-f=${Package} ${Version}\n','libnss3-tools','libnss3','libnspr4'])
        module=hosted_packages();os.environ['PLAYWRIGHT_MODULE_PATH']=str(module)
        if utility.run(['node','--version'])!='v24.22.0' or utility.run(['npm','--version'])!='11.19.1':raise RuntimeError('Hosted Node/npm pin differs')
        env=runtime_environment();env['CINENEST_CUSTOMER_TLS_PASSWORD']=__import__('secrets').token_hex(24);tls=certificates(path,env)
        # A CA-signed localhost-only leaf permits an actual wrong-hostname negative.
        (tls/'smoke-ext').write_text('basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\nsubjectAltName=DNS:localhost\nsubjectKeyIdentifier=hash\nauthorityKeyIdentifier=keyid,issuer\n')
        utility.run(['openssl','x509','-req','-days','1','-sha256','-in',str(tls/'server.csr'),'-CA',str(tls/'ca.crt'),'-CAkey',str(tls/'ca.key'),'-CAcreateserial','-extfile',str(tls/'smoke-ext'),'-out',str(tls/'smoke.crt')])
        utility.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','1','-subj','/CN=localhost','-addext','subjectAltName=DNS:localhost','-keyout',str(tls/'untrusted.key'),'-out',str(tls/'untrusted.crt')])
        for p in tls.iterdir():p.chmod(0o600)
        home=hosted_nss(path,tls/'ca.crt');script=path/'smoke.mjs';script.write_text(HOSTED_SMOKE_JS);script.chmod(0o600)
        config=path/'smoke-config.json';utility.private_json(config,{'uid':os.getuid(),'playwrightModule':str(module),'validCert':str(tls/'smoke.crt'),'validKey':str(tls/'server.key'),'untrustedCert':str(tls/'untrusted.crt'),'untrustedKey':str(tls/'untrusted.key'),'result':str(path/'browser-smoke.json')})
        command=hosted_browser_command(path,str(script),[str(config)],'none',env,home)
        code=hosted_run_browser(command,env,path,max(1,int(deadline-time.monotonic())),path/'smoke-private.log');result['browserContainerExitCode']=code
        if (path/'browser-smoke.json').exists():result.update(json.loads((path/'browser-smoke.json').read_text()))
        if (path/'browser-security.json').exists():result['containerSecurity']=json.loads((path/'browser-security.json').read_text())
        if code or result.get('status')!='PASS':raise RuntimeError('Hosted sandbox/CA smoke failed; stop before Java/PostgreSQL')
        result.update(resources=gate,imageId=image,containerSecurity=json.loads((path/'browser-security.json').read_text()))
    finally:
        hosted_browser_cleanup(path)
        for p in (path/'tls').glob('*'):
            if p.suffix in ('.key','.p12','.csr'):p.unlink()
        after=utility.inventory();result['cleanup']='PASS' if before==after else'FAIL';result['secondsIncludingCleanup']=round(time.time()-s['smokeStartedEpoch'],3);(path/'smoke-result.json').write_text(json.dumps(result,indent=2)+'\n')
        s=hosted_state();s['smoke']='PASS' if result.get('status')=='PASS' and result['cleanup']=='PASS' else'FAIL';s['smokeResult']=result;s['playwrightModule']=str(ROOT/'.cache/staff-hosted-tools/node_modules/playwright');hosted_save(s)
    if s['smoke']!='PASS':raise RuntimeError('Hosted browser smoke incomplete')

def hosted_transient(mode,active,stop=120):
    args=['sudo','-n','systemd-run','--wait','--pipe','--collect','--uid='+str(os.getuid()),'--gid='+str(os.getgid()),'--property=SupplementaryGroups=docker','--unit=cinenest-staff-hosted-'+os.environ['GITHUB_RUN_ID']+'-'+mode,'--working-directory='+str(ROOT),'--property=CPUQuota=50%','--property=MemoryMax=1G','--property=MemorySwapMax=0','--property=TasksMax=256','--property=RuntimeMaxSec='+str(active),'--property=TimeoutStopSec='+str(stop),'--property=KillMode=mixed']
    args.insert(2,'--preserve-env='+','.join(k for k in HOSTED_PUBLIC_ENV+['PATH','JAVA_HOME','HOME','PLAYWRIGHT_MODULE_PATH','DOCKER_HOST'] if os.environ.get(k)))
    args+=unit_environment({k:os.environ[k] for k in HOSTED_PUBLIC_ENV+['PATH','JAVA_HOME','HOME','PLAYWRIGHT_MODULE_PATH','DOCKER_HOST'] if os.environ.get(k)})
    args+=[sys.executable,str(Path(__file__).resolve()),'--hosted-inside-'+mode]
    r=subprocess.run(args,timeout=active+stop)
    if r.returncode:raise RuntimeError('Bounded hosted '+mode+' failed; no automatic rerun')

def hosted_toolchain():
    s=hosted_state()
    if s.get('smoke')!='PASS':raise RuntimeError('Browser smoke must pass before toolchain/integration')
    java=Path(os.environ.get('JAVA_HOME',''))/'bin/java';version=subprocess.run([str(java),'-version'],capture_output=True,text=True,check=True).stderr
    if '25.0.4.1' not in version or utility.run(['node','--version'])!='v24.22.0' or utility.run(['npm','--version'])!='11.19.1':raise RuntimeError('Hosted approved Java/Node/npm required')
    if json.loads((Path(os.environ['PLAYWRIGHT_MODULE_PATH'])/'package.json').read_text())['version']!='1.62.1':raise RuntimeError('Hosted Playwright pin differs')
    if not hosted_image_present(utility.IMAGE) or (not native_staff_mode() and not hosted_image_present(HOSTED_IMAGE)):raise RuntimeError('Hosted qualified images absent')
    if native_staff_mode():native_staff_artifacts(s)
    return {'java':'25.0.4.1','javaBinarySha256':digest(java),'node':'24.22.0','npm':'11.19.1','playwright':'1.62.1','chromium':'151.0.7922.34','maven':'3.9.16','image':utility.IMAGE,'browserImage':NATIVE_BINARY_SHA if native_staff_mode() else HOSTED_IMAGE}

def hosted_runtime_browser(path,env):
    s=hosted_state()
    if s.get('smoke')!='PASS':raise RuntimeError('Qualified browser smoke missing')
    home=hosted_nss(path,path/'tls/ca.crt');wrapper=path/'node-browser-container.py'
    # Java invokes only this script; the admitted placement supplies the bounded browser service.
    wrapper.write_text('#!'+sys.executable+'\nimport os,runpy,sys\nif sys.argv[1:]!=["tests/staff-oidc-e2e.mjs"]:raise SystemExit("Exact staff browser command required")\nm=runpy.run_path('+repr(str(Path(__file__).resolve()))+',run_name="staff_browser_helper")\nraise SystemExit(m["hosted_browser_child"]())\n');wrapper.chmod(0o700);env['CINENEST_NODE']=str(wrapper);env['CINENEST_STAFF_BROWSER_PLACEMENT']='NATIVE_NONROOT' if native_staff_mode() else 'SANDBOXED_CONTAINER'

def hosted_browser_child():
    path=utility.owned_path(os.environ['CINENEST_STAFF_OIDC_RUN']);hosted_state();env=dict(os.environ);home=path/'browser-home'
    if native_staff_mode():return native_staff_browser_child(path,env,home)
    command=hosted_browser_command(path,'tests/staff-oidc-e2e.mjs',[],'host',env,home)
    return hosted_run_browser(command,env,path,240)

def hosted_cleanup():
    if not HOSTED_STATE.exists():return
    s=hosted_state();errors=[]
    for key in ['evidence','smokeEvidence']:
        if not s.get(key):continue
        path=Path(s[key])
        try:
            if path.parent!=Path('/tmp') or path.is_symlink() or path.stat().st_uid!=os.getuid() or not path.name.startswith(('cinenest-customer-credential-','cinenest-staff-smoke-')):raise RuntimeError('Unsafe hosted cleanup path')
            if key=='evidence':
                subprocess.run(['sudo','-n','systemctl','stop',path.name+'-execute.service',path.name+'-prepare.service'],capture_output=True,timeout=30)
                cleanup(path)
            else:hosted_browser_cleanup(path)
            for p in (path/'tls').glob('*'):
                if p.suffix in ('.key','.p12','.csr'):p.unlink(missing_ok=True)
        except Exception as e:errors.append(type(e).__name__)
    for image,existed in s.get('initialImages',{}).items():
        if not existed and hosted_image_present(image):
            try:utility.run(['docker','image','rm',image.rsplit('@',1)[0].rsplit(':',1)[0]+'@'+image.rsplit('@',1)[1]],timeout=45)
            except Exception as e:errors.append(type(e).__name__)
    if native_staff_mode() and s.get('nativeTools'):
        try:
            tools=native_staff_tools_path(s)
            shutil.rmtree(tools)
            if tools.exists():raise RuntimeError('Native artifacts cleanup incomplete')
        except Exception as e:errors.append(type(e).__name__)
    s['cleanup']='FAIL' if errors else'PASS';s['cleanupErrors']=errors;hosted_save(s)
    summary={'staffDiagnostics':staff_result_diagnostics(Path(s['evidence'])) if s.get('evidence') else {'browser':'NOT_RUN'},'sourceSha':s['sha'],'runId':s['runId'],'sessionRequestSha256':s.get('sessionRequestSha256',HOSTED_REQUEST),'smoke':s.get('smokeResult',{'status':'NOT_RUN'}),'staff':'PASS' if s.get('staffResult')=='PASS'else'FAIL'if s.get('staffConsumed')else'NOT_RUN','cleanup':s['cleanup'],'privateLogsUploaded':False,'production':'NONE_NO_GO'}
    print(json.dumps(summary))
    target=os.environ.get('GITHUB_STEP_SUMMARY')
    if target:
        with open(target,'a') as f:f.write('## Staff OIDC qualification\n\n```json\n'+json.dumps(summary,indent=2)+'\n```\n')
    if errors:raise RuntimeError('Hosted cleanup incomplete')

def hosted_main(argument):
    hosted_context()
    if argument=='--hosted-source':hosted_source();return 0
    if argument=='--hosted-native-tools':
        if not native_staff_mode():raise RuntimeError('Exact native Staff mode required')
        native_staff_tools();return 0
    if argument=='--hosted-inside-smoke':hosted_smoke_inside();return 0
    if argument=='--hosted-smoke':
        hosted_transient('smoke',480)
        allowed=hosted_staff_allowed(source_admission())
        with open(os.environ['GITHUB_OUTPUT'],'a') as f:f.write('staff_allowed='+str(allowed).lower()+'\n')
        return 0
    if argument=='--hosted-cleanup':hosted_cleanup();return 0
    s=hosted_state()
    if native_staff_mode() and time.time()-s['createdAtEpoch']>1800:raise RuntimeError('Native Staff preparation window expired')
    if s.get('smoke')!='PASS':raise RuntimeError('Hosted smoke gate failed; no integration allowed')
    os.environ['PLAYWRIGHT_MODULE_PATH']=s['playwrightModule'];os.environ['DOCKER_HOST']='unix:///var/run/docker.sock'
    if argument=='--hosted-prepare':
        if not hosted_staff_allowed(source_admission()):raise RuntimeError('Browser-only completion forbids application preparation')
        (native_resource_gate() if native_staff_mode() else hosted_resource_gate(1));hosted_pull(utility.IMAGE,time.monotonic()+180)
        subprocess.run(['npm','ci','--ignore-scripts'],cwd=ROOT/'frontend',check=True,timeout=180)
        path=utility.new_evidence();s['evidence']=str(path);hosted_save(s)
        utility.supervise('prepare',path,None);return 0
    if argument=='--hosted-execute':
        if not hosted_staff_allowed(source_admission()):raise RuntimeError('Browser-only completion forbids Staff execution')
        if s.get('staffConsumed') or time.time()-s['createdAtEpoch']>40*60:raise RuntimeError('Unused session and enough hosted job time required')
        (native_resource_gate() if native_staff_mode() else hosted_resource_gate(1));path=utility.owned_path(s['evidence']);u=source_admission();sql=u['sqlAdmission'];receipt=path/'sql-approved.json'
        utility.private_json(receipt,{'status':'APPROVED','source':sql['source'],'requestSha256':sql['requestSha256'],'inputs':sql['inputs'],'migrations':u['preservation']['migrations'],'scope':'DISPOSABLE_LOCAL_ONLY','cloudExecution':False})
        utility.MAX_SECONDS=900;utility.ACTIVE_SECONDS=660
        utility.supervise('execute',path,str(receipt));s=hosted_state();s['staffResult']='PASS';s['runtimeSourceSha256']=source_pin();hosted_save(s);return 0
    raise RuntimeError('Unknown hosted mode')


utility.certificates=certificates
utility.__file__=str(Path(__file__).resolve());utility.MAX_SECONDS=1800;utility.ACTIVE_SECONDS=1560;utility.AUTHORIZATION_SHA=REQUEST;utility.PG_TESTS='StaffOidcJourneyIT';utility.BROWSER_GROUPS=GROUPS
utility.source_admission=source_admission;utility.source_pin=source_pin;utility.sql_admission=sql_admission;utility.consumption_path=consumption_path;utility.consume_session=consume_session;utility.stage=stage;utility.prepare=prepare;utility.cleanup=cleanup;utility.supervise=supervise;utility.runtime_environment=runtime_environment

# Proposed only: no native runner execution authority until exact Owner admission.
NATIVE_STATE=ROOT/'.cache/staff-native-state.json'
NATIVE_ARCHIVE={'url': 'https://cdn.playwright.dev/builds/cft/151.0.7922.34/linux64/chrome-linux64.zip', 'sha256': 'ae8736ac28bc69278551500f219fc749575648263c43ec5990749eff43b9fcf8', 'bytes': 193282658}
NATIVE_BINARY_SHA='0b20b130e7edd9dd51873be867761295fe0cfad490c2b9a64f95bd3cfc08fa71'

def native_context(env=None,unit=None,head=None):
    e=os.environ if env is None else env;u=source_admission() if unit is None else unit
    import re
    expected=e.get('CINENEST_STAFF_EXPECTED_SHA','')
    if (e.get('GITHUB_ACTIONS')!='true' or e.get('RUNNER_ENVIRONMENT')!='github-hosted' or e.get('GITHUB_REPOSITORY')!='Hasitha3513/Theater-Project'
        or e.get('GITHUB_EVENT_NAME')!='workflow_dispatch' or e.get('GITHUB_RUN_ATTEMPT')!='1' or e.get('GITHUB_ACTOR')!='Hasitha3513'
        or e.get('GITHUB_TRIGGERING_ACTOR','Hasitha3513')!='Hasitha3513' or e.get('GITHUB_REF')!='refs/heads/codex/complete-staff-oidc'
        or e.get('CINENEST_NATIVE_SMOKE')!='true' or e.get('CINENEST_STAFF_CONFLICTING_MODE','false')!='false'
        or e.get('CINENEST_NATIVE_CONFLICTING_MODE','false')!='false' or not re.fullmatch('[a-f0-9]{40}',expected)
        or expected!=e.get('GITHUB_SHA') or not re.fullmatch('[0-9]+',e.get('GITHUB_RUN_ID',''))):raise RuntimeError('Exact native runner identity/source required')
    if (utility.run(['git','rev-parse','HEAD']) if head is None else head)!=expected:raise RuntimeError('Native checkout differs')
    h=u.get('hostedQualification',{});n=h.get('nativeUbuntu22',{})
    if (n.get('status')!='APPROVED' or not n.get('source') or not re.fullmatch('[a-f0-9]{64}',n.get('requestSha256',''))
        or n.get('browserArchive')!=NATIVE_ARCHIVE or n.get('runner')!='ubuntu-22.04' or n.get('placement')!='NATIVE_NONROOT' or n.get('sessionsAuthorized')!=1 or n.get('sessionsConsumed')!=0
        or n.get('maximumSecondsIncludingCleanup')!=600 or n.get('cleanupReserveSeconds')!=120 or n.get('staffExecutionAllowed') is not False
        or n.get('additionalStaffSessions')!=0 or n.get('cloudSessions')!=0 or n.get('additionalSpending')!=0 or n.get('productionAuthorization')!='NONE'
        or h.get('smokeSessionsConsumed')!=1 or h.get('smokeCompletion',{}).get('sessionsConsumed')!=1
        or h.get('conditionalStaffSessionsConsumed')!=0):raise RuntimeError('Fresh exact native-only authority required; consumed history preserved')
    pins=n.get('sourceFilesSha256',{})
    if set(pins)!={'scripts/verify-staff-oidc-e2e.py','scripts/test-staff-oidc-e2e.py','.github/workflows/foundation.yml'}:raise RuntimeError('Native exact source inventory required')
    if any(digest(ROOT/p)!=v for p,v in pins.items()):raise RuntimeError('Native source fingerprint differs')
    return n

def native_resource_gate():
    import platform
    data={x.split(':')[0]:int(x.split()[1]) for x in Path('/proc/meminfo').read_text().splitlines() if len(x.split())>=2};free=shutil.disk_usage(ROOT).free
    release=Path('/etc/os-release').read_text();swap=data.get('SwapTotal',0)-data.get('SwapFree',0)
    if ('ID=ubuntu' not in release or 'VERSION_ID="22.04"' not in release or platform.machine()!='x86_64' or os.getuid()==0
        or (os.cpu_count() or 0)<3 or free<int(4.5*1024**3) or data.get('MemAvailable',0)<8*1024**2 or swap>64*1024
        or not Path('/sys/fs/cgroup/cgroup.controllers').exists()):raise RuntimeError('Native Ubuntu22 capacity/security precondition failed')
    def read(path):
        try:return Path(path).read_text().strip()
        except OSError:return 'UNKNOWN'
    return {'uid':os.getuid(),'cpus':os.cpu_count(),'diskFreeBytes':free,'memAvailableKiB':data['MemAvailable'],'swapUsedKiB':swap,'cgroupVersion':2,
            'kernel':platform.release(),'apparmor':read('/sys/module/apparmor/parameters/enabled'),'usernsLimit':read('/proc/sys/user/max_user_namespaces'),
            'apparmorUsernsRestriction':read('/proc/sys/kernel/apparmor_restrict_unprivileged_userns'),'securityPolicyChanged':False}

def native_state():
    native_context()
    if NATIVE_STATE.is_symlink() or not NATIVE_STATE.is_file() or NATIVE_STATE.stat().st_uid!=os.getuid() or NATIVE_STATE.stat().st_mode&0o077:raise RuntimeError('Private native state missing')
    s=json.loads(NATIVE_STATE.read_text())
    if s.get('runId')!=os.environ['GITHUB_RUN_ID'] or s.get('sha')!=os.environ['GITHUB_SHA']:raise RuntimeError('Native state identity differs')
    return s

def native_save(value):
    import secrets
    if NATIVE_STATE.is_symlink() or not NATIVE_STATE.is_file() or NATIVE_STATE.stat().st_uid!=os.getuid() or NATIVE_STATE.stat().st_mode&0o077:raise RuntimeError('Native private state update refused')
    old=json.loads(NATIVE_STATE.read_text())
    if any(old.get(k)!=value.get(k) for k in ['runId','sha','path','requestSha256']):raise RuntimeError('Native state identity update refused')
    temp=NATIVE_STATE.with_name(NATIVE_STATE.name+'.new-'+secrets.token_hex(8))
    utility.private_json(temp,value)
    try:os.replace(temp,NATIVE_STATE)
    finally:temp.unlink(missing_ok=True)

def native_unit_args(path,active):
    if active<1 or active>450:raise RuntimeError('Native active duration exceeds authority')
    name='cinenest-native-'+os.environ['GITHUB_RUN_ID'];node=shutil.which('node')
    if not node or os.getuid()==0:raise RuntimeError('Pinned non-root native node required')
    args=['sudo','-n','systemd-run','--wait','--pipe','--collect','--unit='+name,'--uid='+str(os.getuid()),'--gid='+str(os.getgid()),
          '--working-directory='+str(path),'--property=CPUQuota=100%','--property=MemoryMax=2G','--property=MemorySwapMax=0','--property=TasksMax=256',
          '--property=RuntimeMaxSec='+str(active),'--property=TimeoutStopSec=15','--property=KillMode=control-group','--property=NoNewPrivileges=yes',
          '--property=CapabilityBoundingSet=','--property=AmbientCapabilities=','--property=ProtectSystem=strict','--property=ProtectHome=read-only',
          '--property=ProtectKernelTunables=yes','--property=ProtectKernelModules=yes','--property=ProtectControlGroups=yes','--property=PrivateDevices=yes',
          '--property=PrivateTmp=yes','--property=RestrictSUIDSGID=yes','--property=ReadWritePaths='+str(path),
          '--property=ReadOnlyPaths='+str(path/'browsers')+' '+str(path/'tools')+' '+str(path/'smoke.mjs'),
          '--property=IPAddressDeny=any','--property=IPAddressAllow=localhost',
          '--setenv=HOME='+str(path/'browser-home'),'--setenv=PLAYWRIGHT_BROWSERS_PATH='+str(path/'browsers'),
          '--setenv=PATH=/usr/bin:/bin','--setenv=LANG=C.UTF-8',node,str(path/'smoke.mjs'),str(path/'smoke-config.json')]
    return args

def native_archive(path,url,sha,deadline):
    import urllib.request,zipfile,stat
    target=path/'browser.zip';size=0;h=hashlib.sha256()
    with urllib.request.urlopen(url,timeout=min(40,max(1,int(deadline-time.monotonic())))) as response,target.open('wb') as out:
        if not response.geturl().startswith('https://') or __import__('urllib.parse',fromlist=['urlsplit']).urlsplit(response.geturl()).hostname not in ('cdn.playwright.dev','storage.googleapis.com'):raise RuntimeError('Native browser transport downgraded')
        while True:
            b=response.read(1024**2)
            if not b:break
            size+=len(b)
            if size>300*1024**2 or time.monotonic()>=deadline:raise RuntimeError('Native archive exceeded size/time limit')
            h.update(b);out.write(b)
    if h.hexdigest()!=sha:raise RuntimeError('Native browser archive hash differs')
    folder=path/'browsers/chromium-1234';folder.mkdir(parents=True)
    with zipfile.ZipFile(target) as z:
        total=0
        for entry in z.infolist():
            p=Path(entry.filename);mode=entry.external_attr>>16;total+=entry.file_size
            if p.is_absolute() or '..' in p.parts or not p.parts or p.parts[0]!='chrome-linux64' or stat.S_ISLNK(mode) or total>700*1024**2:raise RuntimeError('Unsafe native browser archive entry')
            dest=folder/p
            if entry.is_dir():dest.mkdir(parents=True,exist_ok=True)
            else:
                dest.parent.mkdir(parents=True,exist_ok=True)
                with z.open(entry) as src,dest.open('wb') as out:shutil.copyfileobj(src,out)
                dest.chmod(0o555 if mode&0o111 else 0o444)
    target.unlink();binary=folder/'chrome-linux64/chrome'
    if digest(binary)!=NATIVE_BINARY_SHA:raise RuntimeError('Native browser executable differs')
    (folder/'INSTALLATION_COMPLETE').touch();return binary

def native_source():
    import urllib.request,tempfile
    n=native_context()
    if os.getuid()==0:raise RuntimeError('Native source must be non-root')
    if NATIVE_STATE.exists() or NATIVE_STATE.is_symlink():raise RuntimeError('Native run already reserved')
    if NATIVE_STATE.parent.is_symlink():raise RuntimeError('Unsafe native state directory')
    NATIVE_STATE.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    if NATIVE_STATE.parent.stat().st_uid!=os.getuid():raise RuntimeError('Native state directory owner differs')
    token=os.environ.get('GH_TOKEN','')
    if not token:raise RuntimeError('Native duplicate guard read-only token missing')
    req=urllib.request.Request('https://api.github.com/repos/Hasitha3513/Theater-Project/actions/runs?event=workflow_dispatch&head_sha='+os.environ['GITHUB_SHA']+'&per_page=100',headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json'})
    with urllib.request.urlopen(urllib.request.Request('https://api.github.com/repos/Hasitha3513/Theater-Project',headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json'}),timeout=20) as f:repo=json.load(f)
    if repo.get('private') is not False:raise RuntimeError('Native free public repository requirement failed')
    with urllib.request.urlopen(req,timeout=20) as f:runs=json.load(f)
    if hosted_duplicate_run(runs.get('workflow_runs',[]),os.environ['GITHUB_SHA'],os.environ['GITHUB_RUN_ID']):raise RuntimeError('Prior exact-source dispatch exists')
    before={}
    for name in ['cinenest-native-'+os.environ['GITHUB_RUN_ID'],'cinenest-native-'+os.environ['GITHUB_RUN_ID']+'-supervise']:
        check=subprocess.run(['systemctl','show',name+'.service','-p','LoadState','-p','ActiveState','-p','SubState'],capture_output=True,text=True,timeout=10)
        state=dict(x.split('=',1) for x in check.stdout.splitlines() if '=' in x)
        if state!={'LoadState':'not-found','ActiveState':'inactive','SubState':'dead'}:raise RuntimeError('Native task unit names are not verified unused')
        before[name]=state
    base=Path(os.environ['RUNNER_TEMP']).resolve()
    if not base.is_dir() or base.stat().st_uid!=os.getuid():raise RuntimeError('Owned ephemeral runner temp required')
    path=Path(tempfile.mkdtemp(prefix='cinenest-native-'+os.environ['GITHUB_RUN_ID']+'-',dir=base));path.chmod(0o700)
    try:
        utility.private_json(path/'ownership.json',{'runId':os.environ['GITHUB_RUN_ID'],'uid':os.getuid()})
        utility.private_json(NATIVE_STATE,{'runId':os.environ['GITHUB_RUN_ID'],'sha':os.environ['GITHUB_SHA'],'path':str(path),'requestSha256':n['requestSha256'],'beforeUnits':before,'freshOwnedDirectory':True,'createdAtEpoch':time.time(),'startedEpoch':time.time(),'consumed':False,'staff':'NOT_RUN','smoke':'NOT_RUN'})
    except BaseException:
        if path.parent==base and not path.is_symlink() and path.stat().st_uid==os.getuid():shutil.rmtree(path)
        raise
    print('PASS native exact-source and one-use reservation; actual sandbox NOT_RUN')

def native_owned_path(s):
    path=Path(s['path']);base=Path(os.environ['RUNNER_TEMP']).resolve()
    if path.is_symlink() or path.parent!=base or not path.name.startswith('cinenest-native-'+s['runId']+'-') or path.stat().st_uid!=os.getuid():raise RuntimeError('Native owned path verification failed')
    if json.loads((path/'ownership.json').read_text())!={'runId':s['runId'],'uid':os.getuid()}:raise RuntimeError('Native ownership marker differs')
    return path

def native_cleanup():
    if not NATIVE_STATE.exists():return
    s=native_state();path=native_owned_path(s);name='cinenest-native-'+s['runId'];errors=[]
    states={}
    for unit in [name,name+'-supervise']:
        subprocess.run(['sudo','-n','systemctl','stop',unit+'.service'],capture_output=True,text=True,timeout=25)
        check=subprocess.run(['sudo','-n','systemctl','show',unit+'.service','-p','LoadState','-p','ActiveState','-p','SubState'],capture_output=True,text=True,timeout=10)
        state=dict(x.split('=',1) for x in check.stdout.splitlines() if '=' in x);states[unit]=state
        if (check.returncode and state.get('LoadState')!='not-found') or state.get('ActiveState') not in ('inactive','failed') or state.get('SubState') not in ('dead','failed'):errors.append('UNIT_ABSENCE_UNVERIFIED')
    latest=native_state()
    if latest.get('path')!=s['path']:errors.append('STATE_PATH_CHANGED')
    else:s=latest
    result={'secondsIncludingCleanup':round(time.time()-s.get('startedEpoch',time.time()),3),'runId':s['runId'],'sourceSha':s['sha'],'smoke':s.get('result',{'status':'ERROR' if s.get('consumed') else'NOT_RUN','stage':'SUPERVISOR_INCOMPLETE' if s.get('consumed') else'NOT_STARTED'}),'staff':'NOT_RUN','beforeUnits':s.get('beforeUnits',{}),'unitState':states,'cleanup':'FAIL' if errors else'PASS','privateLogsUploaded':False,'production':'NONE_NO_GO'}
    if not errors:shutil.rmtree(path)
    result['ownedFilesRemoved']=not path.exists();result['secondsIncludingCleanup']=round(time.time()-s.get('startedEpoch',time.time()),3);result['durationLimit']='PASS' if 0<=result['secondsIncludingCleanup']<=600 else'FAIL';s['cleanup']=result['cleanup'];s['resultSummary']=result;native_save(s)
    print(json.dumps(result))
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f:f.write('## Native browser-only qualification\n\n```json\n'+json.dumps(result,indent=2)+'\n```\n')
    if errors or not result['ownedFilesRemoved'] or result['durationLimit']!='PASS':raise RuntimeError('Native cleanup or duration verification incomplete')

def native_smoke_script():
    js=HOSTED_SMOKE_JS.replace("const binary='/ms-playwright/chromium-1234/chrome-linux64/chrome'",'const binary=cfg.binary').replace("assert.ok(['/home/pwuser','/home/ubuntu'].includes(process.env.HOME))",'assert.equal(process.env.HOME,cfg.home)')
    js=js.replace("const c=await readFile('/proc/'+p+'/cmdline','utf8');", "if((await readFile('/proc/'+p+'/cgroup','utf8'))!==(await readFile('/proc/self/cgroup','utf8')))continue;const c=await readFile('/proc/'+p+'/cmdline','utf8');")
    proof="""environment.nativeParent={pid:process.pid,uid:process.getuid(),noNewPrivileges:parent.NoNewPrivs,seccomp:parent.Seccomp,seccompFilters:parent.Seccomp_filters,effectiveCapabilities:parent.CapEff};assert.equal(parent.NoNewPrivs,'1');assert.match(parent.CapEff,/^0+$/);const cg=(await readFile('/proc/self/cgroup','utf8')).trim().split('0::')[1];assert.equal(cg,'/system.slice/cinenest-native-'+cfg.runId+'.service');const root='/sys/fs/cgroup'+cg;const cpu=(await readFile(root+'/cpu.max','utf8')).trim().split(/\\s+/).map(Number);assert.equal(cpu[0]/cpu[1],1);assert.equal((await readFile(root+'/memory.max','utf8')).trim(),'2147483648');assert.equal((await readFile(root+'/memory.swap.max','utf8')).trim(),'0');assert.equal((await readFile(root+'/pids.max','utf8')).trim(),'256');"""
    js=js.replace("else namespaceProbe={status:'UNAVAILABLE'};stage='sandbox-launch'","else throw new Error('Native namespace preflight unavailable');stage='sandbox-launch'")
    js=js.replace('environment={kernel:', 'environment={...environment,kernel:')
    return js.replace("const parent=status(await readFile('/proc/self/status','utf8'));", "const parent=status(await readFile('/proc/self/status','utf8'));"+proof)

def native_supervisor_admission():
    name='/system.slice/cinenest-native-'+os.environ['GITHUB_RUN_ID']+'-supervise.service'
    if os.getuid()==0 or Path('/proc/self/cgroup').read_text().strip()!='0::'+name:raise RuntimeError('Native bounded supervisor membership unverified')
    root=Path('/sys/fs/cgroup'+name);cpu=(root/'cpu.max').read_text().split()
    if len(cpu)!=2 or int(cpu[0])/int(cpu[1])!=.5 or (root/'memory.max').read_text().strip()!='1073741824' or (root/'memory.swap.max').read_text().strip()!='0' or (root/'pids.max').read_text().strip()!='128':raise RuntimeError('Native supervisor resource limits differ')
    return {'cpu':.5,'memoryBytes':1073741824,'swapBytes':0,'tasksMax':128,'membershipVerified':True}

def native_smoke():
    s=native_state();n=native_context();supervisor=native_supervisor_admission();path=native_owned_path(s)
    if s['consumed'] or time.time()-s['createdAtEpoch']>180:raise RuntimeError('Native smoke consumed or prospective preparation expired')
    s['consumed']=True;s['smoke']='IN_PROGRESS';s['startedEpoch']=s.get('startedEpoch',s['createdAtEpoch']);native_save(s);deadline=time.monotonic()+max(1,480-(time.time()-s['createdAtEpoch']));result={'status':'ERROR','stage':'preflight','supervisor':supervisor}
    try:
        result['resources']=native_resource_gate()
        if utility.run(['node','--version'])!='v24.22.0':raise RuntimeError('Native node pin differs')
        if not shutil.which('certutil'):
            utility.run(['sudo','-n','apt-get','update','-qq'],timeout=min(45,max(1,int(deadline-time.monotonic()))))
            utility.run(['sudo','-n','apt-get','install','-y','--no-install-recommends','libnss3-tools'],timeout=min(60,max(1,int(deadline-time.monotonic()))))
        result['nssPackages']=utility.run(['dpkg-query','-W','-f=${Package} ${Version}\n','libnss3-tools','libnss3','libnspr4'])
        module=hosted_packages(path/'tools/node_modules');binary=native_archive(path,n['browserArchive']['url'],n['browserArchive']['sha256'],deadline)
        import secrets
        env={'PATH':os.environ['PATH'],'HOME':str(path),'CINENEST_CUSTOMER_TLS_PASSWORD':secrets.token_hex(24)};tls=certificates(path,env)
        (tls/'smoke-ext').write_text('basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\nsubjectAltName=DNS:localhost\nsubjectKeyIdentifier=hash\nauthorityKeyIdentifier=keyid,issuer\n')
        utility.run(['openssl','x509','-req','-days','1','-sha256','-in',str(tls/'server.csr'),'-CA',str(tls/'ca.crt'),'-CAkey',str(tls/'ca.key'),'-CAcreateserial','-extfile',str(tls/'smoke-ext'),'-out',str(tls/'smoke.crt')])
        utility.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','1','-subj','/CN=localhost','-addext','subjectAltName=DNS:localhost','-keyout',str(tls/'untrusted.key'),'-out',str(tls/'untrusted.crt')])
        for f in tls.iterdir():f.chmod(0o600)
        home=hosted_nss(path,tls/'ca.crt');js=native_smoke_script()
        (path/'smoke.mjs').write_text(js)
        utility.private_json(path/'smoke-config.json',{'uid':os.getuid(),'runId':s['runId'],'binary':str(binary),'home':str(home),'playwrightModule':str(module),'validCert':str(tls/'smoke.crt'),'validKey':str(tls/'server.key'),'untrustedCert':str(tls/'untrusted.crt'),'untrustedKey':str(tls/'untrusted.key'),'result':str(path/'browser-smoke.json')})
        active=min(450,int(deadline-time.monotonic()))
        if shutil.disk_usage(ROOT).free<1024**3:raise RuntimeError('Native minimum disk reserve unavailable')
        if active<30:raise RuntimeError('Insufficient native active time; no browser launched')
        args=native_unit_args(path,active);proc=subprocess.run(args,capture_output=True,text=True,timeout=active+20);result['unitExitCode']=proc.returncode;result['unitDiagnostics']={'permissionDenied':any(x in proc.stderr for x in ['Permission denied','Operation not permitted']),'unsupportedProperty':'Unknown assignment' in proc.stderr or 'Unknown key' in proc.stderr,'rawTextIncluded':False}
        if (path/'browser-smoke.json').is_file():result.update(json.loads((path/'browser-smoke.json').read_text()))
        if proc.returncode or result.get('status')!='PASS':
            if not (path/'browser-smoke.json').is_file():result['stage']='NATIVE_UNIT_STARTUP_UNKNOWN'
            raise RuntimeError('Native sandbox/CA smoke failed; no retry or Staff execution')
    finally:
        result['secondsBeforeCleanup']=round(time.time()-s['startedEpoch'],3);s['result']=result;s['smoke']=result.get('status','ERROR');native_save(s)
    if result.get('status')!='PASS':raise RuntimeError('Native smoke incomplete')

def native_supervise():
    native_context();state=native_state();active=min(450,int(480-(time.time()-state['createdAtEpoch'])))
    if active<30 or time.time()-state['createdAtEpoch']>180:raise RuntimeError('Native preparation exceeded included session budget')
    keys=HOSTED_PUBLIC_ENV+['CINENEST_NATIVE_SMOKE','CINENEST_NATIVE_CONFLICTING_MODE','RUNNER_TEMP','PATH','HOME']
    args=['sudo','-n','systemd-run','--wait','--pipe','--collect','--unit=cinenest-native-'+os.environ['GITHUB_RUN_ID']+'-supervise','--uid='+str(os.getuid()),'--gid='+str(os.getgid()),'--working-directory='+str(ROOT),'--property=CPUQuota=50%','--property=MemoryMax=1G','--property=MemorySwapMax=0','--property=TasksMax=128','--property=RuntimeMaxSec='+str(active),'--property=TimeoutStopSec=15','--property=KillMode=control-group']
    args+=['--setenv='+k+'='+os.environ[k] for k in keys if os.environ.get(k)];args+=[sys.executable,str(Path(__file__).resolve()),'--native-inside-smoke']
    result=subprocess.run(args,timeout=active+20)
    if result.returncode:raise RuntimeError('Native bounded supervisor failed; no retry')


# Exact Owner-approved transfer of the existing, unused Staff reservation; not a new session.
NATIVE_STAFF_REQUEST='b19eec3739c905a2b2acebe5632ea8d8efe5e94f57b857548c9bbad33f93a18c'
FRESH_STAFF_REQUEST='b5b103327e272f20273703fb13974488fc798c261042a90f1cbe40f194103b5d'
def native_staff_completion(unit):
    h=unit.get('hostedQualification',{});f=h.get('nativeStaffCompletion',{});history=h.get('nativeStaffCompletionHistory',[])
    if len(history)!=1 or history[0].get('requestSha256')!='63e866e5f6aef95c452a80da5a55e5db0f15d94f933b1c0b5c3ed3d81cef3393' or history[0].get('sessionsConsumed')!=1 or hashlib.sha256(json.dumps(history[0],sort_keys=True,separators=(',',':')).encode()).hexdigest()!='62a066760f6dda3c4afd10dd2dee212488a9aac8c66f30a0ccdc3f628068759a':raise RuntimeError('Complete consumed Staff history changed or missing')
    prior=history[0].get('runtimeResult',{})
    if (h.get('conditionalStaffSessionsConsumed')!=1 or f.get('status')!='APPROVED' or not f.get('source')
        or f.get('requestSha256')!=FRESH_STAFF_REQUEST or f.get('parentRequestSha256')!=NATIVE_STAFF_REQUEST
        or f.get('sessionsAuthorized')!=1 or f.get('sessionsConsumed')!=0 or f.get('maximumSecondsIncludingCleanup')!=900
        or f.get('activeSeconds')!=660 or f.get('cleanupReserveSeconds')!=240 or f.get('preparationMaximumSeconds')!=1800
        or f.get('firstLaunchWithinSeconds')!=86400 or type(f.get('acceptedAtEpoch')) not in (float,int) or f['acceptedAtEpoch']<=0
        or f.get('previousRunId')!=46632492460 or f.get('previousReceiptSha256')!='176f8200ed80b6d6715f758f33dc90d57fda0f8598b1d739a6bd0a0a7fbc562a'
        or f.get('previousCompletionRequestSha256')!='63e866e5f6aef95c452a80da5a55e5db0f15d94f933b1c0b5c3ed3d81cef3393' or f.get('previousCompletionRecordSha256')!='62a066760f6dda3c4afd10dd2dee212488a9aac8c66f30a0ccdc3f628068759a'
        or prior.get('receiptSha256')!=f.get('previousReceiptSha256') or prior.get('status')!='FAIL' or prior.get('cleanup')!='PASS'
        or f.get('cloudSessions')!=0 or f.get('additionalSpending')!=0 or f.get('productionAuthorization')!='NONE'):
        raise RuntimeError('Exact unused fresh Staff completion and consumed parent failure required')
    return f

def native_staff_mode():return os.environ.get('CINENEST_STAFF_NATIVE')=='true'

def native_staff_admission(unit):
    h=unit.get('hostedQualification',{});a=h.get('nativeStaffPlacement',{});q=h.get('nativeBrowserQualification',{})
    if (a.get('status')!='APPROVED' or not a.get('source') or a.get('requestSha256')!=NATIVE_STAFF_REQUEST
        or a.get('runner')!='ubuntu-22.04' or a.get('placement')!='NATIVE_NONROOT' or a.get('sessionRequestSha256')!=HOSTED_REQUEST
        or a.get('maximumSecondsIncludingCleanup')!=900 or a.get('activeSeconds')!=660 or a.get('cleanupReserveSeconds')!=240
        or a.get('preparationMaximumSeconds')!=1800 or a.get('additionalStaffSessions')!=0 or a.get('additionalSpending')!=0
        or a.get('cloudSessions')!=0 or a.get('productionAuthorization')!='NONE' or h.get('conditionalStaffSessionsConsumed') not in (0,1)
        or a.get('qualifiedBrowserRunId')!=46590179533 or q.get('status')!='PASS' or q.get('runId')!=46590179533
        or q.get('receiptSha256')!='90ff0ddc58b486db1dedc247e0051abe8dc0e8494886f40e0d9df096dc0aaa3c'):
        raise RuntimeError('Exact qualified native Staff placement and unused original session required')
    if h.get('nativeStaffCompletion') is not None:native_staff_completion(unit)
    elif h.get('nativeStaffCompletionHistory') or h.get('conditionalStaffSessionsConsumed')!=0:raise RuntimeError('Original Staff session consumed; exact fresh authority required')
    pins=a.get('sourceFilesSha256',{})
    if set(pins)!={'.github/workflows/foundation.yml','scripts/verify-staff-oidc-e2e.py','scripts/test-staff-oidc-e2e.py','frontend/tests/staff-oidc-e2e.mjs','frontend/tests/staff-oidc.test.mjs'} or any(digest(ROOT/n)!=v for n,v in pins.items()):raise RuntimeError('Native Staff source drift')
    return a

def native_staff_tools_path(s):
    p=Path(s['nativeTools'])
    if p.parent!=Path('/tmp') or not p.name.startswith('cinenest-staff-tools-') or p.is_symlink() or p.stat().st_uid!=os.getuid() or p.stat().st_mode&0o077:raise RuntimeError('Unsafe native Staff artifact ownership')
    a=json.loads((p/'native-staff-owner.json').read_text())
    if a!={'runId':s['runId'],'sha':s['sha'],'requestSha256':NATIVE_STAFF_REQUEST}:raise RuntimeError('Native Staff artifact identity differs')
    return p

def native_staff_artifacts(s):
    p=native_staff_tools_path(s);b=p/'browsers/chromium-1234/chrome-linux64/chrome'
    if b.is_symlink() or digest(b)!=NATIVE_BINARY_SHA:raise RuntimeError('Native Staff pinned Chromium differs')
    if json.loads((p/'tools/node_modules/playwright/package.json').read_text())['version']!='1.62.1':raise RuntimeError('Native Staff Playwright differs')
    return p,b

def native_staff_tools():
    import tempfile
    s=hosted_state();native_staff_admission(source_admission())
    if s.get('nativeTools') or s.get('staffConsumed'):raise RuntimeError('Native Staff preparation cannot be repeated')
    resources=native_resource_gate()
    if os.environ.get('ImageVersion')!='20261122.372.1' or resources['kernel']!='6.8.0-1073-azure':raise RuntimeError('Qualified Ubuntu22 image/kernel drift; no runtime authorized')
    unit='cinenest-native-'+s['runId']
    check=subprocess.run(['systemctl','show',unit+'.service','-p','LoadState','-p','ActiveState','-p','SubState'],capture_output=True,text=True,timeout=10)
    before=dict(x.split('=',1) for x in check.stdout.splitlines() if '=' in x)
    if before!={'LoadState':'not-found','ActiveState':'inactive','SubState':'dead'}:raise RuntimeError('Native Staff unit name not verified unused')
    s['nativeBeforeUnit']=before
    p=Path(tempfile.mkdtemp(prefix='cinenest-staff-tools-',dir='/tmp'));p.chmod(0o700)
    utility.private_json(p/'native-staff-owner.json',{'runId':s['runId'],'sha':s['sha'],'requestSha256':NATIVE_STAFF_REQUEST})
    s['nativeTools']=str(p);hosted_save(s);deadline=time.monotonic()+400
    if utility.run(['node','--version'])!='v24.22.0':raise RuntimeError('Native Node differs')
    if not shutil.which('certutil'):
        utility.run(['sudo','-n','apt-get','update','-qq'],timeout=60)
        utility.run(['sudo','-n','apt-get','install','-y','--no-install-recommends','libnss3-tools'],timeout=90)
    module=hosted_packages(p/'tools/node_modules');native_archive(p,NATIVE_ARCHIVE['url'],NATIVE_ARCHIVE['sha256'],deadline)
    s['playwrightModule']=str(module);s['smoke']='PASS';s['smokeResult']={'status':'PASS_REUSED','qualifiedRunId':46590179533,'newSmokeExecuted':False};s['nativeResources']=resources
    native_staff_artifacts(s);hosted_save(s)
    with open(os.environ['GITHUB_OUTPUT'],'a') as f:f.write('staff_allowed=true\n')
    print('PASS pinned native Staff preparation; qualified browser evidence reused; Staff session UNUSED')

def native_staff_browser_args(path,s,env,home):
    p,b=native_staff_artifacts(s);active=min(450,660-int(time.time()-json.loads((path/'session-started.json').read_text())['epoch']))
    if active<30:raise RuntimeError('Insufficient Staff browser time; cleanup reserved')
    args=native_unit_args(path,active)
    args=[x.replace('--working-directory='+str(path),'--working-directory='+str(ROOT/'frontend')) for x in args]
    args=[x for x in args if not x.startswith('--property=ReadOnlyPaths=') and not x.startswith('--setenv=PLAYWRIGHT_BROWSERS_PATH=')]
    args=[x.replace('--setenv=PATH=/usr/bin:/bin','--setenv=PATH='+os.environ['PATH']) for x in args]
    args[-3:]=[shutil.which('node'),str(ROOT/'frontend/tests/staff-oidc-e2e.mjs')]
    args.insert(args.index(shutil.which('node')),'--property=ReadOnlyPaths='+str(p)+' '+str(ROOT/'frontend'))
    # PrivateTmp stays enabled; expose only the already approved owned inputs.
    args.insert(args.index(shutil.which('node')),'--property=BindPaths='+str(path))
    args.insert(args.index(shutil.which('node')),'--property=BindReadOnlyPaths='+str(p))
    allowed=['CINENEST_CUSTOMER_CONTROL_KEY','CINENEST_CUSTOMER_CA','CINENEST_CUSTOMER_TLS_CERT','CINENEST_CUSTOMER_TLS_KEY','CINENEST_STAFF_BROWSER_CONFIG','CINENEST_STAFF_OIDC_RUN','PLAYWRIGHT_MODULE_PATH','NODE_EXTRA_CA_CERTS','CINENEST_STAFF_BROWSER_PLACEMENT']
    env.update(PLAYWRIGHT_BROWSERS_PATH=str(p/'browsers'),CINENEST_STAFF_NATIVE_BINARY=str(b),CINENEST_STAFF_NATIVE_UNIT='cinenest-native-'+s['runId'],CINENEST_STAFF_NATIVE_HOME=str(home))
    allowed+=['PLAYWRIGHT_BROWSERS_PATH','CINENEST_STAFF_NATIVE_BINARY','CINENEST_STAFF_NATIVE_UNIT','CINENEST_STAFF_NATIVE_HOME']
    at=args.index(shutil.which('node'));args[at:at]=[sys.executable,str(Path(__file__).resolve()),'--unit-env-exec']
    return args,active

def native_staff_browser_child(path,env,home):
    s=hosted_state();args,active=native_staff_browser_args(path,s,env,home)
    ref=path/'native-browser-unit.json'
    utility.private_json(ref,{'unit':'cinenest-native-'+s['runId'],'runId':s['runId'],'sha':s['sha']})
    payload={k:v for k,v in env.items() if k in ['CINENEST_CUSTOMER_CONTROL_KEY','CINENEST_CUSTOMER_CA','CINENEST_CUSTOMER_TLS_CERT','CINENEST_CUSTOMER_TLS_KEY','CINENEST_STAFF_BROWSER_CONFIG','CINENEST_STAFF_OIDC_RUN','PLAYWRIGHT_MODULE_PATH','NODE_EXTRA_CA_CERTS','CINENEST_STAFF_BROWSER_PLACEMENT','PLAYWRIGHT_BROWSERS_PATH','CINENEST_STAFF_NATIVE_BINARY','CINENEST_STAFF_NATIVE_UNIT','CINENEST_STAFF_NATIVE_HOME']}
    try:
        result=subprocess.run(args,env=env,input=json.dumps(payload).encode(),timeout=active+20)
        utility.private_json(path/'native-browser-unit-result.json',{'status':'EXITED','exitCode':result.returncode,'runId':s['runId'],'sourceSha':s['sha']})
        return result.returncode
    except subprocess.TimeoutExpired:
        utility.private_json(path/'native-browser-unit-result.json',{'status':'TIMED_OUT','exitCode':None,'runId':s['runId'],'sourceSha':s['sha']})
        raise RuntimeError('Native Staff browser deadline expired; no retry')
    finally:native_staff_browser_cleanup(path)

def native_staff_browser_cleanup(path):
    ref=path/'native-browser-unit.json'
    if not ref.exists():return
    a=json.loads(ref.read_text());s=hosted_state();unit='cinenest-native-'+s['runId']
    if a!={'unit':unit,'runId':s['runId'],'sha':s['sha']}:raise RuntimeError('Native Staff cleanup identity differs')
    subprocess.run(['sudo','-n','systemctl','stop',unit],capture_output=True,timeout=20)
    state=subprocess.run(['sudo','-n','systemctl','show',unit,'--property=ActiveState','--value'],capture_output=True,text=True,timeout=10)
    if state.returncode==0 and state.stdout.strip() in ('inactive','failed'):pass
    elif state.returncode!=0 and ('could not be found' in state.stderr or 'not found' in state.stderr):pass
    else:raise RuntimeError('Native Staff browser absence unverified')
    ref.unlink()

def native_main(argument):
    native_context()
    if argument=='--native-source':native_source();return 0
    if argument=='--native-smoke':native_supervise();return 0
    if argument=='--native-inside-smoke':native_smoke();return 0
    if argument=='--native-cleanup':native_cleanup();return 0
    raise RuntimeError('No Staff or other native runtime mode authorized')

def unit_env_exec(arguments):
    import re
    group=Path('/proc/self/cgroup').read_text().strip()
    if os.getuid()==0 or not re.fullmatch(r'0::/system.slice/(?:cinenest-customer-credential-[A-Za-z0-9_-]+-worker-[a-z-]+|cinenest-native-[0-9]+)\.service',group):raise RuntimeError('Owned nonroot unit environment receiver required')
    raw=sys.stdin.buffer.read(65537)
    if len(raw)>65536:raise RuntimeError('Bounded unit environment exceeded')
    values=json.loads(raw)
    if not isinstance(values,dict) or any(not re.fullmatch('[A-Z][A-Z0-9_]*',k) or not isinstance(v,str) or '\x00' in v or k in ['GH_TOKEN','GITHUB_TOKEN','NODE_OPTIONS','LD_PRELOAD','LD_LIBRARY_PATH'] for k,v in values.items()):raise RuntimeError('Unit environment payload refused')
    allowed={str(ROOT/'backend/mvnw'),shutil.which('node'),shutil.which('npm')}
    if not arguments or arguments[0] not in allowed:raise RuntimeError('Unit execution target refused')
    os.environ.update(values)
    os.execvpe(arguments[0],arguments,dict(os.environ))

def main(argv=None):
    arguments=list(sys.argv[1:] if argv is None else argv)
    if arguments and arguments[0]=='--unit-env-exec':return unit_env_exec(arguments[1:])
    if arguments and arguments[0].startswith('--native-'):
        if len(arguments)!=1:raise RuntimeError('Exact native-only mode required')
        return native_main(arguments[0])
    if hosted_mode() and arguments==['--hosted-execute']:utility.MAX_SECONDS=900;utility.ACTIVE_SECONDS=660
    if '--execute' in arguments or ('--inside' in arguments and 'execute' in arguments):
        approved=session_authority();utility.MAX_SECONDS=approved['maximumSeconds'];utility.ACTIVE_SECONDS=utility.MAX_SECONDS-240
    if hosted_mode():utility.toolchain=hosted_toolchain
    if arguments and arguments[0].startswith('--hosted-'):
        if len(arguments)!=1:raise RuntimeError('Exact hosted mode required')
        return hosted_main(arguments[0])
    return utility.main(arguments)
if __name__=='__main__':raise SystemExit(main())
