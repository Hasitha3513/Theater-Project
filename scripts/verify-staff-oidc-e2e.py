"""Opt-in bounded local staff OIDC qualification; default performs no runtime action."""
from pathlib import Path
import hashlib,importlib.util,json,os,runpy,sys,time,shutil,subprocess,gc
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
REQUEST='3f7e57d16593cf5efbe6c92d62c5bfdbf6d7cdb867cfe2231311e82fe47e944e'
HELPER=ROOT/'scripts/verify-customer-credential.py'
HELPER_SHA='2c5a745dc3cd7be3aee1028aaf7a245425fa1d9f06c3812de020557f257bea34'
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
    if PH_ACTIVE_RELAY is not None:
        PH_ACTIVE_RELAY.authorize(evidence)
        config=json.loads((evidence/'database-ownership.json').read_text());port=int(config['port'])
        if config.get('transport')!='EXPLICIT_TEST_ADAPTER' or not 1<=port<=65535:raise RuntimeError('Relay TLS endpoint evidence differs')
        pdb_count('tlsConnections',2);valid=pdb_tls(port,evidence/'tls/ca.crt','localhost')
        if valid!='PASS':raise RuntimeError('Relay TLS validation failed')
        pdb_count('tlsConnections',2);invalid=pdb_tls(port,evidence/'tls/ca.crt','unapproved.invalid')
        if valid!='PASS' or invalid!='CERTIFICATE_REJECTED':raise RuntimeError('Relay TLS or hostname negative control failed')
        utility.private_json(evidence/'tls-readiness.json',{'status':'PASS','certificateAndHostnameVerified':True,'invalidHostnameRejected':True,'sqlExecuted':False,'plaintextFallback':False,'automaticRetry':False});return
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

def fixture_database_diagnostics(path):
    """Only fixed SQLSTATE/identifier/context enums leave the existing private XML."""
    import re,xml.etree.ElementTree as ET
    result={'databaseFailures':[],'rawTextIncluded':False}
    report=ROOT/'backend/target/surefire-reports/TEST-com.cinenest.StaffOidcJourneyIT.xml'
    if not report.is_file() or report.is_symlink() or report.stat().st_size>8*1024**2:return result
    states={'23514','23505','23503','23502','42501','42703','42P01','28P01','08001','08006','22001','22P02','42804','42704','57014','53400','53200'}
    names={'venue':'cinenest_rooms.venue','venue_operating_window':'cinenest_rooms.venue_operating_window','minimum_session_policy':'cinenest_rooms.minimum_session_policy','room':'cinenest_rooms.room','package':'cinenest_pricing.package','package_version':'cinenest_pricing.package_version','package_version_room':'cinenest_pricing.package_version_room','hold_policy':'cinenest_booking.hold_policy','inventory_block':'cinenest_booking.inventory_block','reservation_hold':'cinenest_booking.reservation_hold','trusted_bank_request':'cinenest_payments.trusted_bank_request','trusted_bank_booking':'cinenest_booking.trusted_bank_booking','access_grant':'cinenest_identity.access_grant'}
    tables={**names,**{v:v for v in names.values()}}
    constraints={'venue_code_check','room_code_check','reservation_hold_state_check','one_active_hold_per_owner','inventory_block_room_id_tstzrange_excl','venue_pkey','room_pkey','package_pkey','reservation_hold_pkey'}
    try:
        root=ET.parse(report).getroot()
        for failure in (list(root.iter('error'))+list(root.iter('failure')))[:4]:
            text=(failure.text or '')[:65536];message=failure.get('message','')[:65536];text=message+'\n'+text
            sql=sorted(set(re.findall(r'\bSQL(?: state|State)\s*(?:\[|:|=)?\s*([0-9A-Z]{5})(?![0-9A-Za-z])',text)))
            identifiers=re.findall(r'\b(?:relation|table)\s+["\x27]([a-z_][a-z0-9_.]{0,100})["\x27]',text)
            checks=re.findall(r'\bconstraint\s+["\x27]([a-z_][a-z0-9_]{0,100})["\x27]',text)
            frames=[int(x) for x in re.findall(r'com\.cinenest\.StaffOidcJourneyIT\.seedStaffWorkflows\(StaffOidcJourneyIT\.java:([0-9]{1,5})\)',text)]
            result['databaseFailures'].append({'sqlStates':[x for x in sql if x in states][:4] or ['UNKNOWN'],'tables':sorted({tables[x] for x in identifiers if x in tables})[:4],'constraints':sorted({x for x in checks if x in constraints})[:4],'operation':'SEED_STAFF_WORKFLOWS' if frames else 'UNKNOWN','fixtureLines':frames[:4]})
    except (OSError,ValueError,ET.ParseError):return {'databaseFailures':[],'rawTextIncluded':False}
    return result

def staff_result_diagnostics(path):
    import re,xml.etree.ElementTree as ET
    expected_groups=PART1_GROUPS if ph_combined_mode() else GROUPS
    summary={'browser':'UNKNOWN','groups':[],'junit':'UNKNOWN','rawTextIncluded':False}
    ref=path/'browser-results.json'
    if ref.is_file() and not ref.is_symlink() and ref.stat().st_size<=65536:
        try:
            a=json.loads(ref.read_text());summary['browser']=a.get('status') if a.get('status') in ['PASS','FAIL'] else'UNKNOWN'
            groups=a.get('groups',[])
            if isinstance(groups,list) and len(groups)<=len(expected_groups):
                for index,g in enumerate(groups):
                    if not isinstance(g,dict) or g.get('id')!=expected_groups[index] or g.get('status')!='PASS':break
                    summary['groups'].append({'id':g['id'],'status':'PASS'})
            summary['failedGroup']=a.get('failedGroup') if a.get('failedGroup') in expected_groups+['cleanup'] else'UNKNOWN'
            operations=['STAFF_FRONTEND_START','PRIVATE_TRUST_PREPARATION','SANDBOXED_BROWSER_LAUNCH','FIRST_BROWSER_CONTEXT','FIRST_HTTPS_NAVIGATION','UNAUTHENTICATED_SESSION_REQUEST']
            summary['operation']=a.get('operation') if a.get('operation') in operations else'UNKNOWN'
            codes=['ERR_CERT_AUTHORITY_INVALID','ERR_CERT_COMMON_NAME_INVALID','ERR_CONNECTION_REFUSED','ERR_NAME_NOT_RESOLVED','ERR_SSL_PROTOCOL_ERROR','SANDBOX_UNAVAILABLE','NAMESPACE_UNAVAILABLE','BROWSER_LAUNCH_FAILED','UNCLASSIFIED']
            summary['failureCode']=a.get('failureCode') if a.get('failureCode') in codes else'UNKNOWN'
            summary['failureKind']=a.get('failureKind') if a.get('failureKind') in ['AssertionError','TimeoutError','UNAVAILABLE'] else'UNKNOWN'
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
    broker=path/'broker-private.log'
    if broker.is_file() and not broker.is_symlink() and broker.stat().st_size<=2*1024**2:
        text=broker.read_text(errors='replace')[-65536:]
        fixed={'HOSTED_RECEIVER_DISPATCH_CONTEXT_REJECTED':'Exact hosted identity/ref/first-attempt context required','HOSTED_RECEIVER_MODE_REJECTED':'Unknown hosted successor mode refused','LEGACY_RECEIVER_CGROUP_REJECTED':'Owned nonroot unit environment receiver required','HOSTED_RECEIVER_CGROUP_REJECTED':'Hosted browser exact cgroup rejected','HOSTED_RECEIVER_LIMITS_REJECTED':'Hosted browser identity or limits rejected','HOSTED_RECEIVER_ENV_REJECTED':'Hosted browser environment rejected'}
        summary['browserReceiverCodes']=[k for k,v in fixed.items() if v in text]
        codes=['ERR_MODULE_NOT_FOUND','MODULE_NOT_FOUND','ENOENT','EACCES','ENOEXEC','EPERM','ECONNREFUSED','ERR_CERT_AUTHORITY_INVALID','ERR_CERT_COMMON_NAME_INVALID','AssertionError','TypeError','SyntaxError']
        summary['browserProcessCodes']=sorted(set(summary.get('browserProcessCodes',[])+[code for code in codes if re.search(r'\b'+code+r'\b',text)]))
        summary['browserFrames']=(summary.get('browserFrames',[])+[{'line':int(line),'column':int(col)} for line,col in re.findall(r'/tests/staff-oidc-e2e\.mjs:([0-9]{1,5}):([0-9]{1,5})',text)])[:4]
    summary.update(fixture_database_diagnostics(path))
    return summary

def stage_failure_diagnostics(log,code):
    # Fixed categories only: no raw build lines, URLs, environment values or paths.
    text=log.read_text(errors='replace')[-262144:]
    patterns={'MAVEN_DISTRIBUTION_FETCH':'Failed to fetch','MAVEN_DISTRIBUTION_CHECKSUM':'SHA-256 validation failed','JAVA_HOME_INVALID':'JAVA_HOME is not defined correctly','JAVA_NOT_FOUND':'java/javac command does not exist','DEPENDENCY_RESOLUTION':'DependencyResolutionException','PLUGIN_RESOLUTION':'PluginResolutionException','MAVEN_EXECUTION':'MojoExecutionException','TEST_FAILURE':'MojoFailureException','COMPILATION':'COMPILATION ERROR','COMPILER_MISSING':'No compiler is provided','PERMISSION_DENIED':'Permission denied','SYSTEMD_UNIT_FAILURE':'Failed to start transient service unit','SYSTEMD_ACCESS_DENIED':'Access denied','OUT_OF_MEMORY':'OutOfMemoryError','CONNECTION_TIMEOUT':'Connection timed out','NAME_RESOLUTION':'Could not resolve host','ARTIFACT_TRANSFER':'Could not transfer artifact','NO_TESTS':'No tests were executed','MAVEN_WRAPPER_CHECKSUM':'distributionSha256Sum','MAVEN_POM':'Non-resolvable parent POM','UNSUPPORTED_JAVA':'invalid target release','NETWORK_UNREACHABLE':'Network is unreachable','FILESYSTEM_READ_ONLY':'Read-only file system','WRAPPER_TEMP_CREATION':'cannot create temp dir'}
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
    public=set(HOSTED_PUBLIC_ENV+['PATH','HOME','JAVA_HOME','PLAYWRIGHT_MODULE_PATH','DOCKER_HOST','ImageOS','ImageVersion'])
    # sudo secure_path must not replace the pinned Node PATH. Secret values stay out of argv.
    return ['--setenv='+k+'='+v for k,v in env.items() if k in public and __import__('re').fullmatch('(?:[A-Z][A-Z0-9_]*|ImageOS|ImageVersion)',k)]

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
    receiver='--part1-hosted-browser-env' if env.get('CINENEST_STAFF_BROWSER_PLACEMENT')=='HOSTED_PART1' else '--unit-env-exec'
    at=args.index(shutil.which('node'));args[at:at]=[sys.executable,str(Path(__file__).resolve()),receiver]
    return args,active

def native_staff_browser_child(path,env,home):
    s=hosted_state();args,active=native_staff_browser_args(path,s,env,home)
    ref=path/'native-browser-unit.json'
    utility.private_json(ref,{'unit':'cinenest-native-'+s['runId'],'runId':s['runId'],'sha':s['sha']})
    payload={k:v for k,v in env.items() if k in ['CINENEST_CUSTOMER_CONTROL_KEY','CINENEST_CUSTOMER_CA','CINENEST_CUSTOMER_TLS_CERT','CINENEST_CUSTOMER_TLS_KEY','CINENEST_STAFF_BROWSER_CONFIG','CINENEST_STAFF_OIDC_RUN','PLAYWRIGHT_MODULE_PATH','NODE_EXTRA_CA_CERTS','CINENEST_STAFF_BROWSER_PLACEMENT','PLAYWRIGHT_BROWSERS_PATH','CINENEST_STAFF_NATIVE_BINARY','CINENEST_STAFF_NATIVE_UNIT','CINENEST_STAFF_NATIVE_HOME']}
    if env.get('CINENEST_STAFF_BROWSER_PLACEMENT')=='HOSTED_PART1':payload.update({k:env[k] for k in PH_PUBLIC if k in env})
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
    if arguments and arguments[0]=='--part1-hosted-browser-env':return ph_browser_env(arguments[1:])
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

# Exact separately approved Owner-local successor; historical hosted/local authority stays frozen.
PART1_REQUEST='4f9184e0b3f2fb29c603cad38ce9c3f07dce005c120b122684e99c398007c26e'
PART1_AMENDMENT='234ea4e98a0007e3dde95fa4931b3c1d30659afd05f2e9031d252e8c75c03fda'
def part1_admission():
    v=runpy.run_path(str(ROOT/'knowledge/execution/validate_execution.py'))
    errors=v['PL1_errors'](publication=False)
    if errors:raise RuntimeError('Exact Owner-local Staff admission unavailable')
    state=v['PL1_RECORD']
    if state['authority']['requestSha256']!=PART1_REQUEST or state['authority']['amendmentSha256']!=PART1_AMENDMENT:raise RuntimeError('Owner-local approval differs')
    return state

PART1_GROUPS=GROUPS[:5]+['staff-booking-list-detail-and-scope-denial','room-block-create-csrf-and-idempotent-audit','room-block-conflicts-preserve-reservation','availability-after-block-boundary-history-retained','pending-request-unfunded-database-truth']+GROUPS[5:]

def part1_fixture_sql_manifest(source,expected):
    import re
    if not isinstance(source,bytes) or hashlib.sha256(source).hexdigest()!=expected:raise RuntimeError('Exact Staff fixture SQL source drift')
    text=source.decode('utf-8');literals=[]
    for raw in re.findall(r'"(?:[^"\\]|\\.)*"',text):
        value=json.loads(raw)
        if re.match(r'^(SELECT(?: |\()|INSERT(?: |\()|UPDATE(?: |\()|DELETE |CREATE |GRANT |REVOKE )',value):literals.append(value)
    if not literals or 'GRANT ALL' in text or 'ON ALL TABLES' in text or 'ALTER DEFAULT PRIVILEGES' in text:raise RuntimeError('Broad or missing fixture SQL manifest')
    grants=[x for x in literals if re.match(r'^(SELECT|INSERT|UPDATE)\(',x)]
    if not grants:raise RuntimeError('Exact object/column grant manifest missing')
    return {'fixtureSha256':expected,'sqlLiterals':literals,'columnGrants':grants,'runtimeRole':'staff_oidc_runtime','runtimeSchemaDDL':False,'classification':'DISPOSABLE_SYNTHETIC_ONLY'}

def part1_marker():
    return Path('/home/hasitha-wijerathna/Documents/Theater Project/.cache/sql-staging-token-safety-20261122/source/.cache/staff-oidc-sessions')/PART1_REQUEST/'consumed.json'

def part1_local_policy_errors(facts):
    errors=[]
    if facts.get('uid',0)<=0:errors.append('NONROOT_OWNER_REQUIRED')
    if facts.get('availableScratchBytes',0)<5*1024**3:errors.append('SCRATCH_FLOOR')
    if facts.get('memAvailableBytes',0)<8*1024**3:errors.append('MEMORY_FLOOR')
    if facts.get('chromiumSha256')!=NATIVE_BINARY_SHA:errors.append('CHROMIUM_INTEGRITY')
    if facts.get('playwrightVersion')!='1.62.1':errors.append('PLAYWRIGHT_VERSION')
    if facts.get('usernsRestricted')!=0:errors.append('LOCAL_USER_NAMESPACE_POLICY_UNQUALIFIED')
    if facts.get('sessionConsumed') is not False:errors.append('SESSION_ALREADY_CONSUMED_OR_UNKNOWN')
    if facts.get('sandboxQualified') is not True:errors.append('SANDBOX_PROCESS_PROOF_REQUIRED')
    return errors

def part1_local_preflight():
    state=part1_admission();marker=part1_marker()
    frozen=state.get('fixtureSqlAdmission',{})
    source=(ROOT/SQL_INPUT).read_bytes()
    manifest=part1_fixture_sql_manifest(source,hashlib.sha256(source).hexdigest())
    manifest['migrations']={p.relative_to(ROOT).as_posix():digest(p) for p in sorted((ROOT/'backend/src/main/resources/db/migration').glob('V*.sql'))}
    if frozen.get('status')!='FROZEN_SOURCE_BOUND_RUNTIME_PREFLIGHT_REQUIRED' or frozen.get('parentOwnerRequestSha256')!=PART1_REQUEST or frozen.get('manifest')!=manifest or len(manifest['migrations'])!=48:raise RuntimeError('Exact source-bound fixture SQL admission missing or changed')
    if marker.is_symlink() or marker.parent.is_symlink():raise RuntimeError('Unsafe Owner-local session marker')
    binary=Path.home()/'.cache/ms-playwright/chromium-1234/chrome-linux64/chrome'
    module=Path(os.environ.get('PLAYWRIGHT_MODULE_PATH','/nonexistent'))
    version=json.loads((module/'package.json').read_text()).get('version') if (module/'package.json').is_file() else None
    policy=Path('/proc/sys/kernel/apparmor_restrict_unprivileged_userns')
    memory={k:int(v.split()[0])*1024 for k,v in (line.split(':',1) for line in Path('/proc/meminfo').read_text().splitlines()) if k=='MemAvailable'}
    facts={'uid':os.getuid(),'availableScratchBytes':shutil.disk_usage('/tmp').free,'memAvailableBytes':memory.get('MemAvailable',0),
      'chromiumSha256':digest(binary) if binary.is_file() and not binary.is_symlink() else None,
      'playwrightVersion':version,'usernsRestricted':int(policy.read_text().strip()) if policy.is_file() else None,'sessionConsumed':marker.exists(),
      'sandboxQualified':state.get('qualification',{}).get('ownerLocalSandboxProcessProof',{}).get('status')=='PASS'}
    proof=state.get('qualification',{}).get('ownerLocalSandboxProcessProof',{})
    boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip()
    facts['sandboxQualified']=bool(proof.get('status')=='PASS' and proof.get('sourcePin')==part1_pin()
        and proof.get('chromiumSha256')==facts['chromiumSha256'] and proof.get('ownerUid')==os.getuid()
        and proof.get('bootId')==boot and proof.get('noNewPrivs')==1 and proof.get('capEff')=='0'
        and proof.get('seccomp')==2 and proof.get('rendererNamespaceVerified') is True
        and proof.get('networkIsolationVerified') is True and proof.get('filesystemIsolationVerified') is True
        and isinstance(proof.get('verifiedAtEpoch'),(int,float)) and 0<=time.time()-proof['verifiedAtEpoch']<2700)
    errors=part1_local_policy_errors(facts)
    return {'status':'BLOCKED' if errors else 'PASS','errors':errors,'facts':facts,'sessionConsumed':False if not marker.exists() else True,
      'scope':'Read-only dependency/resource/sandbox preflight only; no browser,DB,app or provider request started'}

PART1_ORIGINAL_TOOLCHAIN=utility.toolchain

PART1_MAVEN=Path('/tmp/cinenest-maven-offline-s97dpt6d/tool/apache-maven-3.9.16/bin/mvn')
PART1_REPOSITORY=Path('/tmp/cinenest-maven-offline-s97dpt6d/repository')
PART1_CANONICAL_ROOT=Path('/home/hasitha-wijerathna/Documents/Theater Project/.cache/sql-staging-token-safety-20261122/source')
PART1_OPERATION=part1_marker().parent/'preparation.json'

def part1_pin():
    return hashlib.sha256(json.dumps(part1_admission()['sourceSha256'],sort_keys=True).encode()).hexdigest()

def part1_operation(path):
    path=utility.owned_path(path)
    if PART1_OPERATION.is_symlink() or not PART1_OPERATION.is_file() or PART1_OPERATION.stat().st_uid!=os.getuid() or PART1_OPERATION.stat().st_mode&0o077:raise RuntimeError('Private fixed preparation evidence required')
    state=json.loads(PART1_OPERATION.read_text())
    if state.get('requestSha256')!=PART1_REQUEST or state.get('path')!=str(path) or state.get('sourcePin')!=part1_pin() or not isinstance(state.get('startedEpoch'),(float,int)) or state.get('deadlineEpoch')!=state['startedEpoch']+2700 or not 0<=time.time()-state['startedEpoch']<2700:raise RuntimeError('Preparation source, path or time binding differs')
    return state

def part1_project(path):
    target=path/'source';target.mkdir(mode=0o700)
    names=utility.run(['git','ls-files','backend','frontend']).splitlines();pins={}
    for n in names:
        original=ROOT/n
        if original.is_symlink() or not original.is_file():raise RuntimeError('Unsafe task source projection')
        out=target/n;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(original,out);pins[n]=digest(original)
        if digest(out)!=pins[n]:raise RuntimeError('Projected source mismatch')
    (target/'backend/mvnw').chmod(0o700)
    deps=ROOT/'frontend/node_modules'
    if not deps.is_dir():raise RuntimeError('Locked cached frontend dependencies unavailable')
    (target/'frontend/node_modules').symlink_to(deps.resolve(),target_is_directory=True)
    utility.private_json(path/'projection.json',{'sourcePin':part1_pin(),'files':pins})
    return target

def part1_projection(path):
    state=json.loads((path/'projection.json').read_text())
    if state.get('sourcePin')!=part1_pin():raise RuntimeError('Projection authority drift')
    target=path/'source'
    for n,h in state['files'].items():
        p=target/n
        if p.is_symlink() or digest(p)!=h or digest(ROOT/n)!=h:raise RuntimeError('Projected input changed')
    return target

def part1_tools():
    tools=PART1_ORIGINAL_TOOLCHAIN()
    if not PART1_MAVEN.is_file() or not PART1_REPOSITORY.is_dir():raise RuntimeError('Verified offline Maven cache absent')
    text=utility.run([str(PART1_MAVEN),'--version'],env=dict(original_runtime_environment(),MAVEN_SKIP_RC='true'))
    if 'Apache Maven 3.9.16' not in text:raise RuntimeError('Pinned Maven differs')
    tools['mavenExecutableSha256']=digest(PART1_MAVEN)
    return tools

def part1_consume(path):
    op=part1_operation(path);marker=part1_marker()
    if time.time()>op['startedEpoch']+900 or op['deadlineEpoch']-time.time()<1800:raise RuntimeError('Preparation deadline exhausted; runtime and cleanup reserve protected')
    if any(x.is_symlink() for x in [marker.parent,marker.parent.parent,marker.parent.parent.parent]):raise RuntimeError('Unsafe canonical session custody')
    if part1_local_preflight()['status']!='PASS':raise RuntimeError('Fresh consume-time security/resource preflight failed')
    utility.private_json(marker,{'requestSha256':PART1_REQUEST,'amendmentSha256':PART1_AMENDMENT,'sourcePin':part1_pin(),'evidence':str(path),'epoch':time.time(),'maximumSecondsIncludingCleanup':1800})

def part1_sql(reference):
    p=Path(reference)
    if p.is_symlink() or not p.is_file() or p.stat().st_uid!=os.getuid() or p.stat().st_mode&0o077:raise RuntimeError('Private frozen SQL reference required')
    expected=part1_admission()['fixtureSqlAdmission']
    if json.loads(p.read_text())!=expected:raise RuntimeError('SQL reference differs from exact source-bound admission')
    return expected

