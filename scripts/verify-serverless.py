#!/usr/bin/env python3
"""Source-only by default. Separate exact authority is required for the disposable SQL-only entrypoint."""
from pathlib import Path
import hashlib,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]

def inspect():
    state=json.loads((ROOT/'knowledge/execution/status.json').read_text())['serverlessImplementation']
    errors=[]
    if state['authority']['status']!='APPROVED' or state['runtimeSessions']!=0 or state['cloudMutations'] or state['additionalSpending']!=0:errors.append('authority boundary')
    for name,digest in state['preservation'].items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:errors.append('historical migration drift')
    package=json.loads((ROOT/'frontend/package.json').read_text());lock=json.loads((ROOT/'frontend/package-lock.json').read_text())
    if lock['packages']['']['devDependencies']!=package['devDependencies']:errors.append('dependency lock drift')
    for name,version in {'next':'16.4.5','react':'19.3.1','react-dom':'19.3.1'}.items():
        if package['dependencies'][name]!=version:errors.append('application stack drift')
    if package['devDependencies'].get('@opennextjs/cloudflare')!='1.20.19' or package['devDependencies'].get('wrangler')!='4.170.0':errors.append('adapter pin drift')
    worker=json.loads((ROOT/'frontend/wrangler.jsonc').read_text())
    if worker['workers_dev'] or worker['preview_urls'] or worker['routes'] or worker['limits']['cpu_ms']!=30000:errors.append('public route or cost limit drift')
    if set(worker['compatibility_flags'])!={'nodejs_compat','global_fetch_strictly_public'}:errors.append('compatibility flags')
    for name in ['identity','booking','pricing','verification','notifications']:
        text=(ROOT/f'backend/src/main/java/com/cinenest/{name}/package-info.java').read_text()
        if '"foundation"' not in text:errors.append('missing approved public port dependency')
    if 'allowedDependencies = {}' not in (ROOT/'backend/src/main/java/com/cinenest/foundation/package-info.java').read_text():errors.append('reverse module dependency')
    return errors

def main():
    if len(sys.argv)>1:raise SystemExit('REFUSED: this command has no runtime/deploy mode; exact separate qualification authority required')
    errors=inspect()
    if errors:print('\n'.join(errors));return 1
    print('PASS source-only serverless admission/adapter checks; PostgreSQL/provider/browser/production NOT_RUN')
    return 0


# A separate exact Owner runtime admission is mandatory. These paths are inert during source verification.
SQL_IMAGE='postgres:18.6@sha256:74935e72241653ca55e0414067e6d8763aceb8a810eb51b452253ec3dcfc4336'
SQL_LABEL='com.cinenest.serverless-sql-owner'
def private_write(path,value):
    path.write_text(json.dumps(value,indent=2)+'\n');path.chmod(0o600)
def docker(args,timeout=20):
    import os
    env={'PATH':os.environ['PATH'],'DOCKER_HOST':'unix:///var/run/docker.sock'}
    return subprocess.run(['docker',*args],env=env,text=True,capture_output=True,timeout=timeout,check=True).stdout.strip()
def pinned_image_id():
    # Registry manifest digests and Engine configuration IDs are distinct identifiers.
    rows=json.loads(docker(['image','inspect',SQL_IMAGE]))
    if not isinstance(rows,list) or len(rows)!=1:raise ValueError('Ambiguous pinned image')
    row=rows[0];digest=SQL_IMAGE.split('@')[1]
    references={repo+'@'+digest for repo in ['postgres','docker.io/library/postgres','index.docker.io/library/postgres']}
    if not references.intersection(row.get('RepoDigests',[])) or row.get('Os')!='linux' or row.get('Architecture')!='amd64' or not __import__('re').fullmatch(r'sha256:[a-f0-9]{64}',row.get('Id','')):raise ValueError('Pinned manifest/platform identity unavailable')
    return row['Id']

