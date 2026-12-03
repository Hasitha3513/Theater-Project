"""Opt-in single-use hosted V49 packaging. No local/provider execution authority.

Actual Google IAM, authenticated customer/Staff browser E2E and production are NOT_RUN.
Only existing exact local SQL fixtures are used; old authorities/controllers are frozen.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import signal
import socket
import ssl
import struct
import subprocess
import sys
import tarfile
import time
import threading
from xml.etree import ElementTree
import urllib.request

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
REQUEST = 'dd6da26206fe4e7dcb36d96b85d500bb3b39156d0be964c58d01f5009fe27a67'
BASE = '7988d4483bb0ca914714fa8b0cc0eebad7ac7ba5'
LABEL = 'com.cinenest.hosted-v49'
GIB = 1024**3
def current_build_manifest(root, registry):
    original = registry['hostedV49Containers']['buildSourceSha256']
    state = registry['hostedV49StaffSessionCompletion']
    updates = state['buildSourceUpdates']
    if set(updates) != {'frontend/lib/backend.ts', 'frontend/tests/ui.test.mjs'}:
        raise ValueError('BUILD_UPDATE_SCOPE')
    expected = dict(original)
    expected.update(updates)
    if state['buildSourceSha256'] != expected:
        raise ValueError('BUILD_MANIFEST_PROJECTION')
    for name, fingerprint in expected.items():
        path = root/name
        if path.is_symlink() or not path.is_file() or digest(path.read_bytes()) != fingerprint:
            raise ValueError('BUILD_SOURCE_FINGERPRINT')
    return expected

def sanitized_preparation_tail(output):
    # Only pure dependency preparation before DB credentials exist; never SQL/runtime output.
    text = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", output[-16384:])
    text = re.sub(r"https?://[^\s]+", "[URL_REDACTED]", text)
    text = re.sub(r"-----BEGIN[^\n]*PRIVATE KEY-----.*", "[KEY_REDACTED]", text, flags=re.S)
    text = re.sub(r"\b(?:ghp_|github_pat_)[A-Za-z0-9_]+", "[TOKEN_REDACTED]", text)
    text = re.sub(r"\beyJ[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+){1,2}", "[TOKEN_REDACTED]", text)
    text = re.sub(r"(?i)\b\S*(?:password|token|secret|credential|authorization)\S*", "[SENSITIVE_REDACTED]", text)
    lines = [line[:240] for line in text.splitlines() if line.strip()]
    selected = [line for line in lines if any(x in line for x in ('[ERROR]', 'mvnw:', 'curl:', 'wget:', 'Error:', 'error:'))]
    return (selected or lines[-12:])[-20:]


class ChildFailure(RuntimeError):
    def __init__(self, operation, status, output, allow_preparation_tail=False):
        super().__init__('CHILD_FAILURE')
        self.details = {'operation': operation if operation in {'docker','sudo','openssl','java','mvnw','findmnt','mkfs.ext4','truncate','git'} else 'OTHER', 'exitCode': status}
        self.details['category'] = 'OFFLINE_ARTIFACT_MISSING' if any(x in output for x in ('Cannot access central', 'has not been downloaded', 'offline mode')) else 'TEST_FAILURE' if 'There are test failures' in output else 'UNKNOWN'
        categories = {'MAVEN_PARENT_RESOLUTION':('Non-resolvable parent POM',),'MAVEN_DEPENDENCY_RESOLUTION':('Could not resolve dependencies','Could not transfer artifact','Could not resolve artifact'),'MAVEN_PLUGIN_RESOLUTION':('PluginResolutionException','PluginResolution'),'MAVEN_COMPILATION':('COMPILATION ERROR','Compilation failure'),'MAVEN_PROJECT_PATH':('Non-readable POM','POM file','requires a project'),'JAVA_HEAP':('OutOfMemoryError','Java heap space'),'JAVA_HOME':('JAVA_HOME environment variable','JAVA_HOME is set'),'HOME_UNSET':('HOME: parameter not set','HOME: unbound variable'),'FILESYSTEM_PERMISSION':('Permission denied','Read-only file system'),'FILESYSTEM_MISSING':('No such file or directory',),'TLS_CERTIFICATE':('PKIX path building failed','certificate verify failed'),'TOOLCHAIN_ENFORCER':('RequireJavaVersion','RequireMavenVersion'),'MAVEN_WRAPPER_DOWNLOAD':('wget: Failed to fetch','curl: Failed to fetch'),'DISTRIBUTION_CHECKSUM':('Failed to validate Maven distribution SHA-256',)}
        self.details['failureCodes'] = sorted(k for k,v in categories.items() if any(x in output for x in v))
        self.details['errorLineCount'] = sum('[ERROR]' in line for line in output.splitlines())
        candidates = set(re.findall(r'Failed to execute goal ([A-Za-z0-9_.:-]{1,180})',output))
        allowed_plugins = {'maven-enforcer-plugin','maven-compiler-plugin','maven-surefire-plugin','maven-resources-plugin','maven-jar-plugin','maven-clean-plugin','maven-install-plugin','maven-dependency-plugin','spring-boot-maven-plugin'}
        self.details['mavenGoals'] = []
        for candidate in sorted(candidates):
            parts = candidate.split(':')
            if len(parts) == 4 and parts[0] in {'org.apache.maven.plugins','org.springframework.boot'} and parts[1] in allowed_plugins and re.fullmatch(r'[0-9]+(?:\.[0-9]+){1,3}(?:-(?:M|RC)[0-9]+|-SNAPSHOT)?',parts[2]) and parts[3] in {'enforce','compile','testCompile','test','resources','testResources','jar','repackage','clean','install','build-classpath'}:
                self.details['mavenGoals'].append(candidate)
        self.details['mavenGoals'] = self.details['mavenGoals'][:4]
        if allow_preparation_tail and operation == 'mvnw':
            self.details['preparationTail'] = sanitized_preparation_tail(output)
        self.details['sqlStates'] = sorted(set(re.findall(r'(?:SQLState|SQLSTATE)[^A-Z0-9]{0,8}([A-Z0-9]{5})', output)))


PG_SUBOPERATIONS = {'NETWORK_CREATE','CERTIFICATE_CREATE','DATABASE_CREATE','NETWORK_CONNECT','POSTGRES_TCP_READINESS','TLS_KEY_COPY','TLS_CERT_COPY','TLS_FILE_PERMISSIONS','TLS_ENABLE','TLS_CERT_PATH','TLS_KEY_PATH','TLS_RELOAD','JDBC_SETUP','JDBC_INSPECTION'}


def safe_pg_suboperation(value):
    return value if isinstance(value,str) and value in PG_SUBOPERATIONS else 'UNKNOWN'


HTTP_EXPECTATIONS = {
    'FRONTEND_ROOT': {'customer': (200,), 'staff': (200,)},
    'BACKEND_ANONYMOUS': {'customer': (401,403), 'staff': (401,403)},
    'FRONTEND_SESSION': {'customer': (401,403), 'staff': (503,)},
    'FRONTEND_CSRF': {'customer': (403,), 'staff': (503,)},
    'BACKEND_INVALID_ORIGIN_TOKEN': {'customer': (401,403), 'staff': (401,403)},
}

class HttpAssertion(AssertionError):
    def __init__(self, realm, check, actual):
        super().__init__('HTTP_STATUS_MISMATCH')
        if realm not in ('customer','staff') or check not in HTTP_EXPECTATIONS:
            raise ValueError('UNKNOWN_HTTP_CHECK')
        self.details = {'realm':realm,'check':check,'expected':list(HTTP_EXPECTATIONS[check][realm]),'actual':actual if type(actual) is int and 100 <= actual <= 599 else None}


class GatewayAssertion(HttpAssertion):
    def __init__(self, actual):
        AssertionError.__init__(self, 'HTTP_STATUS_MISMATCH')
        self.details = {'realm':'customer','check':'UPSTREAM_GATEWAY','expected':[502],
                        'actual':actual if type(actual) is int and 100 <= actual <= 599 else None}


def check_http_status(realm, check, actual):
    error = HttpAssertion(realm,check,actual)
    if error.details['actual'] not in error.details['expected']:
        raise error


def controller_failure_line(error):
    line = None; frame = error.__traceback__
    while frame:
        if Path(frame.tb_frame.f_code.co_filename).resolve() == Path(__file__).resolve() and frame.tb_frame.f_code.co_name not in {'command','docker','sql'}:
            line = frame.tb_lineno
        frame = frame.tb_next
    return line


def published_image_receipts(evidence):
    rows=[]
    for role in ('backend','frontend'):
        path=evidence/(role+'-identity.json')
        if not path.is_file(): continue
        try:
            value=json.loads(path.read_text())
            if not re.fullmatch(r'sha256:[a-f0-9]{64}',value.get('id','')) or not re.fullmatch(r'[a-f0-9]{40}',value.get('sourceCommit','')) or not re.fullmatch(r'[a-f0-9]{64}',value.get('snapshot','')) or type(value.get('size')) is not int or value['size'] < 0:
                raise ValueError('IMAGE_RECEIPT_IDENTITY_INVALID')
            rows.append({'role':role,'status':'PASS',**{key:value[key] for key in ('id','sourceCommit','snapshot','size')}})
        except (OSError,ValueError,KeyError,TypeError):
            rows.append({'role':role,'status':'INVALID_RECEIPT'})
    return rows


def pinned_java_environment(environment):
    """Explicit Java selection for this process tree; never consult system java."""
    home = Path(environment.get('JAVA_HOME', ''))
    if not home.is_absolute() or not (home/'bin/java').is_file() or not (home/'bin/javac').is_file():
        raise ValueError('PINNED_JAVA_HOME_REQUIRED')
    release = (home/'release').read_text()
    if not re.search(r'(?m)^JAVA_RUNTIME_VERSION="25\.0\.4\.1\+1-LTS"$', release) or not re.search(r'(?m)^IMPLEMENTOR="Eclipse Adoptium"$', release):
        raise ValueError('PINNED_JAVA_RELEASE_MISMATCH')
    return dict(environment, JAVA_HOME=str(home), PATH=str(home/'bin')+os.pathsep+environment.get('PATH',''), MAVEN_SKIP_RC='true')


def version_command(argv, environment, timeout):
    """Only non-secret toolchain commands; own/collect their complete process group."""
    process = subprocess.Popen(argv, env=environment, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
    try:
        stdout, stderr = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGTERM)
        try:
            process.communicate(timeout=2)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL); process.communicate(timeout=2)
        error = ChildFailure('mvnw', None, '')
        error.details.update(category='TIMEOUT', timedOut=True)
        raise error
    output = stdout+stderr
    if process.returncode:
        raise ChildFailure(Path(argv[0]).name, process.returncode, output)
    return output


def prepare_toolchain(root, environment, deadline, runner=version_command, sleeper=time.sleep):
    """Retry distribution preparation only; wrapper retains its exact checksum."""
    env = pinned_java_environment(environment)
    def remaining():
        seconds = min(60, deadline-time.time()-5)
        if seconds <= 0: raise ValueError('TOOLCHAIN_DEADLINE')
        return seconds
    java = str(Path(env['JAVA_HOME'])/'bin/java')
    details = runner([java, '-XshowSettings:properties', '-version'], env, remaining())
    if not re.search(r'(?m)^\s*java.runtime.version = 25\.0\.4\.1\+1-LTS\s*$', details) or not re.search(r'(?m)^\s*java.vendor = Eclipse Adoptium\s*$', details):
        raise ValueError('JAVA_CHILD_RUNTIME_MISMATCH')
    actual = re.search(r'(?m)^\s*java.home = (.+)$', details)
    if not actual or Path(actual.group(1).strip()).resolve() != Path(env['JAVA_HOME']).resolve():
        raise ValueError('JAVA_CHILD_HOME_MISMATCH')
    properties = (root/'backend/.mvn/wrapper/maven-wrapper.properties').read_text()
    if 'distributionUrl=https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.9.16/apache-maven-3.9.16-bin.zip' not in properties or 'distributionSha256Sum=5af3b743dd8b876b5c45da33b676251e5f1687712644abb4ee519ca56e1d89ce' not in properties:
        raise ValueError('MAVEN_DISTRIBUTION_PIN_MISMATCH')
    for attempt in range(3):
        try:
            output = runner([str(root/'backend/mvnw'), '--version'], env, remaining())
            break
        except ChildFailure as error:
            retryable = 'MAVEN_WRAPPER_DOWNLOAD' in error.details['failureCodes'] or error.details['category'] == 'TIMEOUT'
            if not retryable or attempt == 2: raise
            print(json.dumps({'toolchainPreparationAttempt':attempt+1,'exitCode':error.details['exitCode'],'failureCodes':error.details['failureCodes'],'category':error.details['category']}), flush=True)
            sleeper(min(2,max(0,deadline-time.time())))
    output = re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]', '', output)
    if not re.search(r'(?m)^Apache Maven 3\.9\.16(?:\s|$)',output) or not re.search(r'(?m)^Java version: 25\.0\.4\.1(?:,|\s)', output):
        raise ValueError('MAVEN_CHILD_RUNTIME_MISMATCH')
    runtime = re.search(r'(?m)^Java version: .*runtime: (.+)$', output)
    if not runtime or Path(runtime.group(1).strip()).resolve() != Path(env['JAVA_HOME']).resolve():
        raise ValueError('MAVEN_CHILD_HOME_MISMATCH')
    print('PASS pinned Java25.0.4.1+1-LTS and Maven3.9.16 child runtime; distribution checksum retained', flush=True)
    return env


def junit_summary(root):
    rows = []
    for path in sorted(root.glob('backend/target/surefire-reports/TEST-*.xml')):
        if path.name not in ('TEST-com.cinenest.CloudRunRuntimeIT.xml', 'TEST-com.cinenest.ProductionRuntimeIT.xml','TEST-com.cinenest.pricing.internal.PublicationTimeTest.xml'):
            continue
        try:
            suite = ElementTree.parse(path).getroot()
            row = {'suite': path.stem.removeprefix('TEST-'), **{k: int(suite.get(k, '0')) for k in ['tests','failures','errors','skipped']}}
            row['fixtureLines'] = sorted(set(re.findall(r'(?:CloudRunRuntimeIT|ProductionRuntimeIT|PublicationTimeTest)\.java:([0-9]{1,5})', ElementTree.tostring(suite, encoding='unicode'))))
            rows.append(row)
        except (OSError, ValueError, ElementTree.ParseError):
            rows.append({'suite':'UNKNOWN','status':'UNREADABLE'})
    return rows


GROUPS = ['capacity-and-quota', 'dependency-preparation', 'image-build-and-identity', 'postgres-v49-tls-restricted-role',
          'strict-tls-negative', 'startup-failure-denials', 'four-service-startup', 'customer-connectivity-denials', 'staff-connectivity-denials',
          'realm-network-isolation', 'upstream-gateway-failure', 'resource-limits', 'failure-recovery', 'graceful-shutdown']


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def capacity(cpu, available, paths, docker):
    if cpu < 4 or available < 10*GIB or docker.get('CgroupVersion') != '2':
        raise ValueError('CAPACITY_CPU_RAM_CGROUP')
    devices = {}
    for row in paths:
        if row['filesystem'] not in ('ext4', 'xfs') or row['free'] < 12*GIB:
            raise ValueError('CAPACITY_PERSISTENT_DISK')
        devices[row['device']] = min(devices.get(row['device'], row['free']), row['free'])
    return {'cpu': cpu, 'availableMemoryBytes': available, 'backingFilesystems': paths,
            'uniqueBackingDevices': len(devices), 'minimumFreeBytes': min(devices.values())}


def authority(env, state, sha, runs):
    if (env.get('GITHUB_ACTIONS') != 'true' or env.get('RUNNER_ENVIRONMENT') != 'github-hosted'
            or env.get('RUNNER_OS') != 'Linux' or env.get('RUNNER_ARCH') != 'X64'
            or env.get('GITHUB_REPOSITORY') != 'Hasitha3513/Theater-Project'
            or env.get('GITHUB_EVENT_NAME') != 'workflow_dispatch' or env.get('GITHUB_RUN_ATTEMPT') != '1'
            or env.get('CINENEST_HOSTED_REQUEST') != REQUEST or env.get('CINENEST_HOSTED_EXPECTED_SHA') != sha):
        raise ValueError('HOSTED_AUTHORITY_ENV')
    if state['status'] != 'READY' or state['authority']['requestSha256'] != REQUEST or state['authority']['status'] != 'APPROVED':
        raise ValueError('HOSTED_READY_AUTHORITY')
    if state.get('qualification',{}).get('runtime','NOT_RUN') != 'NOT_RUN':
        raise ValueError('HOSTED_SESSION_ALREADY_CONSUMED')
    if state['runtime'] != {'sessions': 1, 'maximumSeconds': 2700, 'cleanupSeconds': 600, 'additionalSpending': 0}:
        raise ValueError('HOSTED_RUNTIME_SCOPE')
    matching = [str(r['id']) for r in runs if r.get('display_title') == 'CineNest V49 '+REQUEST]
    if matching != [env.get('GITHUB_RUN_ID')]:
        raise ValueError('HOSTED_SESSION_CONSUMED_OR_AMBIGUOUS')


def image_contract(info, snapshot):
    if (not re.fullmatch(r'sha256:[a-f0-9]{64}', info.get('Id', ''))
            or info['Config']['User'] != '10001:10001'
            or info['Config'].get('Labels', {}).get('com.cinenest.packaging.snapshot') != snapshot
            or any(x.startswith(('CINENEST_DB_PASSWORD=', 'CINENEST_DB_USER=')) for x in info['Config'].get('Env', []))):
        raise ValueError('IMAGE_IDENTITY_DENIED')
    return info['Id']


def complete(rows):
    return len(rows) == len(GROUPS) and {r['id'] for r in rows} == set(GROUPS) and all(r['status'] == 'PASS' for r in rows)


def safe_cleanup_identity(info, name, owner, expected_id):
    if info.get('Id') != expected_id or info.get('Name', '').lstrip('/') != name or info['Config'].get('Labels', {}).get(LABEL) != owner:
        raise ValueError('CLEANUP_IDENTITY_DENIED')


def daemon_tar_bound(path):
    """Count expanded manifest-declared Docker layers before any daemon load."""
    total = path.stat().st_size
    with tarfile.open(path) as outer:
        members = outer.getmembers()
        if len(members) > 512 or len({row.name for row in members}) != len(members):
            raise ValueError('IMAGE_ARCHIVE_INDEX_DENIED')
        for member in members:
            if member.name.startswith('/') or '..' in Path(member.name).parts or member.issym() or member.islnk():
                raise ValueError('IMAGE_ARCHIVE_PATH_DENIED')
        try:
            manifest_member = outer.getmember('manifest.json')
            if not manifest_member.isfile() or manifest_member.size > 1024**2:
                raise ValueError('IMAGE_MANIFEST_SIZE_DENIED')
            with outer.extractfile(manifest_member) as stream:
                manifest = json.load(stream)
            if not isinstance(manifest,list) or len(manifest) != 1 or not isinstance(manifest[0],dict) or not isinstance(manifest[0].get('Layers'),list):
                raise ValueError('IMAGE_MANIFEST_LAYOUT_DENIED')
            names = manifest[0]['Layers']
            if not names or len(names) > 128 or len(set(names)) != len(names):
                raise ValueError('IMAGE_LAYER_LIST_DENIED')
            for name in names:
                member = outer.getmember(name)
                if not member.isfile():
                    raise ValueError('IMAGE_LAYER_TYPE_DENIED')
                with outer.extractfile(member) as stream, tarfile.open(fileobj=stream, mode='r|*') as layer:
                    for row in layer:
                        total += max(row.size, sum(n for _, n in row.sparse)) if row.sparse else row.size
                        total += 16384
                        if total+32*1024**2 > 2*GIB:
                            raise ValueError('IMAGE_EXPANDED_STORAGE_LIMIT')
        except (KeyError,TypeError,ValueError,tarfile.TarError) as error:
            if isinstance(error,ValueError) and re.fullmatch(r'[A-Z0-9_]+',str(error)):
                raise
            raise ValueError('IMAGE_ARCHIVE_LAYOUT_UNKNOWN') from None
    return total+32*1024**2


def load_legacy():
    spec = importlib.util.spec_from_file_location('retained_packaging', ROOT/'scripts/verify-cloud-run.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Qualification:
    def __init__(self, started, evidence):
        self.started = started
        self.deadline = started+2700
        self.evidence = evidence
        self.owner = 'cn-v49-'+os.environ['GITHUB_RUN_ID']
        self.private = Path('/tmp')/self.owner
        self.private.mkdir(mode=0o700)
        self.containers = {}; self.images = []; self.networks = []; self.volumes = []
        self.loops = []; self.mounts = []; self.builder = None; self.relays = []
        self.rows = [{'id': x, 'status': 'NOT_RUN'} for x in GROUPS]
        self.stage = 'preflight'; self.before = None; self.image_bytes = 0
        self.passwords = []; self.sampling = []; self.input_images = []; self.peaks = {}; self.minimum_disk_free = None; self.capacity_observed = None
        self.legacy = load_legacy()
        self.stop_samples = threading.Event(); self.sampler = None; self.sample_errors = 0

    def start_sampling(self):
        def sample():
            while not self.stop_samples.wait(2):
                names = list(self.containers)
                if self.builder:
                    names.append('buildx_buildkit_'+self.builder+'0')
                try:
                    rows = []
                    if names:
                        result = subprocess.run(['docker','stats','--no-stream','--format','{{json .}}',*names],capture_output=True,text=True,timeout=5)
                        if result.returncode == 0:
                            rows = [json.loads(line) for line in result.stdout.splitlines()]
                    free = min(shutil.disk_usage(p).free for p in (os.environ['RUNNER_TEMP'],'/tmp'))
                    self.minimum_disk_free = free if self.minimum_disk_free is None else min(self.minimum_disk_free,free)
                    for row in rows:
                        cpu = float(row['CPUPerc'].rstrip('%'))
                        match = re.fullmatch(r'([0-9.]+)([kMGT]?i?B)',row['MemUsage'].split(' / ')[0])
                        if not match:
                            raise ValueError('METRIC_UNIT_UNKNOWN')
                        value,unit = match.groups(); powers = {'B':1,'kB':1000,'MB':1000**2,'GB':1000**3,'TB':1000**4,'KiB':1024,'MiB':1024**2,'GiB':1024**3,'TiB':1024**4}
                        memory = int(float(value)*powers[unit])
                        before = self.peaks.setdefault(row['Name'],{'cpuPercent':0,'memoryBytes':0})
                        before['cpuPercent'] = max(before['cpuPercent'],cpu);before['memoryBytes'] = max(before['memoryBytes'],memory)
                    self.sampling.append({'atSeconds':round(time.time()-self.started,2),'diskFreeBytes':free,'containers':rows})
                    self.sampling = self.sampling[-30:]
                except (OSError,ValueError,subprocess.TimeoutExpired):
                    self.sample_errors += 1
        self.sampler = threading.Thread(target=sample,daemon=True); self.sampler.start()

    def record(self, name):
        next(r for r in self.rows if r['id'] == name)['status'] = 'PASS'
        print('PASS '+name, flush=True)

    def command(self, argv, timeout=30, cleanup=False, env=None, input=None):
        remaining = self.deadline-time.time()-(0 if cleanup else 600)
        if remaining <= 0:
            raise RuntimeError('CLEANUP_RESERVE_REACHED')
        if not cleanup and shutil.disk_usage(os.environ['RUNNER_TEMP']).free < 2*GIB:
            raise RuntimeError('DISK_FREE_FLOOR')
        result = subprocess.run(argv, input=input, env=env, capture_output=True, text=True,
                                timeout=min(timeout, remaining))
        if result.returncode:
            # Never echo commands/output/environment/SQL that may contain a generated password.
            error = ChildFailure(Path(argv[0]).name, result.returncode, result.stdout+result.stderr, allow_preparation_tail=self.stage == 'dependency-preparation' and not self.passwords and not re.search(r'(?i)password|token|secret|credential|authorization|cookie|bearer|private\s*key', result.stdout+result.stderr))
            if self.stage == 'postgres-v49-tls-restricted-role':
                error.details['suboperation'] = safe_pg_suboperation(getattr(self,'pg_suboperation',None))
            raise error
        return result.stdout

    def docker(self, *args, **kw):
        return self.command(['docker', *args], **kw)

    def inventory(self):
        return {kind: sorted(self.docker(*args, cleanup=True).splitlines()) for kind, args in {
            'containers': ['ps', '-aq', '--no-trunc'], 'images': ['image', 'ls', '-aq', '--no-trunc'],
            'volumes': ['volume', 'ls', '-q'], 'networks': ['network', 'ls', '--no-trunc', '--format', '{{.ID}}']}.items()}

    def quota(self, label, gib):
        # Dedicated sparse ext4 filesystem is an enforced byte limit, not a polling quota.
        backing = self.private/(label+'.ext4'); target = self.private/label
        target.mkdir(); self.command(['truncate', '-s', str(gib*GIB), str(backing)])
        self.command(['mkfs.ext4', '-q', '-F', str(backing)], timeout=60)
        loop = self.command(['sudo', '-n', 'losetup', '--find', '--show', str(backing)]).strip()
        if not re.fullmatch(r'/dev/loop[0-9]+', loop):
            raise ValueError('QUOTA_LOOP_IDENTITY')
        self.loops.append((loop, backing))
        self.command(['sudo', '-n', 'mount', '-t', 'ext4', '-o', 'nodev,nosuid', loop, str(target)])
        self.mounts.append(target)
        self.command(['sudo', '-n', 'chown', str(os.getuid())+':'+str(os.getgid()), str(target)])
        fs = json.loads(self.command(['findmnt', '-J', '-T', str(target), '-o', 'FSTYPE,SOURCE']))['filesystems'][0]
        if fs['fstype'] != 'ext4' or fs['source'] != loop or shutil.disk_usage(target).total > gib*GIB:
            raise ValueError('QUOTA_NOT_ENFORCED')
        return target

    def preflight(self):
        info = json.loads(self.docker('info', '--format', '{{json .}}'))
        paths = []
        for path in [os.environ['RUNNER_TEMP'], '/tmp', str(ROOT), info['DockerRootDir'], '/var/lib/containerd']:
            row = json.loads(self.command(['findmnt', '-J', '-T', path, '-o', 'FSTYPE,MAJ:MIN']))['filesystems'][0]
            paths.append({'path': path, 'filesystem': row['fstype'], 'device': row['maj:min'], 'free': shutil.disk_usage(path).free})
        mem = int(next(x.split()[1] for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')))*1024
        self.capacity_observed = {'cpu':os.cpu_count(),'availableMemoryBytes':mem,'backingFilesystems':paths,'dockerCgroupVersion':info.get('CgroupVersion')}
        proof = capacity(os.cpu_count(), mem, paths, info)
        cgroup = Path('/sys/fs/cgroup')/Path('/proc/self/cgroup').read_text().strip().split('::')[1].lstrip('/')
        if (cgroup/'memory.swap.max').read_text().strip() != '0' or int((cgroup/'memory.max').read_text()) > GIB:
            raise ValueError('SUPERVISOR_MEMORY_SCOPE')
        q,p = (cgroup/'cpu.max').read_text().split()
        if q == 'max' or int(q) > int(p)//2 or int((cgroup/'pids.max').read_text()) > 128:
            raise ValueError('SUPERVISOR_CPU_PID_SCOPE')
        self.before = self.inventory()
        (self.evidence/'inventory-before.json').write_text(json.dumps(self.before))
        self.cache = self.quota('build', 8); self.output = self.quota('outputs', 2)
        (self.evidence/'capacity.json').write_text(json.dumps(proof, indent=2))
        self.start_sampling()
        self.record('capacity-and-quota')
        for reference in [self.legacy.BUILDER, self.legacy.POSTGRES]:
            self.docker('pull', reference, timeout=180)
            identity = json.loads(self.docker('image', 'inspect', reference))[0]['Id']
            if identity not in self.before['images']:
                self.input_images.append((identity, reference))

    def prepare(self):
        self.stage = 'dependency-preparation'
        self.context = self.output/'source'; self.context.mkdir()
        archive = self.output/'source.tar'
        with archive.open('wb') as destination:
            subprocess.run(['git','archive','HEAD'],cwd=ROOT,stdout=destination,check=True,timeout=30)
        with tarfile.open(archive) as source:
            source.extractall(self.context,filter='data')
        archive.unlink()
        self.maven = self.cache/'m2'; self.maven.mkdir()
        env = prepare_toolchain(self.context, dict(os.environ, MAVEN_OPTS='-Xmx192m', MAVEN_USER_HOME=str(self.maven/'wrapper-home'), TMPDIR=str(self.output)), min(time.time()+190,self.deadline-600))
        self.toolchain_env = env
        self.command([str(self.context/'backend/mvnw'), '-B', '-f', str(self.context/'backend/pom.xml'), '-Dmaven.repo.local='+str(self.maven), '-DargLine=-Xmx192m', '-Dtest=PublicationTimeTest', 'test'],env=env,timeout=240)
        reports = [row for row in junit_summary(self.context) if row.get('suite') == 'com.cinenest.pricing.internal.PublicationTimeTest']
        if len(reports) != 1 or {key:reports[0].get(key) for key in ('tests','failures','errors','skipped')} != {'tests':3,'failures':0,'errors':0,'skipped':0}:
            raise ValueError('PREPARATION_JUNIT_NOT_PASS')
        self.record('dependency-preparation')

    def build(self):
        self.stage = 'image-build-and-identity'
        manifest = current_build_manifest(ROOT, json.loads((ROOT/'knowledge/execution/status.json').read_text()))
        snapshot = digest(b''.join(n.encode()+b'\0'+(ROOT/n).read_bytes() for n in sorted(manifest)))
        self.builder = self.owner+'-builder'
        volume = 'buildx_buildkit_'+self.builder+'0_state'
        self.docker('volume', 'create', '--label', LABEL+'='+self.owner, '--driver', 'local',
                    '--opt', 'type=none', '--opt', 'device='+str(self.cache), '--opt', 'o=bind', volume)
        self.volumes.append(volume)
        self.docker('buildx', 'create', '--name', self.builder, '--driver', 'docker-container',
                    '--driver-opt', 'image='+self.legacy.BUILDER+',memory=4g,memory-swap=4g,cpu-period=100000,cpu-quota=250000', timeout=60)
        self.docker('buildx', 'inspect', self.builder, '--bootstrap', timeout=180)
        builder_container = 'buildx_buildkit_'+self.builder+'0'
        # Buildx's default state volume must be replaced by the exact size-limited task volume.
        # Refuse silently unbounded state: verify the actual mount before any build.
        info = json.loads(self.docker('inspect', builder_container))[0]
        if not any(x.get('Name') == volume for x in info['Mounts']):
            raise ValueError('BUILDER_QUOTA_BINDING_UNAVAILABLE')
        self.docker('update', '--pids-limit', '256', builder_container)
        epoch = self.command(['git', 'show', '-s', '--format=%ct', 'HEAD']).strip()
        context = self.context
        for app in ['backend', 'frontend']:
            archive = self.output/(app+'.tar'); tag = self.owner+'-'+app+':qualification'
            self.docker('buildx', 'build', '--builder', self.builder, '--platform', 'linux/amd64',
                        '--output', 'type=docker,dest='+str(archive), '--build-arg', 'SOURCE_DATE_EPOCH='+epoch,
                        '--build-arg', 'CINENEST_BUILD_ID='+snapshot, '--tag', tag,
                        '-f', str(context/app/'Dockerfile'), str(context), timeout=660)
            bound = daemon_tar_bound(archive)
            output_usage = shutil.disk_usage(self.output)
            transient = output_usage.total-output_usage.free-archive.stat().st_size
            if self.image_bytes+bound+transient > 2*GIB:
                raise ValueError('IMAGE_EXPANDED_STORAGE_LIMIT')
            self.docker('load', '--input', str(archive), timeout=90)
            image = json.loads(self.docker('image', 'inspect', tag))[0]
            identity = image_contract(image, snapshot)
            if identity in self.before['images']:
                raise ValueError('PREEXISTING_IMAGE_NOT_OWNED')
            self.images.append((identity, tag)); self.image_bytes += bound; archive.unlink()
            (self.evidence/(app+'-identity.json')).write_text(json.dumps({'id': identity, 'repoDigests': image.get('RepoDigests', []), 'snapshot': snapshot, 'sourceCommit': os.environ['CINENEST_HOSTED_EXPECTED_SHA'], 'size': image['Size']}))
        self.release_builder()
        self.record('image-build-and-identity')

    def release_builder(self):
        if self.builder:
            self.docker('buildx', 'rm', '--keep-state', '--force', self.builder, cleanup=True, timeout=45)
            self.builder = None

    def container(self, suffix, extra, image, memory, cpu=0.5, postgres=False):
        name = self.owner+'-'+suffix
        args = ['run', '-d', '--name', name, '--label', LABEL+'='+self.owner, '--cpus', str(cpu),
                '--memory', str(memory*1024**2), '--memory-swap', str(memory*1024**2), '--pids-limit', '128']
        if not postgres:
            args += ['--cap-drop', 'ALL', '--security-opt', 'no-new-privileges', '--read-only',
                     '--tmpfs', '/tmp:rw,size=64m,uid=10001,gid=10001']
        expected_image = json.loads(self.docker('image','inspect',image))[0]['Id']
        identity = self.docker(*args, *extra, image).strip(); self.containers[name] = identity
        info = json.loads(self.docker('inspect', name))[0]; host = info['HostConfig']
        if info['Image'] != expected_image:
            raise ValueError('RUNNING_IMAGE_IDENTITY_DRIFT')
        if host['NanoCpus'] != int(cpu*10**9) or host['Memory'] != memory*1024**2 or host['MemorySwap'] != host['Memory'] or host['PidsLimit'] != 128:
            raise ValueError('CONTAINER_LIMIT_DRIFT')
        if not postgres and (not host['ReadonlyRootfs'] or host['CapDrop'] != ['ALL'] or 'no-new-privileges' not in host['SecurityOpt'] or info['Config']['User'] != '10001:10001'):
            raise ValueError('CONTAINER_SECURITY_DRIFT')
        return name

    def wait_http(self, port, endpoint, status, seconds=150):
        until = min(time.time()+seconds, self.deadline-600)
        while time.time() < until:
            try:
                result = self.legacy.http(port, endpoint)
                if result[0] == status:
                    return result
            except (OSError,TimeoutError):
                pass
            time.sleep(1)
        raise RuntimeError('HTTP_READINESS_TIMEOUT')

    def sql(self, statement):
        return self.legacy.postgres_sql(self.docker, self.passwords[0], self.pg, statement)

    def wait_postgres_tcp(self, attempts=50):
        self.pg_suboperation = 'POSTGRES_TCP_READINESS'
        self.pg_probe = {'attempts':0,'lastExitCode':None,'ready':False,'running':None,'oomKilled':None}
        until = min(time.time()+60,self.deadline-600)
        for attempt in range(attempts):
            if time.time() >= until: break
            self.pg_probe['attempts'] = attempt+1
            info = json.loads(self.docker('inspect',self.pg,timeout=max(0.1,min(5,until-time.time()))))[0]
            safe_cleanup_identity(info,self.pg,self.owner,self.containers[self.pg])
            state = info['State']
            self.pg_probe.update(running=state.get('Running') if type(state.get('Running')) is bool else None,oomKilled=state.get('OOMKilled') if type(state.get('OOMKilled')) is bool else None)
            if self.pg_probe['running'] is not True or self.pg_probe['oomKilled'] is not False:
                raise RuntimeError('POSTGRES_NOT_RUNNING_OR_OOM_UNKNOWN')
            try:
                self.docker('exec',self.pg,'pg_isready','-h','127.0.0.1','-p','5432','-t','1','-q','-U','fixture_owner','-d','cloudrun_qualification',timeout=max(0.1,min(3,until-time.time())))
                self.pg_probe.update(lastExitCode=0,ready=True); return
            except ChildFailure as error:
                self.pg_probe['lastExitCode'] = error.details['exitCode']
                if error.details['exitCode'] not in (1,2): raise
                time.sleep(min(1,max(0,until-time.time())))
        raise RuntimeError('POSTGRES_TCP_READINESS_TIMEOUT')

    def verify_gateway_failure(self, frontend_port, backend):
        self.stage = 'upstream-gateway-failure'
        info = json.loads(self.docker('inspect', backend))[0]
        safe_cleanup_identity(info, backend, self.owner, self.containers[backend])
        if info['State'].get('Running') is not True or info['State'].get('Paused') is not False:
            raise ValueError('GATEWAY_BACKEND_NOT_RUNNING')
        self.docker('pause', backend, timeout=6)
        try:
            # Real isolated socket traffic: backend is paused, so the existing five-second
            # adapter timeout must yield502. No mocked fetch, credentials or HTTP expectation changes.
            actual = self.legacy.http(frontend_port, '/api/accounts/me')[0]
            if actual != 502: raise GatewayAssertion(actual)
        finally:
            self.docker('unpause', backend, timeout=6, cleanup=True)
        self.wait_http(frontend_port, '/healthz', 200)
        check_http_status('customer', 'FRONTEND_SESSION', self.legacy.http(frontend_port, '/api/accounts/me')[0])
        self.record('upstream-gateway-failure')

    def runtime(self):
        self.stage = 'postgres-v49-tls-restricted-role'
        password, runtime_password = secrets.token_hex(24), secrets.token_hex(24)
        self.passwords = [password, runtime_password]
        self.pg_suboperation = 'NETWORK_CREATE'
        for realm in ['customer', 'staff']:
            network = self.owner+'-'+realm+'-net'
            self.docker('network', 'create', '--internal', '--label', LABEL+'='+self.owner, network); self.networks.append(network)
        self.pg_suboperation = 'CERTIFICATE_CREATE'
        self.command(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-keyout', str(self.private/'server.key'),
                      '-out', str(self.private/'server.crt'), '-days', '1', '-subj', '/CN=localhost', '-addext',
                      'subjectAltName=DNS:localhost,IP:127.0.0.1,DNS:'+self.owner+'-db'])
        (self.private/'server.key').chmod(0o600)
        self.pg_suboperation = 'DATABASE_CREATE'
        self.pg = self.container('db', ['--network', self.networks[0], '--tmpfs', '/var/lib/postgresql:rw,size=496m', '--shm-size', '16m',
                     '-e', 'POSTGRES_USER=fixture_owner', '-e', 'POSTGRES_PASSWORD='+password, '-e', 'POSTGRES_DB=cloudrun_qualification'], self.legacy.POSTGRES, 1024, postgres=True)
        self.pg_suboperation = 'NETWORK_CONNECT'
        self.docker('network', 'connect', self.networks[1], self.pg)
        self.wait_postgres_tcp()
        for f in ['server.key', 'server.crt']:
            self.pg_suboperation = 'TLS_KEY_COPY' if f == 'server.key' else 'TLS_CERT_COPY'
            self.docker('cp', str(self.private/f), self.pg+':/tmp/'+f)
        self.pg_suboperation = 'TLS_FILE_PERMISSIONS'
        self.docker('exec', '-u', '0', self.pg, 'sh', '-c', 'chown postgres:postgres /tmp/server.key /tmp/server.crt && chmod 600 /tmp/server.key')
        for operation,statement in [('TLS_ENABLE',"ALTER SYSTEM SET ssl='on';"),('TLS_CERT_PATH',"ALTER SYSTEM SET ssl_cert_file='/tmp/server.crt';"),('TLS_KEY_PATH',"ALTER SYSTEM SET ssl_key_file='/tmp/server.key';"),('TLS_RELOAD',"SELECT pg_reload_conf();")]:
            self.pg_suboperation = operation
            self.sql(statement)
        info = json.loads(self.docker('inspect', self.pg))[0]
        address = info['NetworkSettings']['Networks'][self.networks[0]]['IPAddress']
        relay = self.legacy.InternalNetworkRelay(address).start(); self.relays.append(relay)
        tls_deadline = min(time.time()+30,self.deadline-600)
        while True:
            try:
                with socket.create_connection(('127.0.0.1',relay.ports[5432]),timeout=5) as connection:
                    connection.sendall(struct.pack('!II',8,80877103))
                    if connection.recv(1) != b'S':
                        raise OSError('TLS_RELOAD_PENDING')
                    with ssl.create_default_context(cafile=str(self.private/'server.crt')).wrap_socket(connection,server_hostname='127.0.0.1'):
                        break
            except ssl.SSLCertVerificationError:
                raise ValueError('TLS_VALID_CERTIFICATE_REJECTED') from None
            except OSError:
                if time.time() >= tls_deadline:
                    raise ValueError('TLS_RELOAD_TIMEOUT') from None
                time.sleep(0.25)
        for trusted, hostname in [(True,'invalid-hostname.test'),(False,'127.0.0.1')]:
            context = ssl.create_default_context(cafile=str(self.private/'server.crt') if trusted else None)
            try:
                with socket.create_connection(('127.0.0.1',relay.ports[5432]),timeout=8) as connection:
                    connection.sendall(struct.pack('!II',8,80877103))
                    if connection.recv(1) != b'S':
                        raise ValueError('TLS_NEGATIVE_PROTOCOL')
                    with context.wrap_socket(connection,server_hostname=hostname):
                        pass
                raise ValueError('INVALID_TLS_ACCEPTED')
            except ssl.SSLCertVerificationError:
                pass
        self.record('strict-tls-negative')
        url = 'jdbc:postgresql://127.0.0.1:'+str(relay.ports[5432])+'/cloudrun_qualification?sslmode=verify-full&sslrootcert='+str(self.private/'server.crt')
        env = dict(self.toolchain_env, CINENEST_CLOUD_RUN_DB_TEST='true', CINENEST_PACKAGING_DB_URL=url,
                   CINENEST_PACKAGING_DB_OWNER='fixture_owner', CINENEST_PACKAGING_DB_PASSWORD=password,
                   CINENEST_PACKAGING_RUNTIME_PASSWORD=runtime_password, MAVEN_OPTS='-Xmx128m')
        for test in ['CloudRunRuntimeIT#prepareIsolatedSchema', 'ProductionRuntimeIT#inspectExistingRestrictedRole']:
            self.pg_suboperation = 'JDBC_SETUP' if test.startswith('CloudRunRuntimeIT') else 'JDBC_INSPECTION'
            self.command([str(self.context/'backend/mvnw'), '-B', '-o', '-f', str(self.context/'backend/pom.xml'), '-Dmaven.repo.local='+str(self.maven), '-DargLine=-Xmx192m',
                          '-Dtest='+test, 'test'], env=dict(env, CINENEST_PRODUCTION_DB_TEST='true'), timeout=180)
        self.record('postgres-v49-tls-restricted-role')
        self.stage = 'four-service-startup'
        history = self.sql("SELECT md5(string_agg(row_to_json(h)::text,'' ORDER BY installed_rank)) FROM public.flyway_schema_history h;")
        unit = 'cn-v49-'+os.environ['GITHUB_RUN_ID']+'.service'
        self.command(['sudo','-n','systemctl','set-property','--runtime',unit,'MemoryMax=512M'])
        denied_common = ['--network',self.networks[0],'-v',str(self.private/'server.crt')+':/run/secrets/db-ca.pem:ro','-e','PORT=8081','-e','CINENEST_BIND_ADDRESS=0.0.0.0','-e','CINENEST_DB_POOL_MAX=2','-e','CINENEST_DB_USER=cloudrun_runtime','-e','CINENEST_DB_PASSWORD='+runtime_password,'-e','CINENEST_DB_URL=jdbc:postgresql://'+self.pg+':5432/cloudrun_qualification?sslmode=verify-full&sslrootcert=/run/secrets/db-ca.pem']
        for suffix,extra in [('missing-secret',['-e','CINENEST_DB_PASSWORD=']),('tls-denied',['-e','CINENEST_DB_URL=jdbc:postgresql://'+self.pg+':5432/cloudrun_qualification?sslmode=disable'])]:
            denied = self.container(suffix,denied_common+extra,self.images[0][0],1536)
            code = self.docker('wait',denied,timeout=75).strip()
            info = json.loads(self.docker('inspect',denied))[0]
            assert code != '0' and not info['State']['OOMKilled']
            assert 'Cloud Run configuration unavailable or denied' in self.docker('logs',denied)
            identity = self.containers.pop(denied); safe_cleanup_identity(info,denied,self.owner,identity)
            self.docker('rm',denied)
        self.record('startup-failure-denials')
        apps = []
        for realm, network in zip(['customer', 'staff'], self.networks):
            common = ['--network', network, '-v', str(self.private/'server.crt')+':/run/secrets/db-ca.pem:ro',
                      '-e', 'PORT=8081', '-e', 'CINENEST_BIND_ADDRESS=0.0.0.0', '-e', 'CINENEST_DB_POOL_MAX=2',
                      '-e', 'CINENEST_DB_USER=cloudrun_runtime', '-e', 'CINENEST_DB_PASSWORD='+runtime_password,
                      '-e', 'JAVA_TOOL_OPTIONS=-Xmx768m', '-e', 'CINENEST_PRODUCTION_REALM='+realm, '-e', 'CINENEST_DB_URL=jdbc:postgresql://'+self.pg+':5432/cloudrun_qualification?sslmode=verify-full&sslrootcert=/run/secrets/db-ca.pem']
            backend = self.container(realm+'-backend', common, self.images[0][0], 1536)
            frontend = self.container(realm+'-frontend', ['--network', 'container:'+backend, '-e', 'PORT=8080',
                         '-e', 'CINENEST_FRONTEND_REALM='+realm, '-e', 'CINENEST_AUTH_ORIGIN=http://127.0.0.1:8081'], self.images[1][0], 512)
            addr = json.loads(self.docker('inspect', backend))[0]['NetworkSettings']['Networks'][network]['IPAddress']
            app_relay = self.legacy.InternalNetworkRelay(addr).start(); self.relays.append(app_relay)
            self.stage = realm+'-connectivity-denials'
            for port, endpoint in [(app_relay.ports[8081], '/health/ready'), (app_relay.ports[8081], '/health/live'), (app_relay.ports[8080], '/healthz')]:
                self.wait_http(port, endpoint, 200)
            check_http_status(realm, 'FRONTEND_ROOT', self.legacy.http(app_relay.ports[8080], '/')[0])
            check_http_status(realm, 'BACKEND_ANONYMOUS', self.legacy.http(app_relay.ports[8081], '/api/accounts/me')[0])
            # Staff provider configuration remains disabled: its adapter must fail closed (503).
            check_http_status(realm, 'FRONTEND_SESSION', self.legacy.http(app_relay.ports[8080], '/api/accounts/me')[0])
            check_http_status(realm, 'FRONTEND_CSRF', self.legacy.http(app_relay.ports[8080], '/api/session/logout', 'POST', {'Origin': 'https://wrong.example'})[0])
            check_http_status(realm, 'BACKEND_INVALID_ORIGIN_TOKEN', self.legacy.http(app_relay.ports[8081], '/api/accounts/me', headers={'X-Serverless-Authorization': 'Bearer invalid', 'Authorization': 'Bearer invalid'})[0])
            self.record(realm+'-connectivity-denials'); apps.extend([frontend, backend])
        assert len(apps) == 4 and all(json.loads(self.docker('inspect', c))[0]['State']['Running'] for c in apps)
        self.stage = 'four-service-startup'
        self.record('four-service-startup')
        for realm, network in zip(['customer', 'staff'], self.networks):
            backend = self.owner+'-'+realm+'-backend'
            assert set(json.loads(self.docker('inspect', backend))[0]['NetworkSettings']['Networks']) == {network}
            assert json.loads(self.docker('network', 'inspect', network))[0]['Internal']
            other = self.owner+'-'+('staff' if realm == 'customer' else 'customer')+'-backend'
            other_network = self.networks[1] if realm == 'customer' else self.networks[0]
            other_address = json.loads(self.docker('inspect',other))[0]['NetworkSettings']['Networks'][other_network]['IPAddress']
            script = "try { await fetch(process.argv[1],{signal:AbortSignal.timeout(2000)}); process.exit(1); } catch { process.exit(0); }"
            self.docker('exec',self.owner+'-'+realm+'-frontend','node','--input-type=module','-e',script,'http://'+other_address+':8081/health/live',timeout=6)
        self.record('realm-network-isolation')
        self.verify_gateway_failure(self.relays[1].ports[8080], self.owner+'-customer-backend')
        assert self.sampler is not None and self.sampler.is_alive()
        for _ in range(5):
            if all(c in self.peaks for c in [*apps,self.pg]):
                break
            time.sleep(2)
        if not all(c in self.peaks for c in [*apps,self.pg]):
            raise ValueError('RUNTIME_METRICS_MISSING')
        self.record('resource-limits')
        self.stage = 'failure-recovery'
        self.sql("ALTER ROLE cloudrun_runtime NOLOGIN; SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE usename='cloudrun_runtime';")
        for relay in self.relays[1:]:
            self.wait_http(relay.ports[8081], '/health/ready', 503, 40)
            assert self.legacy.http(relay.ports[8081], '/health/live')[0] == 200
        self.sql('ALTER ROLE cloudrun_runtime LOGIN;')
        for relay in self.relays[1:]:
            self.wait_http(relay.ports[8081], '/health/ready', 200, 40)
        assert self.sql("SELECT md5(string_agg(row_to_json(h)::text,'' ORDER BY installed_rank)) FROM public.flyway_schema_history h;") == history
        assert self.sql('SELECT count(*) FROM cinenest_identity.account;') == '0'
        self.record('failure-recovery')
        self.stage = 'graceful-shutdown'
        for c in apps:
            tick = time.monotonic()
            self.docker('stop', '-t', '8', c, timeout=15)
            assert time.monotonic()-tick < 10
            info = json.loads(self.docker('inspect', c))[0]
            assert not info['State']['OOMKilled'] and info['State']['ExitCode'] != 137
        self.record('graceful-shutdown')

    def cleanup(self):
        errors = []
        self.stop_samples.set()
        if self.sampler:
            self.sampler.join(7)
            if self.sampler.is_alive():
                errors.append('SAMPLER_NOT_STOPPED')
        for relay in self.relays:
            relay.close()
        for name, identity in reversed(list(self.containers.items())):
            try:
                info = json.loads(self.docker('inspect', name, cleanup=True))[0]
                safe_cleanup_identity(info, name, self.owner, identity)
                self.docker('rm', '-f', name, cleanup=True)
            except Exception as e:
                errors.append('CONTAINER_'+type(e).__name__)
        try:
            self.release_builder()
        except Exception as e:
            errors.append('BUILDER_'+type(e).__name__)
        for volume in self.volumes:
            try:
                info = json.loads(self.docker('volume', 'inspect', volume, cleanup=True))[0]
                if info['Labels'].get(LABEL) != self.owner:
                    raise ValueError('VOLUME_OWNERSHIP')
                self.docker('volume', 'rm', volume, cleanup=True)
            except Exception as e:
                errors.append('VOLUME_'+type(e).__name__)
        for network in self.networks:
            try:
                info = json.loads(self.docker('network', 'inspect', network, cleanup=True))[0]
                if info['Labels'].get(LABEL) != self.owner:
                    raise ValueError('NETWORK_OWNERSHIP')
                self.docker('network', 'rm', network, cleanup=True)
            except Exception as e:
                errors.append('NETWORK_'+type(e).__name__)
        for identity, tag in [*self.images, *self.input_images]:
            try:
                if identity in self.before['images'] or json.loads(self.docker('image', 'inspect', tag, cleanup=True))[0]['Id'] != identity:
                    raise ValueError('IMAGE_OWNERSHIP')
                self.docker('image', 'rm', tag, cleanup=True)
                if identity in self.docker('image', 'ls', '-aq', '--no-trunc', cleanup=True).splitlines():
                    self.docker('image', 'rm', identity, cleanup=True)
            except Exception as e:
                errors.append('IMAGE_'+type(e).__name__)
        for target in reversed(self.mounts):
            try:
                self.command(['sudo', '-n', 'umount', str(target)], cleanup=True)
            except Exception as e:
                errors.append('UNMOUNT_'+type(e).__name__)
        if not errors:
            for loop, backing in reversed(self.loops):
                try:
                    observed = self.command(['sudo', '-n', 'losetup', '-n', '-O', 'BACK-FILE', loop], cleanup=True).strip()
                    if Path(observed) != backing:
                        raise ValueError('LOOP_OWNERSHIP')
                    self.command(['sudo', '-n', 'losetup', '-d', loop], cleanup=True)
                except Exception as e:
                    errors.append('LOOP_'+type(e).__name__)
        if not errors:
            shutil.rmtree(self.private)
        if self.before is not None and self.inventory() != self.before:
            errors.append('RESOURCE_INVENTORY_MISMATCH')
        return errors


def required_ci(runs, sha):
    expected = {'.github/workflows/foundation.yml','.github/workflows/ci.yml'}
    for workflow in expected:
        matches = [r for r in runs if r.get('head_sha') == sha and r.get('path') == workflow and r.get('event') == 'pull_request']
        if not matches or matches[0].get('status') != 'completed' or matches[0].get('conclusion') != 'success':
            raise ValueError('EXACT_HEAD_REQUIRED_CI_NOT_PASS')


def github_run_history(token):
    repo_request = urllib.request.Request('https://api.github.com/repos/Hasitha3513/Theater-Project', headers={'Authorization':'Bearer '+token})
    with urllib.request.urlopen(repo_request, timeout=20) as response:
        repo = json.load(response)
    if repo.get('visibility') != 'public' or repo.get('archived') or repo.get('disabled'):
        raise ValueError('FREE_PUBLIC_RUNNER_REQUIRED')
    ci_request = urllib.request.Request('https://api.github.com/repos/Hasitha3513/Theater-Project/actions/runs?event=pull_request&per_page=100',headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json'})
    with urllib.request.urlopen(ci_request,timeout=20) as response:
        required_ci(json.load(response)['workflow_runs'],os.environ['CINENEST_HOSTED_EXPECTED_SHA'])
    base = 'https://api.github.com/repos/Hasitha3513/Theater-Project/actions/workflows/foundation.yml/runs?event=workflow_dispatch&per_page=100'
    request = urllib.request.Request(base, headers={'Authorization': 'Bearer '+token, 'Accept': 'application/vnd.github+json'})
    rows = []
    for page in range(1,101):
        request.full_url = base+'&page='+str(page)
        with urllib.request.urlopen(request, timeout=20) as response:
            current = json.load(response)['workflow_runs']
        rows.extend(current)
        if len(current) < 100:
            return rows
    raise ValueError('RUN_HISTORY_INCOMPLETE')


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--execute', action='store_true'); parser.add_argument('--prepare-toolchain', action='store_true'); parser.add_argument('--maven-default-home', action='store_true'); args = parser.parse_args()
    if args.maven_default_home and not args.prepare_toolchain: raise ValueError('DEFAULT_WRAPPER_ONLY_PREPARATION')
    if args.prepare_toolchain:
        if args.execute: raise ValueError('TOOLCHAIN_MODE_CONFLICT')
        environment = dict(os.environ)
        if args.maven_default_home: environment.pop('MAVEN_USER_HOME',None)
        else: environment['MAVEN_USER_HOME'] = str(ROOT/'.cache/maven')
        prepare_toolchain(ROOT,environment,time.time()+190)
        return 0
    if not args.execute:
        print('NOT_RUN: exact hosted approval and --execute required'); return 2
    state = json.loads((ROOT/'knowledge/execution/status.json').read_text())['hostedV49StaffSessionCompletion']
    sha = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    authority(os.environ, state, sha, github_run_history(os.environ['GH_TOKEN']))
    # Offline exact successor gate runs BEFORE unit creation, images or SQL.
    guard = subprocess.run([sys.executable, '-B', 'knowledge/execution/validate_execution.py', '--hosted-container-admission-only'], cwd=ROOT)
    if guard.returncode:
        raise ValueError('EXACT_SOURCE_ADMISSION')
    os.environ.pop('GH_TOKEN', None)
    started = float(os.environ['CINENEST_HOSTED_STARTED_AT']); evidence = Path(os.environ['RUNNER_TEMP'])/('cn-v49-evidence-'+os.environ['GITHUB_RUN_ID'])
    evidence.mkdir(mode=0o700)
    marker = evidence/'consumed.json'; marker.write_text(json.dumps({'requestSha256': REQUEST, 'runId': os.environ['GITHUB_RUN_ID'], 'sourceSha': sha, 'sessionConsumed': True}))
    q = Qualification(started, evidence)
    result = {'requestSha256': REQUEST, 'sourceSha': sha, 'groups': q.rows, 'googleIam': 'NOT_RUN_LOCAL_SCOPE', 'providerE2E': 'NOT_RUN', 'production': 'NONE'}
    def stop(*_):
        raise RuntimeError('SESSION_TERMINATED_CLEANUP_REQUIRED')
    signal.signal(signal.SIGTERM, stop)
    try:
        q.preflight(); q.prepare(); q.build(); q.runtime()
    except BaseException as error:
        result['junit'] = junit_summary(getattr(q,'context',ROOT))
        result['junitStatus'] = 'UNREADABLE' if any(row.get('status') == 'UNREADABLE' for row in result['junit']) else 'PRESENT' if result['junit'] else 'MISSING'
        if isinstance(error, subprocess.TimeoutExpired):
            result['childFailure'] = {'operation':Path(error.cmd[0]).name,'exitCode':None,'category':'TIMEOUT','timedOut':True}
        if isinstance(error, ChildFailure):
            result['childFailure'] = error.details
        if isinstance(error, HttpAssertion):
            result['httpFailure'] = error.details
        result['controllerFailureLine'] = controller_failure_line(error)
        if q.stage == 'postgres-v49-tls-restricted-role':
            result['postgresSuboperation'] = safe_pg_suboperation(getattr(q,'pg_suboperation',None))
            if hasattr(q,'pg_probe'): result['postgresReadiness'] = q.pg_probe
        result['failure'] = {'stage': q.stage, 'kind': type(error).__name__, 'code': str(error) if re.fullmatch(r'[A-Z0-9_]+', str(error)) else 'UNCLASSIFIED_REDACTED'}
        row = next((x for x in q.rows if x['id'] == q.stage and x['status'] == 'NOT_RUN'), None) or next((x for x in q.rows if x['status'] == 'NOT_RUN'), None)
        if row:
            row['status'] = 'FAIL'
    finally:
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        result['cleanupErrors'] = q.cleanup(); result['cleanup'] = 'FAIL' if result['cleanupErrors'] else 'PASS'
        result['secondsIncludingCleanup'] = round(time.time()-started, 3); result['measuredContainerSample'] = q.sampling; result['samplingErrors'] = q.sample_errors; result['capacityObserved'] = q.capacity_observed; result['baselineInventoryCaptured'] = q.before is not None; result['observedSampledPeaks'] = q.peaks; result['minimumObservedBackingDiskFreeBytes'] = q.minimum_disk_free; result['metricsLimit'] = 'Two-second observations are sampled peaks, not continuous maxima; cgroup/quota bounds independently enforced'
        result['status'] = 'PASS' if complete(q.rows) and result['cleanup'] == 'PASS' and time.time() <= q.deadline else 'FAIL'
        result['builtImages'] = published_image_receipts(evidence)
        if result['status'] == 'PASS' and (len(result['builtImages']) != 2 or any(row['status'] != 'PASS' for row in result['builtImages'])):
            result['status'] = 'FAIL'; result['imageEvidenceStatus'] = 'INCOMPLETE'
        raw = json.dumps(result, indent=2)
        if any(s in raw for s in q.passwords):
            raise RuntimeError('EVIDENCE_SECRET_SCAN')
        (evidence/'result.json').write_text(raw+'\n'); print(raw, flush=True)
        with Path(os.environ['GITHUB_STEP_SUMMARY']).open('a') as summary:
            summary.write('```json\n'+raw+'\n```\n')
    return 0 if result['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