def part1_environment(path=None):
    if path is None:path=Path(json.loads(PART1_OPERATION.read_text())['path'])
    path=utility.owned_path(path);home=path/'stage-home'
    if home.is_symlink():raise RuntimeError('Unsafe private runtime HOME')
    home.mkdir(mode=0o700,exist_ok=True)
    scratch=path/'tmp'
    if scratch.is_symlink():raise RuntimeError('Unsafe private temporary path')
    scratch.mkdir(mode=0o700,exist_ok=True)
    env=original_runtime_environment();env.update(HOME=str(home),TMPDIR=str(scratch),MAVEN_SKIP_RC='true')
    env.update(DOCKER_HOST='unix:///var/run/docker.sock',PLAYWRIGHT_MODULE_PATH=os.environ['PLAYWRIGHT_MODULE_PATH'],
      PLAYWRIGHT_BROWSERS_PATH=str(Path.home()/'.cache/ms-playwright'),CINENEST_STAFF_BROWSER_PLACEMENT='OWNER_LOCAL',
      CINENEST_STAFF_LOCAL_BINARY=str(Path.home()/'.cache/ms-playwright/chromium-1234/chrome-linux64/chrome'),
      CINENEST_STAFF_OWNER_UID=str(os.getuid()),CINENEST_STAFF_RUNTIME_PASSWORD=__import__('secrets').token_hex(24))
    return env

def part1_certificates(path,env):
    tls=certificates(path,env)
    env['HOME']=str(hosted_nss(path,tls/'ca.crt'))
    env['NODE_EXTRA_CA_CERTS']=str(tls/'ca.crt')
    return tls

def part1_worker_environment_errors(values):
    import re
    allowed=set('PATH HOME TMPDIR JAVA_HOME LANG LC_ALL DOCKER_HOST NEXT_TELEMETRY_DISABLED CINENEST_BUILD_CPUS UV_THREADPOOL_SIZE RAYON_NUM_THREADS PLAYWRIGHT_MODULE_PATH PLAYWRIGHT_BROWSERS_PATH CINENEST_STAFF_BROWSER_PLACEMENT CINENEST_STAFF_LOCAL_BINARY CINENEST_STAFF_OWNER_UID CINENEST_STAFF_RUNTIME_PASSWORD MAVEN_SKIP_RC MAVEN_OPTS XDG_RUNTIME_DIR DBUS_SESSION_BUS_ADDRESS CINENEST_STAFF_LOCAL_EVIDENCE CINENEST_STAFF_OIDC_RUN POSTGRES_PASSWORD CINENEST_CUSTOMER_TLS_PASSWORD CINENEST_CUSTOMER_RUN CINENEST_DB_USER CINENEST_NODE CINENEST_CUSTOMER_CONTROL_KEY CINENEST_DB_PASSWORD CINENEST_CUSTOMER_SQL_SHA256 CINENEST_CUSTOMER_TLS_P12 CINENEST_CUSTOMER_CA CINENEST_CUSTOMER_TLS_CERT CINENEST_CUSTOMER_TLS_KEY NODE_EXTRA_CA_CERTS CINENEST_DB_URL'.split())
    if not isinstance(values,dict):return ['ENVIRONMENT_SHAPE']
    if any(k not in allowed or not isinstance(v,str) or '\x00' in v for k,v in values.items()):return ['ENVIRONMENT_ALLOWLIST']
    if values.get('MAVEN_OPTS')!='-Xmx384m -XX:ActiveProcessorCount=2' or values.get('MAVEN_SKIP_RC')!='true':return ['TOOL_OPTION_INJECTION']
    if values.get('CINENEST_STAFF_BROWSER_PLACEMENT')!='OWNER_LOCAL':return ['PLACEMENT_SUBSTITUTION']
    return []

def part1_env_exec(arguments):
    import re
    group=Path('/proc/self/cgroup').read_text().strip()
    if os.getuid()==0 or not re.fullmatch(r'0::/user.slice/user-[0-9]+\.slice/user@[0-9]+\.service/app\.slice/cinenest-customer-credential-[A-Za-z0-9_-]+-worker-[a-z-]+\.service',group):raise RuntimeError('Exact nonroot Owner-local worker required')
    utility.bounded_group()
    status=dict(line.split(':',1) for line in Path('/proc/self/status').read_text().splitlines() if ':' in line)
    if status.get('NoNewPrivs','').strip()!='1' or status.get('Seccomp','').strip()!='2' or not __import__('re').fullmatch('0+',status.get('CapEff','').strip()):raise RuntimeError('Actual worker privilege/seccomp policy unavailable')
    raw=sys.stdin.buffer.read(65537)
    if len(raw)>65536:raise RuntimeError('Worker environment exceeds bound')
    env=json.loads(raw)
    if part1_worker_environment_errors(env):raise RuntimeError('Unsafe worker environment')
    path=utility.owned_path(env.get('CINENEST_STAFF_LOCAL_EVIDENCE','/invalid'));part1_operation(path)
    if env.get('CINENEST_STAFF_OIDC_RUN')!=str(path) or ('CINENEST_CUSTOMER_RUN' in env and env['CINENEST_CUSTOMER_RUN']!=str(path)):raise RuntimeError('Worker fixture path substitution')
    if 'CINENEST_DB_URL' in env and json.loads((path/'database-ownership.json').read_text()).get('jdbcUrl')!=env['CINENEST_DB_URL']:raise RuntimeError('Worker database target substitution')
    if not arguments or arguments[0] not in [str(PART1_MAVEN),shutil.which('npm')]:raise RuntimeError('Worker executable outside exact tooling')
    os.environ.update(env);os.execvpe(arguments[0],arguments,dict(os.environ))

def part1_stage(name,args,cwd,env,path,deadline):
    part1_operation(path);target=part1_projection(path)
    remaining=int(deadline-time.monotonic())
    if remaining<=0:raise RuntimeError('Local stage deadline exhausted')
    if name=='postgres-http-chromium':tls_readiness(path,deadline)
    env=dict(env);env.update(XDG_RUNTIME_DIR='/run/user/'+str(os.getuid()),DBUS_SESSION_BUS_ADDRESS='unix:path=/run/user/'+str(os.getuid())+'/bus',CINENEST_STAFF_LOCAL_EVIDENCE=str(path),CINENEST_STAFF_OIDC_RUN=str(path),MAVEN_OPTS='-Xmx384m -XX:ActiveProcessorCount=2')
    if args[0]=='./mvnw':args=[str(PART1_MAVEN),'-Dmaven.repo.local='+str(PART1_REPOSITORY),'-DargLine=-Xmx1024m -XX:ActiveProcessorCount=2 -Djava.io.tmpdir='+str(path/'tmp'),*args[1:]];work=target/'backend'
    elif args[0]=='npm':args=[shutil.which('npm'),*args[1:]];work=target/'frontend'
    else:raise RuntimeError('Unsupported local qualification stage')
    unit=path.name+'-worker-'+name;utility.private_json(path/'active-worker.json',{'unit':unit})
    command=['systemd-run','--user','--wait','--pipe','--collect','--unit='+unit,'--working-directory='+str(work),
      '--property=CPUQuota=150%','--property=MemoryMax=5G','--property=MemorySwapMax=0','--property=TasksMax=768',
      '--property=RuntimeMaxSec='+str(remaining),'--property=TimeoutStopSec=10','--property=KillMode=control-group',
      '--property=NoNewPrivileges=yes','--property=CapabilityBoundingSet=','--property=ProtectSystem=strict',
      '--property=PrivateDevices=yes','--property=SystemCallArchitectures=native','--property=SystemCallFilter=~@keyring @reboot @swap',
      '--property=InaccessiblePaths=-/home/hasitha-wijerathna/.local/share/cinenest/owner-keys -/home/hasitha-wijerathna/.config/gcloud -/home/hasitha-wijerathna/.aws -/home/hasitha-wijerathna/.ssh',
      '--property=ReadWritePaths='+str(path),'--property=IPAddressDeny=any','--property=IPAddressAllow=localhost']
    command+=unit_environment({k:env[k] for k in ['PATH','JAVA_HOME','HOME'] if k in env})
    command += [sys.executable,str(Path(__file__).resolve()),'--part1-env-exec',*args]
    try:
        with os.fdopen(os.open(path/(name+'.log'),os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'w') as out:
            result=subprocess.run(command,cwd=work,env=env,input=json.dumps(env).encode(),stdout=out,stderr=subprocess.STDOUT,timeout=remaining+15)
        if result.returncode:raise RuntimeError('Owner-local '+name+' failed; sanitized closeout required')
    finally:
        subprocess.run(['systemctl','--user','stop',unit],capture_output=True,timeout=15)
        check=subprocess.run(['systemctl','--user','show',unit,'--property=LoadState','--property=ActiveState'],capture_output=True,text=True,timeout=10)
        info=dict(line.split('=',1) for line in check.stdout.splitlines() if '=' in line)
        absent=(check.returncode==0 and (info.get('LoadState')=='not-found' or info.get('ActiveState') in ('inactive','failed')))
        absent=absent or (check.returncode!=0 and any(x in check.stderr.lower() for x in ['could not be found','not found']))
        if not absent:raise RuntimeError('Owner-local worker stop unverified; owned reference retained')
        (path/'active-worker.json').unlink(missing_ok=True)

def part1_cleanup(path):
    path=utility.owned_path(path)
    if PART1_OPERATION.is_symlink() or not PART1_OPERATION.is_file() or PART1_OPERATION.stat().st_uid!=os.getuid() or PART1_OPERATION.stat().st_mode&0o077:raise RuntimeError('Cleanup canonical custody unavailable')
    op=json.loads(PART1_OPERATION.read_text())
    if op.get('requestSha256')!=PART1_REQUEST or op.get('path')!=str(path):raise RuntimeError('Cleanup cannot target another session')
    ref=path/'active-worker.json'
    if ref.exists():
        if ref.is_symlink():raise RuntimeError('Unsafe worker cleanup reference')
        unit=json.loads(ref.read_text())['unit']
        if not __import__('re').fullmatch(__import__('re').escape(path.name)+r'-worker-[a-z-]+',unit):raise RuntimeError('Foreign worker cleanup denied')
        subprocess.run(['systemctl','--user','stop',unit],capture_output=True,timeout=15)
        check=subprocess.run(['systemctl','--user','show',unit,'--property=LoadState','--property=ActiveState'],capture_output=True,text=True,timeout=10)
        info=dict(line.split('=',1) for line in check.stdout.splitlines() if '=' in line)
        absent=(check.returncode==0 and (info.get('LoadState')=='not-found' or info.get('ActiveState') in ('inactive','failed')))
        absent=absent or (check.returncode!=0 and any(x in check.stderr.lower() for x in ['could not be found','not found']))
        if not absent:raise RuntimeError('Application worker cleanup unverified; database preserved')
        ref.unlink()
    cleanup(path)
    for name in ['source','stage-home','browser-home','tmp','tls']:
        owned=path/name
        if owned.is_symlink():raise RuntimeError('Unsafe local disposable cleanup path')
        if owned.is_dir():shutil.rmtree(owned)

def part1_prepare(path):
    utility.bounded_group();utility.supervision_group(path,'prepare');op=part1_operation(path)
    if time.time()>=op['startedEpoch']+900:raise RuntimeError('Preparation time exhausted')
    tools=part1_tools();env=part1_environment();end=time.monotonic()+min(850,op['startedEpoch']+900-time.time())
    part1_stage('backend-compile',['./mvnw','-o','-B','test-compile'],ROOT/'backend',env,path,end)
    part1_stage('frontend-build',['npm','run','build'],ROOT/'frontend',env,path,end)
    utility.private_json(path/'prepared.json',{'sourceSha256':part1_pin(),'toolchain':tools,'runtimeStarted':False})

def part1_reports(path,started):
    import xml.etree.ElementTree as ET
    p=part1_projection(path)/'backend/target/surefire-reports/TEST-com.cinenest.StaffOidcJourneyIT.xml'
    if not p.is_file() or p.is_symlink() or p.stat().st_mtime<started-2:raise RuntimeError('Fresh current Staff test report required')
    root=ET.parse(p).getroot();counts={n:int(root.attrib[n]) for n in ['tests','failures','errors','skipped']}
    if root.attrib.get('name')!='com.cinenest.StaffOidcJourneyIT' or counts['tests']<1 or counts['failures'] or counts['errors'] or counts['skipped'] or len(root.findall('testcase'))!=counts['tests'] or any(root.findall('.//'+n) for n in ['failure','error','skipped']):raise RuntimeError('Incomplete or unsuccessful Staff report')
    return {'StaffOidcJourneyIT':counts}

def part1_configure(path):
    utility.source_admission=part1_admission;utility.source_pin=part1_pin;utility.sql_admission=part1_sql
    utility.consume_session=part1_consume;utility.runtime_environment=lambda:part1_environment(path)
    utility.toolchain=part1_tools;utility.stage=part1_stage;utility.certificates=part1_certificates
    utility.verify_reports=lambda started:part1_reports(path,started)
    utility.BROWSER_GROUPS=PART1_GROUPS;utility.PG_TESTS='StaffOidcJourneyIT';utility.MAX_SECONDS=1800;utility.ACTIVE_SECONDS=1560

def part1_supervise(phase,path):
    op=part1_operation(path);seconds=min(900,op['startedEpoch']+900-time.time()) if phase=='prepare' else min(1800,op['deadlineEpoch']-time.time())
    if seconds<=240:raise RuntimeError('Cleanup reserve unavailable')
    active=min(780,seconds-120) if phase=='prepare' else min(1560,seconds-240)
    command=['systemd-run','--user','--wait','--pipe','--collect','--unit='+path.name+'-'+phase,
      '--working-directory='+str(ROOT),'--property=CPUQuota=50%','--property=MemoryMax=1G','--property=MemorySwapMax=0',
      '--property=TasksMax=256','--property=RuntimeMaxSec='+str(int(active)),'--property=TimeoutStopSec=60',
      '--property=KillMode=control-group','--property=NoNewPrivileges=yes']
    if phase=='execute':command+=['--property=ExecStopPost='+sys.executable+' "'+str(Path(__file__).resolve())+'" --part1-cleanup "'+str(path)+'"']
    command+=unit_environment({k:os.environ[k] for k in ['JAVA_HOME','PATH','HOME','PLAYWRIGHT_MODULE_PATH','DOCKER_HOST','XDG_RUNTIME_DIR','DBUS_SESSION_BUS_ADDRESS'] if k in os.environ})
    command += [sys.executable,str(Path(__file__).resolve()),'--part1-inside',phase,str(path)]
    result=subprocess.run(command,timeout=seconds if phase=='prepare' else seconds-120)
    if result.returncode:raise RuntimeError('Owner-local '+phase+' failed; no automatic restart')

def part1_run():
    state=part1_admission();preflight=part1_local_preflight()
    if preflight['status']!='PASS':raise RuntimeError('Mandatory Owner-local preflight blocked; session unused')
    if ROOT.resolve()!=PART1_CANONICAL_ROOT or PART1_OPERATION.exists() or part1_marker().exists():raise RuntimeError('Canonical one-time source/session unavailable')
    part1_tools();path=utility.new_evidence();started=time.time()
    PART1_OPERATION.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    if PART1_OPERATION.parent.is_symlink():raise RuntimeError('Unsafe canonical preparation directory')
    utility.private_json(PART1_OPERATION,{'requestSha256':PART1_REQUEST,'sourcePin':part1_pin(),'path':str(path),'startedEpoch':started,'deadlineEpoch':started+2700})
    try:
        part1_project(path);part1_supervise('prepare',path)
        if part1_local_preflight()['status']!='PASS':raise RuntimeError('Fresh pre-runtime policy changed; session unused')
        utility.private_json(path/'sql-approved.json',state['fixtureSqlAdmission'])
        part1_supervise('execute',path)
    finally:
        # No global cleanup or retry; only the owned path and recorded resource IDs.
        part1_cleanup(path)

def part1_main(arguments):
    if arguments==['--part1-local-preflight']:
        result=part1_local_preflight();print(json.dumps(result,sort_keys=True));return 0 if result['status']=='PASS' else 2
    if arguments==['--part1-run']:part1_run();return 0
    if arguments and arguments[0]=='--part1-env-exec':return part1_env_exec(arguments[1:])
    if len(arguments)==2 and arguments[0]=='--part1-cleanup':part1_admission();part1_cleanup(utility.owned_path(arguments[1]));return 0
    if len(arguments)==3 and arguments[0]=='--part1-inside' and arguments[1] in ['prepare','execute']:
        path=utility.owned_path(arguments[2]);part1_operation(path);part1_configure(path)
        if arguments[1]=='prepare':part1_prepare(path)
        else:utility.execute(path,str(path/'sql-approved.json'))
        return 0
    if arguments and arguments[0].startswith('--part1-'):raise RuntimeError('Unknown Owner-local mode refused')
    return main(arguments)
# Independently Owner-approved hosted successor. Never rearms historical/local sessions.
PH_REQUEST='2371c365eb90aad8e795106fb9069153e83e1514c66ad2ee1766998b17f07570'
PH_BRANCH='codex/part1-staff-hosted-20261209'
PH_STATE=ROOT/'.cache/part1-staff-hosted-state.json'
PHT_REQUEST='d19b159082bda4205a25c4cdd897a03f56f95544034d873a21ece4298f4cf139'
def ph_tooling():return os.environ.get('CINENEST_PART1_TOOLING_ONLY')=='true'
def ph_request():return RELAY_RUNTIME_REQUEST if ph_combined_mode() else PDB_REQUEST if ph_db_only() else PHT_REQUEST if ph_tooling() else PH_REQUEST
def ph_admission():
    v=runpy.run_path(str(ROOT/'knowledge/execution/validate_execution.py'))
    if v['PH_errors']():raise RuntimeError('Exact hosted successor source admission unavailable')
    state=v['PH_RECORD']
    if ph_combined_mode():
        if v['TRANSPORT_runtime_errors']():raise RuntimeError('Combined hosted authority missing, expired or consumed')
        return dict(state,fixtureSqlAdmission=state.get('effectiveFixtureSqlAdmission',state['fixtureSqlAdmission']))
    if state.get('qualification',{}).get('sourceTests')!='PASS' or state.get('qualification',{}).get('securityReview')!='PASS':raise RuntimeError('Hosted reviewed source qualification incomplete')
    if ph_db_only():
        db=state.get('databaseProjectionVerificationAttempt',{})
        if db.get('status')!='READY' or db.get('requestSha256')!=PDB_REQUEST or db.get('attemptsConsumed')!=0 or db.get('mode')!='DB_ONLY_NO_APPLICATION':raise RuntimeError('DB-only diagnostic authority missing or consumed')
        prep=state.get('qualification',{}).get('databaseEndpointDiagnosticPreparation',{})
        if prep.get('result')!='PASS' or prep.get('securityReview')!='PASS':raise RuntimeError('DB-only source preparation unqualified')
        prior=state.get('qualification',{}).get('previousCleanupReconciliation',{})
        if prior.get('classification')!='CLEANUP_NOT_VERIFIABLE' or prior.get('containment')!='PASS_JOB_LOCAL_EPHEMERAL_VM_PROVIDER_DECOMMISSION_POLICY' or prior.get('historicalCleanup')!='FAIL':raise RuntimeError('Previous DB cleanup containment unavailable')
        return state
    if ph_tooling():
        tooling=state.get('correctedToolingVerificationAttempt',{})
        if tooling.get('status')!='READY' or tooling.get('requestSha256')!=PHT_REQUEST or tooling.get('attemptsConsumed')!=0:raise RuntimeError('Tooling-only authority missing or consumed')
        return state
    fresh=state.get('staffImageContextVerificationAttempt',{})
    if (fresh.get('status')!='READY' or fresh.get('requestSha256')!=PH_REQUEST or fresh.get('attemptsConsumed')!=0 or fresh.get('qualifiedToolingRunId')!=48464582666):raise RuntimeError('Staff request missing or consumed; fresh exact authority required')
    proof=state.get('qualification',{}).get('correctedToolingVerificationRun',{})
    if proof.get('id')!=48464582666 or proof.get('status')!='PASS' or proof.get('cleanup')!='PASS':raise RuntimeError('Qualified tooling evidence missing')
    return state
def ph_context(env=None,head=None):
    import re
    e=os.environ if env is None else env
    expected=e.get('CINENEST_PART1_EXPECTED_SHA','')
    if any(e.get(k,'false') not in ['true','false'] for k in ['CINENEST_PART1_TOOLING_ONLY','CINENEST_PART1_DB_ONLY']) or (e.get('CINENEST_PART1_TOOLING_ONLY')=='true' and e.get('CINENEST_PART1_DB_ONLY')=='true'):raise RuntimeError('Unknown or conflicting hosted mode')
    fixed={'GITHUB_ACTIONS':'true','RUNNER_ENVIRONMENT':'github-hosted','GITHUB_REPOSITORY':'Hasitha3513/Theater-Project','GITHUB_EVENT_NAME':'workflow_dispatch','GITHUB_RUN_ATTEMPT':'1','GITHUB_ACTOR':'Hasitha3513','GITHUB_TRIGGERING_ACTOR':'Hasitha3513','GITHUB_REF':'refs/heads/'+PH_BRANCH,'CINENEST_PART1_HOSTED_REQUEST':ph_request()}
    if any(e.get(k)!=v for k,v in fixed.items()) or not re.fullmatch('[a-f0-9]{40}',expected) or expected!=e.get('GITHUB_SHA') or not re.fullmatch('[0-9]+',e.get('GITHUB_RUN_ID','')):raise RuntimeError('Exact hosted identity/ref/first-attempt context required')
    if (utility.run(['git','rev-parse','HEAD']) if head is None else head)!=expected:raise RuntimeError('Hosted exact checkout differs')
    return ph_admission()
def ph_save(s):
    if PH_STATE.is_symlink() or not PH_STATE.is_file() or PH_STATE.stat().st_uid!=os.getuid() or PH_STATE.stat().st_mode&0o077:raise RuntimeError('Private hosted state required')
    old=json.loads(PH_STATE.read_text())
    if any(old.get(k)!=s.get(k) for k in ['requestSha256','runId','sha','createdAtEpoch','path']):raise RuntimeError('Hosted state identity drift')
    temp=PH_STATE.with_suffix('.new');utility.private_json(temp,s);os.replace(temp,PH_STATE)
def ph_state():
    ph_context()
    if PH_STATE.is_symlink() or not PH_STATE.is_file() or PH_STATE.stat().st_uid!=os.getuid() or PH_STATE.stat().st_mode&0o077:raise RuntimeError('Private hosted reservation missing')
    s=json.loads(PH_STATE.read_text())
    if s.get('requestSha256')!=ph_request() or s.get('runId')!=os.environ['GITHUB_RUN_ID'] or s.get('sha')!=os.environ['GITHUB_SHA']:raise RuntimeError('Hosted reservation mismatch')
    return s
def ph_budget(s,reserve=120):
    elapsed=time.time()-s['createdAtEpoch']
    if elapsed<0:raise RuntimeError('Hosted clock/state moved into future')
    remaining=(1200 if ph_db_only() else 2700)-elapsed
    if remaining<=reserve:raise RuntimeError('Hosted total duration/cleanup reserve exhausted')
    return remaining-reserve
def ph_source():
    import urllib.request
    ph_context()
    if PH_STATE.exists():raise RuntimeError('Hosted session already reserved')
    # Durable first-run accounting for this exact source; prior consumed sources stay closed.
    token=os.environ.get('GH_TOKEN')
    if not token:raise RuntimeError('Read-only Actions history token required')
    headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'}
    url='https://api.github.com/repos/Hasitha3513/Theater-Project/actions/workflows/foundation.yml/runs?event=workflow_dispatch&branch='+PH_BRANCH+'&head_sha='+os.environ['GITHUB_SHA']+'&per_page=100'
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*a,**k):return None
    opener=urllib.request.build_opener(NoRedirect())
    if ph_combined_mode():ph_combined_ci(opener,headers)
    with opener.open(urllib.request.Request(url,headers=headers),timeout=15) as response:history=json.load(response)
    if history.get('total_count')!=1 or len(history.get('workflow_runs',[]))!=1 or str(history['workflow_runs'][0]['id'])!=os.environ['GITHUB_RUN_ID'] or history['workflow_runs'][0].get('head_sha')!=os.environ['GITHUB_SHA'] or history['workflow_runs'][0].get('head_branch')!=PH_BRANCH:raise RuntimeError('Dedicated hosted request already dispatched or history ambiguous')
    branch_url='https://api.github.com/repos/Hasitha3513/Theater-Project/actions/workflows/foundation.yml/runs?event=workflow_dispatch&branch='+PH_BRANCH+'&per_page=100'
    with opener.open(urllib.request.Request(branch_url,headers=headers),timeout=15) as response:branch_history=json.load(response)
    ph_history(branch_history,os.environ['GITHUB_RUN_ID'],os.environ['GITHUB_SHA'])
    with opener.open(urllib.request.Request('https://api.github.com/repos/Hasitha3513/Theater-Project',headers=headers),timeout=15) as response:repo=json.load(response)
    if repo.get('private') is not False or repo.get('visibility')!='public':raise RuntimeError('Zero-spending public standard-runner condition failed')
    path=utility.new_evidence();PH_STATE.parent.mkdir(mode=0o700,exist_ok=True)
    utility.private_json(PH_STATE,{'requestSha256':ph_request(),'runId':os.environ['GITHUB_RUN_ID'],'sha':os.environ['GITHUB_SHA'],'createdAtEpoch':time.time(),'path':str(path),'consumed':False,'smoke':'NOT_RUN','staff':'NOT_RUN','cleanup':'NOT_RUN','initialImages':{utility.IMAGE:hosted_image_present(utility.IMAGE)}})
    print('PASS distinct hosted reservation; original local session untouched')