def owned_info(evidence,timeout=20):
    owner=json.loads((evidence/'ownership.json').read_text())
    if not __import__('re').fullmatch(r'cinenest-serverless-sql-[a-f0-9]{24}',owner['name']) or owner['name']!=evidence.name or owner['name']!='cinenest-serverless-sql-'+owner['nonce']:raise ValueError('Invalid owned resource name')
    ids=docker(['container','ls','--all','--quiet','--no-trunc','--filter','name=^/'+owner['name']+'$'],timeout=timeout)
    if not ids:return None
    rows=json.loads(docker(['container','inspect',owner['name']],timeout=timeout))
    if len(rows)!=1:raise ValueError('Ambiguous owned resource')
    row=rows[0]
    if row['Image']!=pinned_image_id() or row['Config'].get('Image')!=SQL_IMAGE or row['Name']!='/'+owner['name'] or row['Config'].get('Labels',{}).get(SQL_LABEL)!=owner['nonce']:raise ValueError('Resource ownership drift')
    receipt=evidence/'container.json'
    if receipt.exists() and json.loads(receipt.read_text())['id']!=row['Id']:raise ValueError('Container identity drift')
    return row

def sql_cleanup(evidence):
    import shutil
    if evidence.is_symlink():raise ValueError('Refusing linked cleanup')
    evidence=evidence.resolve();cache=(ROOT/'.cache/serverless-sql-qualification-20261201').resolve()
    if evidence.parent!=cache or evidence.is_symlink():raise ValueError('Refusing unrelated cleanup')
    row=owned_info(evidence,timeout=5)
    if row:docker(['container','rm','--force','--volumes',row['Id']],timeout=20)
    if owned_info(evidence,timeout=5) is not None:raise ValueError('Owned container removal unverified')
    tls=evidence/'tls'
    if tls.is_symlink():raise ValueError('Refusing linked TLS cleanup')
    if tls.exists():
        if {p.name for p in tls.iterdir()}-{'ca.key','ca.crt','ca.srl','server.key','server.csr','extensions','server.crt','server.p12'}:raise ValueError('Unexpected TLS cleanup content')
        shutil.rmtree(tls)
    if tls.exists():raise ValueError('Secret cleanup unverified')
    cleanup={'ownedContainer':'ABSENT','privateTls':'REMOVED','cachedImage':'PRESERVED','status':'PASS'}
    private_write(evidence/'cleanup.json',cleanup)
    print(json.dumps({'sqlCleanup':cleanup}),flush=True)

def maven_failure_codes(text):
    # Emit fixed categories only, never artifact URLs, log lines or exception messages.
    checks={'OFFLINE_ARTIFACT_MISSING':['has not been downloaded from it before','Cannot access central','in offline mode'],
            'PLUGIN_RESOLUTION':['PluginResolutionException','No plugin found for prefix'],
            'DEPENDENCY_RESOLUTION':['DependencyResolutionException','Could not resolve dependencies'],
            'NO_MATCHING_TESTS':['No tests matching pattern'],
            'TEST_ASSERTION_FAILURE':['There are test failures'],
            'MAVEN_WRAPPER_DOWNLOAD':['Failed to fetch'],
            'FORK_FAILURE':['SurefireBooterForkException','Error occurred in starting fork']}
    return sorted(code for code,markers in checks.items() if any(marker in text for marker in markers)) or ['UNKNOWN']

def sql_inside(evidence):
    import os,secrets,time,socket,ssl,struct,runpy
    packet_raw=(evidence/'request.json').read_bytes();verified_sql_packet(packet_raw)
    marker=ROOT/'.cache/serverless-sql-qualification-20261201'/('consumed-'+hashlib.sha256(packet_raw).hexdigest()+'.json')
    if json.loads(marker.read_text()).get('consumed')!=1:raise ValueError('One-use runtime reservation missing')
    started=time.monotonic();owner=json.loads((evidence/'ownership.json').read_text())
    relative=next(line.split(':',2)[2] for line in Path('/proc/self/cgroup').read_text().splitlines() if line.startswith('0::'))
    group=Path('/sys/fs/cgroup')/relative.lstrip('/')
    cpu=(group/'cpu.max').read_text().split()
    if group.name!=owner['name']+'.service' or cpu[0]=='max' or not 0<int(cpu[0])<=2*int(cpu[1]) or (group/'memory.max').read_text().strip()!=str(3*1024**3) or (group/'memory.swap.max').read_text().strip()!='0' or int((group/'pids.max').read_text())>512:raise ValueError('Exact bounded user unit required')
    env={k:os.environ[k] for k in ['PATH','HOME','JAVA_HOME','LANG'] if k in os.environ}
    env.update(DOCKER_HOST='unix:///var/run/docker.sock',POSTGRES_PASSWORD=secrets.token_hex(24),CINENEST_CUSTOMER_TLS_PASSWORD=secrets.token_hex(24))
    stage='PRIVATE_PKI'
    try:
        # Reuse the already qualified strict CA helper without launching its browser/runtime entrypoint.
        helper=runpy.run_path(str(ROOT/'scripts/verify-staff-oidc-e2e.py'),run_name='serverless_qualified_pki')
        tls=helper['certificates'](evidence,env)
        result=subprocess.run(['openssl','verify','-x509_strict','-verify_hostname','invalid.example','-CAfile',str(tls/'ca.crt'),str(tls/'server.crt')],capture_output=True,timeout=10)
        if result.returncode==0:raise ValueError('Invalid hostname accepted')
        entry="mkdir -p /tmp/cinenest-tls && cp /run/input-tls/ca.crt /run/input-tls/server.crt /run/input-tls/server.key /tmp/cinenest-tls/ && chown -R postgres:postgres /tmp/cinenest-tls && chmod 600 /tmp/cinenest-tls/server.key && exec docker-entrypoint.sh postgres -c ssl=on -c ssl_cert_file=/tmp/cinenest-tls/server.crt -c ssl_key_file=/tmp/cinenest-tls/server.key -c ssl_ca_file=/tmp/cinenest-tls/ca.crt"
        args=['docker','run','--pull=never','--detach','--rm','--name',owner['name'],'--label',SQL_LABEL+'='+owner['nonce'],'--cpus=1','--memory=1g','--memory-swap=1g','--pids-limit=128','--shm-size=16m','--tmpfs','/var/lib/postgresql:rw,size=496m','--tmpfs','/tmp:rw,size=32m','--mount','type=bind,source='+str(tls)+',target=/run/input-tls,readonly','--publish','127.0.0.1::5432','--env','POSTGRES_DB=cinenest_serverless_qualification','--env','POSTGRES_USER=fixture_owner','--env','POSTGRES_PASSWORD','--entrypoint','sh',SQL_IMAGE,'-ec',entry]
        stage='DATABASE_CONTAINER_LAUNCH'
        subprocess.run(args,env=env,capture_output=True,timeout=30,check=True)
        stage='CONTAINER_IDENTITY_AND_LIMITS'
        row=owned_info(evidence);host=row['HostConfig'];ports=row['NetworkSettings']['Ports']['5432/tcp']
        if row['Image']!=pinned_image_id() or host['Privileged'] or host.get('CapAdd') or host['Memory']!=1024**3 or host['MemorySwap']!=1024**3 or host['NanoCpus']!=10**9 or host['PidsLimit']!=128 or len(ports)!=1 or ports[0]['HostIp']!='127.0.0.1':raise ValueError('Database isolation or limits drift')
        stage='DATABASE_PROCESS_IDENTITY'
        uid=docker(['exec',owner['name'],'sh','-c',"awk '/^Uid:/{print $2}' /proc/1/status"])
        if not uid.isdigit() or int(uid)==0:raise ValueError('Database process must be non-root')
        private_write(evidence/'container.json',{'id':row['Id'],'name':owner['name'],'image':row['Image'],'port':ports[0]['HostPort']})
        stage='DATABASE_TLS_READINESS'
        port=int(ports[0]['HostPort']);trust=ssl.create_default_context(cafile=str(tls/'ca.crt'));trust.minimum_version=ssl.TLSVersion.TLSv1_2
        for _ in range(80):
            try:
                with socket.create_connection(('127.0.0.1',port),timeout=1) as plain:
                    plain.sendall(struct.pack('!II',8,80877103))
                    if plain.recv(1)!=b'S':raise OSError('TLS not ready')
                    with trust.wrap_socket(plain,server_hostname='localhost') as secure:protocol=secure.version()
                break
            except OSError:time.sleep(.25)
        else:raise ValueError('Strict database TLS unavailable')
        stage='DATABASE_TLS_NEGATIVE_CONTROLS'
        for context,hostname in [(trust,'invalid.example'),(ssl.create_default_context(),'localhost')]:
            try:
                with socket.create_connection(('127.0.0.1',port),timeout=2) as plain:
                    plain.sendall(struct.pack('!II',8,80877103))
                    if plain.recv(1)!=b'S':raise ValueError('TLS protocol unavailable')
                    with context.wrap_socket(plain,server_hostname=hostname):pass
            except ssl.SSLCertVerificationError:continue
            raise ValueError('Invalid certificate or hostname accepted')
        private_write(evidence/'tls-result.json',{'strictCA':True,'hostname':'localhost','protocol':protocol,'invalidHostnameRejected':True,'invalidCertificateRejected':True,'browser':'NOT_RUN'})
        env.update(CINENEST_SERVERLESS_SQL_SESSION='APPROVED_DISPOSABLE_ONLY',CINENEST_SERVERLESS_FIXTURE_URL='jdbc:postgresql://127.0.0.1:'+str(port)+'/cinenest_serverless_qualification?sslmode=verify-full&sslrootcert='+str(tls/'ca.crt'),CINENEST_SERVERLESS_FIXTURE_PASSWORD=env['POSTGRES_PASSWORD'],MAVEN_OPTS='-Xmx256m -XX:ActiveProcessorCount=1')
        stage='OFFLINE_TEST_AGENT'
        agent=Path.home()/'.m2/repository/org/mockito/mockito-core/5.23.0/mockito-core-5.23.0.jar'
        if not agent.is_file():raise ValueError('Qualified cached Mockito agent missing')
        stage='OFFLINE_MAVEN_TESTS'
        report_started=time.time()
        with (evidence/'maven.log').open('wb') as log:
            result=subprocess.run(['./mvnw','-B','-o','-DargLine=-Xmx1536m -XX:ActiveProcessorCount=2 -javaagent:'+str(agent),'-Dtest=ServerlessDeferredWorkIT','test'],cwd=ROOT/'backend',env=env,stdout=log,stderr=subprocess.STDOUT,timeout=max(1,min(480,600-int(time.monotonic()-started))))
        stage='JUNIT_RESULT'
        import xml.etree.ElementTree as ET
        report=ROOT/'backend/target/surefire-reports/TEST-com.cinenest.booking.internal.ServerlessDeferredWorkIT.xml'
        actual={'status':'MISSING_OR_INVALID_REPORT'}
        try:
            if report.stat().st_mtime<report_started:raise ValueError('Stale report')
            suite=ET.parse(report).getroot();actual={k:int(suite.attrib[k]) for k in ['tests','failures','errors','skipped']}
        except (OSError,ValueError,KeyError,ET.ParseError):pass
        failures=[]
        if actual.get('status')!='MISSING_OR_INVALID_REPORT':
            import re
            for case in suite.findall('testcase'):
                for failure in list(case.findall('failure'))+list(case.findall('error')):
                    raw=failure.get('message','')+' '+(failure.text or '')
                    failures.append({'test':case.get('name','UNKNOWN')[:120],'type':failure.get('type','UNKNOWN')[:120],'sourceLines':re.findall(r'ServerlessDeferredWorkIT.java:[0-9]+',raw)[:4],'sqlStates':re.findall(r'(?:SQLState|SQLSTATE)[:= ]+([0-9A-Z]{5})',raw)[:4],'numericExpectedActual':re.findall(r'(?:expected|but was|actual)[: ]+<?(-?[0-9]+)>?',raw)[:4]})
        success=result.returncode==0 and actual=={'tests':verified_sql_packet(packet_raw)['testsExpected'],'failures':0,'errors':0,'skipped':0}
        summary={'status':'PASS' if success else 'FAIL','exitCode':result.returncode,'junit':actual,'failedAssertions':failures,'mavenFailureCodes':[] if success else maven_failure_codes((evidence/'maven.log').read_text(errors='replace')),'runtime':'DISPOSABLE_POSTGRESQL_ONLY','provider':'NOT_RUN','production':'NO_GO'}
        private_write(evidence/'result.json',summary)
        print(json.dumps({'sqlQualification':summary}),flush=True)
        if not success:raise ValueError('Disposable SQL qualification failed; sanitized result retained')
    except (OSError,ValueError,KeyError,subprocess.SubprocessError) as error:
        print(json.dumps({'sqlStage':stage,**failure_diagnostic(error)}),flush=True)
        raise
    finally:sql_cleanup(evidence)