def ph_history(history,run_id,sha):
    if ph_combined_mode():return ph_combined_history(history,run_id,sha)
    rows=history.get('workflow_runs',[])
    if ph_db_only():
        ids={48343723272:('81219eaee4f51e338a474bb71e3864d87cdf44e8','failure'),48446589825:('00d48f9ac59b042024fb08143c339e95b0cd4d34','failure'),48459225727:('19978cd07e3f072e65476e709d5dc5e786a995b3','failure'),48464582666:('3bbab9e9318656a52e0ec6d1a2f107b0db7ebe53','success'),48473392685:('2368f53a65c1e44e9c9143ec09a1e53b816a7704','failure'),48478963143:('7456ce68f3f39fdc96088afb26e210674817ccdd','failure'),48486981713:('cb3cacbe7781f0e261f4b13818989e4a6931fbbc','failure'),48495930579:('e60871b9d8877cb247e9c934c040eed9eccc733b','failure'),int(run_id):(sha,None)}
        if history.get('total_count')!=9 or len(rows)!=9 or {x.get('id') for x in rows}!=set(ids):raise RuntimeError('DB diagnostic already dispatched or history ambiguous')
        if any(x.get('head_sha')!=ids[x['id']][0] or x.get('head_branch')!=PH_BRANCH or (x['id']!=int(run_id) and x.get('conclusion')!=ids[x['id']][1]) for x in rows):raise RuntimeError('DB diagnostic consumed/current source history differs')
        return
    if ph_tooling():
        ids={48343723272:'81219eaee4f51e338a474bb71e3864d87cdf44e8',48446589825:'00d48f9ac59b042024fb08143c339e95b0cd4d34',48459225727:'19978cd07e3f072e65476e709d5dc5e786a995b3',int(run_id):sha}
        if history.get('total_count')!=4 or len(rows)!=4 or {x.get('id') for x in rows}!=set(ids):raise RuntimeError('Tooling-only attempt already dispatched or history ambiguous')
        if any(x.get('head_sha')!=ids[x['id']] or x.get('head_branch')!=PH_BRANCH or (x['id']!=int(run_id) and x.get('conclusion')!='failure') for x in rows):raise RuntimeError('Tooling-only consumed/current source history differs')
        return
    ids={48343723272:('81219eaee4f51e338a474bb71e3864d87cdf44e8','failure'),48446589825:('00d48f9ac59b042024fb08143c339e95b0cd4d34','failure'),48459225727:('19978cd07e3f072e65476e709d5dc5e786a995b3','failure'),48464582666:('3bbab9e9318656a52e0ec6d1a2f107b0db7ebe53','success'),48473392685:('2368f53a65c1e44e9c9143ec09a1e53b816a7704','failure'),int(run_id):(sha,None)}
    if history.get('total_count')!=6 or len(rows)!=6 or {x.get('id') for x in rows}!=set(ids):raise RuntimeError('Staff attempt already dispatched or branch history ambiguous')
    if any(x.get('head_sha')!=ids[x['id']][0] or x.get('head_branch')!=PH_BRANCH or (x['id']!=int(run_id) and x.get('conclusion')!=ids[x['id']][1]) for x in rows):raise RuntimeError('Consumed or current hosted source history mismatch')

def ph_resources():
    facts=native_resource_gate()
    if facts['memAvailableKiB']*1024<8589934592:raise RuntimeError('Actual available RAM below8GiB')
    facts.update(imageOS=os.environ.get('ImageOS','UNKNOWN'),imageVersion=os.environ.get('ImageVersion','UNKNOWN'))
    if facts['imageOS']!='ubuntu22' or facts['apparmor']!='Y':raise RuntimeError('Actual Ubuntu22/AppArmor environment unavailable')
    return facts
def ph_tools():
    s=ph_state();ph_budget(s);s['resources']=ph_resources();ph_save(s)
    path=utility.owned_path(s['path']);tools=path/'tools-stage';tools.mkdir(mode=0o700)
    # No package-manager/system changes: required NSS tools must already exist.
    if not shutil.which('certutil'):raise RuntimeError('Existing NSS trust tool unavailable; no unapproved apt installation')
    if utility.run(['node','--version'])!='v24.22.0' or utility.run(['npm','--version'])!='11.19.1':raise RuntimeError('Pinned Node/npm mismatch')
    module=hosted_packages(tools/'tools/node_modules');binary=native_archive(tools,NATIVE_ARCHIVE['url'],NATIVE_ARCHIVE['sha256'],time.monotonic()+min(120,ph_budget(s)))
    if digest(binary)!=NATIVE_BINARY_SHA:raise RuntimeError('Pinned Chromium differs')
    s.update(nativeTools=str(tools),playwrightModule=str(module));ph_save(s)
    env=dict(original_runtime_environment(),HOME=str(tools),CINENEST_CUSTOMER_TLS_PASSWORD=__import__('secrets').token_hex(24))
    tls=certificates(tools,env)
    (tls/'smoke-ext').write_text('basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\nsubjectAltName=DNS:localhost\nsubjectKeyIdentifier=hash\nauthorityKeyIdentifier=keyid,issuer\n')
    utility.run(['openssl','x509','-req','-days','1','-sha256','-in',str(tls/'server.csr'),'-CA',str(tls/'ca.crt'),'-CAkey',str(tls/'ca.key'),'-CAcreateserial','-extfile',str(tls/'smoke-ext'),'-out',str(tls/'smoke.crt')])
    utility.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','1','-subj','/CN=localhost','-addext','subjectAltName=DNS:localhost','-keyout',str(tls/'untrusted.key'),'-out',str(tls/'untrusted.crt')])
    home=hosted_nss(tools,tls/'ca.crt');smoke_script=native_smoke_script().replace("'/system.slice/cinenest-native-'","'/cinenest.slice/cinenest-part1.slice/cinenest-part1-'+cfg.runId+'.slice/cinenest-native-'");(tools/'smoke.mjs').write_text(smoke_script)
    utility.private_json(tools/'smoke-config.json',{'uid':os.getuid(),'runId':s['runId'],'binary':str(binary),'home':str(home),'playwrightModule':str(module),'validCert':str(tls/'smoke.crt'),'validKey':str(tls/'server.key'),'untrustedCert':str(tls/'untrusted.crt'),'untrustedKey':str(tls/'untrusted.key'),'result':str(tools/'browser-smoke.json')})
    result=subprocess.run(native_unit_args(tools,min(300,int(ph_budget(s)))),capture_output=True,timeout=min(330,ph_budget(s)))
    smoke=json.loads((tools/'browser-smoke.json').read_text()) if (tools/'browser-smoke.json').is_file() else {'status':'FAIL','stage':'NO_SANITIZED_BROWSER_RESULT'}
    s['smokeResult']=smoke;s['smoke']='PASS' if result.returncode==0 and smoke.get('status')=='PASS' else'FAIL';ph_save(s)
    subprocess.run(['sudo','-n','systemctl','stop','cinenest-native-'+s['runId']],capture_output=True,timeout=20)
    if s['smoke']!='PASS':raise RuntimeError('Actual sandbox/strictTLS smoke failed; no app or DB runtime')
    print('PASS actual nonroot Chromium sandbox and strict private-CA negative controls')
def ph_native_artifacts(s):
    p=Path(s['nativeTools']);root=utility.owned_path(s['path'])
    if p!=root/'tools-stage' or p.is_symlink() or p.stat().st_uid!=os.getuid():raise RuntimeError('Hosted tooling custody differs')
    b=p/'browsers/chromium-1234/chrome-linux64/chrome'
    if digest(b)!=NATIVE_BINARY_SHA or json.loads((p/'tools/node_modules/playwright/package.json').read_text())['version']!='1.62.1':raise RuntimeError('Hosted exact browser artifacts drift')
    return p,b
def ph_sql(reference):
    p=Path(reference);expected=ph_admission()['fixtureSqlAdmission']
    if p.is_symlink() or p.stat().st_mode&0o077 or json.loads(p.read_text())!=expected:raise RuntimeError('Hosted exact fixture SQL drift')
    return expected
def ph_pin():return hashlib.sha256(json.dumps(ph_admission()['sourceSha256'],sort_keys=True).encode()).hexdigest()
def ph_consume(path):
    s=ph_state();ph_budget(s,1800);ph_resources()
    if s['smoke']!='PASS' or s['consumed'] or str(path)!=s['path']:raise RuntimeError('Hosted integration gates failed')
    s['consumed']=True;s['runtimeStartedEpoch']=time.time();ph_save(s)
def ph_runtime_env():
    s=ph_state();p,b=ph_native_artifacts(s)
    env=original_runtime_environment();env.update({k:os.environ[k] for k in PH_PUBLIC if k in os.environ})
    env.update(PLAYWRIGHT_MODULE_PATH=s['playwrightModule'],DOCKER_HOST='unix:///var/run/docker.sock',CINENEST_STAFF_RUNTIME_PASSWORD=__import__('secrets').token_hex(24),CINENEST_STAFF_BROWSER_PLACEMENT='HOSTED_PART1',CINENEST_PART1_HOSTED_REQUEST=ph_request())
    return env
PH_PUBLIC=['GITHUB_ACTIONS','RUNNER_ENVIRONMENT','GITHUB_REPOSITORY','GITHUB_EVENT_NAME','GITHUB_RUN_ATTEMPT','GITHUB_ACTOR','GITHUB_TRIGGERING_ACTOR','GITHUB_REF','GITHUB_SHA','GITHUB_RUN_ID','CINENEST_PART1_EXPECTED_SHA','CINENEST_PART1_HOSTED_REQUEST','CINENEST_PART1_TOOLING_ONLY','CINENEST_PART1_DB_ONLY']
def ph_configure():
    global hosted_state,native_staff_artifacts,native_staff_tools_path,native_staff_mode,hosted_mode,original_cleanup
    hosted_state=ph_state;native_staff_artifacts=ph_native_artifacts;native_staff_tools_path=lambda s:ph_native_artifacts(s)[0];native_staff_mode=lambda:True;hosted_mode=lambda:True
    globals()['native_unit_args']=ph_native_unit_args
    utility.run=ph_run;utility.verify_container_limits=ph_container_limits;original_cleanup=ph_cleanup_resources
    utility.source_admission=ph_admission;utility.source_pin=ph_pin;utility.sql_admission=ph_sql;utility.consume_session=ph_consume
    utility.runtime_environment=ph_runtime_env;utility.toolchain=ph_toolchain;utility.stage=ph_stage;utility.certificates=certificates
    utility.verify_reports=ph_reports;utility.BROWSER_GROUPS=PART1_GROUPS;utility.PG_TESTS='StaffOidcJourneyIT';utility.MAX_SECONDS=1800;utility.ACTIVE_SECONDS=1560
    utility.supervise=ph_supervise;utility.cleanup=cleanup
    # Existing wrapper's public environment must carry the new authority, never tokens.
    for key in PH_PUBLIC:
        if key not in HOSTED_PUBLIC_ENV:HOSTED_PUBLIC_ENV.append(key)
def ph_toolchain():
    s=ph_state();ph_native_artifacts(s)
    text=utility.run([str(Path(os.environ['JAVA_HOME'])/'bin/java'),'--version'])
    if '25.0.4.1' not in text:raise RuntimeError('Exact hosted JDK differs')
    if utility.run(['node','--version'])!='v24.22.0':raise RuntimeError('Node differs')
    return {'java':'25.0.4.1','javaSha256':digest(Path(os.environ['JAVA_HOME'])/'bin/java'),'node':'24.22.0','playwright':'1.62.1','chromium':NATIVE_BINARY_SHA,'fixture':digest(ROOT/SQL_INPUT)}
def ph_reports(started):
    import xml.etree.ElementTree as ET
    p=ROOT/'backend/target/surefire-reports/TEST-com.cinenest.StaffOidcJourneyIT.xml'
    if not p.is_file() or p.is_symlink() or p.stat().st_mtime<started-2:raise RuntimeError('Fresh hosted Staff report missing')
    report=ET.parse(p).getroot();counts={n:int(report.attrib[n]) for n in ['tests','failures','errors','skipped']}
    if report.attrib.get('name')!='com.cinenest.StaffOidcJourneyIT' or counts['tests']<1 or any(counts[n] for n in ['failures','errors','skipped']) or len(report.findall('testcase'))!=counts['tests']:raise RuntimeError('Hosted Staff report incomplete')
    return {'StaffOidcJourneyIT':counts}
def ph_scratch(path):
    path=utility.owned_path(path);scratch=path/'tmp'
    if scratch.is_symlink():raise RuntimeError('Hosted temporary-directory symlink refused')
    scratch.mkdir(mode=0o700,exist_ok=True)
    if not scratch.is_dir() or scratch.stat().st_uid!=os.getuid() or scratch.stat().st_mode&0o077:raise RuntimeError('Private owned hosted temporary directory required')
    return scratch
def ph_maven_options(scratch):
    return ('-Xmx384m -XX:ActiveProcessorCount=2 -Djava.io.tmpdir='+str(scratch),'-DargLine=-Xmx1024m -XX:ActiveProcessorCount=2 -Djava.io.tmpdir='+str(scratch))
def ph_verify_temporary_environment(path,values):
    scratch=ph_scratch(path)
    if values.get('TMPDIR')!=str(scratch) or values.get('MAVEN_OPTS')!=ph_maven_options(scratch)[0]:raise RuntimeError('Hosted temporary-directory or Maven options binding mismatch')
    return scratch
def ph_stage(name,args,cwd,env,evidence,deadline):
    # Original stage already enforces separate capped native browser and worker units.
    # Add strict worker egress/filesystem/privilege restrictions without changing tests.
    if name=='postgres-http-chromium':
        tls_readiness(evidence,deadline);broker=ph_runtime_browser(evidence,env)
    broker=locals().get('broker')
    remaining=int(deadline-time.monotonic())
    if remaining<=0:raise RuntimeError('Hosted stage time exhausted')
    runtime=name=='postgres-http-chromium'
    if runtime and ph_combined_mode():remaining=min(remaining,900)
    unit=evidence.name+'-worker-'+name
    if not __import__('re').fullmatch('cinenest-customer-credential-[A-Za-z0-9_-]+-worker-[a-z-]+',unit):raise RuntimeError('Unsafe worker unit')
    scratch=ph_scratch(evidence);maven_options,arg_line=ph_maven_options(scratch)
    env=dict(env,TMPDIR=str(scratch),MAVEN_OPTS=maven_options,CINENEST_STAFF_OIDC_RUN=str(evidence))
    if name=='backend-provider-dependencies' or ph_tooling():env.pop('CINENEST_STAFF_OIDC_RUN',None)
    if ph_tooling() and args[0]=='./mvnw':args=['./mvnw','--settings',str(evidence/'maven-settings.xml'),'--global-settings',str(evidence/'maven-settings.xml'),'--toolchains',str(evidence/'maven-toolchains.xml'),*args[1:]]
    if args[0]=='./mvnw':args=[str(ROOT/'backend/mvnw'),'--strict-checksums','-Dmaven.repo.local='+str(Path.home()/'.m2/repository'),arg_line,*args[1:]]
    else:args=[shutil.which(args[0]),*args[1:]]
    utility.private_json(evidence/'active-worker.json',{'unit':unit})
    command=['sudo','-n','systemd-run','--uid='+str(os.getuid()),'--gid='+str(os.getgid()),'--property=SupplementaryGroups=docker','--wait','--pipe','--collect','--slice='+ph_slice(),'--unit='+unit,'--working-directory='+str(cwd),'--property=CPUQuota='+('50%' if runtime else'150%'),'--property=MemoryMax='+('3G' if runtime else'5G'),'--property=MemorySwapMax=0','--property=TasksMax=768','--property=RuntimeMaxSec='+str(remaining),'--property=TimeoutStopSec=10','--property=KillMode=control-group','--property=NoNewPrivileges=yes','--property=CapabilityBoundingSet=','--property=SystemCallFilter=~@keyring @reboot @swap','--property=ProtectSystem=strict','--property=ReadWritePaths='+(' '.join([str(ROOT/'backend/target'),str(ROOT/'frontend/.next')]) if runtime else str(ROOT))+' '+str(evidence)+' '+str(Path.home()/'.m2')]
    if runtime:command+=['--property=IPAddressDeny=any','--property=IPAddressAllow=localhost']
    command+=unit_environment({k:env[k] for k in ['PATH','HOME','JAVA_HOME'] if k in env})
    command += [sys.executable,str(Path(__file__).resolve()),'--part1-hosted-app-env',*args]
    try:
        with os.fdopen(os.open(evidence/(name+'.log'),os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'w') as log:
            proc=subprocess.run(command,input=json.dumps(env).encode(),stdout=log,stderr=subprocess.STDOUT,env=env,timeout=remaining+15)
        if proc.returncode:
            failure=ph_failure_diagnostics(name,evidence/(name+'.log'),proc.returncode)
            utility.private_json(evidence/(name+'-failure.json'),failure)
            print(json.dumps({'hostedStageFailure':failure}),flush=True)
            raise RuntimeError('Hosted stage failed; sanitized fixed-category diagnostics recorded')
    finally:
        subprocess.run(['sudo','-n','systemctl','stop',unit],capture_output=True,timeout=20)
        result=subprocess.run(['systemctl','show',unit,'--property=ActiveState','--value'],capture_output=True,text=True,timeout=10)
        if not ((result.returncode==0 and result.stdout.strip() in ('inactive','failed')) or (result.returncode!=0 and any(x in result.stderr.lower() for x in ['not found','could not be found']))):raise RuntimeError('Hosted worker stop unverified')
        (evidence/'active-worker.json').unlink(missing_ok=True)
        if broker is not None:
            native_staff_browser_cleanup(evidence)
            try:broker.wait(timeout=20)
            except subprocess.TimeoutExpired:broker.terminate();broker.wait(timeout=10)
PH_STAGES=['backend-offline-dependencies','backend-offline-provider','backend-toolchain','frontend-dependencies','backend-dependencies','backend-provider-dependencies','backend-compile','frontend-build','postgres-http-chromium']
def ph_maven_version(text):
    import re
    clean=re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]', '',text)
    if not re.search(r'(?m)^Apache Maven 3\.9\.16(?:\s|$)',clean) or not re.search(r'(?m)^Java version: 25\.0\.4\.1(?:,|\s)',clean):raise RuntimeError('Exact Maven/Java child runtime unavailable')
    print('PASS Maven3.9.16 and Java25.0.4.1 child runtime; exact wrapper checksum retained',flush=True)

def ph_failure_diagnostics(stage,log,code):
    import re
    if stage not in PH_STAGES or type(code) is not int or not -255<=code<=255:raise RuntimeError('Unknown hosted failure classification refused')
    result=stage_failure_diagnostics(log,code);result['stage']=stage
    text=log.read_text(errors='replace')[-262144:]
    result['httpStatuses']=sorted({int(x) for x in re.findall(r'(?i)(?:HTTP/[0-9.]+\s+|status(?: code)?[ :=]+|awaiting response\.\.\.\s*|ERROR )([45][0-9]{2})\b',text)})
    outcomes=re.findall(r'Finished with result: (exit-code|oom-kill|timeout|signal|success)\b',text)
    result['unitResult']=outcomes[-1] if outcomes else 'UNKNOWN'
    guards={'WORKER_ENVIRONMENT':'Unsafe hosted application environment','WORKER_CGROUP':'Hosted application outside owned bounded worker','WORKER_ISOLATION':'Hosted worker isolation unverified','WORKER_EXECUTABLE':'Hosted worker executable refused','SOURCE_CONTEXT':'Exact hosted identity/ref/first-attempt context required','SOURCE_INTEGRITY':'Exact hosted successor source admission unavailable','SOURCE_CHECKOUT':'Hosted exact checkout differs','RESOURCE_CAPS':'Application limits must be <=3 CPU/7 GiB/1024 tasks with no swap','WRAPPER_FETCH':'Failed to fetch','WRAPPER_HOME':'HOME:','PYTHON_ATTRIBUTE':'AttributeError:','PYTHON_NAME':'NameError:','PYTHON_KEY':'KeyError:','PYTHON_IMPORT':'ModuleNotFoundError:','PYTHON_JSON':'JSONDecodeError:','PYTHON_TYPE':'TypeError:','PYTHON_FILE':'FileNotFoundError:','PYTHON_PERMISSION':'PermissionError:','PYTHON_CHILD':'CalledProcessError:','PYTHON_TIMEOUT':'TimeoutExpired:'}
    result['workerFailureCodes']=sorted(key for key,phrase in guards.items() if phrase in text)
    result['workerSourceLines']=[int(x) for x in re.findall(r'verify-staff-oidc-e2e\.py[\"\'], line ([0-9]{1,5})',text)][-8:]
    if result['workerFailureCodes'] and result['classification']=='UNKNOWN':result['classification']='ATTRIBUTED_FIXED_CODES'
    result['workerCheckpoints']=[x for x in re.findall(r'PHT_CHECKPOINT=([A-Z_]+)',text) if x in ['INPUT','ENVIRONMENT','AUTHORITY','CGROUP','ISOLATION','EXEC_REQUESTED']]
    result['automaticRetry']=False;result['rawTextIncluded']=False
    return result