def verified_sql_packet(raw):
    packet=json.loads(raw);sha=hashlib.sha256(raw).hexdigest()
    state=json.loads((ROOT/'knowledge/execution/status.json').read_text())['serverlessImplementation']
    ci=packet.get('kind')=='MANDATORY_CI_SQL_ONLY'
    if ci:
        import os,platform
        if os.environ.get('GITHUB_ACTIONS')!='true' or os.environ.get('GITHUB_REPOSITORY')!='Hasitha3513/Theater-Project' or os.environ.get('GITHUB_EVENT_NAME') not in ('pull_request','push') or os.environ.get('RUNNER_ENVIRONMENT')!='github-hosted' or os.environ.get('ImageOS')!='ubuntu24' or platform.machine()!='x86_64' or os.getuid()==0:raise ValueError('Approved standard hosted CI placement required')
    authority=state.get('ciSqlQualification' if ci else 'localSqlQualification',{})
    if authority.get('status')!='APPROVED' or authority.get('requestSha256')!=sha or not authority.get('ownerSource'):raise ValueError('Exact Owner SQL/runtime approval missing')
    if packet['runtimeSessions']!=1 or packet['maximumSecondsIncludingCleanup']!=900 or packet['image']!=SQL_IMAGE or packet['cloudOperations'] or packet['spending']!=0:raise ValueError('Runtime scope drift')
    expected={name for name in state['sourceSha256'] if not name.startswith('knowledge/')}
    required={'scripts/verify-serverless.py','backend/src/main/resources/db/migration/V49__durable_serverless_wakeups.sql','backend/src/test/java/com/cinenest/ServerlessDeferredWorkIT.java'}
    if not required.issubset(expected) or set(packet['sourceSha256'])!=expected:raise ValueError('Incomplete runtime source manifest')
    for name,digest in packet['sourceSha256'].items():
        if name not in state['orderedPaths']:raise ValueError('Unadmitted runtime source')
        p=ROOT/name
        if p.is_symlink() or hashlib.sha256(p.read_bytes()).hexdigest()!=digest:raise ValueError('Runtime source drift')
    helpers=packet.get('preservedHelperSha256',{})
    if set(helpers)!={'scripts/verify-staff-oidc-e2e.py','scripts/verify-customer-credential.py'}:raise ValueError('Incomplete qualified helper manifest')
    for name,digest in helpers.items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:raise ValueError('Qualified helper drift')
    return packet

def consume_sql_once(cache,sha):
    import os
    marker=cache/('consumed-'+sha+'.json')
    fd=os.open(marker,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    with os.fdopen(fd,'w') as f:
        f.write(json.dumps({'requestSha256':sha,'consumed':1,'status':'CONSUMED_BEFORE_LAUNCH'})+'\n');f.flush();os.fsync(f.fileno())
    return marker

def sql_preflight():
    import shutil
    stage='DISK_CAPACITY'
    try:
        free=shutil.disk_usage(ROOT).free
        print(json.dumps({'preflight':stage,'availableBytes':free,'minimumBytes':1024**3}),flush=True)
        if free<1024**3:raise ValueError('SQL-only one GiB disk floor not met; browser floor remains unchanged')
        stage='MEMORY_CAPACITY'
        available=int(next(line.split()[1] for line in Path('/proc/meminfo').read_text().splitlines() if line.startswith('MemAvailable:')))*1024
        print(json.dumps({'preflight':stage,'availableBytes':available,'minimumBytes':5*1024**3}),flush=True)
        if available<5*1024**3:raise ValueError('Insufficient reserved memory')
        stage='PINNED_IMAGE_IDENTITY'
        matched=bool(pinned_image_id())
        print(json.dumps({'preflight':stage,'expectedIdentityMatched':matched}),flush=True)
        if not matched:raise ValueError('Pinned cached database image missing')
    except (OSError,ValueError,StopIteration,subprocess.SubprocessError) as error:
        # Fixed stage/type only; never expose subprocess output or raw exception text.
        print(json.dumps({'preflightFailure':stage,'errorType':type(error).__name__}),flush=True)
        raise ValueError('Preflight refused') from None

def sql_execute(packet_path):
    import os,secrets,time,shutil
    packet_path=Path(packet_path)
    if packet_path.is_symlink() or packet_path.stat().st_size>1024*1024:raise ValueError('Invalid exact request')
    raw=packet_path.read_bytes();packet=verified_sql_packet(raw);sha=hashlib.sha256(raw).hexdigest()
    subprocess.run([sys.executable,'-B','knowledge/execution/validate_execution.py','--serverless-admission-only'],cwd=ROOT,check=True,timeout=30)
    sql_preflight()
    ci=packet.get('kind')=='MANDATORY_CI_SQL_ONLY'
    if not ci:subprocess.run(['systemctl','--user','is-active','default.target'],capture_output=True,check=True,timeout=10)
    cache=ROOT/'.cache/serverless-sql-qualification-20261201';cache.mkdir(mode=0o700,parents=True,exist_ok=True)
    consume_sql_once(cache,sha) # Preserved even if startup fails; never automatically reset.
    resource=('cinenest-serverless-sql-'+hashlib.sha256((os.environ['GITHUB_RUN_ID']+':'+os.environ['GITHUB_RUN_ATTEMPT']).encode()).hexdigest()[:24]) if ci else packet['resourceName']
    if not __import__('re').fullmatch(r'cinenest-serverless-sql-[a-f0-9]{24}',resource):raise ValueError('Invalid approved resource name')
    nonce=resource.removeprefix('cinenest-serverless-sql-');evidence=cache/resource;evidence.mkdir(mode=0o700)
    (evidence/'request.json').write_bytes(raw);(evidence/'request.json').chmod(0o600)
    private_write(evidence/'ownership.json',{'name':evidence.name,'nonce':nonce,'authoritySha256':sha})
    before=docker(['container','ls','--all','--quiet','--no-trunc']).splitlines();private_write(evidence/'inventory-before.json',before)
    unit=evidence.name;started=time.monotonic()
    leader=['sudo','-n','systemd-run','--uid='+str(os.getuid()),'--gid='+str(os.getgid()),'--property=SupplementaryGroups=docker','--property=NoNewPrivileges=true','--property=CapabilityBoundingSet=','--property=PrivateTmp=true'] if ci else ['systemd-run','--user']
    command=leader+['--wait','--pipe','--collect','--unit='+unit,'--working-directory='+str(ROOT),'--property=CPUQuota=200%','--property=MemoryMax=3G','--property=MemorySwapMax=0','--property=TasksMax=512','--property=RuntimeMaxSec=660','--property=TimeoutStopSec=120','--property=KillMode=control-group','--property=ExecStopPost='+sys.executable+' "'+str(Path(__file__).resolve())+'" --cleanup-sql "'+str(evidence)+'"']
    for key in ['JAVA_HOME','PATH','HOME']+(['GITHUB_ACTIONS','GITHUB_REPOSITORY','GITHUB_EVENT_NAME','GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','RUNNER_ENVIRONMENT','ImageOS'] if ci else []):
        if os.environ.get(key):command+=['--setenv='+key+'='+os.environ[key]]
    command+=[sys.executable,str(Path(__file__).resolve()),'--inside-sql',str(evidence)]
    status=1
    try:
        status=subprocess.run(command,timeout=780).returncode
    finally:
        sql_cleanup(evidence)
        for _ in range(20):
            unit_state=subprocess.run(['systemctl',* ([] if ci else ['--user']),'show',unit,'--property=LoadState','--value'],text=True,capture_output=True,timeout=1)
            if unit_state.stdout.strip()=='not-found':break
            time.sleep(.25)
        else:raise ValueError('Owned user unit removal unverified')
        after=docker(['container','ls','--all','--quiet','--no-trunc'],timeout=5).splitlines();same=set(before)==set(after)
        private_write(evidence/'inventory-after.json',after)
        private_write(evidence/'completion.json',{'exitCode':status,'inventoryConsistent':same,'secondsIncludingCleanup':round(time.monotonic()-started,3),'maximumSeconds':900,'cleanup':'PASS','cost':'NO_NEW_SPENDING','evidencePath':str(evidence)})
        print(json.dumps({'sqlCompletion':{'exitCode':status,'inventoryConsistent':same,'secondsIncludingCleanup':round(time.monotonic()-started,3),'maximumSeconds':900,'unitAbsent':unit_state.stdout.strip()=='not-found'}}),flush=True)
        if not same or time.monotonic()-started>900:raise ValueError('Independent inventory/duration qualification failed')
    return status

SAFE_BOUNDARY_REASONS = {'Ambiguous owned resource': 'CHECK_001', 'Ambiguous pinned image': 'CHECK_002', 'Approved standard hosted CI placement required': 'CHECK_003', 'Container identity drift': 'CHECK_004', 'Database isolation or limits drift': 'CHECK_005', 'Database process must be non-root': 'CHECK_006', 'Disposable SQL qualification failed; sanitized result retained': 'CHECK_007', 'Exact Owner SQL/runtime approval missing': 'CHECK_008', 'Exact bounded user unit required': 'CHECK_009', 'Exact mandatory CI SQL approval missing': 'CHECK_010', 'Incomplete qualified helper manifest': 'CHECK_011', 'Incomplete runtime source manifest': 'CHECK_012', 'Independent inventory/duration qualification failed': 'CHECK_013', 'Insufficient reserved memory': 'CHECK_014', 'Invalid approved resource name': 'CHECK_015', 'Invalid certificate or hostname accepted': 'CHECK_016', 'Invalid exact request': 'CHECK_017', 'Invalid hostname accepted': 'CHECK_018', 'Invalid owned resource name': 'CHECK_019', 'One-use runtime reservation missing': 'CHECK_020', 'Owned container removal unverified': 'CHECK_021', 'Owned user unit removal unverified': 'CHECK_022', 'Pinned cached database image missing': 'CHECK_023', 'Pinned manifest/platform identity unavailable': 'CHECK_024', 'Preflight refused': 'CHECK_025', 'Qualified cached Mockito agent missing': 'CHECK_026', 'Qualified helper drift': 'CHECK_027', 'Refusing linked TLS cleanup': 'CHECK_028', 'Refusing linked cleanup': 'CHECK_029', 'Refusing unrelated cleanup': 'CHECK_030', 'Resource ownership drift': 'CHECK_031', 'Runtime scope drift': 'CHECK_032', 'Runtime source drift': 'CHECK_033', 'SQL-only one GiB disk floor not met; browser floor remains unchanged': 'CHECK_034', 'Secret cleanup unverified': 'CHECK_035', 'Stale report': 'CHECK_036', 'Strict database TLS unavailable': 'CHECK_037', 'TLS protocol unavailable': 'CHECK_038', 'Unadmitted runtime source': 'CHECK_039', 'Unexpected TLS cleanup content': 'CHECK_040'}
def failure_diagnostic(error):
    result={'boundary':'FAIL','errorType':type(error).__name__}
    if type(error) is ValueError and len(error.args)==1 and type(error.args[0]) is str and error.args[0] in SAFE_BOUNDARY_REASONS:
        result['checkCode']=SAFE_BOUNDARY_REASONS[error.args[0]]
    for key in ['errno','returncode']:
        value=getattr(error,key,None)
        if type(value) is int:result[key]=value
    return result

if __name__=='__main__':
    try:
        if len(sys.argv)==2 and sys.argv[1]=='--qualify-mandatory-ci-sql':
            record=json.loads((ROOT/'knowledge/execution/status.json').read_text())['serverlessImplementation'].get('ciSqlQualification',{})
            if record.get('status')!='APPROVED':raise ValueError('Exact mandatory CI SQL approval missing')
            import tempfile
            with tempfile.TemporaryDirectory(prefix='cinenest-ci-sql-authority-') as folder:
                packet=Path(folder)/'request.json';packet.write_text(record['requestRaw']);raise SystemExit(sql_execute(packet))
        if len(sys.argv)==3 and sys.argv[1]=='--qualify-disposable-sql':raise SystemExit(sql_execute(sys.argv[2]))
        if len(sys.argv)==3 and sys.argv[1]=='--inside-sql':sql_inside(Path(sys.argv[2]));raise SystemExit(0)
        if len(sys.argv)==3 and sys.argv[1]=='--cleanup-sql':sql_cleanup(Path(sys.argv[2]));raise SystemExit(0)
        raise SystemExit(main())
    except (OSError,ValueError,KeyError,subprocess.SubprocessError) as error:
        print(json.dumps(failure_diagnostic(error)),flush=True)
        raise SystemExit('FAIL serverless qualification boundary; no automatic retry or PASS claimed')