def ph_runtime_browser(path,env):
    ca=path/'tls/ca.crt'
    if path.is_symlink() or (path/'tls').is_symlink() or ca.is_symlink() or not ca.is_file() or ca.stat().st_uid!=os.getuid() or ca.stat().st_mode&0o077 or env.get('CINENEST_CUSTOMER_CA')!=str(ca) or env.get('NODE_EXTRA_CA_CERTS') not in (None,str(ca)) or 'NODE_TLS_REJECT_UNAUTHORIZED' in env:raise RuntimeError('Hosted browser exact private CA required')
    home=hosted_nss(path,path/'tls/ca.crt');wrapper=path/'hosted-browser.py'
    # The unprivileged app only signals the already-owned bounded broker; it never sudoes.
    wrapper.write_text('#!'+sys.executable+'\nimport pathlib,os,json,time,sys\nif sys.argv[1:]!=["tests/staff-oidc-e2e.mjs"]:raise SystemExit(2)\np=pathlib.Path('+repr(str(path))+')\nfd=os.open(p/"browser-requested",os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);os.close(fd)\nend=time.monotonic()+230\nwhile time.monotonic()<end:\n f=p/"broker-result.json"\n if f.is_file():raise SystemExit(0 if json.loads(f.read_text()).get("exitCode")==0 else 1)\n time.sleep(.1)\nraise SystemExit(2)\n');wrapper.chmod(0o700)
    env.update(NODE_EXTRA_CA_CERTS=str(ca),CINENEST_NODE=str(wrapper),CINENEST_STAFF_OIDC_RUN=str(path),CINENEST_STAFF_BROWSER_PLACEMENT='HOSTED_PART1',CINENEST_STAFF_BROWSER_CONFIG=str(path/'staff-browser-config.json'))
    log=os.open(path/'broker-private.log',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    try:return subprocess.Popen([sys.executable,str(Path(__file__).resolve()),'--part1-hosted-browser-broker'],env=env,stdout=log,stderr=subprocess.STDOUT)
    finally:os.close(log)
def ph_browser_identity_errors(state,reference,values,group,uid,status,limits,arguments,node):
    """Pure negative-control contract; live authority is obtained by ph_state first."""
    import re
    run=state.get('runId','');head=state.get('sha','');path=state.get('path','');unit='cinenest-native-'+run
    expected='0::/cinenest.slice/cinenest-part1.slice/cinenest-part1-'+run+'.slice/'+unit+'.service'
    if not re.fullmatch('[0-9]+',run) or not re.fullmatch('[a-f0-9]{40}',head) or not state.get('consumed') or state.get('smoke')!='PASS':return ['BROWSER_SESSION']
    if group!=expected or uid<=0 or uid!=state.get('browserOwnerUid'):return ['BROWSER_IDENTITY']
    if reference!={'unit':unit,'runId':run,'sha':head}:return ['BROWSER_REFERENCE']
    if values.get('CINENEST_STAFF_BROWSER_PLACEMENT')!='HOSTED_PART1' or values.get('CINENEST_STAFF_OIDC_RUN')!=path or values.get('CINENEST_STAFF_BROWSER_CONFIG')!=str(Path(path)/'staff-browser-config.json'):return ['BROWSER_INPUT_PATH']
    if status.get('NoNewPrivs','').strip()!='1' or status.get('Seccomp','').strip()!='2' or not re.fullmatch('0+',status.get('CapEff','').strip()):return ['BROWSER_ISOLATION']
    if limits!={'cpu':1,'memory':2147483648,'swap':0,'tasks':256}:return ['BROWSER_LIMITS']
    if not node or arguments!=[node,str(ROOT/'frontend/tests/staff-oidc-e2e.mjs')]:return ['BROWSER_EXECUTABLE']
    return []

def ph_browser_env(arguments):
    raw=sys.stdin.buffer.read(65537)
    if len(raw)>65536:raise RuntimeError('Hosted browser input bound exceeded')
    values=json.loads(raw)
    allowed=set(PH_PUBLIC+['CINENEST_CUSTOMER_CONTROL_KEY','CINENEST_CUSTOMER_CA','CINENEST_CUSTOMER_TLS_CERT','CINENEST_CUSTOMER_TLS_KEY','CINENEST_STAFF_BROWSER_CONFIG','CINENEST_STAFF_OIDC_RUN','PLAYWRIGHT_MODULE_PATH','NODE_EXTRA_CA_CERTS','CINENEST_STAFF_BROWSER_PLACEMENT','PLAYWRIGHT_BROWSERS_PATH','CINENEST_STAFF_NATIVE_BINARY','CINENEST_STAFF_NATIVE_UNIT','CINENEST_STAFF_NATIVE_HOME'])
    if not isinstance(values,dict) or any(k not in allowed or not isinstance(v,str) or '\x00' in v for k,v in values.items()):raise RuntimeError('Hosted browser environment rejected')
    os.environ.update(values)
    state=ph_state() # Genuine source/Owner/job/caller/checkout/private session verification.
    ph_budget(state)
    path=utility.owned_path(state['path']);ref=path/'native-browser-unit.json'
    if ref.is_symlink() or not ref.is_file() or ref.stat().st_uid!=os.getuid() or ref.stat().st_mode&0o077:raise RuntimeError('Hosted browser reference custody rejected')
    state=dict(state,browserOwnerUid=path.stat().st_uid)
    group=Path('/proc/self/cgroup').read_text().strip();expected='0::/cinenest.slice/cinenest-part1.slice/'+ph_slice()+'/cinenest-native-'+state['runId']+'.service'
    if group!=expected:raise RuntimeError('Hosted browser exact cgroup rejected')
    root=Path('/sys/fs/cgroup'+group[3:]);cpu=(root/'cpu.max').read_text().split()
    limits={'cpu':int(cpu[0])/int(cpu[1]),'memory':int((root/'memory.max').read_text()),'swap':int((root/'memory.swap.max').read_text()),'tasks':int((root/'pids.max').read_text())}
    status=dict(line.split(':',1) for line in Path('/proc/self/status').read_text().splitlines() if ':' in line)
    if ph_browser_identity_errors(state,json.loads(ref.read_text()),values,group,os.getuid(),status,limits,arguments,shutil.which('node')):raise RuntimeError('Hosted browser identity or limits rejected')
    os.execvpe(arguments[0],arguments,dict(os.environ))

def ph_browser_broker(path):
    s=ph_state()
    if not s['consumed'] or s['smoke']!='PASS':raise RuntimeError('Runtime and actual sandbox proof required')
    end=time.monotonic()+min(180,ph_budget(s))
    while not (path/'browser-requested').exists():
        if time.monotonic()>end:raise RuntimeError('App browser request deadline exhausted')
        time.sleep(.1)
    config=path/'staff-browser-config.json'
    if config.is_symlink() or config.stat().st_uid!=os.getuid() or config.stat().st_mode&0o077:raise RuntimeError('Private application browser configuration required')
    result=1
    try:result=native_staff_browser_child(path,dict(os.environ),path/'browser-home');return result
    finally:utility.private_json(path/'broker-result.json',{'exitCode':result})
def ph_supervise(mode,path,reference):
    s=ph_state();remaining=min(1800 if mode=='execute' else 780,int(ph_budget(s)))
    if remaining<240:raise RuntimeError('Hosted stage cleanup reserve unavailable')
    active=min(1560 if mode=='execute' else 660,remaining-120)
    command=['sudo','-n','systemd-run','--uid='+str(os.getuid()),'--gid='+str(os.getgid()),'--property=SupplementaryGroups=docker','--wait','--pipe','--collect','--slice='+ph_slice(),'--unit='+path.name+'-'+mode,'--working-directory='+str(ROOT),'--property=CPUQuota=50%','--property=MemoryMax=1G','--property=MemorySwapMax=0','--property=TasksMax=256','--property=RuntimeMaxSec='+str(active),'--property=TimeoutStopSec=60','--property=KillMode=control-group']
    command+=unit_environment({k:os.environ[k] for k in PH_PUBLIC+['PATH','HOME','JAVA_HOME','PLAYWRIGHT_MODULE_PATH','DOCKER_HOST','ImageOS','ImageVersion'] if k in os.environ})
    command += [sys.executable,str(Path(__file__).resolve()),'--part1-hosted-inside',mode,str(path)]
    proc=subprocess.run(command,timeout=remaining-120 if mode=='execute' else remaining)
    if proc.returncode:raise RuntimeError('Hosted bounded '+mode+' failed; no restart')
def ph_prepare_inside(path):
    ph_toolchain();env=ph_runtime_env();deadline=time.monotonic()+min(600,ph_budget(ph_state()))
    ph_stage('backend-compile',['./mvnw','-o','-B','test-compile'],ROOT/'backend',env,path,deadline)
    ph_stage('frontend-build',['npm','run','build'],ROOT/'frontend',env,path,deadline)
    utility.private_json(path/'prepared.json',{'sourceSha256':ph_pin(),'toolchain':ph_toolchain()})
def ph_cleanup():
    if not PH_STATE.exists():return
    s=ph_state();path=utility.owned_path(s['path']);errors=[]
    try:
        for suffix in ['execute','prepare']:
            subprocess.run(['sudo','-n','systemctl','stop',path.name+'-'+suffix],capture_output=True,timeout=20)
        native_staff_browser_cleanup(path);cleanup(path)
        scratch=path/'tmp'
        if scratch.is_symlink():raise RuntimeError('Hosted scratch cleanup symlink refused')
        if scratch.exists():
            if not scratch.is_dir() or scratch.stat().st_uid!=os.getuid() or scratch.stat().st_mode&0o077:raise RuntimeError('Hosted scratch cleanup ownership refused')
            shutil.rmtree(scratch)
        tools=path/'tools-stage'
        if tools.exists():shutil.rmtree(tools)
        if (path/'tls').exists():shutil.rmtree(path/'tls')
        if not s.get('initialImages',{}).get(utility.IMAGE,True) and hosted_image_present(utility.IMAGE):PH_ORIGINAL_RUN(['docker','image','rm',utility.IMAGE],timeout=30)
    except Exception as failure:errors.append(type(failure).__name__)
    s['cleanup']='FAIL' if errors else'PASS';ph_save(s)
    summary={'requestSha256':ph_request(),'runId':s['runId'],'sourceSha':s['sha'],'resources':s.get('resources',{}),'sandbox':s.get('smokeResult',{'status':'NOT_RUN'}),'staff':s.get('staff','NOT_RUN'),'diagnostics':staff_result_diagnostics(path),'stageFailures':[json.loads((path/(name+'-failure.json')).read_text()) for name in PH_STAGES if (path/(name+'-failure.json')).is_file()],'tooling':json.loads((path/'tooling-result.json').read_text()) if (path/'tooling-result.json').is_file() else {'status':'NOT_RUN_OR_FAILED'},'cleanup':s['cleanup'],'rawLogsUploaded':False,'relay':relay_diagnostics(path),'database':relay_database_diagnostics(path,s),'production':'NO_GO'}
    print(json.dumps(summary))
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f:f.write('## Part1 synthetic hosted qualification\n```json\n'+json.dumps(summary,indent=2)+'\n```\n')
    if errors:raise RuntimeError('Hosted cleanup incomplete')
PH_ORIGINAL_RUN=utility.run
PH_NATIVE_UNIT_ARGS=native_unit_args
PH_CONTAINER_LIMITS=utility.verify_container_limits
PH_BASE_CLEANUP=original_cleanup
def ph_slice():return 'cinenest-part1-'+os.environ['GITHUB_RUN_ID']+'.slice'
def ph_native_unit_args(path,active):
    args=PH_NATIVE_UNIT_ARGS(path,active)
    return args[:args.index('--wait')]+['--slice='+ph_slice(),'--property=BindPaths='+str(path)]+args[args.index('--wait'):]
def ph_run(args,**kwargs):
    args=list(args)
    if args[:2]==['docker','run']:
        if utility.IMAGE not in args or '--detach' not in args or '--pull=never' not in args:raise RuntimeError('Unexpected hosted container creation')
        path=utility.owned_path(ph_state()['path']);owner=json.loads((path/'ownership.json').read_text());network=owner['name']+'-isolated'
        if (path/'isolated-network.json').exists():raise RuntimeError('Owned isolated network already created; no retry')
        utility.private_json(path/'isolated-network.json',{'id':network,'name':network,'owner':owner['owner'],'creation':'RESERVED_BEFORE_MUTATION'})
        identifier=PH_ORIGINAL_RUN(['docker','network','create','--internal','--label','cinenest.part1-network-owner='+owner['owner'],network])
        temp=path/'isolated-network.new.json';utility.private_json(temp,{'id':identifier,'name':network,'owner':owner['owner'],'creation':'CREATED'});os.replace(temp,path/'isolated-network.json')
        args[2:2]=['--cgroup-parent='+ph_slice(),'--network='+network]
    return PH_ORIGINAL_RUN(args,**kwargs)
def ph_database_endpoint_diagnostics(container,network):
    import re
    state=container.get('State',{});state=state if isinstance(state,dict) else {}
    status=state.get('Status');status=status if status in ['created','running','paused','restarting','removing','exited','dead'] else 'UNKNOWN'
    code=state.get('ExitCode');code=code if type(code) is int and 0<=code<=255 else 'UNKNOWN'
    host=container.get('HostConfig',{});host=host if isinstance(host,dict) else {}
    configured=host.get('PortBindings',{});configured=configured if isinstance(configured,dict) else {}
    requested=configured.get('5432/tcp');requested=requested if isinstance(requested,list) else []
    settings=container.get('NetworkSettings',{});settings=settings if isinstance(settings,dict) else {}
    ports=settings.get('Ports',{});ports=ports if isinstance(ports,dict) else {}
    actual=ports.get('5432/tcp');actual=actual if isinstance(actual,list) else []
    one=len(actual)==1 and isinstance(actual[0],dict)
    port=actual[0].get('HostPort') if one else None
    valid=one and actual[0].get('HostIp')=='127.0.0.1' and isinstance(port,str) and re.fullmatch('[0-9]{1,5}',port) is not None and 1<=int(port)<=65535
    running=state.get('Running') is True and status=='running' and not any(state.get(k) is True for k in ['OOMKilled','Dead','Restarting'])
    configured_loopback=len(requested)==1 and isinstance(requested[0],dict) and requested[0].get('HostIp')=='127.0.0.1'
    return {'stage':'postgres-http-chromium','classification':'DB_ENDPOINT_PREFLIGHT','failureCodes':[] if running and valid and configured_loopback else ['DB_LOOPBACK_BINDING_UNAVAILABLE'],'containerStatus':status,'containerRunning':running,'containerExitCode':code,'oomKilled':state.get('OOMKilled') is True,'configuredLoopbackPublish':configured_loopback,'actualPortKeyPresent':'5432/tcp' in ports,'actualBindingCount':min(len(actual),10),'actualLoopbackBindingValid':bool(valid),'networkInternal':network.get('Internal') is True,'networkDriver':network.get('Driver') if network.get('Driver') in ['bridge','host','none','overlay','macvlan','ipvlan'] else 'UNKNOWN','underlyingDockerCause':'UNKNOWN','rawTextIncluded':False,'automaticRetry':False}
def ph_container_limits(container):
    PH_CONTAINER_LIMITS(container)
    if container['HostConfig'].get('CgroupParent')!=ph_slice():raise RuntimeError('Postgres outside aggregate task slice')
    path=utility.owned_path(ph_state()['path']);ref=json.loads((path/'isolated-network.json').read_text())
    info=json.loads(PH_ORIGINAL_RUN(['docker','network','inspect',ref['id']]))[0]
    if info.get('Internal') is not True or info.get('Name')!=ref['name'] or info.get('Labels',{}).get('cinenest.part1-network-owner')!=ref['owner'] or set(container['NetworkSettings']['Networks'])!={ref['name']}:raise RuntimeError('Postgres egress isolation unverified')
    if PH_ACTIVE_RELAY is not None:
        PH_ACTIVE_RELAY.authorize(path);PH_ACTIVE_RELAY.network=info
        relay_validate_target(container,info,json.loads((path/'ownership.json').read_text()),ref)
        return
    diagnostic=ph_database_endpoint_diagnostics(container,info)
    if diagnostic['failureCodes']:
        utility.private_json(path/'postgres-http-chromium-failure.json',diagnostic)
        raise RuntimeError('Hosted database loopback endpoint unavailable')
def ph_cleanup_resources(path):
    path=utility.owned_path(path);relay_stop(path);ref=path/'isolated-network.json'
    if ref.exists():
        if ref.is_symlink():raise RuntimeError('Unsafe network cleanup reference')
        net=json.loads(ref.read_text());owner=json.loads((path/'ownership.json').read_text())
        if net.get('name')!=owner['name']+'-isolated' or net.get('owner')!=owner['owner']:raise RuntimeError('Foreign network cleanup denied')
        container=utility.owned_container(path)
        if container:
            PH_ORIGINAL_RUN(['docker','stop','--time','5',container['Id']],timeout=15);utility.wait_owned_container_removal(path,container['Id'])
        found=subprocess.run(['docker','network','inspect',net['id']],capture_output=True,text=True,timeout=10,env=utility.local_docker_environment())
        if found.returncode==0:
            actual=json.loads(found.stdout)[0]
            if actual.get('Name')!=net['name'] or actual.get('Labels',{}).get('cinenest.part1-network-owner')!=net['owner'] or actual.get('Containers'):raise RuntimeError('Network ownership or emptiness unverified')
            PH_ORIGINAL_RUN(['docker','network','rm',net['id']],timeout=15)
        elif 'not found' not in found.stderr.lower() and 'no such' not in found.stderr.lower():raise RuntimeError('Network absence unverified')
        ref.unlink()
    PH_BASE_CLEANUP(path)
def ph_entry(phase):
    allowed_phases=['source','diagnose','cleanup'] if ph_db_only() else ['source','tools','prepare','execute','cleanup']
    if phase not in allowed_phases:raise RuntimeError('Unknown hosted entry phase')
    ph_context();run=os.environ['GITHUB_RUN_ID'];unit='cinenest-part1-parent-'+run+'-'+phase
    allowed=PH_PUBLIC+['PATH','HOME','JAVA_HOME','ImageOS','ImageVersion','GITHUB_STEP_SUMMARY']
    values={k:os.environ[k] for k in allowed if k in os.environ}
    if phase=='source':values['GH_TOKEN']=os.environ.get('GH_TOKEN','')
    seconds=(1200 if ph_db_only() else 2700) if not PH_STATE.exists() else max(1,int(ph_budget(ph_state(),0)))
    if ph_db_only() and phase=='cleanup' and PH_STATE.exists():
        prior=ph_state()
        if prior.get('dbStartedEpoch') is not None:seconds=max(1,min(seconds,int(600-(time.time()-prior['dbStartedEpoch']))))
    args=['sudo','-n','systemd-run','--uid='+str(os.getuid()),'--gid='+str(os.getgid()),'--wait','--pipe','--collect','--slice='+ph_slice(),'--unit='+unit,'--working-directory='+str(ROOT),'--property=CPUQuota=50%','--property=MemoryMax=1G','--property=MemorySwapMax=0','--property=TasksMax=256','--property=RuntimeMaxSec='+str(seconds),'--property=TimeoutStopSec=30','--property=KillMode=control-group']
    args+=unit_environment({k:values[k] for k in ['PATH','HOME','JAVA_HOME'] if k in values})
    args += [sys.executable,str(Path(__file__).resolve()),'--part1-hosted-receive',phase]
    result=subprocess.run(args,input=json.dumps(values).encode(),timeout=seconds+30)
    if result.returncode:raise RuntimeError('Hosted phase failed; no automatic retry')
    return 0
def ph_receive(phase):
    import re
    raw=sys.stdin.buffer.read(65537)
    if len(raw)>65536:raise RuntimeError('Hosted input limit exceeded')
    env=json.loads(raw);allowed=set(PH_PUBLIC+['PATH','HOME','JAVA_HOME','ImageOS','ImageVersion','GITHUB_STEP_SUMMARY']+(['GH_TOKEN'] if phase=='source' else []))
    if not isinstance(env,dict) or any(k not in allowed or not isinstance(v,str) or '\x00' in v for k,v in env.items()):raise RuntimeError('Hosted environment allowlist failed')
    os.environ.update(env)
    expected='0::/system.slice/'+ph_slice()+'/cinenest-part1-parent-'+os.environ['GITHUB_RUN_ID']+'-'+phase+'.service'
    group=Path('/proc/self/cgroup').read_text().strip()
    # systemd may represent the custom slice as its own hierarchical subtree.
    if os.getuid()==0 or not group.endswith('/'+ph_slice()+'/cinenest-part1-parent-'+os.environ['GITHUB_RUN_ID']+'-'+phase+'.service'):raise RuntimeError('Exact bounded hosted parent membership required')
    os.environ.update(env);ph_context()
    utility.run(['sudo','-n','systemctl','set-property','--runtime',ph_slice(),'CPUQuota=400%','MemoryMax=8G','MemorySwapMax=0','TasksMax=2048'])
    root=Path('/sys/fs/cgroup'+group.split('0::',1)[1]);slice_root=root.parent
    cpu=(slice_root/'cpu.max').read_text().split()
    if int(cpu[0])/int(cpu[1])!=4 or (slice_root/'memory.max').read_text().strip()!=str(8*1024**3) or (slice_root/'memory.swap.max').read_text().strip()!='0':raise RuntimeError('Actual aggregate task ceilings unverified')
    return ph_main(['--part1-hosted-'+phase])
def ph_app_env(arguments):
    print('PHT_CHECKPOINT=INPUT',flush=True)
    raw=sys.stdin.buffer.read(65537)
    if len(raw)>65536:raise RuntimeError('Application environment bound exceeded')
    values=json.loads(raw)
    if isinstance(values,dict) and values.get('CINENEST_PART1_TOOLING_ONLY')=='true':os.environ['CINENEST_PART1_TOOLING_ONLY']='true'
    base=set('PATH HOME TMPDIR JAVA_HOME LANG LC_ALL DOCKER_HOST NEXT_TELEMETRY_DISABLED CINENEST_BUILD_CPUS UV_THREADPOOL_SIZE RAYON_NUM_THREADS PLAYWRIGHT_MODULE_PATH CINENEST_STAFF_RUNTIME_PASSWORD CINENEST_STAFF_BROWSER_PLACEMENT MAVEN_OPTS CINENEST_STAFF_OIDC_RUN POSTGRES_PASSWORD CINENEST_CUSTOMER_TLS_PASSWORD CINENEST_CUSTOMER_RUN CINENEST_DB_USER CINENEST_NODE CINENEST_CUSTOMER_CONTROL_KEY CINENEST_DB_PASSWORD CINENEST_CUSTOMER_SQL_SHA256 CINENEST_CUSTOMER_TLS_P12 CINENEST_CUSTOMER_CA CINENEST_CUSTOMER_TLS_CERT CINENEST_CUSTOMER_TLS_KEY NODE_EXTRA_CA_CERTS CINENEST_DB_URL CINENEST_STAFF_BROWSER_CONFIG'.split())|set(PH_PUBLIC)
    if ph_tooling():base|={'MVNW_VERBOSE','MAVEN_SKIP_RC','WGETRC'}
    if not isinstance(values,dict) or any(k not in base or not isinstance(v,str) or '\x00' in v for k,v in values.items()):raise RuntimeError('Unsafe hosted application environment')
    if ph_tooling():
        if values.get('MVNW_VERBOSE')!='true' or values.get('MAVEN_SKIP_RC')!='true' or 'CINENEST_STAFF_OIDC_RUN' in values:raise RuntimeError('Tooling-only environment refused')
        print('PHT_CHECKPOINT=ENVIRONMENT',flush=True)
    os.environ.update(values);ph_context()
    ph_verify_temporary_environment(utility.owned_path(ph_state()['path']),values)
    if ph_tooling():
        if values.get('WGETRC')!=str(utility.owned_path(ph_state()['path'])/'maven-download.wgetrc'):raise RuntimeError('Tooling-only download configuration refused')
        print('PHT_CHECKPOINT=AUTHORITY',flush=True)
    group=Path('/proc/self/cgroup').read_text().strip();suffix='/'+ph_slice()+'/'
    if os.getuid()==0 or suffix not in group or not __import__('re').fullmatch(r'cinenest-customer-credential-[A-Za-z0-9_-]+-worker-[a-z-]+\.service',group.rsplit('/',1)[-1]):raise RuntimeError('Hosted application outside owned bounded worker')
    if ph_tooling():print('PHT_CHECKPOINT=CGROUP',flush=True)
    utility.bounded_group();status=dict(line.split(':',1) for line in Path('/proc/self/status').read_text().splitlines() if ':' in line)
    if status.get('NoNewPrivs','').strip()!='1' or status.get('Seccomp','').strip()!='2' or not __import__('re').fullmatch('0+',status.get('CapEff','').strip()):raise RuntimeError('Hosted worker isolation unverified')
    if not arguments or arguments[0] not in [str(ROOT/'backend/mvnw'),shutil.which('npm')]:raise RuntimeError('Hosted worker executable refused')
    if ph_tooling():
        print('PHT_CHECKPOINT=ISOLATION',flush=True)
        ph_tooling_command(arguments)
        print('PHT_CHECKPOINT=EXEC_REQUESTED',flush=True)
    os.execvpe(arguments[0],arguments,dict(os.environ))
def ph_tooling_command(arguments):
    prefix=[str(ROOT/'backend/mvnw'),'--strict-checksums','-Dmaven.repo.local='+str(Path.home()/'.m2/repository'),ph_maven_options(utility.owned_path(ph_state()['path'])/'tmp')[1]]
    config=['--settings',str(utility.owned_path(ph_state()['path'])/'maven-settings.xml'),'--global-settings',str(utility.owned_path(ph_state()['path'])/'maven-settings.xml'),'--toolchains',str(utility.owned_path(ph_state()['path'])/'maven-toolchains.xml')]
    prefix+=config
    allowed=[['--version'],['-B','test-compile'],['-B','-Dtest=StaffOidcJourneyIT','test'],['-o','-B','test-compile'],['-o','-B','-Dtest=StaffOidcJourneyIT','test']]
    if arguments[:len(prefix)]!=prefix or arguments[len(prefix):] not in allowed:raise RuntimeError('Tooling-only executable/goal refused')
def ph_tooling_prepare():
    import re
    s=ph_state();path=utility.owned_path(s['path']);s['resources']=ph_resources();ph_save(s)
    # No browser/native artifacts, PostgreSQL, OIDC, synthetic secrets or application opt-in.
    env=original_runtime_environment();env.update({k:os.environ[k] for k in PH_PUBLIC if k in os.environ});env.update(MVNW_VERBOSE='true',MAVEN_SKIP_RC='true')
    env.pop('PLAYWRIGHT_MODULE_PATH',None)
    home=Path.home()/'.m2';home.mkdir(mode=0o700,exist_ok=True)
    facts={'settingsPresent':(home/'settings.xml').exists(),'toolchainsPresent':(home/'toolchains.xml').exists(),'repositoryWritable':os.access(home,os.W_OK),'workingDirectoryExists':(ROOT/'backend').is_dir(),'wrapperExecutable':os.access(ROOT/'backend/mvnw',os.X_OK)}
    print(json.dumps({'toolingConfiguration':facts}),flush=True)
    if not all(facts[k] for k in ['repositoryWritable','workingDirectoryExists','wrapperExecutable']):raise RuntimeError('Unexpected tooling configuration; no secret/config loading')
    # Java emits properties to stderr: use a private bounded capture, never dump the environment.
    process=subprocess.run([str(Path(os.environ['JAVA_HOME'])/'bin/java'),'-XshowSettings:properties','-version'],capture_output=True,text=True,timeout=20,env=env)
    text=process.stdout+process.stderr
    if process.returncode or not re.search(r'(?m)^\s*java.runtime.version = 25\.0\.4\.1\+1-LTS\s*$',text) or not re.search(r'(?m)^\s*java.vendor = Eclipse Adoptium\s*$',text):raise RuntimeError('Exact tooling Java runtime rejected')
    for name,content in [('maven-settings.xml','<settings xmlns="http://maven.apache.org/SETTINGS/1.2.0"><interactiveMode>false</interactiveMode></settings>'),('maven-toolchains.xml','<toolchains/>'),('maven-download.wgetrc','tries=1\ntimeout=30\n')]:
        with os.fdopen(os.open(path/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'w') as file:file.write(content)
    env['WGETRC']=str(path/'maven-download.wgetrc')
    deadline=time.monotonic()+min(1200,ph_budget(s,120))
    for name,args in [('backend-toolchain',['--version']),('backend-dependencies',['-B','test-compile']),('backend-provider-dependencies',['-B','-Dtest=StaffOidcJourneyIT','test']),('backend-offline-dependencies',['-o','-B','test-compile']),('backend-offline-provider',['-o','-B','-Dtest=StaffOidcJourneyIT','test'])]:
        ph_stage(name,['./mvnw',*args],ROOT/'backend',env,path,deadline)
        if name=='backend-toolchain':ph_maven_version((path/(name+'.log')).read_text(errors='replace'))
        print(json.dumps({'toolingStage':name,'status':'PASS'}),flush=True)
    artifacts={}
    for suffix in ['org/apache/maven/plugins/maven-surefire-plugin/3.5.6/maven-surefire-plugin-3.5.6.jar','org/apache/maven/surefire/surefire-junit-platform/3.5.6/surefire-junit-platform-3.5.6.jar']:
        p=home/'repository'/suffix;side=p.with_suffix('.jar.sha1')
        if not p.is_file() or not side.is_file() or not re.fullmatch('[a-fA-F0-9]{40}',side.read_text().strip()) or hashlib.sha1(p.read_bytes()).hexdigest()!=side.read_text().strip().lower():raise RuntimeError('Required plugin/provider checksum unavailable')
        artifacts[suffix]=digest(p)
    result={'status':'PASS','java':'25.0.4.1+1-LTS','maven':'3.9.16','surefire':'3.5.6','provider':'JUnitPlatformProvider','onlineAndOfflineResolution':'PASS','artifactSha256':artifacts,'applicationStarted':False,'postgresStarted':False,'oidcStarted':False,'browserStarted':False}
    utility.private_json(path/'tooling-result.json',result);print(json.dumps({'toolingResult':result}),flush=True)

def ph_main(args):
    if args==['--part1-hosted-relay-child']:return relay_child_entry()
    if args and args[0]=='--part1-hosted-browser-env':return ph_browser_env(args[1:])
    if args and args[0]=='--part1-hosted-app-env':return ph_app_env(args[1:])
    if len(args)==2 and args[0]=='--part1-hosted-entry':return ph_entry(args[1])
    if len(args)==2 and args[0]=='--part1-hosted-receive':return ph_receive(args[1])
    ph_context()
    if ph_db_only():return pdb_main(args)
    ph_configure()
    if ph_tooling() and args not in [['--part1-hosted-source'],['--part1-hosted-prepare'],['--part1-hosted-cleanup']]:raise RuntimeError('Tooling-only phase denied')
    if args==['--part1-hosted-source']:ph_source();return 0
    if args==['--part1-hosted-tools']:ph_tools();return 0
    if args==['--part1-hosted-cleanup']:ph_cleanup();return 0
    s=ph_state();path=utility.owned_path(s['path']);ph_budget(s)
    if ph_tooling():return ph_tooling_prepare()
    if s['smoke']!='PASS':raise RuntimeError('Actual hosted sandbox qualification required')
    os.environ['PLAYWRIGHT_MODULE_PATH']=s['playwrightModule'];os.environ['DOCKER_HOST']='unix:///var/run/docker.sock'
    if args==['--part1-hosted-browser-broker']:return ph_browser_broker(path)
    if args==['--part1-hosted-prepare']:
        ph_resources();ph_toolchain();hosted_pull(utility.IMAGE,time.monotonic()+min(120,ph_budget(s)))
        # Existing pinned wrapper/lock dependency acquisition occurs before isolated runtime.
        (Path.home()/'.m2').mkdir(mode=0o700,exist_ok=True)
        env=ph_runtime_env();deadline=time.monotonic()+min(400,ph_budget(s,1800))
        ph_stage('backend-toolchain',['./mvnw','--version'],ROOT/'backend',env,path,deadline)
        ph_maven_version((path/'backend-toolchain.log').read_text(errors='replace'))
        ph_stage('frontend-dependencies',['npm','ci','--ignore-scripts'],ROOT/'frontend',env,path,deadline)
        ph_stage('backend-dependencies',['./mvnw','-B','test-compile'],ROOT/'backend',env,path,deadline)
        ph_stage('backend-provider-dependencies',['./mvnw','-B','-Dtest=StaffOidcJourneyIT','test'],ROOT/'backend',env,path,deadline)
        ph_supervise('prepare',path,None);return 0
    if args==['--part1-hosted-execute']:
        ph_resources();ph_budget(s,1800);receipt=path/'sql-approved.json';utility.private_json(receipt,ph_admission()['fixtureSqlAdmission'])
        try:ph_supervise('execute',path,str(receipt));s=ph_state();s['staff']='PASS';ph_save(s)
        finally:ph_cleanup()
        return 0
    if len(args)==3 and args[0]=='--part1-hosted-inside' and args[1] in ['prepare','execute'] and args[2]==str(path):
        if args[1]=='prepare':ph_prepare_inside(path)
        elif relay_selected():relay_execute(path,str(path/'sql-approved.json'))
        else:utility.execute(path,str(path/'sql-approved.json'))
        return 0
    raise RuntimeError('Unknown hosted successor mode refused')

# Separately admitted DB-only controller. Never calls application execute or SQL fixtures.
PDB_REQUEST='b6b77251ca142882e418a9a64e5db065e4df9f42004bb95f17fec46087aa9566'
def ph_db_only():return os.environ.get('CINENEST_PART1_DB_ONLY')=='true'
def pdb_count(key,maximum):
    s=ph_state();counts=s.setdefault('dbCounts',{});value=counts.get(key,0)
    if type(value) is not int or not 0<=value<maximum:raise RuntimeError('DB diagnostic operation limit exhausted')
    counts[key]=value+1;ph_save(s)
def pdb_run(args,timeout=15,**kwargs):
    s=ph_state();remaining=ph_budget(s,120)
    if s.get('dbStartedEpoch') is not None:remaining=min(remaining,600-(time.time()-s['dbStartedEpoch'])-120)
    if remaining<=0:raise RuntimeError('DB diagnostic cleanup reserve exhausted')
    return PH_ORIGINAL_RUN(args,timeout=max(1,min(timeout,int(remaining))),**kwargs)
def pdb_projection(cleanup=False):
    # Build balanced JSON; index handles absent optional fields in Docker's strict raw-map fallback.
    def leaf(*keys):return '{{json (index . '+' '.join(json.dumps(k) for k in keys)+')}}'
    def obj(items):return '{'+','.join(json.dumps(k)+':'+v for k,v in items)+'}'
    if cleanup:
        return obj([('Id',leaf('Id')),('Name',leaf('Name')),('Config',obj([('Labels',leaf('Config','Labels'))])),('State',obj([('Running',leaf('State','Running'))]))])
    config=obj([(k,leaf('Config',k)) for k in ['Image','Labels','ExposedPorts']])
    state=[(k,leaf('State',k)) for k in ['Status','Running','ExitCode','OOMKilled','Dead','Restarting']]
    state.append(('HealthStatus','{{with (index . "State" "Health")}}{{json (index . "Status")}}{{else}}null{{end}}'))
    host=obj([(k,leaf('HostConfig',k)) for k in ['NanoCpus','Memory','MemorySwap','PidsLimit','ShmSize','Tmpfs','CgroupParent','Privileged','RestartPolicy','NetworkMode','PortBindings']])
    network=obj([(k,leaf('NetworkSettings',k)) for k in ['SandboxID','Ports','Networks']])
    return obj([('Id',leaf('Id')),('Name',leaf('Name')),('Config',config),('State',obj(state)),('HostConfig',host),('NetworkSettings',network)])
def pdb_container(path,cleanup=False):
    pdb_count('containerInspections',3);owner=json.loads((path/'ownership.json').read_text())
    data=json.loads((pdb_cleanup_run if cleanup else pdb_run)(['docker','container','inspect',owner['name'],'--format',pdb_projection(cleanup=cleanup)]))
    if data.get('Name')!='/'+owner['name'] or data.get('Config',{}).get('Labels',{}).get(utility.LABEL)!=owner['owner']:raise RuntimeError('DB diagnostic foreign container refused')
    if not __import__('re').fullmatch('[a-f0-9]{64}',data.get('Id','')):raise RuntimeError('DB diagnostic container metadata malformed')
    if cleanup and type(data.get('State',{}).get('Running')) is not bool:raise RuntimeError('DB cleanup running state unavailable')
    s=ph_state()
    if s.get('dbContainerId') and s['dbContainerId']!=data.get('Id'):raise RuntimeError('DB diagnostic container identity drift')
    return data
def pdb_network(path,cleanup=False):
    pdb_count('networkInspections',2);ref=json.loads((path/'isolated-network.json').read_text());owner=json.loads((path/'ownership.json').read_text())
    data=json.loads((pdb_cleanup_run if cleanup else pdb_run)(['docker','network','inspect',ref['id']]))[0]
    if data.get('Id')!=ref['id'] or data.get('Name')!=owner['name']+'-isolated' or data.get('Internal') is not True or data.get('Driver')!='bridge' or data.get('Labels',{}).get('cinenest.part1-network-owner')!=owner['owner']:raise RuntimeError('DB diagnostic network isolation or ownership differs')
    return data
def pdb_version(raw):
    import re
    d=json.loads(raw);out={}
    for side in ['Client','Server']:
        row=d.get(side,{});v=row.get('Version','');a=row.get('Arch','');api=row.get('ApiVersion','')
        if not re.fullmatch(r'[0-9]+(?:\.[0-9]+){1,3}(?:[-+][A-Za-z0-9.-]+)?',v) or a not in ['amd64','x86_64'] or not re.fullmatch(r'[0-9]+\.[0-9]+',api):raise RuntimeError('DB diagnostic Docker identity unavailable')
        out[side.lower()]={'version':v,'architecture':a,'apiVersion':api}
    return out
def pdb_log_codes(text):
    # Fixed classes only; raw startup output, including arbitrary exception text, never leaves custody.
    rules={'TLS_INPUT_MISSING':lambda t:'/run/input-tls/' in t and any(x in t for x in ['cannot stat','can\'t stat','No such file']), 'TLS_INPUT_PERMISSION':lambda t:'/run/input-tls/' in t and 'Permission denied' in t,'TLS_PRIVATE_KEY_PERMISSIONS':lambda t:'private key file' in t and ('permissions' in t or 'could not load' in t),'PGDATA_PERMISSION':lambda t:'Permission denied' in t and any(x in t for x in ['initdb','/var/lib/postgresql']),'POSTGRES_READY':lambda t:'database system is ready to accept connections' in t,'POSTGRES_FATAL':lambda t:'FATAL:' in t,'POSTGRES_PANIC':lambda t:'PANIC:' in t}
    return sorted(k for k,f in rules.items() if f(text))
def pdb_logs(path,identifier):
    import select
    pdb_count('containerLogReads',1);target=path/'db-startup-private.log';fd=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    chunks=[];size=0;deadline=time.monotonic()+10
    proc=subprocess.Popen(['docker','logs','--tail','80',identifier],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=utility.local_docker_environment(original_runtime_environment()))
    try:
        while time.monotonic()<deadline and size<65536:
            ready,_,_=select.select([proc.stdout],[],[],max(0,deadline-time.monotonic()))
            if not ready:break
            block=os.read(proc.stdout.fileno(),min(4096,65536-size))
            if not block:break
            os.write(fd,block);chunks.append(block);size+=len(block)
    finally:
        os.close(fd)
        if proc.poll() is None:proc.terminate()
        try:proc.wait(timeout=3)
        except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=3)
        proc.stdout.close()
    return {'classes':pdb_log_codes(b''.join(chunks).decode(errors='replace')),'boundedBytes':size,'rawTextIncluded':False}
PDB_ENTRY=('mkdir -p /tmp/cinenest-tls && cp /run/input-tls/ca.crt /run/input-tls/server.crt '
 '/run/input-tls/server.key /tmp/cinenest-tls/ && chown -R postgres:postgres /tmp/cinenest-tls '
 '&& chmod 600 /tmp/cinenest-tls/server.key && exec docker-entrypoint.sh postgres '
 '-c ssl=on -c ssl_cert_file=/tmp/cinenest-tls/server.crt '
 '-c ssl_key_file=/tmp/cinenest-tls/server.key -c ssl_ca_file=/tmp/cinenest-tls/ca.crt')
def pdb_command(path,tls,owner):
    # Retain the sole container until explicit cleanup so an early exit cannot erase its diagnostics.
    return ['docker','run','--pull=never','--detach','--name',owner['name'],'--label',utility.LABEL+'='+owner['owner'],'--cpus=1','--memory=1g','--memory-swap=1g','--pids-limit=128','--shm-size=16m','--tmpfs','/var/lib/postgresql:rw,size=496m','--tmpfs','/tmp:rw,size=32m','--mount','type=bind,source='+str(tls)+',target=/run/input-tls,readonly','--publish','127.0.0.1::5432','--env','POSTGRES_DB=cinenest_test','--env','POSTGRES_USER=cinenest_test','--env','POSTGRES_PASSWORD','--entrypoint','sh',utility.IMAGE,'-ec',PDB_ENTRY]
def pdb_snapshot(container,network):
    PH_CONTAINER_LIMITS(container)
    if container['HostConfig'].get('CgroupParent')!=ph_slice() or container['HostConfig'].get('Privileged') is not False or container['HostConfig'].get('RestartPolicy',{}).get('Name') not in ['','no']:raise RuntimeError('DB diagnostic container security differs')
    if set(container['NetworkSettings']['Networks'])!={network['Name']}:raise RuntimeError('DB diagnostic additional network refused')
    d=ph_database_endpoint_diagnostics(container,network);options=network.get('Options') or {}
    d['gatewayMode']=options.get('com.docker.network.bridge.gateway_mode_ipv4') if options.get('com.docker.network.bridge.gateway_mode_ipv4') in ['nat','routed','nat-unprotected','isolated'] else 'DEFAULT_OR_UNKNOWN'
    d['postgresExposed']=isinstance(container['Config'].get('ExposedPorts'),dict) and '5432/tcp' in container['Config']['ExposedPorts'];d['topology']='HOST_TO_CONTAINER_LOOPBACK_PUBLISHED_PORT'
    d['healthStatus']=container['State'].get('HealthStatus') if container['State'].get('HealthStatus') in ['healthy','unhealthy','starting'] else 'NONE_OR_UNKNOWN'
    d['networkModeIsOwnedInternal']=container['HostConfig'].get('NetworkMode')==network['Name'];sandbox=container['NetworkSettings'].get('SandboxID');d['networkNamespacePresent']=isinstance(sandbox,str) and __import__('re').fullmatch('[a-f0-9]{64}',sandbox) is not None
    return d
def pdb_tls(port,ca,hostname):
    import socket,ssl,struct
    context=ssl.create_default_context(cafile=str(ca));context.minimum_version=ssl.TLSVersion.TLSv1_2
    try:
        with socket.create_connection(('127.0.0.1',port),timeout=3) as plain:
            plain.sendall(struct.pack('!II',8,80877103))
            if plain.recv(1)!=b'S':return 'FAIL_TLS_NOT_SUPPORTED'
            with context.wrap_socket(plain,server_hostname=hostname) as secure:return 'PASS' if secure.version() in ['TLSv1.2','TLSv1.3'] else 'FAIL_PROTOCOL'
    except ssl.SSLCertVerificationError:return 'CERTIFICATE_REJECTED'
    except (OSError,ssl.SSLError):return 'FAIL_CONNECTION'
PDB_STAGES=['RESOURCE_PREFLIGHT','DOCKER_VERSION','IMAGE_PREPARE','TLS_CREATION','CONTAINER_CREATION','NETWORK_SNAPSHOT','CONTAINER_SNAPSHOT','STARTUP_LOG','READINESS','TLS','RESULT']
def pdb_stage(name):
    if name not in PDB_STAGES:raise RuntimeError('Unknown DB diagnostic stage')
    state=ph_state();state['dbStage']=name;ph_save(state)
def pdb_failure_code(failure):
    known={'DB diagnostic Docker identity unavailable':'DOCKER_IDENTITY_UNAVAILABLE','DB diagnostic existing tools unavailable':'EXISTING_TOOLS_UNAVAILABLE','Actual available RAM below8GiB':'MEMORY_FLOOR','Actual Ubuntu22/AppArmor environment unavailable':'RUNNER_SECURITY_CONTEXT','DB diagnostic operation limit exhausted':'OPERATION_LIMIT','DB diagnostic cleanup reserve exhausted':'CLEANUP_RESERVE','DB diagnostic runtime/cleanup deadline exhausted':'RUNTIME_DEADLINE','DB diagnostic foreign container refused':'FOREIGN_CONTAINER','DB diagnostic network isolation or ownership differs':'NETWORK_ISOLATION','DB diagnostic container security differs':'CONTAINER_SECURITY','DB diagnostic additional network refused':'UNEXPECTED_NETWORK'}
    if type(failure) is RuntimeError:
        for text,code in known.items():
            if failure.args==(text,):return code
    relay_code=relay_failure_code(failure)
    if relay_code!='RELAY_UNCLASSIFIED_SAFE_STOP':return relay_code
    if isinstance(failure,subprocess.TimeoutExpired):return 'COMMAND_TIMEOUT'
    if isinstance(failure,subprocess.CalledProcessError):
        error=failure.stderr[-65536:] if isinstance(failure.stderr,str) else ''
        if 'template' in error.lower() and 'Health' in error and ('map has no entry' in error or "can't evaluate field" in error):return 'INSPECT_OPTIONAL_HEALTH_TEMPLATE'
        if 'template parsing error' in error.lower():return 'INSPECT_TEMPLATE_ERROR'
        return 'COMMAND_NONZERO'
    return 'UNCLASSIFIED_SAFE_STOP'
def pdb_diagnose():
    import platform,secrets
    s=ph_state();path=utility.owned_path(s['path']);ph_budget(s,600)
    adapter=HostedRelayTransport() if relay_selected() else None
    if adapter is not None:adapter.authorize(path)
    if s.get('dbConsumed'):raise RuntimeError('DB diagnostic consumed; no restart')
    pdb_stage('RESOURCE_PREFLIGHT');s=ph_state();s['resources']=ph_resources();ph_save(s)
    if platform.machine()!='x86_64' or not shutil.which('openssl') or not shutil.which('docker'):raise RuntimeError('DB diagnostic existing tools unavailable')
    pdb_stage('DOCKER_VERSION');s=ph_state();utility.local_docker_environment();s['dockerVersion']=pdb_version(pdb_run(['docker','version','--format','{{json .}}']))
    ph_save(s);pdb_stage('IMAGE_PREPARE');hosted_pull(utility.IMAGE,time.monotonic()+min(180,ph_budget(s,600)))
    s=ph_state();s['dbImageAcquired']=True;ph_save(s)
    s=ph_state();s.update(dbConsumed=True,dbStartedEpoch=time.time(),dbCounts={});ph_save(s)
    env=original_runtime_environment();env.update(POSTGRES_PASSWORD=secrets.token_hex(24),CINENEST_CUSTOMER_TLS_PASSWORD=secrets.token_hex(24))
    pdb_stage('TLS_CREATION');tls=certificates(path,env);owner=json.loads((path/'ownership.json').read_text())
    pdb_stage('CONTAINER_CREATION');s=ph_state();s['dbCreationReserved']=True;ph_save(s)
    command=pdb_command(path,tls,owner)
    if adapter is not None:command=adapter.creation_command(command)
    identifier=ph_run(command,env=env,timeout=min(30,int(ph_budget(s))))
    if not __import__('re').fullmatch('[a-f0-9]{64}',identifier):raise RuntimeError('DB diagnostic container creation response invalid')
    if adapter is not None:adapter.container_created(path,identifier)
    s=ph_state();s['dbContainerId']=identifier;ph_save(s);pdb_stage('NETWORK_SNAPSHOT');network=pdb_network(path);snapshots=[];current=None
    s=ph_state();s['dbNetworkId']=network['Id'];ph_save(s);pdb_stage('CONTAINER_SNAPSHOT')
    for delay in [0,2]:
        if delay:time.sleep(delay)
        current=pdb_container(path);snapshots.append(pdb_snapshot(current,network))
        s=ph_state();s['dbSnapshots']=snapshots;ph_save(s)
    pdb_stage('STARTUP_LOG');logs=pdb_logs(path,identifier);s=ph_state();s['dbStartup']=logs;ph_save(s)
    latest=snapshots[-1];readiness='NOT_RUN';tls_result='NOT_RUN';bad_host='NOT_RUN'
    if latest['containerRunning'] and (latest['actualLoopbackBindingValid'] or adapter is not None):
        pdb_stage('READINESS')
        for _ in range(10):
            pdb_count('readinessProbes',10)
            probe=subprocess.run(['docker','exec',identifier,'pg_isready','-h','127.0.0.1','-U','cinenest_test'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=3,env=utility.local_docker_environment(env))
            if probe.returncode==0:
                readiness='PASS'
                state=ph_state();state['relayContainerId']=identifier;state['relayDatabaseReady']='PASS';ph_save(state);break
            readiness='FAIL';time.sleep(.5)
        if readiness=='PASS':
            if adapter is not None:
                adapter.network=network
                port=int(adapter.endpoint(path,current,env,time.monotonic()+min(480,ph_budget(ph_state()))))
            else:port=int(current['NetworkSettings']['Ports']['5432/tcp'][0]['HostPort'])
            s=ph_state();s['dbHostPort']=port;ph_save(s)
            pdb_stage('TLS');pdb_count('tlsConnections',2);tls_result=pdb_tls(port,tls/'ca.crt','localhost')
            if adapter is not None and tls_result!='PASS':raise RuntimeError('Relay TLS validation failed')
            pdb_count('tlsConnections',2);bad_host=pdb_tls(port,tls/'ca.crt','unapproved.invalid')
    cause='UNKNOWN'
    if latest['oomKilled']:cause='VERIFIED_CONTAINER_OOM'
    elif not latest['containerRunning'] and 'TLS_INPUT_MISSING' in logs['classes']:cause='VERIFIED_TLS_INPUT_FILES_MISSING_DURING_CONTAINER_ENTRYPOINT'
    elif not latest['containerRunning'] and 'TLS_INPUT_PERMISSION' in logs['classes']:cause='VERIFIED_TLS_INPUT_PERMISSION_FAILURE'
    elif not latest['containerRunning'] and 'TLS_PRIVATE_KEY_PERMISSIONS' in logs['classes']:cause='VERIFIED_POSTGRES_TLS_KEY_PERMISSION_FAILURE'
    pdb_stage('RESULT');s=ph_state();s['dbResult']={'diagnostic':'PASS_EVIDENCE_CAPTURED','cause':cause,'containerStartup':'PASS' if latest['containerRunning'] else 'FAIL','postgresReadiness':readiness,'endpointDiscovery':'PASS' if latest['actualLoopbackBindingValid'] else 'FAIL','tls':tls_result,'invalidHostname':bad_host,'staff':'NOT_RUN','applicationStarted':False,'sqlExecuted':False};ph_save(s)
    if adapter is not None:
        s['dbResult'].update(transport='OWNED_LOOPBACK_RELAY',endpointDiscovery='PASS' if tls_result=='PASS' else 'FAIL',containerRunning='PASS' if latest['containerRunning'] else 'FAIL',databaseReady=readiness,transportReady='PASS' if tls_result=='PASS' else 'FAIL',jdbcConnection='NOT_RUN_NO_SQL_OR_JDBC_AUTHORITY_IN_DB_ONLY_MODE')
        ph_save(s)
    print(json.dumps({'databaseDiagnostic':s['dbResult']}),flush=True)
def pdb_cleanup_run(args,timeout=15):
    state=ph_state();remaining=ph_budget(state,0)
    if state.get('dbStartedEpoch') is not None:remaining=min(remaining,600-(time.time()-state['dbStartedEpoch']))
    if remaining<=0:raise RuntimeError('DB diagnostic runtime/cleanup deadline exhausted')
    return PH_ORIGINAL_RUN(args,timeout=max(1,min(timeout,int(remaining))))
def pdb_cleanup():
    if not PH_STATE.exists():print('NOT_RUN no DB diagnostic reservation');return
    s=ph_state();path=utility.owned_path(s['path']);errors=[];owner=json.loads((path/'ownership.json').read_text())
    if s.get('dbCleanupComplete') is True and s.get('cleanup')=='PASS':print('PASS DB-only cleanup already verified; no repeated provider operations');return
    try:
        relay_stop(path)
        if s.get('dbCreationReserved'):
            current=pdb_container(path,cleanup=True);identifier=current['Id']
            if current.get('State',{}).get('Running'):pdb_cleanup_run(['docker','stop','--time','5',identifier],timeout=15)
            pdb_cleanup_run(['docker','rm',identifier],timeout=15)
            if pdb_cleanup_run(['docker','ps','-aq','--no-trunc','--filter','id='+identifier],timeout=10):raise RuntimeError('DB diagnostic container cleanup unverified')
        ref=path/'isolated-network.json'
        if ref.exists():
            network=pdb_network(path,cleanup=True)
            s=ph_state();s['dbNetworkId']=network['Id'];ph_save(s)
            if network.get('Containers'):raise RuntimeError('DB diagnostic foreign network occupants')
            pdb_cleanup_run(['docker','network','rm',network['Id']],timeout=15)
            if pdb_cleanup_run(['docker','network','ls','-q','--filter','id='+network['Id']],timeout=10):raise RuntimeError('DB diagnostic network cleanup unverified')
            ref.unlink()
        port=s.get('dbHostPort')
        if port and pdb_cleanup_run(['ss','-H','-ltn','sport','=',':'+str(port)],timeout=10):raise RuntimeError('DB diagnostic port still open')
    except Exception as failure:errors.append(type(failure).__name__)
    try:
        for name in ['tls','db-startup-private.log']:
            p=path/name
            if p.is_symlink() or (p.exists() and p.stat().st_uid!=os.getuid()):raise RuntimeError('DB diagnostic cleanup ownership differs')
            if p.is_dir():shutil.rmtree(p)
            elif p.exists():p.unlink()
        if s.get('dbImageAcquired') and not s.get('initialImages',{}).get(utility.IMAGE,True) and hosted_image_present(utility.IMAGE):pdb_cleanup_run(['docker','image','rm',utility.IMAGE],timeout=30)
    except Exception as failure:errors.append(type(failure).__name__)
    s=ph_state();s['cleanup']='FAIL' if errors else 'PASS';s['dbCleanupComplete']=not errors;ph_save(s)
    summary={'requestSha256':PDB_REQUEST,'runId':s['runId'],'sourceSha':s['sha'],'image':utility.IMAGE,'resources':s.get('resources',{}),'dockerVersion':s.get('dockerVersion',{}),'snapshots':s.get('dbSnapshots',[]),'startup':s.get('dbStartup',{}),'result':s.get('dbResult',{'diagnostic':'FAIL_STOPPED','cause':'UNKNOWN'}),'counts':s.get('dbCounts',{}),'failureStage':s.get('dbStage') if s.get('dbStage') in PDB_STAGES else 'UNKNOWN','failureCode':s.get('dbFailureCode','NONE'),'failureClass':s.get('dbFailureClass','NONE'),'failureExitCode':s.get('dbFailureExitCode','UNKNOWN'),'cleanup':s['cleanup'],'cleanupFailureClasses':sorted(set(errors)),'ownedContainerId':s.get('dbContainerId') if __import__('re').fullmatch('[a-f0-9]{64}',s.get('dbContainerId','')) else 'NOT_CAPTURED','ownedNetworkId':s.get('dbNetworkId') if __import__('re').fullmatch('[a-f0-9]{64}',s.get('dbNetworkId','')) else 'NOT_CAPTURED','rawLogsUploaded':False,'relay':relay_diagnostics(path),'staff':'NOT_RUN','applicationStarted':False,'production':'NO_GO'}
    print(json.dumps({'databaseOnlySummary':summary}),flush=True)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as out:out.write('### DB-only diagnostic\n\n```json\n'+json.dumps(summary,indent=2)+'\n```\n')
    if errors:raise RuntimeError('DB diagnostic cleanup failed')
def pdb_main(args):
    if args not in [['--part1-hosted-source'],['--part1-hosted-diagnose'],['--part1-hosted-cleanup']]:raise RuntimeError('DB-only authority cannot execute application/tooling/browser phase')
    try:
        if args==['--part1-hosted-source']:ph_source();return 0
        if args==['--part1-hosted-diagnose']:pdb_diagnose();return 0
        pdb_cleanup();return 0
    except Exception as failure:
        kind=type(failure).__name__;kind=kind if kind in ['RuntimeError','ValueError','KeyError','TypeError','CalledProcessError','TimeoutExpired','OSError','FileExistsError','FileNotFoundError','PermissionError','JSONDecodeError'] else 'UNKNOWN_EXCEPTION'
        if PH_STATE.exists():
            state=ph_state();state['dbFailureClass']=kind;state['dbFailureCode']=pdb_failure_code(failure);state['dbFailureExitCode']=failure.returncode if isinstance(failure,subprocess.CalledProcessError) and type(failure.returncode) is int and 0<=failure.returncode<=255 else 'UNKNOWN';ph_save(state)
        print(json.dumps({'databaseDiagnosticFailure':{'phase':args[0],'classification':kind,'code':pdb_failure_code(failure),'rawTextIncluded':False,'automaticRetry':False}}),flush=True);return 1

# Source fragment installed only in the admitted qualification helper.
RELAY_SOURCE_REQUEST='4429db50f699bbdd782598def7e7dc83f23f547726804ab1cac8225c1265b663'
RELAY_BUFFER=65536
PH_ACTIVE_RELAY=None

def relay_selected():
    if not ph_combined_mode():return False
    v=runpy.run_path(str(ROOT/'knowledge/execution/validate_execution.py'))
    guard=v.get('TRANSPORT_runtime_errors')
    if guard is None or guard():return False
    relay_authority();return True

def relay_execute(path,reference):
    global PH_ACTIVE_RELAY
    if PH_ACTIVE_RELAY is not None:raise RuntimeError('Relay adapter already active')
    adapter=HostedRelayTransport();PH_ACTIVE_RELAY=adapter
    try:return utility.execute(path,reference,transport=adapter)
    finally:PH_ACTIVE_RELAY=None


RELAY_RUNTIME_REQUEST='af8993f35c5b0fa4c34c043fa67a454be2c95f6e8db3b94d988d7e35e9713c18'
RELAY_RUNTIME_OWNER_EVIDENCE='d622db36cab7899d50fc357de14516fd508de1015e1ae3a01f5e66e3a8d95e12'

def relay_read_record():
    # Parse only the inert canonical record, never execute/compile the historical validator.
    import ast
    record=None;expected=None
    with (ROOT/'knowledge/execution/validate_execution.py').open() as source:
        for line in source:
            if line.startswith('PH_RECORD=json.loads('):record=json.loads(ast.literal_eval(line[len('PH_RECORD=json.loads('):].rstrip()[:-1]))
            elif line.startswith('PH_RECORD_SHA='):expected=ast.literal_eval(line.split('=',1)[1])
    if not isinstance(record,dict) or hashlib.sha256(json.dumps(record,sort_keys=True,separators=(',',':')).encode()).hexdigest()!=expected:raise RuntimeError('Relay canonical source record integrity mismatch')
    return record

def relay_child_authority():
    if RELAY_RUNTIME_REQUEST is None or RELAY_RUNTIME_OWNER_EVIDENCE is None:raise RuntimeError('Separate verified relay runtime admission missing')
    # A local flag/dictionary cannot change these source-bound approved-request anchors.
    record=relay_read_record();source=record.get('transportSourceAuthority',{});approved=record.get('transportExecutionAttempt',{})
    if source.get('status')!='APPROVED' or source.get('requestSha256')!=RELAY_SOURCE_REQUEST or source.get('ownerEvidenceSha256')!='ac58c3447276a80c5e4558851e0af93f3fb3a2a661f8e6fd82d989f91d20c417' or digest_bytes(source.get('requestRaw','').encode())!=RELAY_SOURCE_REQUEST:raise RuntimeError('Relay genuine source evidence mismatch')
    if approved.get('status')!='READY' or approved.get('attemptsConsumed')!=0 or approved.get('ownerApproval')!='APPROVED' or approved.get('requestSha256')!=RELAY_RUNTIME_REQUEST or digest_bytes(approved.get('requestRaw','').encode())!=RELAY_RUNTIME_REQUEST or approved.get('ownerEvidenceSha256')!=RELAY_RUNTIME_OWNER_EVIDENCE or approved.get('mode') not in ['DB_TRANSPORT_ONLY','STAFF_SYNTHETIC_WITH_TRANSPORT']:raise RuntimeError('Relay genuine execution evidence mismatch')
    if approved.get('dispatchNotAfterEpoch')!=1797101428 or not 1797015028<=time.time()<1797101428:raise RuntimeError('Combined hosted dispatch approval expired or not active')
    relay_limits(approved)
    fixed={'GITHUB_ACTIONS':'true','RUNNER_ENVIRONMENT':'github-hosted','GITHUB_REPOSITORY':'Hasitha3513/Theater-Project','GITHUB_EVENT_NAME':'workflow_dispatch','GITHUB_RUN_ATTEMPT':'1','GITHUB_ACTOR':'Hasitha3513','GITHUB_TRIGGERING_ACTOR':'Hasitha3513','GITHUB_REF':'refs/heads/'+PH_BRANCH,'CINENEST_PART1_HOSTED_REQUEST':RELAY_RUNTIME_REQUEST}
    if any(os.environ.get(k)!=v for k,v in fixed.items()):raise RuntimeError('Relay genuine job identity mismatch')
    head=PH_ORIGINAL_RUN(['git','rev-parse','HEAD'])
    if head!=os.environ.get('GITHUB_SHA') or head!=os.environ.get('CINENEST_PART1_EXPECTED_SHA'):raise RuntimeError('Relay exact checkout mismatch')
    validator='knowledge/execution/validate_execution.py'
    if PH_ORIGINAL_RUN(['git','hash-object',validator])!=PH_ORIGINAL_RUN(['git','rev-parse','HEAD:'+validator]):raise RuntimeError('Relay committed evidence differs')
    for name,expected in record['sourceSha256'].items():
        if digest(ROOT/name)!=expected:raise RuntimeError('Relay installed source differs')
    if PH_STATE.is_symlink() or PH_STATE.stat().st_uid!=os.getuid() or PH_STATE.stat().st_mode&0o077:raise RuntimeError('Relay session custody invalid')
    state=json.loads(PH_STATE.read_text())
    if ph_tooling() or (approved['mode']=='DB_TRANSPORT_ONLY')!=ph_db_only():raise RuntimeError('Relay execution mode mismatch')
    if state.get('requestSha256')!=RELAY_RUNTIME_REQUEST or state.get('sha')!=head or state.get('runId')!=os.environ.get('GITHUB_RUN_ID'):raise RuntimeError('Relay exact session mismatch')
    ph_budget(state)
    return state,approved

def digest_bytes(raw):return hashlib.sha256(raw).hexdigest()

RELAY_CHILD_EVIDENCE=None
RELAY_CHILD_IDENTITY=None
RELAY_FAILURE_CODES={
 'Relay genuine execution evidence mismatch':'RELAY_EXECUTION_EVIDENCE_REJECTED',
 'Relay genuine job identity mismatch':'RELAY_JOB_IDENTITY',
 'Separate verified relay runtime admission missing':'RELAY_AUTHORITY_MISSING',
 'Relay canonical source record integrity mismatch':'RELAY_SOURCE_INTEGRITY',
 'Relay target integrity mismatch':'RELAY_TARGET_INTEGRITY',
 'Relay effective resource/security policy mismatch':'RELAY_RESOURCE_POLICY',
 'Relay effective network policy mismatch':'RELAY_NETWORK_POLICY',
 'Relay live BPF accounting unavailable':'RELAY_BPF_UNAVAILABLE',
 'Relay actual cgroup or privilege limit mismatch':'RELAY_ACTUAL_LIMITS',
 'Relay inspected IPv4/CIDR proof invalid':'RELAY_TARGET_OWNERSHIP',
 'Relay container creation/inspection mismatch':'RELAY_CONTAINER_IDENTITY',
 'Relay bounded startup timeout':'RELAY_STARTUP_TIMEOUT',
 'Relay startup failed':'RELAY_STARTUP_FAILED',
 'Relay existing unit collision':'RELAY_UNIT_COLLISION',
 'Relay cleanup foreign unit refused':'RELAY_UNIT_OWNERSHIP',
 'Relay PostgreSQL process readiness failed; no authentication PASS inferred':'DATABASE_READINESS_FAILED',
 'PostgreSQL authentication check failed':'DATABASE_AUTHENTICATION_FAILED',
 'Relay TLS or hostname negative control failed':'RELAY_TLS_FAILED',
 'Relay TLS validation failed':'RELAY_TLS_FAILED',
 'Relay unit stop unverified':'RELAY_CLEANUP_FAILED',
 'Relay listener stop unverified':'RELAY_CLEANUP_FAILED',
 'Relay process still alive':'RELAY_CLEANUP_FAILED',
 'Relay worker stop unverified':'RELAY_CLEANUP_FAILED',
 'Relay supervisor stop unverified':'RELAY_CLEANUP_FAILED'}

def relay_failure_code(failure):
    return RELAY_FAILURE_CODES.get(failure.args[0],'RELAY_UNCLASSIFIED_SAFE_STOP') if type(failure) is RuntimeError and len(failure.args)==1 and isinstance(failure.args[0],str) else 'RELAY_UNCLASSIFIED_SAFE_STOP'

def relay_diagnostics(path):
    out={'status':'NOT_RUN','rawTextIncluded':False,'automaticRetry':False}
    for filename in ['relay-failure.json','relay-launch-failure.json','relay-result.json','relay-cleanup.json']:
        p=path/filename
        if not p.exists():continue
        if p.is_symlink() or p.stat().st_uid!=os.getuid() or p.stat().st_mode&0o077 or p.stat().st_size>8192:return {'status':'UNVERIFIED','code':'RELAY_EVIDENCE_CUSTODY','rawTextIncluded':False}
        try:d=json.loads(p.read_text())
        except (OSError,ValueError):return {'status':'UNVERIFIED','code':'RELAY_EVIDENCE_FORMAT','rawTextIncluded':False}
        if not isinstance(d,dict):return {'status':'UNVERIFIED','code':'RELAY_EVIDENCE_FORMAT','rawTextIncluded':False}
        out['status']='EVIDENCE_CAPTURED'
        if filename=='relay-failure.json':out['failureCode']=d.get('code') if isinstance(d.get('code'),str) and d['code'] in set(RELAY_FAILURE_CODES.values())|{'RELAY_UNCLASSIFIED_SAFE_STOP'} else 'RELAY_UNCLASSIFIED_SAFE_STOP'
        if filename=='relay-launch-failure.json':
            out['launch']=relay_launch_diagnostics(b'',d.get('supervisorExitCode'),d.get('outputTruncated')is True,d.get('readerStopped')is True)
            out['launch']['code']=d.get('code') if isinstance(d.get('code'),str) and d['code'] in set(RELAY_FAILURE_CODES.values())|{'RELAY_UNCLASSIFIED_SAFE_STOP'} else 'RELAY_STARTUP_FAILED'
            out['launch']['supervisorFailureClass']=d.get('supervisorFailureClass') if d.get('supervisorFailureClass') in ['PRIVILEGE_BLOCKED','MANAGER_BUS_UNAVAILABLE','PROPERTY_REJECTED','IDENTITY_RESOLUTION_FAILED','UNIT_COLLISION','EXECUTABLE_UNAVAILABLE','LOCAL_STORAGE_EXHAUSTED','MEMORY_EXHAUSTED','UNIT_CREATION_FAILED'] else 'UNKNOWN'
            n=d.get('retainedOutputBytes');out['launch']['retainedOutputBytes']=n if type(n)is int and 0<=n<=65536 else 'UNKNOWN'
            out['launch']['childClassification']=d.get('childClassification') if d.get('childClassification') in ['RuntimeError','ValueError','TypeError','KeyError','OSError','TimeoutExpired','CalledProcessError','JSONDecodeError'] else 'UNKNOWN'
            for key,allowed in [('managerResult',{'success','exit-code','oom-kill','timeout','signal','core-dump','resources'}),('managerExitLabel',{'EXEC','CHDIR','USER','GROUP','LIMITS','NAMESPACE','SECCOMP','CAPABILITIES','KILL','TERM','ABRT','SEGV'}),('pythonStartupClass',{'MemoryError','ModuleNotFoundError','ImportError','SyntaxError','PermissionError','FileNotFoundError','OSError','RuntimeError','ValueError','KeyError','TypeError'})]:out['launch'][key]=d.get(key) if isinstance(d.get(key),str) and d[key] in allowed else 'UNKNOWN'
            value=d.get('managerExitStatus');out['launch']['managerExitStatus']=value if type(value)is int and 0<=value<=255 else 'UNKNOWN'
            # Unit facts are generated from a fixed property allowlist; never copy arbitrary receipt fields.
            out['launch']['parentFailureCode']=d.get('parentFailureCode') if isinstance(d.get('parentFailureCode'),str) and d['parentFailureCode'] in set(RELAY_FAILURE_CODES.values())|{'RELAY_UNCLASSIFIED_SAFE_STOP'} else 'RELAY_UNCLASSIFIED_SAFE_STOP'
            facts=d.get('unit',{});facts=facts if isinstance(facts,dict) else {};unit_available=facts.get('status')=='AVAILABLE' and facts.get('LoadState')=='loaded';out['launch']['unit']={'status':'AVAILABLE' if unit_available else 'UNAVAILABLE'}
            out['launch']['unit']['unitPresence']='PRESENT' if unit_available else 'NOT_FOUND' if facts.get('LoadState')=='not-found' or facts.get('unitPresence')=='NOT_FOUND' else 'UNVERIFIED'
            for key in ['configuredUidMatches','cpuQuotaMatches','ipAccountingEnabled']:out['launch']['unit'][key]=facts.get(key) if unit_available and type(facts.get(key))is bool else 'UNKNOWN'
            for key in ['ExecMainCode','ExecMainStatus','MemoryMax','MemoryPeak','TasksMax','IPIngressPackets','IPEgressPackets']:
                value=facts.get(key);out['launch']['unit'][key]=value if unit_available and type(value)is int and 0<=value<2**64-1 else 'UNKNOWN'
            for key,allowed in [('LoadState',{'loaded','not-found','error','masked'}),('ActiveState',{'active','activating','deactivating','inactive','failed'}),('Result',{'success','exit-code','signal','core-dump','watchdog','timeout','oom-kill','resources','start-limit-hit','protocol'})]:out['launch']['unit'][key]=facts.get(key) if unit_available and isinstance(facts.get(key),str) and facts[key] in allowed else 'UNKNOWN'
        if filename=='relay-result.json':
            for key,limit in [('accepted',512),('maximumConcurrentObserved',4),('bufferLimit',RELAY_BUFFER)]:
                value=d.get(key);out[key]=value if type(value)is int and 0<=value<=limit else 'UNKNOWN'
            out['tlsTerminated']=False if d.get('tlsTerminated') is False else 'UNKNOWN';out['trafficLogged']=False if d.get('trafficLogged') is False else 'UNKNOWN'
        if filename=='relay-cleanup.json':out['cleanup']='PASS' if d.get('status')=='PASS' and d.get('processAndListenerAbsent') is True else 'NOT_VERIFIED'
    return out

def relay_authority():
    v=runpy.run_path(str(ROOT/'knowledge/execution/validate_execution.py'))
    if v['PH_errors']():raise RuntimeError('Relay source admission unavailable')
    record=v['PH_RECORD'];source=record.get('transportSourceAuthority',{})
    if source.get('status')!='APPROVED' or source.get('requestSha256')!=RELAY_SOURCE_REQUEST:raise RuntimeError('Exact relay source approval missing')
    guard=v.get('TRANSPORT_runtime_errors')
    if RELAY_RUNTIME_REQUEST is None or RELAY_RUNTIME_OWNER_EVIDENCE is None or guard is None or guard():raise RuntimeError('Separate verified relay runtime admission missing')
    ph_context();state=ph_state();approved=record.get('transportExecutionAttempt',{})
    if approved.get('status')!='READY' or approved.get('attemptsConsumed')!=0 or approved.get('requestSha256')!=ph_request() or approved.get('mode') not in ['DB_TRANSPORT_ONLY','STAFF_SYNTHETIC_WITH_TRANSPORT']:raise RuntimeError('Relay runtime authority invalid or consumed')
    if state['requestSha256']!=approved['requestSha256']:raise RuntimeError('Relay session identity mismatch')
    return state,approved

def relay_validate_target(container,network,owner,reference):
    import ipaddress,re
    cid=container.get('Id','');nid=network.get('Id','')
    if not isinstance(cid,str) or not isinstance(nid,str) or not re.fullmatch('[a-f0-9]{64}',cid) or not re.fullmatch('[a-f0-9]{64}',nid):raise RuntimeError('Relay full resource IDs required')
    if container.get('Name')!='/'+owner['name'] or container.get('Config',{}).get('Labels',{}).get(utility.LABEL)!=owner['owner'] or container.get('Config',{}).get('Image')!=utility.IMAGE:raise RuntimeError('Relay container ownership mismatch')
    if nid!=reference['id'] or network.get('Name')!=owner['name']+'-isolated' or network.get('Labels',{}).get('cinenest.part1-network-owner')!=owner['owner'] or network.get('Internal') is not True or network.get('Driver')!='bridge' or network.get('EnableIPv6') is True:raise RuntimeError('Relay internal network mismatch')
    if container.get('State',{}).get('Running') is not True or container.get('HostConfig',{}).get('PortBindings'):raise RuntimeError('Relay requires running unpublished PostgreSQL')
    endpoints=container.get('NetworkSettings',{}).get('Networks',{})
    if set(endpoints)!={network['Name']}:raise RuntimeError('Relay extra network refused')
    endpoint=endpoints[network['Name']]
    if endpoint.get('NetworkID')!=nid:raise RuntimeError('Relay network identity drift')
    try:
        ip=ipaddress.IPv4Address(endpoint['IPAddress']);ranges=network['IPAM']['Config']
        private=[ipaddress.ip_network(x) for x in ['10.0.0.0/8','172.16.0.0/12','192.168.0.0/16']]
        subnets=[ipaddress.ip_network(x['Subnet'],strict=True) for x in ranges if ':' not in x.get('Subnet','')]
        if len(subnets)!=1 or not any(subnets[0].subnet_of(x) for x in private) or ip not in subnets[0] or ip in [subnets[0].network_address,subnets[0].broadcast_address] or any(str(ip)==x.get('Gateway') for x in ranges):raise ValueError()
        if set(network['Containers'])!={cid}:raise ValueError()
        attached=network['Containers'][cid]
        if attached.get('Name')!=owner['name'] or ipaddress.ip_interface(attached['IPv4Address']).ip!=ip:raise ValueError()
    except (KeyError,TypeError,ValueError):raise RuntimeError('Relay inspected IPv4/CIDR proof invalid') from None
    return {'target':str(ip),'containerId':cid,'networkId':nid,'targetPort':5432}

def relay_pump(client,upstream,deadline,stop):
    # Opaque byte forwarding: no TLS parsing, termination, credential access or traffic logging.
    import select,socket
    sockets=[client,upstream];pending={s:bytearray() for s in sockets};reading={s:True for s in sockets};half_closed=set();peak=0
    for s in sockets:s.setblocking(False)
    try:
        while time.time()<deadline and not stop.is_set():
            if not any(reading.values()) and not any(pending.values()):return peak
            reads=[s for s in sockets if reading[s] and len(pending[sockets[1-sockets.index(s)]])<RELAY_BUFFER]
            writes=[s for s in sockets if pending[s]]
            ready_r,ready_w,_=select.select(reads,writes,[],min(.1,max(0,deadline-time.time())))
            for s in ready_r:
                other=sockets[1-sockets.index(s)]
                try:data=s.recv(min(16384,RELAY_BUFFER-len(pending[other])))
                except BlockingIOError:continue
                if data:pending[other].extend(data);peak=max(peak,len(pending[other]))
                else:reading[s]=False
            for s in ready_w:
                try:sent=s.send(pending[s])
                except BlockingIOError:continue
                if sent<=0:raise OSError('Relay closed')
                del pending[s][:sent]
            for s in sockets:
                other=sockets[1-sockets.index(s)]
                if not reading[other] and not pending[s] and s not in half_closed:
                    try:s.shutdown(socket.SHUT_WR)
                    except OSError:pass
                    half_closed.add(s)
        return peak
    finally:
        for s in sockets:s.close()

def relay_description(path,run_id):
    if not __import__('re').fullmatch('[0-9]+',str(run_id)):raise RuntimeError('Relay unit identity invalid')
    return 'CineNest relay '+str(run_id)+' '+path.name

def relay_require_absent(unit):
    check=subprocess.run(['systemctl','show',unit,'--property=LoadState'],capture_output=True,text=True,timeout=5)
    data=dict(line.split('=',1) for line in check.stdout.splitlines() if '=' in line)
    if check.returncode==0 and data.get('LoadState')=='not-found':return
    if check.returncode!=0 and any(x in check.stderr.lower() for x in ['not found','could not be found']):return
    raise RuntimeError('Relay existing unit collision')


def relay_unit_arguments(path,target,seconds):
    if not 1<=seconds<=1800:raise RuntimeError('Relay deadline invalid')
    import ipaddress
    ip=ipaddress.IPv4Address(target)
    if not ip.is_private or ip.is_loopback or ip.is_link_local:raise RuntimeError('Relay target invalid')
    unit='cinenest-part1-relay-'+os.environ['GITHUB_RUN_ID']
    command=['sudo','-n','systemd-run','--uid='+str(os.getuid()),'--gid='+str(os.getgid()),'--wait','--pipe','--slice='+ph_slice(),'--unit='+unit,'--working-directory='+str(ROOT)]
    properties=['Description='+relay_description(path,os.environ['GITHUB_RUN_ID']),'CPUQuota=10%','MemoryMax=64M','MemorySwapMax=0','TasksMax=32','RuntimeMaxSec='+str(seconds),'TimeoutStopSec=5','KillMode=control-group','NoNewPrivileges=yes','CapabilityBoundingSet=','PrivateDevices=yes','ProtectSystem=strict','ProtectHome=read-only','ReadWritePaths='+str(path),'IPAddressDeny=any','IPAddressAllow=127.0.0.0/8 ::1/128 '+str(ip)+'/32','IPAccounting=yes','RestrictAddressFamilies=AF_INET AF_UNIX','RestrictSUIDSGID=yes','LockPersonality=yes','SystemCallArchitectures=native','SystemCallFilter=~@keyring @reboot @swap','InaccessiblePaths=-/home/hasitha-wijerathna/.local/share/cinenest/owner-keys -/home/hasitha-wijerathna/.config/gcloud -/home/runner/.config/gcloud -/home/runner/.aws -/home/runner/.ssh']
    command+=['--property='+p for p in properties]
    # Only public job identity and source/session identifiers; no bearer, DB password or credential environment.
    values={k:os.environ[k] for k in PH_PUBLIC+['PATH','HOME','ImageOS','ImageVersion'] if k in os.environ}
    command+=unit_environment({k:values[k] for k in ['PATH','HOME'] if k in values})
    command += [sys.executable,str(Path(__file__).resolve()),'--part1-hosted-relay-child']
    return unit,command,values

def relay_verify_unit(unit,target,description):
    import ipaddress
    names=['Description','User','NoNewPrivileges','PrivateDevices','CapabilityBoundingSet','MemoryMax','MemorySwapMax','TasksMax','CPUQuotaPerSecUSec','IPAddressDeny','IPAddressAllow','RestrictAddressFamilies','IPAccounting','IPIngressPackets','IPEgressPackets']
    raw=PH_ORIGINAL_RUN(['systemctl','show',unit,*['--property='+p for p in names]],timeout=10)
    data=dict(line.split('=',1) for line in raw.splitlines() if '=' in line)
    exact={'Description':description,'User':str(os.getuid()),'NoNewPrivileges':'yes','PrivateDevices':'yes','CapabilityBoundingSet':'','MemoryMax':'67108864','MemorySwapMax':'0','TasksMax':'32','CPUQuotaPerSecUSec':'100ms','IPAccounting':'yes'}
    if any(data.get(k)!=v for k,v in exact.items()):raise RuntimeError('Relay effective resource/security policy mismatch')
    if any(not data.get(k,'').isdigit() or not 0<=int(data[k])<2**64-1 for k in ['IPIngressPackets','IPEgressPackets']):raise RuntimeError('Relay live BPF accounting unavailable')
    try:
        deny={ipaddress.ip_network(x) for x in data['IPAddressDeny'].split()};allow={ipaddress.ip_network(x) for x in data['IPAddressAllow'].split()}
        if deny!={ipaddress.ip_network('0.0.0.0/0'),ipaddress.ip_network('::/0')} or allow!={ipaddress.ip_network('127.0.0.0/8'),ipaddress.ip_network('::1/128'),ipaddress.ip_network(target+'/32')}:raise ValueError()
        if set(data['RestrictAddressFamilies'].split())!={'AF_INET','AF_UNIX'}:raise ValueError()
    except (KeyError,ValueError):raise RuntimeError('Relay effective network policy mismatch') from None

def relay_wait_database(identifier):
    state,approved=relay_authority()
    if not isinstance(identifier,str) or __import__('re').fullmatch('[a-f0-9]{64}',identifier) is None or state.get('relayContainerId')!=identifier:raise RuntimeError('Relay readiness container identity differs')
    if state.get('relayDatabaseReady')=='PASS':return
    for _ in range(10):
        pdb_count('readinessProbes',10)
        result=subprocess.run(['docker','exec',identifier,'pg_isready','-h','127.0.0.1','-U','cinenest_test'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=3,env=utility.local_docker_environment(original_runtime_environment()))
        if result.returncode==0:
            state=ph_state();state['relayDatabaseReady']='PASS';ph_save(state);return
        time.sleep(.5)
    raise RuntimeError('Relay PostgreSQL process readiness failed; no authentication PASS inferred')

def relay_password_checks(path,identifier,env):
    state,approved=relay_authority()
    if not isinstance(identifier,str) or __import__('re').fullmatch('[a-f0-9]{64}',identifier) is None or approved.get('authenticationProbes')!=2 or state.get('relayContainerId')!=identifier or state.get('relayDatabaseReady')!='PASS' or state.get('relayTransportReady')!='PASS' or not isinstance(state.get('relayNetworkId'),str) or __import__('re').fullmatch('[a-f0-9]{64}',state['relayNetworkId']) is None:raise RuntimeError('Separate bounded PostgreSQL authentication authority missing')
    # Test the same authenticated server interface used by the relay, not initdb's
    # separate container-loopback trust path. Preserve the exact TLS hostname.
    try:target=relay_read_target(path,state.get('relayTargetSha256'))
    except (OSError,ValueError,TypeError):raise RuntimeError('Relay authentication target unavailable') from None
    if not isinstance(target,dict):raise RuntimeError('Relay authentication target invalid')
    if any(target.get(k)!=state.get(k) for k in ['requestSha256','runId','sha','path']) or target.get('containerId')!=identifier or target.get('networkId')!=state.get('relayNetworkId') or target.get('targetPort')!=5432:raise RuntimeError('Relay authentication target/session mismatch')
    try:
        address=__import__('ipaddress').IPv4Address(target['target'])
        if not any(address in __import__('ipaddress').ip_network(n) for n in ['10.0.0.0/8','172.16.0.0/12','192.168.0.0/16']):raise ValueError()
    except (KeyError,TypeError,ValueError):raise RuntimeError('Relay authentication target invalid') from None
    password=env.get('POSTGRES_PASSWORD')
    if not isinstance(password,str) or not password:raise RuntimeError('Synthetic database password unavailable')
    base=['docker','exec','--env','PGPASSWORD','--env','LC_ALL=C',identifier,'psql','--no-password','-X','-t','-A','host=localhost hostaddr='+str(address)+' port=5432 dbname=cinenest_test user=cinenest_test sslmode=verify-full sslrootcert=/tmp/cinenest-tls/ca.crt','--command','SELECT 1']
    for invalid in [False,True]:
        pdb_count('authenticationProbes',2)
        private=original_runtime_environment();private.update(PGPASSWORD='invalid-'+__import__('secrets').token_hex(24) if invalid else password,LC_ALL='C',LANG='C')
        result=subprocess.run(base,env=utility.local_docker_environment(private),capture_output=True,text=True,timeout=5)
        if (not invalid and (result.returncode!=0 or result.stdout.strip()!='1')) or (invalid and (result.returncode==0 or 'password authentication failed' not in result.stderr[:8192])):raise RuntimeError('PostgreSQL authentication check failed')
    utility.private_json(path/'database-authentication.json',{'status':'PASS','validCredentialsAccepted':True,'invalidCredentialsRejected':True,'tls':'VERIFY_FULL','operations':2,'successfulReadOnlyQueries':1,'rawTextIncluded':False,'jdbc':'NOT_INFERRED'})

def relay_read_target(path,expected_digest):
    import re
    reference=path/'relay-target.json'
    if reference.is_symlink() or reference.stat().st_uid!=os.getuid() or reference.stat().st_mode&0o077 or reference.stat().st_size>8192:raise RuntimeError('Relay target custody invalid')
    raw=reference.read_bytes()
    if not isinstance(expected_digest,str) or re.fullmatch('[a-f0-9]{64}',expected_digest) is None or hashlib.sha256(raw).hexdigest()!=expected_digest:raise RuntimeError('Relay target integrity mismatch')
    return json.loads(raw)


def relay_child():
    global RELAY_CHILD_EVIDENCE,RELAY_CHILD_IDENTITY
    if RELAY_RUNTIME_REQUEST is None or RELAY_RUNTIME_OWNER_EVIDENCE is None:raise RuntimeError('Separate verified relay runtime admission missing')
    import threading,socket,signal
    raw=sys.stdin.buffer.read(8193)
    if len(raw)>8192:raise RuntimeError('Relay input bound exceeded')
    packet=json.loads(raw);public=packet.get('public',{})
    if set(packet)!={'public','path','targetSha256'} or not isinstance(public,dict) or any(k not in PH_PUBLIC+['PATH','HOME','ImageOS','ImageVersion'] or not isinstance(v,str) for k,v in public.items()):raise RuntimeError('Relay public context invalid')
    os.environ.update(public);state,approved=relay_child_authority();path=utility.owned_path(packet['path'])
    if str(path)!=state['path']:raise RuntimeError('Relay evidence path mismatch')
    RELAY_CHILD_EVIDENCE=path;RELAY_CHILD_IDENTITY={k:state[k] for k in ['requestSha256','runId','sha']}
    group=Path('/proc/self/cgroup').read_text().strip();unit='cinenest-part1-relay-'+state['runId']
    if os.getuid()==0 or not group.endswith('/'+ph_slice()+'/'+unit+'.service'):raise RuntimeError('Relay bounded unit identity missing')
    root=Path('/sys/fs/cgroup'+group.split('0::',1)[1]);cpu=(root/'cpu.max').read_text().split()
    status=Path('/proc/self/status').read_text()
    if int(cpu[0])/int(cpu[1])!=.1 or (root/'memory.max').read_text().strip()!='67108864' or (root/'memory.swap.max').read_text().strip()!='0' or (root/'pids.max').read_text().strip()!='32' or 'NoNewPrivs:\t1' not in status or int(next(x.split(':',1)[1].strip() for x in status.splitlines() if x.startswith('CapBnd:')),16)!=0:raise RuntimeError('Relay actual cgroup or privilege limit mismatch')
    target=relay_read_target(path,packet['targetSha256'])
    if any(target.get(k)!=state.get(k) for k in ['requestSha256','runId','sha','path']):raise RuntimeError('Relay target/session mismatch')
    relay_verify_unit(unit,target['target'],relay_description(path,state['runId']))
    deadline=target['deadlineEpoch'];maximum,concurrent=relay_limits(approved)
    if not 1<=maximum<=512 or deadline<=time.time() or deadline-time.time()>1800 or target.get('targetPort')!=5432:raise RuntimeError('Relay immutable limits invalid')
    stop=threading.Event();signal.signal(signal.SIGTERM,lambda *_:stop.set());signal.signal(signal.SIGINT,lambda *_:stop.set())
    listener=socket.socket(socket.AF_INET,socket.SOCK_STREAM);listener.bind(('127.0.0.1',0));listener.listen(concurrent);listener.settimeout(.1);port=listener.getsockname()[1]
    start=Path('/proc/self/stat').read_text().rsplit(')',1)[1].split()[19]
    utility.private_json(path/'relay-ready.json',{'requestSha256':state['requestSha256'],'runId':state['runId'],'sha':state['sha'],'path':str(path),'unit':unit,'pid':os.getpid(),'startTicks':start,'port':port,'host':'127.0.0.1','containerId':target['containerId'],'networkId':target['networkId'],'transport':'OWNED_LOOPBACK_RELAY','tlsTerminated':False})
    def connect():
        upstream=socket.socket(socket.AF_INET,socket.SOCK_STREAM);upstream.settimeout(2)
        try:upstream.connect((target['target'],5432))
        except OSError:upstream.close();raise
        return upstream
    result=relay_serve(listener,connect,deadline,maximum,stop,maximum_concurrent=concurrent)
    utility.private_json(path/'relay-result.json',result)
    return 0


def relay_serve(listener,connect,deadline,maximum,stop,*,maximum_concurrent=2):
    import threading,socket
    if listener.getsockname()[0]!='127.0.0.1' or type(maximum)is not int or not 1<=maximum<=512 or type(maximum_concurrent)is not int or maximum_concurrent not in [2,4] or (maximum_concurrent==2 and maximum>128) or deadline<=time.time():raise RuntimeError('Relay listener or immutable limit invalid')
    workers=[];accepted=0;failures=set();peak_workers=0
    def worker(client):
        try:relay_pump(client,connect(),deadline,stop)
        except Exception:client.close();failures.add('CONNECTION_STOPPED')
    try:
        while time.time()<deadline and not stop.is_set() and accepted<maximum:
            workers=[x for x in workers if x.is_alive()]
            if len(workers)>=maximum_concurrent:stop.wait(.05);continue
            try:client,address=listener.accept()
            except socket.timeout:continue
            accepted+=1
            if address[0]!='127.0.0.1':client.close();failures.add('NON_LOOPBACK_CLIENT');continue
            thread=threading.Thread(target=worker,args=(client,),daemon=False);workers.append(thread);peak_workers=max(peak_workers,len(workers));thread.start()
        listener.close()
        for thread in workers:thread.join(timeout=max(0,deadline-time.time()))
    finally:
        listener.close();stop.set()
        for thread in workers:thread.join(timeout=3)
    if any(x.is_alive() for x in workers):raise RuntimeError('Relay worker stop unverified')
    return {'accepted':accepted,'maximumAccepted':maximum,'maximumConcurrentObserved':peak_workers,'maximumConcurrent':maximum_concurrent,'bufferLimit':RELAY_BUFFER,'tlsTerminated':False,'trafficLogged':False,'failureClasses':sorted(failures),'stopped':True}


def relay_child_entry():
    try:return relay_child()
    except Exception as failure:
        kind=type(failure).__name__;kind=kind if kind in ['RuntimeError','ValueError','TypeError','KeyError','OSError','TimeoutExpired','CalledProcessError','JSONDecodeError'] else 'UNKNOWN'
        code=relay_failure_code(failure)
        if RELAY_CHILD_EVIDENCE is not None:
            try:utility.private_json(RELAY_CHILD_EVIDENCE/'relay-failure.json',dict(RELAY_CHILD_IDENTITY,stage='RELAY_CHILD',classification=kind,code=code,rawTextIncluded=False))
            except (OSError,ValueError,TypeError):pass
        print(json.dumps({'relayFailure':kind,'code':code,'rawTextIncluded':False,'automaticRetry':False}),flush=True);return 1


def relay_stop(path):
    ref=path/'relay-process.json'
    if not ref.exists():return
    if ref.is_symlink() or ref.stat().st_uid!=os.getuid() or ref.stat().st_mode&0o077:raise RuntimeError('Relay cleanup custody invalid')
    info=json.loads(ref.read_text());state=ph_state();unit='cinenest-part1-relay-'+state['runId']
    if info.get('unit')!=unit or any(info.get(k)!=state[k] for k in ['requestSha256','runId','sha','path']):raise RuntimeError('Relay cleanup identity mismatch')
    description=relay_description(path,state['runId'])
    if info.get('description')!=description:raise RuntimeError('Relay cleanup identity mismatch')
    before=subprocess.run(['systemctl','show',unit,'--property=LoadState','--property=Description','--property=User','--property=ActiveState'],capture_output=True,text=True,timeout=5)
    properties=dict(line.split('=',1) for line in before.stdout.splitlines() if '=' in line)
    already_absent=before.returncode==0 and properties.get('LoadState')=='not-found' or before.returncode!=0 and any(x in before.stderr.lower() for x in ['not found','could not be found'])
    if not already_absent:
        if before.returncode!=0 or properties.get('Description')!=description or properties.get('User')!=str(os.getuid()):raise RuntimeError('Relay cleanup foreign unit refused')
        # Only the already verified owned failed unit may be released for collection.
        if properties.get('ActiveState')=='failed':subprocess.run(['sudo','-n','systemctl','reset-failed',unit],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=5)
        subprocess.run(['sudo','-n','systemctl','stop',unit],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=10)

    check=subprocess.run(['systemctl','show',unit,'--property=LoadState','--property=ActiveState'],capture_output=True,text=True,timeout=10)
    data=dict(line.split('=',1) for line in check.stdout.splitlines() if '=' in line)
    absent=check.returncode==0 and (data.get('LoadState')=='not-found' or data.get('ActiveState') in ['inactive','failed'])
    absent=absent or check.returncode!=0 and any(x in check.stderr.lower() for x in ['not found','could not be found'])
    if not absent:raise RuntimeError('Relay unit stop unverified')
    ready=path/'relay-ready.json'
    if ready.exists():
        if ready.is_symlink() or ready.stat().st_uid!=os.getuid() or ready.stat().st_mode&0o077:raise RuntimeError('Relay readiness custody invalid')
        r=json.loads(ready.read_text())
        if any(r.get(k)!=state[k] for k in ['requestSha256','runId','sha','path']) or r.get('unit')!=unit:raise RuntimeError('Relay readiness identity mismatch')
        pid=r.get('pid');port=r.get('port')
        if type(pid)is not int or pid<=1 or type(port)is not int or not 1<=port<=65535:raise RuntimeError('Relay cleanup metadata invalid')
        proc=Path('/proc')/str(pid)/'stat'
        if proc.exists() and proc.read_text().rsplit(')',1)[1].split()[19]==r.get('startTicks'):raise RuntimeError('Relay process still alive')
        if PH_ORIGINAL_RUN(['ss','-H','-ltn','sport','=',':'+str(port)],timeout=5):raise RuntimeError('Relay listener stop unverified')
    utility.private_json(path/'relay-cleanup.json',{'unit':unit,'processAndListenerAbsent':True,'status':'PASS'})
    ref.unlink()

class RelayOutputCapture:
    """Bounded in-memory drain; only allowlisted diagnostics may leave this object."""
    def __init__(self,stream):
        import threading
        self.stream=stream;self.data=bytearray();self.truncated=False;self.stop=threading.Event()
        self.thread=threading.Thread(target=self._drain,daemon=True);self.thread.start()
    def _drain(self):
        import select
        fd=self.stream.fileno();os.set_blocking(fd,False)
        try:
            while not self.stop.is_set():
                if not select.select([fd],[],[],.1)[0]:continue
                block=os.read(fd,4096)
                if not block:break
                room=65536-len(self.data);self.data.extend(block[:room]);self.truncated=self.truncated or len(block)>room
        except (OSError,ValueError):pass
    def diagnostics(self,exit_code):
        self.thread.join(timeout=1)
        return relay_launch_diagnostics(bytes(self.data),exit_code,self.truncated,not self.thread.is_alive())
    def close(self):
        self.stop.set();self.thread.join(timeout=1)
        if not self.thread.is_alive():self.stream.close();self.data.clear()
        return not self.thread.is_alive()

def relay_launch_diagnostics(raw,exit_code,truncated=False,reader_stopped=True):
    result={'stage':'RELAY_SUPERVISOR','code':'RELAY_STARTUP_FAILED','childClassification':'UNKNOWN','supervisorExitCode':exit_code if type(exit_code)is int and -255<=exit_code<=255 else 'UNKNOWN','outputTruncated':bool(truncated),'readerStopped':bool(reader_stopped),'rawTextIncluded':False,'automaticRetry':False}
    import re
    text=re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]','',raw[:65536].decode('utf-8',errors='replace'))
    result.update(managerResult='UNKNOWN',managerExitStatus='UNKNOWN',managerExitLabel='UNKNOWN',pythonStartupClass='UNKNOWN',supervisorFailureClass='UNKNOWN',retainedOutputBytes=len(raw[:65536]))
    # Classify only fixed public launcher messages; never expose matched text or values.
    lower=text.lower()
    for category,phrases in [
        ('PRIVILEGE_BLOCKED',('no new privileges flag is set','a password is required','interactive authentication required','authentication is required','access denied','permission denied')),
        ('MANAGER_BUS_UNAVAILABLE',('failed to connect to bus','failed to get d-bus connection')),
        ('PROPERTY_REJECTED',('failed to parse ip address prefix','unknown assignment','failed to parse assignment','failed to parse property','invalid property assignment','unknown property')),
        ('IDENTITY_RESOLUTION_FAILED',('failed to resolve user','failed to resolve group','invalid user','unknown user','unknown group')),
        ('UNIT_COLLISION',('already exists',)),
        ('EXECUTABLE_UNAVAILABLE',('failed to execute','failed at step exec','command not found')),
        ('LOCAL_STORAGE_EXHAUSTED',('no space left on device',)),
        ('MEMORY_EXHAUSTED',('out of memory','cannot allocate memory')),
        ('UNIT_CREATION_FAILED',('failed to start transient service unit','failed to create transient service'))]:
        if any(phrase in lower for phrase in phrases):result['supervisorFailureClass']=category;break
    hit=re.search(r'(?m)^Finished with result: (success|exit-code|oom-kill|timeout|signal|core-dump|resources)\s*$',text)
    if hit:result['managerResult']=hit[1]
    hit=re.search(r'(?m)^Main processes terminated with: code=(?:exited|killed|dumped)/status=([0-9]{1,3})(?:/([A-Z_]{1,32}))?\s*$',text)
    if hit:
        result['managerExitStatus']=int(hit[1]) if int(hit[1])<=255 else 'UNKNOWN'
        result['managerExitLabel']=hit[2] if hit[2] in ['EXEC','CHDIR','USER','GROUP','LIMITS','NAMESPACE','SECCOMP','CAPABILITIES','KILL','TERM','ABRT','SEGV'] else 'UNKNOWN'
    hit=re.search(r'(?m)^(MemoryError|ModuleNotFoundError|ImportError|SyntaxError|PermissionError|FileNotFoundError|OSError|RuntimeError|ValueError|KeyError|TypeError)(?::|$)',text)
    if hit:result['pythonStartupClass']=hit[1]
    known={'RuntimeError','ValueError','TypeError','KeyError','OSError','TimeoutExpired','CalledProcessError','JSONDecodeError','UNKNOWN'}
    for line in text.splitlines():
        if not line.startswith('{'):continue
        try:value=json.loads(line)
        except (ValueError,RecursionError):continue
        if not isinstance(value,dict) or value.get('rawTextIncluded') is not False or value.get('automaticRetry') is not False:continue
        if not isinstance(value.get('relayFailure'),str) or not isinstance(value.get('code'),str) or value['relayFailure'] not in known or value['code'] not in set(RELAY_FAILURE_CODES.values())|{'RELAY_UNCLASSIFIED_SAFE_STOP'}:continue
        result.update(code=value['code'],childClassification=value['relayFailure'])
    return result

def relay_unit_failure_facts(unit):
    if __import__('re').fullmatch('cinenest-part1-relay-[0-9]+',unit) is None:raise RuntimeError('Relay diagnostic unit identity invalid')
    names=['LoadState','ActiveState','Result','ExecMainCode','ExecMainStatus','MemoryMax','MemoryPeak','TasksMax','CPUQuotaPerSecUSec','User','IPAccounting','IPIngressPackets','IPEgressPackets']
    try:raw=PH_ORIGINAL_RUN(['systemctl','show',unit,*['--property='+k for k in names]],timeout=3)
    except (OSError,subprocess.SubprocessError):return {'status':'UNAVAILABLE','rawTextIncluded':False}
    data=dict(line.split('=',1) for line in raw.splitlines() if '=' in line)
    # Default properties of a collected/not-found unit are not actual policy evidence.
    if data.get('LoadState')!='loaded':return {'status':'UNAVAILABLE','unitPresence':'NOT_FOUND' if data.get('LoadState')=='not-found' else 'UNVERIFIED','rawTextIncluded':False}
    out={'status':'AVAILABLE','unitPresence':'PRESENT','rawTextIncluded':False}
    for k,allowed in [('LoadState',{'loaded','not-found','error','masked'}),('ActiveState',{'active','activating','deactivating','inactive','failed'}),('Result',{'success','exit-code','signal','core-dump','watchdog','timeout','oom-kill','resources','start-limit-hit','protocol'})]:out[k]=data.get(k) if data.get(k) in allowed else 'UNKNOWN'
    for k,maximum in [('ExecMainCode',255),('ExecMainStatus',255),('MemoryMax',8589934592),('MemoryPeak',8589934592),('TasksMax',8192),('IPIngressPackets',2**64-2),('IPEgressPackets',2**64-2)]:
        value=data.get(k,'');out[k]=int(value) if value.isascii() and value.isdigit() and int(value)<=maximum else 'UNKNOWN'
    out['configuredUidMatches']=data.get('User')==str(os.getuid());out['cpuQuotaMatches']=data.get('CPUQuotaPerSecUSec')=='100ms';out['ipAccountingEnabled']=data.get('IPAccounting')=='yes'
    return out

class HostedRelayTransport(utility.QualificationTransport):
    def __init__(self):
        self.binding,self.approval=relay_authority();self.network=None;self.process=None;self.capture=None;self.container_id=None
    def authorize(self,path):
        current,approval=relay_authority()
        if any(current[k]!=self.binding[k] for k in ['requestSha256','runId','sha','path']) or approval!=self.approval or str(utility.owned_path(path))!=current['path']:raise RuntimeError('Relay adapter identity changed')
    def creation_command(self,command):
        path=Path(self.binding['path']);self.authorize(path);command=list(command)
        owner=json.loads((path/'ownership.json').read_text());expected=pdb_command(path,path/'tls',owner)
        checked=list(command)
        if len(checked)>4 and checked[4]=='--rm':del checked[4]
        if checked!=expected:raise RuntimeError('Relay exact creation command differs')
        at=command.index('--publish');del command[at:at+2];return command
    def container_created(self,path,identifier):
        self.authorize(path)
        if self.container_id is not None or not isinstance(identifier,str) or __import__('re').fullmatch('[a-f0-9]{64}',identifier) is None:raise RuntimeError('Relay actual creation identity invalid')
        self.container_id=identifier
        state=ph_state()
        if state.get('relayContainerId') not in [None,identifier]:raise RuntimeError('Relay durable creation identity mismatch')
        state['relayContainerId']=identifier;ph_save(state)
    def endpoint(self,path,container,env,deadline):
        self.authorize(path)
        if container.get('Id')!=self.container_id:raise RuntimeError('Relay container creation/inspection mismatch')
        owner=json.loads((path/'ownership.json').read_text());ref=json.loads((path/'isolated-network.json').read_text())
        network=self.network
        if network is None:raise RuntimeError('Relay actual inspected network missing')
        PH_CONTAINER_LIMITS(container)
        if container['HostConfig'].get('CgroupParent')!=ph_slice():raise RuntimeError('Relay PostgreSQL outside aggregate slice')
        target=relay_validate_target(container,network,owner,ref)
        state=ph_state();state.update(relayContainerRunning='PASS',relayNetworkId=network['Id']);ph_save(state)
        relay_wait_database(self.container_id)
        if (path/'relay-process.json').exists() or (path/'relay-target.json').exists():raise RuntimeError('Relay already started; no restart')
        seconds=min(480 if self.approval['mode']=='DB_TRANSPORT_ONLY' else 1680,int(deadline-time.monotonic()),int(ph_budget(ph_state())))
        if seconds<5:raise RuntimeError('Relay cleanup reserve unavailable')
        target.update({k:self.binding[k] for k in ['requestSha256','runId','sha','path']});target['deadlineEpoch']=time.time()+seconds
        utility.private_json(path/'relay-target.json',target)
        target_sha=digest(path/'relay-target.json');state=ph_state();state['relayTargetSha256']=target_sha;ph_save(state)
        unit,command,public=relay_unit_arguments(path,target['target'],seconds)
        relay_require_absent(unit)
        utility.private_json(path/'relay-process.json',dict({k:self.binding[k] for k in ['requestSha256','runId','sha','path']},unit=unit,description=relay_description(path,self.binding['runId'])))
        proc=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env={'PATH':os.environ['PATH'],'HOME':os.environ['HOME']})
        self.process=proc;self.capture=RelayOutputCapture(proc.stdout)
        try:
            proc.stdin.write(json.dumps({'public':public,'path':str(path),'targetSha256':target_sha}).encode());proc.stdin.close()
            limit=time.monotonic()+min(30,seconds)
            while time.monotonic()<limit:
                ready=path/'relay-ready.json'
                if ready.exists():
                    if ready.is_symlink() or ready.stat().st_uid!=os.getuid() or ready.stat().st_mode&0o077:raise RuntimeError('Relay ready custody invalid')
                    r=json.loads(ready.read_text())
                    if any(r.get(k)!=self.binding[k] for k in ['requestSha256','runId','sha','path']) or r.get('unit')!=unit or r.get('host')!='127.0.0.1' or r.get('containerId')!=container['Id'] or r.get('networkId')!=network['Id'] or r.get('tlsTerminated') is not False:raise RuntimeError('Relay listener evidence mismatch')
                    port=r.get('port')
                    if type(port)is not int or not 1<=port<=65535 or proc.poll() is not None:raise RuntimeError('Relay listener unavailable')
                    relay_verify_unit(unit,target['target'],relay_description(path,self.binding['runId']))
                    state=ph_state();state['relayTransportReady']='PASS';ph_save(state)
                    if self.approval.get('authenticationProbes')==2:relay_password_checks(path,self.container_id,env)
                    return str(port)
                if proc.poll() is not None:raise RuntimeError('Relay startup failed')
                time.sleep(.05)
            raise RuntimeError('Relay bounded startup timeout')
        except Exception as failure:
            facts=relay_unit_failure_facts(unit)
            try:relay_stop(path)
            finally:
                diagnostic=self.capture.diagnostics(proc.poll());diagnostic.update(parentFailureCode=relay_failure_code(failure),unit=facts)
                utility.private_json(path/'relay-launch-failure.json',diagnostic)
            raise
    def readiness(self,path,container,env):
        self.authorize(path);state=ph_state()
        if state.get('relayContainerId')!=container.get('Id') or state.get('relayDatabaseReady')!='PASS':raise RuntimeError('Relay genuine readiness evidence unavailable')
    def close(self,path):
        try:
            relay_stop(path)
            if self.process is not None:
                try:self.process.wait(timeout=10)
                except subprocess.TimeoutExpired:raise RuntimeError('Relay supervisor stop unverified') from None
        finally:
            if self.capture is not None and not self.capture.close():raise RuntimeError('Relay diagnostic reader stop unverified')



def relay_database_diagnostics(path,state):
    import re
    result={k:state.get(k,'NOT_RUN') for k in ['relayContainerRunning','relayDatabaseReady','relayTransportReady']}
    for k in list(result):result[k]='PASS' if result[k]=='PASS' else 'NOT_RUN_OR_NOT_VERIFIED'
    result.update(jdbc='PASS' if state.get('staff')=='PASS' else 'NOT_RUN_OR_NOT_VERIFIED',tls='NOT_RUN_OR_NOT_VERIFIED',authentication='NOT_RUN_OR_NOT_VERIFIED',rawTextIncluded=False)
    for key in ['relayContainerId','relayNetworkId']:
        value=state.get(key);result[key]=value if isinstance(value,str) and re.fullmatch('[a-f0-9]{64}',value) else 'NOT_RETAINED'
    result['counts']={}
    for key,maximum in [('readinessProbes',10),('tlsConnections',2),('authenticationProbes',2)]:
        value=state.get('dbCounts',{}).get(key,0);result['counts'][key]=value if type(value)is int and 0<=value<=maximum else 'UNKNOWN'
    for filename,key,fields in [('tls-readiness.json','tls',['certificateAndHostnameVerified','invalidHostnameRejected']),('database-authentication.json','authentication',['validCredentialsAccepted','invalidCredentialsRejected'])]:
        p=path/filename
        if not p.exists():continue
        if p.is_symlink() or p.stat().st_uid!=os.getuid() or p.stat().st_mode&0o077 or p.stat().st_size>8192:result[key]='EVIDENCE_UNVERIFIED';continue
        try:data=json.loads(p.read_text())
        except (OSError,ValueError):result[key]='EVIDENCE_UNVERIFIED';continue
        if data.get('status')=='PASS' and all(data.get(k)is True for k in fields):result[key]='PASS'
    return result

def ph_combined_mode():
    return os.environ.get('CINENEST_PART1_HOSTED_REQUEST')==RELAY_RUNTIME_REQUEST and RELAY_RUNTIME_REQUEST is not None

def ph_combined_ci(opener,headers):
    import urllib.request
    head=os.environ['GITHUB_SHA']
    if __import__('re').fullmatch('[a-f0-9]{40}',head) is None:raise RuntimeError('Combined CI checkout invalid')
    url='https://api.github.com/repos/Hasitha3513/Theater-Project/actions/runs?head_sha='+head+'&per_page=20'
    with opener.open(urllib.request.Request(url,headers=headers),timeout=15) as response:history=json.load(response)
    for name in ['CineNest foundation','CineNest serverless qualification']:
        rows=[x for x in history.get('workflow_runs',[]) if x.get('name')==name and x.get('event') in ['pull_request','push'] and x.get('head_sha')==head]
        if not rows or rows[0].get('status')!='completed' or rows[0].get('conclusion')!='success':raise RuntimeError('Mandatory exact-head CI not successful')

def ph_combined_history(history,run_id,sha):
    ids={48343723272:('81219eaee4f51e338a474bb71e3864d87cdf44e8','failure'),48446589825:('00d48f9ac59b042024fb08143c339e95b0cd4d34','failure'),48459225727:('19978cd07e3f072e65476e709d5dc5e786a995b3','failure'),48464582666:('3bbab9e9318656a52e0ec6d1a2f107b0db7ebe53','success'),48473392685:('2368f53a65c1e44e9c9143ec09a1e53b816a7704','failure'),48478963143:('7456ce68f3f39fdc96088afb26e210674817ccdd','failure'),48486981713:('cb3cacbe7781f0e261f4b13818989e4a6931fbbc','failure'),48495930579:('e60871b9d8877cb247e9c934c040eed9eccc733b','failure'),48507305940:('d860f4c87d32a85a2ee83e266aa89bcc13082b6f','success'),48604767729:('0c54e9f523b14e4c982815fabf9e2a5b3c7579a2','failure'),48692726308:('9e886d95cf174477d1fe8bc27dce71323610714b','failure'),48700894496:('d62bf45f7e3a23952b7c5891069595eeea60e57f','failure'),48710748043:('fa223970e573d6578b92534cce890aa6872b20a6','failure'),48762298707:('cdb3946058d3445adb914ec31c24acb597df9708','failure'),48775023538:('eb93c8b6376875818b5059d73569ae1b0e4fb471','failure'),48788793472:('8bfe4c2eb908c401e31107a2803ceb96507e9f00','failure'),48810715136:('aeda3dfd877b91c31496a5675adcafc1f0b6e2c7','failure'),48828609216:('a28b97f95f33459c880f18f0b1ffcb144571fecf','failure'),48840460071:('f9df6726a5109f90e386926bc47ef54fa9ec1fde','failure'),int(run_id):(sha,None)}
    rows=history.get('workflow_runs',[])
    if history.get('total_count')!=20 or len(rows)!=20 or {x.get('id') for x in rows}!=set(ids):raise RuntimeError('Combined hosted attempt already dispatched or history ambiguous')
    if any(x.get('head_sha')!=ids[x['id']][0] or x.get('head_branch')!=PH_BRANCH or (x['id']!=int(run_id) and x.get('conclusion')!=ids[x['id']][1]) for x in rows):raise RuntimeError('Combined consumed/current source history differs')

def relay_limits(approved):
    if approved.get('mode')=='DB_TRANSPORT_ONLY':
        if approved.get('maximumRelayConnections',2)!=2 or approved.get('maximumConcurrentConnections',2)!=2:raise RuntimeError('DB-only relay limits differ')
        return 2,2
    if approved.get('mode')!='STAFF_SYNTHETIC_WITH_TRANSPORT' or approved.get('maximumRelayConnections')!=512 or approved.get('maximumConcurrentConnections')!=4:raise RuntimeError('Staff-only relay limits differ')
    return 512,4

if __name__=='__main__':
    arguments=sys.argv[1:]
    raise SystemExit(ph_main(arguments) if arguments and arguments[0].startswith('--part1-hosted-') else part1_main(arguments))
