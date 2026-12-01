"""Offline authority/resource/SQL guards; never launches PostgreSQL or Chromium."""
import importlib.util,json,os,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('staff_runner',R/'scripts/verify-staff-oidc-e2e.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class StaffGuards(unittest.TestCase):
 def test_default_has_no_runtime_side_effect(self):
  with patch.object(m.utility,'new_evidence',side_effect=AssertionError('No side effect')):self.assertEqual(m.main([]),0)
 def test_group_matrix_is_complete_distinct_and_not_cloud(self):self.assertEqual(len(m.GROUPS),8);self.assertEqual(len(set(m.GROUPS)),8);self.assertNotIn('cloud',' '.join(m.GROUPS))
 def test_qualified_resource_helper_is_pinned(self):self.assertEqual(m.digest(m.HELPER),m.HELPER_SHA);self.assertEqual(m.utility.MAX_SECONDS,1800);self.assertEqual(m.utility.ACTIVE_SECONDS,1560);self.assertIn('postgres:18.6@sha256:',m.utility.IMAGE)
 def test_exact_new_scope_not_frozen_old_approval(self):self.assertEqual(m.REQUEST,'3f7e57d16593cf5efbe6c92d62c5bfdbf6d7cdb867cfe2231311e82fe47e944e');self.assertIn('staff-oidc-sessions',str(m.consumption_path(m.REQUEST)))
 def test_missing_private_sql_refused(self):
  with self.assertRaises(RuntimeError):m.sql_admission('/nonexistent/staff.json')
 def test_unapproved_sql_cannot_pass(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/'sql.json';p.write_text(json.dumps({'status':'REQUESTED_NOT_APPROVED'}));p.chmod(0o600)
   with patch.object(m,'source_admission',return_value={'sqlAdmission':{}}),self.assertRaises(RuntimeError):m.sql_admission(p)
 def test_consumed_session_and_missing_sql_refused(self):
  for consumed in [0,1]:
   with patch.object(m,'source_admission',return_value={'runtime':{'sessionsConsumed':consumed}}),patch.object(m,'SQL_RECEIPT',None),self.assertRaises(RuntimeError):m.consume_session('/not-used')
 def test_public_or_symlink_receipt_refused_before_parse(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/'sql.json';p.write_text('{}');p.chmod(0o644)
   with self.assertRaises(RuntimeError):m.sql_admission(p)
   link=Path(tmp)/'link';link.symlink_to(p)
   with self.assertRaises(RuntimeError):m.sql_admission(link)
 def test_browser_has_no_interception_cookie_injection_or_tls_ignore(self):
  s=(R/'frontend/tests/staff-oidc-e2e.mjs').read_text();self.assertNotIn('.route(',s);self.assertNotIn('addCookies',s);self.assertNotRegex(s,r'ignoreHTTPSErrors\s*:\s*true');self.assertNotIn('--ignore-certificate',s);self.assertRegex(s,r'ignoreHTTPSErrors\s*:\s*false');self.assertIn('SANDBOXED_CONTAINER',s);self.assertNotIn('/usr/bin/bwrap',s);self.assertIn('process.getuid() > 0',s)
 def test_supervisor_worker_and_database_aggregate_stay_bounded(self):
  s=(R/'scripts/verify-staff-oidc-e2e.py').read_text();self.assertIn('CPUQuota=50%',s);self.assertIn('MemoryMax=1G',s);self.assertIn('CPUQuota=150%',s);self.assertIn('MemoryMax=5G',s);self.assertIn('TimeoutStopSec=240',s)
 def test_fresh_matrix_receipt_must_reject_wrong_status_or_missing_groups(self):
  s=(R/'scripts/verify-customer-credential.py').read_text();self.assertIn("browser.get('status') != 'PASS'",s);self.assertIn("g.get('status') != 'PASS'",s);self.assertIn("browser.get('cookieInjection') is not False",s)
 def test_postgres_tls_probe_keeps_ca_and_hostname_verification_without_sql(self):
  from unittest.mock import MagicMock
  import struct
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);(root/'database-ownership.json').write_text(json.dumps({'port':'54321'}))
   plain=MagicMock();plain.__enter__.return_value=plain;plain.recv.return_value=b'S';trust=MagicMock();encrypted=MagicMock();encrypted.version.return_value='TLSv1.3';trust.wrap_socket.return_value.__enter__.return_value=encrypted
   with patch('socket.create_connection',return_value=plain) as connect,patch('ssl.create_default_context',return_value=trust) as ca:
    m.tls_readiness(root,m.time.monotonic()+30)
    connect.assert_called_once_with(('127.0.0.1',54321),timeout=2);plain.sendall.assert_called_once_with(struct.pack('!II',8,80877103));trust.wrap_socket.assert_called_once_with(plain,server_hostname='localhost');ca.assert_called_once_with(cafile=str(root/'tls/ca.crt'))
   self.assertEqual(json.loads((root/'tls-readiness.json').read_text())['sqlExecuted'],False)
 def test_corrected_ca_passes_strict_chain_and_hostname_and_rejects_wrong_hostname(self):
  import subprocess,secrets
  with tempfile.TemporaryDirectory() as tmp:
   env=dict(os.environ,CINENEST_CUSTOMER_TLS_PASSWORD=secrets.token_hex(24));tls=m.certificates(Path(tmp),env)
   self.assertEqual((tls/'ca.key').stat().st_mode&0o777,0o600)
   good=subprocess.run(['openssl','verify','-x509_strict','-purpose','sslserver','-verify_hostname','localhost','-CAfile',str(tls/'ca.crt'),str(tls/'server.crt')],capture_output=True)
   bad=subprocess.run(['openssl','verify','-x509_strict','-purpose','sslserver','-verify_hostname','invalid.example','-CAfile',str(tls/'ca.crt'),str(tls/'server.crt')],capture_output=True)
   self.assertEqual(good.returncode,0);self.assertNotEqual(bad.returncode,0)
 def test_consumed_staff_session_requires_fresh_bounded_completion(self):
  original={'runtime':{'sessionsConsumed':0},'qualification':{}}
  self.assertEqual(m.session_authority(original)['maximumSeconds'],1800)
  prior={'runtime':{'sessionsConsumed':1},'qualification':{'firstLocalAttempt':{'cleanup':'PASS','receiptSha256':'b'*64}}}
  with self.assertRaises(RuntimeError):m.session_authority(prior)
  prior['completionSession']={'status':'APPROVED','source':'SYNTHETIC_TEST_ONLY','parentSourceRequestSha256':m.REQUEST,'sessionsAuthorized':1,'sessionsConsumed':0,'maximumSecondsIncludingCleanup':900,'cloudSessions':0,'additionalSpending':0,'productionAuthorization':'NONE','previousRuntimeReceiptSha256':'b'*64,'requestSha256':'a'*64}
  self.assertEqual(m.session_authority(prior)['maximumSeconds'],900)
  import copy
  for key,value in [('status','REQUESTED_NOT_APPROVED'),('sessionsConsumed',1),('sessionsAuthorized',2),('maximumSecondsIncludingCleanup',901),('cloudSessions',1),('additionalSpending',1),('productionAuthorization','GO'),('previousRuntimeReceiptSha256','c'*64),('requestSha256',m.REQUEST)]:
   forged=copy.deepcopy(prior);forged['completionSession'][key]=value
   with self.subTest(key=key),self.assertRaises(RuntimeError):m.session_authority(forged)
 def test_history_cannot_be_rearmed_and_cleanup_is_required(self):
  with self.assertRaises(RuntimeError):m.session_authority({'runtime':{'sessionsConsumed':0},'qualification':{'firstLocalAttempt':{}}})
 def test_browser_diagnostics_exclude_raw_error_and_record_fixed_operation(self):
  import subprocess
  s=(R/'frontend/tests/staff-oidc-e2e.mjs').read_text();function=s[s.index('function failureCode('):s.index('const expected =')]
  js=function+"\nimport assert from 'node:assert/strict';assert.equal(failureCode({message:'PRIVATE token=secret ERR_CERT_AUTHORITY_INVALID'}),'ERR_CERT_AUTHORITY_INVALID');assert.equal(failureCode({message:'PRIVATE token=secret'}),'UNCLASSIFIED');assert.equal(failureCode({message:'browserType.launch: PRIVATE'}),'BROWSER_LAUNCH_FAILED');"
  node=__import__('shutil').which('node');self.assertIsNotNone(node,'Pinned Node must be available on PATH')
  self.assertEqual(subprocess.run([node,'--version'],check=True,capture_output=True,text=True).stdout.strip(),'v24.22.0')
  subprocess.run([node,'--input-type=module','-e',js],check=True,capture_output=True)
  catch=s[s.index('} catch (failure) {'):];self.assertNotIn('failure.message',catch);self.assertNotIn('failure.stack',catch);self.assertIn('failureCode: failureCode(failure)',catch)
 def hosted_good(self):
  e={'GITHUB_ACTIONS':'true','RUNNER_ENVIRONMENT':'github-hosted','GITHUB_REPOSITORY':'Hasitha3513/Theater-Project','GITHUB_EVENT_NAME':'workflow_dispatch','GITHUB_RUN_ATTEMPT':'1','GITHUB_ACTOR':'Hasitha3513','GITHUB_REF':'refs/heads/codex/complete-staff-oidc','GITHUB_SHA':'a'*40,'CINENEST_STAFF_EXPECTED_SHA':'a'*40,'GITHUB_RUN_ID':'1234','CINENEST_STAFF_CONFLICTING_MODE':'false'}
  h={'status':'APPROVED','source':'OWNER_TEST_ONLY','requestSha256':m.HOSTED_REQUEST,'smokeSessionsAuthorized':1,'conditionalStaffSessionTransferred':1,'additionalStaffSessions':0,'cloudSessions':0,'additionalSpending':0,'productionAuthorization':'NONE','sameSqlHostedPlacementApproved':True}
  return e,{'hostedQualification':h}
 def test_hosted_context_rejects_identity_sha_mode_and_retry_drift(self):
  e,u=self.hosted_good();self.assertEqual(m.hosted_context(e,'a'*40,u)['status'],'APPROVED')
  for key,value in [('GITHUB_ACTIONS','false'),('RUNNER_ENVIRONMENT','self-hosted'),('GITHUB_REPOSITORY','other/repo'),('GITHUB_EVENT_NAME','pull_request'),('GITHUB_RUN_ATTEMPT','2'),('GITHUB_ACTOR','other'),('GITHUB_TRIGGERING_ACTOR','other'),('GITHUB_REF','refs/heads/main'),('GITHUB_SHA','b'*40),('CINENEST_STAFF_EXPECTED_SHA',''),('GITHUB_RUN_ID','unsafe'),('CINENEST_STAFF_CONFLICTING_MODE','true')]:
   bad=dict(e);bad[key]=value
   with self.subTest(key=key),self.assertRaises(RuntimeError):m.hosted_context(bad,'a'*40,u)
  with self.assertRaises(RuntimeError):m.hosted_context(e,'b'*40,u)
 def test_hosted_authority_cannot_expand_sessions_spend_or_sql_scope(self):
  import copy
  e,u=self.hosted_good()
  for key,value in [('status','REQUESTED_NOT_APPROVED'),('source',''),('requestSha256','b'*64),('smokeSessionsAuthorized',2),('conditionalStaffSessionTransferred',2),('additionalStaffSessions',1),('cloudSessions',1),('additionalSpending',1),('productionAuthorization','GO'),('sameSqlHostedPlacementApproved',False)]:
   bad=copy.deepcopy(u);bad['hostedQualification'][key]=value
   with self.subTest(key=key),self.assertRaises(RuntimeError):m.hosted_context(e,'a'*40,bad)
 def test_transferred_reservation_cannot_run_locally(self):
  with patch.object(m,'hosted_mode',return_value=False),self.assertRaises(RuntimeError):m.session_authority({'hostedQualification':{'status':'APPROVED'}})
 def test_hosted_requires_smoke_and_refuses_reused_staff_session(self):
  e,u=self.hosted_good()
  with patch.object(m,'hosted_context'),patch.object(m,'hosted_state',return_value={'smoke':'PASS','staffConsumed':False}):self.assertEqual(m.hosted_session_authority(u)['maximumSeconds'],900)
  for x in [{'smoke':'FAIL','staffConsumed':False},{'smoke':'PASS','staffConsumed':True},{'smoke':'NOT_RUN','staffConsumed':False}]:
   with patch.object(m,'hosted_context'),patch.object(m,'hosted_state',return_value=x),self.assertRaises(RuntimeError):m.hosted_session_authority(u)
 def test_exact_reference_policy_and_no_host_library_overlay(self):
  import hashlib
  p=R/m.HOSTED_POLICY;self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),m.HOSTED_POLICY_SHA);j=json.loads(p.read_text());self.assertEqual(j['defaultAction'],'SCMP_ACT_ERRNO');self.assertTrue(any(x['names']==['clone','setns','unshare']for x in j['syscalls']))
  import inspect
  s=inspect.getsource(m.hosted_browser_command)
  for text in ['--cap-drop=ALL','--read-only','apparmor=docker-default','no-new-privileges:true','--pids-limit=256','--memory-swap=2g','--cpus=1','--init']:self.assertIn(text,s)
  for text in ['--privileged','SYS_ADMIN','apparmor=unconfined','/usr/lib','docker.sock','--ipc=host']:self.assertNotIn(text,s)
 def test_hosted_smoke_javascript_parses_status_and_keeps_negative_controls(self):
  import subprocess
  node='/home/hasitha-wijerathna/.local/toolchains/node-v24.22.0-linux-x64/bin/node'
  if not Path(node).exists():node=__import__('shutil').which('node')
  subprocess.run([node,'--input-type=module','--check'],input=m.HOSTED_SMOKE_JS,text=True,check=True,capture_output=True)
  fn=m.HOSTED_SMOKE_JS[m.HOSTED_SMOKE_JS.index('function status('):m.HOSTED_SMOKE_JS.index('async function renderers')]
  js=fn+"\nimport assert from 'node:assert/strict';const x=status('Seccomp: 2\\nNSpid: 45 1\\nNoNewPrivs: 1');assert.equal(x.Seccomp,'2');assert.equal(x.NSpid,'45 1');"
  subprocess.run([node,'--input-type=module','-e',js],text=True,check=True,capture_output=True)
  for text in ['chromiumSandbox:true','ignoreHTTPSErrors:false','ERR_CERT_COMMON_NAME_INVALID','ERR_CERT_AUTHORITY_INVALID','Seccomp_filters','NSpid','browser.close()']:self.assertIn(text,m.HOSTED_SMOKE_JS)
  self.assertNotIn('--no-sandbox',m.HOSTED_SMOKE_JS)
 def test_normal_ci_and_v42_steps_are_preserved(self):
  import subprocess
  s=(R/'.github/workflows/foundation.yml').read_text();normal=s.split('\n  staff-oidc:\n')[0];block="      staff_oidc:\n        description: Opt-in bounded staff browser smoke and exact-source qualification\n        type: boolean\n        default: false\n"
  normal=normal.replace('      native_staff_smoke:\n        description: Opt-in separately authorized native Ubuntu22 browser-only smoke\n        type: boolean\n        default: false\n','').replace("    if: ${{ !(github.event_name == 'workflow_dispatch' && (inputs.staff_oidc || inputs.native_staff_smoke)) }}\n","    if: ${{ !(github.event_name == 'workflow_dispatch' && inputs.staff_oidc) }}\n");normal=normal.replace(block,'').replace("    if: ${{ !(github.event_name == 'workflow_dispatch' && inputs.staff_oidc) }}\n",'',1);old=subprocess.check_output(['git','show',m.source_admission()['baseline']+':.github/workflows/foundation.yml'],cwd=R,text=True);self.assertEqual(normal.rstrip(),old.rstrip())
  job=s.split('\n  staff-oidc:\n')[1];self.assertLess(job.index('--hosted-native-tools'),job.index('--hosted-execute'));self.assertIn('if: always()',job);self.assertNotIn('continue-on-error:',job);self.assertNotIn(': write',job);self.assertIn('timeout-minutes: 47',job)

 def test_hosted_resource_pressure_fails_before_runtime(self):
  from types import SimpleNamespace
  mem='MemAvailable: 12582912 kB\nSwapTotal: 4194304 kB\nSwapFree: 4194304 kB\n'
  def read(p,*a,**k):return mem if str(p)=='/proc/meminfo' else 'ID=ubuntu\nVERSION_ID="24.04"\n'
  with patch.object(m.Path,'read_text',read),patch.object(m.os,'getuid',return_value=1001),patch.object(m.os,'cpu_count',return_value=4),patch.object(m.shutil,'disk_usage',return_value=SimpleNamespace(free=8*1024**3)),patch.object(m.utility,'run',return_value='2'):
   self.assertEqual(m.hosted_resource_gate()['cgroupVersion'],2)
   with patch.object(m.shutil,'disk_usage',return_value=SimpleNamespace(free=4*1024**3)),self.assertRaises(RuntimeError):m.hosted_resource_gate()
   with patch.object(m.os,'cpu_count',return_value=2),self.assertRaises(RuntimeError):m.hosted_resource_gate()
   with patch.object(m.os,'getuid',return_value=0),self.assertRaises(RuntimeError):m.hosted_resource_gate()
   with patch.object(m.utility,'run',return_value='1'),self.assertRaises(RuntimeError):m.hosted_resource_gate()
   mem='MemAvailable: 4194304 kB\nSwapTotal: 4194304 kB\nSwapFree: 4194304 kB\n'
   with self.assertRaises(RuntimeError):m.hosted_resource_gate()
   mem='MemAvailable: 12582912 kB\nSwapTotal: 4194304 kB\nSwapFree: 4000000 kB\n'
   with self.assertRaises(RuntimeError):m.hosted_resource_gate()
 def test_private_trust_home_is_not_reused(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);(p/'browser-home').mkdir()
   with self.assertRaises(RuntimeError):m.hosted_nss(p,p/'ca.crt')
 def test_missing_digest_cannot_be_replaced_with_another_image(self):
  import time
  with patch.object(m,'hosted_image_present',return_value=True),patch.object(m.utility,'run',return_value=json.dumps([{'Id':'sha256:bad','RepoDigests':['other@sha256:bad']}])),self.assertRaises(RuntimeError):m.hosted_pull(m.HOSTED_IMAGE,time.monotonic()+5)

 def test_actual_browser_configuration_rejects_security_and_resource_drift(self):
  import copy
  info={'Config':{'User':'1001:1001','Image':m.HOSTED_IMAGE},'HostConfig':{'Privileged':False,'ReadonlyRootfs':True,'NanoCpus':10**9,'Memory':2*1024**3,'MemorySwap':2*1024**3,'PidsLimit':256,'CapDrop':['ALL'],'CapAdd':[],'NetworkMode':'none','IpcMode':'private','SecurityOpt':['no-new-privileges:true','seccomp='+json.dumps(json.loads((R/m.HOSTED_POLICY).read_text()))]},'AppArmorProfile':'docker-default'}
  self.assertTrue(m.hosted_browser_security(info,'none',1001,1001)['exactSeccompPolicy'])
  for key,value in [('Privileged',True),('ReadonlyRootfs',False),('NanoCpus',2*10**9),('Memory',3*1024**3),('MemorySwap',-1),('PidsLimit',512),('CapDrop',[]),('CapAdd',['SYS_ADMIN']),('NetworkMode','host'),('IpcMode','host'),('SecurityOpt',['seccomp=unconfined'])]:
   bad=copy.deepcopy(info);bad['HostConfig'][key]=value
   with self.subTest(key=key),self.assertRaises(RuntimeError):m.hosted_browser_security(bad,'none',1001,1001)
  bad=copy.deepcopy(info);bad['AppArmorProfile']='unconfined'
  with self.assertRaises(RuntimeError):m.hosted_browser_security(bad,'none',1001,1001)

 def test_pinned_public_path_survives_sudo_without_secret_values_in_argv(self):
  args=m.unit_environment({'PATH':'/pinned/node:/usr/bin','HOME':'/home/runner','CINENEST_CUSTOMER_CONTROL_KEY':'PRIVATE_DO_NOT_LOG','POSTGRES_PASSWORD':'PRIVATE_DATABASE_VALUE'})
  self.assertIn('--setenv=PATH=/pinned/node:/usr/bin',args);self.assertIn('--setenv=HOME=/home/runner',args);self.assertNotIn('--setenv=CINENEST_CUSTOMER_CONTROL_KEY',args);self.assertNotIn('PRIVATE_DO_NOT_LOG',' '.join(args));self.assertNotIn('PRIVATE_DATABASE_VALUE',' '.join(args))
 def test_hosted_duplicate_run_guard_does_not_confuse_unrelated_ci(self):
  rows=[{'id':1,'head_sha':'b'*40,'event':'workflow_dispatch'},{'id':2,'head_sha':'a'*40,'event':'pull_request'},{'id':3,'head_sha':'a'*40,'event':'workflow_dispatch'}]
  self.assertFalse(m.hosted_duplicate_run(rows,'a'*40,'3'));self.assertTrue(m.hosted_duplicate_run(rows,'a'*40,'4'))
 def test_consumed_hosted_smoke_requires_fresh_exact_completion(self):
  import copy
  e,u=self.hosted_good();h=u['hostedQualification'];h['smokeSessionsConsumed']=1
  with self.assertRaises(RuntimeError):m.hosted_context(e,'a'*40,u)
  h['smokeCompletion']={'status':'APPROVED','source':'OWNER_TEST_ONLY','parentRequestSha256':m.HOSTED_REQUEST,'sessionsAuthorized':1,'sessionsConsumed':0,'maximumSecondsIncludingCleanup':600,'additionalStaffSessions':0,'cloudSessions':0,'additionalSpending':0,'requestSha256':'c'*64}
  self.assertEqual(m.hosted_context(e,'a'*40,u)['status'],'APPROVED')
  for key,value in [('status','REQUESTED_NOT_APPROVED'),('sessionsConsumed',1),('sessionsAuthorized',2),('maximumSecondsIncludingCleanup',601),('additionalStaffSessions',1),('cloudSessions',1),('additionalSpending',1),('requestSha256','invalid')]:
   bad=copy.deepcopy(u);bad['hostedQualification']['smokeCompletion'][key]=value
   with self.subTest(key=key),self.assertRaises(RuntimeError):m.hosted_context(e,'a'*40,bad)
 def test_hosted_smoke_diagnostic_never_outputs_raw_messages_or_tokens(self):
  import subprocess
  node=__import__('shutil').which('node') or '/home/hasitha-wijerathna/.local/toolchains/node-v24.22.0-linux-x64/bin/node'
  fn=m.HOSTED_SMOKE_JS[m.HOSTED_SMOKE_JS.index('function safeDiagnostic('):m.HOSTED_SMOKE_JS.index('async function renderers')]
  js=fn+"\nimport assert from 'node:assert/strict';const d=safeDiagnostic({message:'PRIVATE token=SECRET https://evil.invalid/cb?code=PRIVATE zygote_host_impl_linux.cc:221 No such file or directory signal=SIGTRAP'});assert.equal(d.file,'zygote_host_impl_linux.cc');assert.equal(d.line,221);assert.equal(d.errno,'ENOENT');assert.equal(d.signal,'SIGTRAP');assert.equal(d.attribution.events.length,1);assert.equal(JSON.stringify(d).includes('PRIVATE'),false);"
  subprocess.run([node,'--input-type=module','-e',js],text=True,check=True,capture_output=True)
  self.assertIn("channel:'chromium'",m.HOSTED_SMOKE_JS);self.assertNotIn('chromium_headless_shell-',m.HOSTED_SMOKE_JS);self.assertIn('result.update(json.loads',__import__('inspect').getsource(m.hosted_smoke_inside))

 def test_namespace_probe_preserves_nonroot_identity_and_is_not_sandbox_acceptance(self):
  self.assertIn("'--map-current-user'",m.HOSTED_SMOKE_JS);self.assertNotIn('--map-root-user',m.HOSTED_SMOKE_JS);self.assertIn("stage='namespace-preflight'",m.HOSTED_SMOKE_JS);self.assertIn('Seccomp_filters',m.HOSTED_SMOKE_JS);self.assertIn('depth(x)>depth(parent)',m.HOSTED_SMOKE_JS);self.assertIn('timeout:3000',m.HOSTED_SMOKE_JS)
 def test_library_summary_rejects_missing_and_never_emits_raw_paths(self):
  import subprocess
  fn=m.HOSTED_SMOKE_JS[m.HOSTED_SMOKE_JS.index('function safeDiagnostic('):m.HOSTED_SMOKE_JS.index('async function renderers')]
  js=fn+"\nimport assert from 'node:assert/strict';let x=resolutionSummary({status:0,stdout:'libnss3.so => /PRIVATE/TOKEN/libnss3.so\\nlibbad.so => not found',stderr:''});assert.equal(x.status,'FAIL');assert.deepEqual(x.missing,['libbad.so']);assert.equal(JSON.stringify(x).includes('PRIVATE'),false);assert.equal(resolutionSummary({status:null,error:new Error('PRIVATE')}).status,'UNKNOWN');assert.equal(resolutionSummary({status:0,stdout:''}).status,'UNKNOWN');assert.equal(resolutionSummary({status:0,stdout:'libc.so.6 => /lib/libc.so.6'}).status,'PASS');"
  node=__import__('shutil').which('node') or '/home/hasitha-wijerathna/.local/toolchains/node-v24.22.0-linux-x64/bin/node'
  subprocess.run([node,'--input-type=module','-e',js],check=True,capture_output=True,text=True)
 def test_library_probe_is_loader_list_only_without_browser_entry(self):
  s=m.HOSTED_SMOKE_JS[m.HOSTED_SMOKE_JS.index('async function elfInterpreter('):m.HOSTED_SMOKE_JS.index('async function renderers')]
  for text in ["['--list',file]",'nssDlopenInitialization','UNKNOWN_NOT_EXECUTED','libsoftokn3.so','libfreeblpriv3.so','libnssckbi.so','chrome_sandbox','timeout:5000','maxBuffer:262144'] :self.assertIn(text,s)
  for text in ['LD_PRELOAD','LD_LIBRARY_PATH','--no-sandbox','chromium.launch','--version']:self.assertNotIn(text,s)
  self.assertLess(m.HOSTED_SMOKE_JS.index("stage='library-resolution'"),m.HOSTED_SMOKE_JS.index('chromium.launch'))
 def test_browser_only_completion_cannot_start_staff_or_application(self):
  u={'hostedQualification':{'smokeCompletion':{'staffExecutionAllowed':False}}}
  self.assertFalse(m.hosted_staff_allowed(u))
  with self.assertRaises(RuntimeError):m.hosted_session_authority(u)
  w=(R/'.github/workflows/foundation.yml').read_text().split('\n  staff-oidc:\n')[1]
  self.assertEqual(w.count("if: steps.browser_smoke.outputs.staff_allowed == 'true'"),4)
  self.assertIn('id: browser_smoke',w)
 def diagnostic(self,message,**metadata):
  import subprocess
  fn=m.HOSTED_SMOKE_JS[m.HOSTED_SMOKE_JS.index('function safeDiagnostic('):m.HOSTED_SMOKE_JS.index('async function elfInterpreter')]
  error={'message':message,**metadata.pop('error',{})};context=metadata.pop('context',{})
  js=fn+'\nconsole.log(JSON.stringify(safeDiagnostic('+json.dumps(error)+','+json.dumps(context)+')));'
  node=__import__('shutil').which('node') or '/home/hasitha-wijerathna/.local/toolchains/node-v24.22.0-linux-x64/bin/node'
  return json.loads(subprocess.run([node,'--input-type=module'],input=js,text=True,capture_output=True,check=True,timeout=10).stdout)
 def test_attribution_does_not_mix_errno_or_signal_across_lines(self):
  d=self.diagnostic('[pid=100][err] [105:106:1201:FATAL:zygote_host_impl_linux.cc:221] Check failed: ready\n[pid=200][err] No such file or directory\n[pid=100] <process did exit: exitCode=null, signal=SIGABRT>')
  self.assertEqual((d['file'],d['errno'],d['signal']),('zygote_host_impl_linux.cc','UNKNOWN','UNKNOWN'))
  e=d['attribution']['events'];self.assertEqual(e[1]['wrapperPid'],200);self.assertEqual(e[1]['errno'],'ENOENT');self.assertEqual(e[2]['wrapperPid'],100);self.assertEqual(e[2]['signal'],'SIGABRT')
 def test_attribution_distinguishes_wrapper_emitter_and_launch_identity(self):
  d=self.diagnostic('<launched> pid=100\n[pid=100][err] [105:106:1201:ERROR:credentials.cc:55] Operation not permitted')
  a,b=d['attribution']['events'];self.assertEqual(a['launchedPid'],100);self.assertEqual((b['wrapperPid'],b['emitterPid'],b['emitterTid']),(100,105,106));self.assertEqual(b['childRole'],'UNKNOWN');self.assertEqual(d['attribution']['parentChildRelationship'],'UNKNOWN_UNLESS_EXPLICITLY_RECORDED')
 def test_attribution_classifies_only_explicit_failure_evidence(self):
  cases=[('error while loading shared libraries: libbad.so: cannot open shared object file','MISSING_EXECUTABLE_OR_LIBRARY'),('spawn chrome ENOENT','PROCESS_SPAWN_FAILURE'),('spawnSync /private/chrome ENOENT','PROCESS_SPAWN_FAILURE'),('Failed to move to new namespace: Operation not permitted','NAMESPACE_SETUP_FAILURE'),('No usable sandbox!','SANDBOX_INITIALIZATION_FAILURE'),('NSS_Init failed SEC_ERROR_BAD_DATABASE','NSS_INITIALIZATION_FAILURE'),('spawn chrome EAGAIN','PROCESS_SPAWN_FAILURE'),('GLIBC_2.99 not found','HOST_CONTAINER_COMPATIBILITY'),('zygote_host_impl_linux.cc:221 No such file or directory','UNKNOWN')]
  for text,category in cases:
   with self.subTest(text=text):self.assertEqual(self.diagnostic(text)['attribution']['events'][0]['category'],category)
 def test_attribution_preserves_structured_exit_signal_stage_and_uid(self):
  d=self.diagnostic('opaque',error={'signal':'SIGSYS','code':'EACCES','exitCode':126},context={'stage':'sandbox-launch','uid':1001,'token':'PRIVATE'})['attribution']
  self.assertEqual((d['structuredSignal'],d['structuredErrorCode'],d['structuredExitCode'],d['stage'],d['uid']),('SIGSYS','EACCES',126,'sandbox-launch',1001));self.assertNotIn('PRIVATE',json.dumps(d))
 def test_attribution_retains_per_process_exit_code(self):
  e=self.diagnostic('[pid=21] <process did exit: exitCode=127, signal=null>\n[pid=22] <process did exit: exitCode=0, signal=null>')['attribution']['events'];self.assertEqual([(x['wrapperPid'],x['exitCode'])for x in e],[(21,127),(22,0)])
 def test_attribution_excludes_raw_credentials_urls_paths_and_certificates(self):
  raw='Authorization: Bearer SECRET_VALUE https://private.invalid/?code=TOP_SECRET\n-----BEGIN PRIVATE KEY-----\nPRIVATE_BODY\n[pid=77][err] spawn /private/credential/chrome ENOENT'
  d=json.dumps(self.diagnostic(raw));
  for word in ['SECRET_VALUE','TOP_SECRET','private.invalid','PRIVATE_BODY','PRIVATE KEY','/private/credential']:self.assertNotIn(word,d)
 def test_attribution_bounds_output_and_keeps_incomplete_unknown(self):
  d=self.diagnostic('unclassified');self.assertEqual(d['attribution']['status'],'UNKNOWN');self.assertEqual(d['attribution']['events'],[])
  d=self.diagnostic(('No usable sandbox!\n'*80)+'x'*262144);a=d['attribution'];self.assertEqual(len(a['events']),64);self.assertTrue(a['inputTruncated']);self.assertGreater(a['eventsOmitted'],0)
 def test_attribution_never_labels_file_hint_as_verified_process_role(self):
  d=self.diagnostic('[pid=55][err] [56:56:1201:ERROR:zygote_main_linux.cc:200] Permission denied')['attribution']['events'][0];self.assertEqual(d['childRole'],'UNKNOWN');self.assertEqual(d['category'],'UNKNOWN');self.assertEqual(d['errno'],'EACCES')
 def test_attribution_records_argument_hint_without_guessing_role_or_raw_command(self):
  d=self.diagnostic('[pid=55][err] chrome --type=zygote --secret=PRIVATE spawn chrome EACCES')['attribution']['events'][0];self.assertEqual(d['childRole'],'ZYGOTE_ARGUMENT');self.assertEqual(d['category'],'PROCESS_SPAWN_FAILURE');self.assertNotIn('PRIVATE',json.dumps(d))
 def test_attribution_preserves_numeric_signal_without_guessing_pid(self):
  d=self.diagnostic('Received signal 11')['attribution']['events'][0];self.assertEqual(d['signal'],'SIGSEGV');self.assertIsNone(d['wrapperPid']);self.assertIsNone(d['emitterPid']);self.assertEqual(d['category'],'UNKNOWN')
 def test_attribution_primary_prefers_fatal_without_mixing_warning_errno(self):
  d=self.diagnostic('[pid=11][err] [12:12:1201:WARNING:credentials.cc:25] Permission denied\n[pid=11][err] [13:13:1201:FATAL:zygote_host_impl_linux.cc:221] Check failed')
  self.assertEqual((d['file'],d['line'],d['errno']),('zygote_host_impl_linux.cc',221,'UNKNOWN'));self.assertEqual(d['attribution']['events'][1]['severity'],'FATAL')
 def native_good(self):
  e,u=self.hosted_good();e.update(CINENEST_NATIVE_SMOKE='true',CINENEST_STAFF_CONFLICTING_MODE='false',CINENEST_NATIVE_CONFLICTING_MODE='false')
  h=u['hostedQualification'];h.update(smokeSessionsConsumed=1,smokeCompletion={'sessionsConsumed':1},conditionalStaffSessionsConsumed=0)
  h['nativeUbuntu22']={'status':'APPROVED','source':'OWNER_TEST_ONLY','requestSha256':'d'*64,'browserArchive':m.NATIVE_ARCHIVE,'runner':'ubuntu-22.04','placement':'NATIVE_NONROOT','sessionsAuthorized':1,'sessionsConsumed':0,'maximumSecondsIncludingCleanup':600,'cleanupReserveSeconds':120,'staffExecutionAllowed':False,'additionalStaffSessions':0,'cloudSessions':0,'additionalSpending':0,'productionAuthorization':'NONE','sourceFilesSha256':{n:m.digest(R/n)for n in ['scripts/verify-staff-oidc-e2e.py','scripts/test-staff-oidc-e2e.py','.github/workflows/foundation.yml']}}
  return e,u
 def test_native_exact_identity_and_placement(self):
  import copy
  e,u=self.native_good();self.assertEqual(m.native_context(e,u,'a'*40)['runner'],'ubuntu-22.04')
  for key,value in [('RUNNER_ENVIRONMENT','self-hosted'),('CINENEST_NATIVE_SMOKE','false'),('GITHUB_ACTOR','other'),('GITHUB_RUN_ATTEMPT','2'),('CINENEST_STAFF_CONFLICTING_MODE','true'),('CINENEST_NATIVE_CONFLICTING_MODE','true'),('GITHUB_SHA','b'*40)]:
   bad=dict(e);bad[key]=value
   with self.subTest(key=key),self.assertRaises(RuntimeError):m.native_context(bad,u,'a'*40)
 def test_native_pending_consumed_or_expanded_authority_refused(self):
  import copy
  e,u=self.native_good()
  for key,value in [('status','REQUESTED_NOT_APPROVED'),('sessionsConsumed',1),('sessionsAuthorized',2),('runner','ubuntu-24.04'),('placement','DOCKER'),('maximumSecondsIncludingCleanup',601),('cleanupReserveSeconds',119),('staffExecutionAllowed',True),('additionalStaffSessions',1),('cloudSessions',1),('additionalSpending',1),('productionAuthorization','GO')]:
   bad=copy.deepcopy(u);bad['hostedQualification']['nativeUbuntu22'][key]=value
   with self.subTest(key=key),self.assertRaises(RuntimeError):m.native_context(e,bad,'a'*40)
 def test_native_keeps_both_consumed_smokes_and_unused_staff(self):
  import copy
  e,u=self.native_good()
  for field in ['smokeSessionsConsumed','conditionalStaffSessionsConsumed']:
   bad=copy.deepcopy(u);bad['hostedQualification'][field]=0 if field=='smokeSessionsConsumed' else 1
   with self.assertRaises(RuntimeError):m.native_context(e,bad,'a'*40)
  u['hostedQualification']['smokeCompletion']['sessionsConsumed']=0
  with self.assertRaises(RuntimeError):m.native_context(e,u,'a'*40)
 def test_native_hash_and_archive_substitution_refused(self):
  e,u=self.native_good();n=u['hostedQualification']['nativeUbuntu22'];n['sourceFilesSha256']['scripts/verify-staff-oidc-e2e.py']='0'*64
  with self.assertRaises(RuntimeError):m.native_context(e,u,'a'*40)
  e,u=self.native_good();u['hostedQualification']['nativeUbuntu22']['browserArchive']={}
  with self.assertRaises(RuntimeError):m.native_context(e,u,'a'*40)
 def test_native_unit_limits_no_capabilities_no_public_network(self):
  with patch.dict(os.environ,{'GITHUB_RUN_ID':'123'}),patch.object(m.os,'getuid',return_value=1001),patch.object(m.os,'getgid',return_value=1001),patch.object(m.shutil,'which',return_value='/pinned/node'):
   args=m.native_unit_args(Path('/owned'),450);text=' '.join(args)
   for value in ['--uid=1001','--property=CPUQuota=100%','--property=MemoryMax=2G','--property=MemorySwapMax=0','--property=TasksMax=256','--property=NoNewPrivileges=yes','--property=CapabilityBoundingSet=','--property=ProtectSystem=strict','--property=IPAddressDeny=any','--property=IPAddressAllow=localhost','--property=KillMode=control-group']:self.assertIn(value,args)
   for value in ['--no-sandbox','SYS_ADMIN','--privileged','apparmor=unconfined','--setenv=GH_TOKEN']:self.assertNotIn(value,text)
   for seconds in [0,451]:
    with self.assertRaises(RuntimeError):m.native_unit_args(Path('/owned'),seconds)
 def test_native_renderer_and_tls_proofs_remain_mandatory(self):
  js=m.native_smoke_script()
  for value in ['chromiumSandbox:true','ignoreHTTPSErrors:false','ERR_CERT_COMMON_NAME_INVALID','ERR_CERT_AUTHORITY_INVALID','Seccomp_filters','NSpid','2147483648','pids.max','memory.swap.max','cpu.max','/proc/self/cgroup']:self.assertIn(value,js)
  self.assertNotIn('--no-sandbox',js);self.assertNotIn("['/home/pwuser','/home/ubuntu']",js)
 def test_native_javascript_is_valid_without_launch(self):
  import subprocess
  node=__import__('shutil').which('node') or '/home/hasitha-wijerathna/.local/toolchains/node-v24.22.0-linux-x64/bin/node'
  subprocess.run([node,'--input-type=module','--check'],input=m.native_smoke_script(),text=True,capture_output=True,check=True)
 def test_native_refuses_staff_or_unknown_execution_mode(self):
  with patch.object(m,'native_context'):
   for mode in ['--native-staff','--native-execute','--execute']:
    with self.assertRaises(RuntimeError):m.native_main(mode)
 def test_native_capacity_gates_before_browser(self):
  from types import SimpleNamespace
  mem='MemAvailable: 12582912 kB\nSwapTotal: 4194304 kB\nSwapFree: 4194304 kB\n'
  def read(p,*args,**kwargs):return mem if str(p)=='/proc/meminfo' else 'ID=ubuntu\nVERSION_ID="22.04"\n'
  with patch.object(m.Path,'read_text',read),patch.object(m.Path,'exists',return_value=True),patch.object(m.os,'getuid',return_value=1001),patch.object(m.os,'cpu_count',return_value=4),patch.object(m.shutil,'disk_usage',return_value=SimpleNamespace(free=8*1024**3)):
   self.assertEqual(m.native_resource_gate()['cgroupVersion'],2)
   with patch.object(m.shutil,'disk_usage',return_value=SimpleNamespace(free=4*1024**3)),self.assertRaises(RuntimeError):m.native_resource_gate()
   with patch.object(m.os,'getuid',return_value=0),self.assertRaises(RuntimeError):m.native_resource_gate()
   with patch.object(m.Path,'exists',return_value=False),self.assertRaises(RuntimeError):m.native_resource_gate()
 def test_native_reservation_cannot_repeat(self):
  with patch.object(m,'native_context'),patch.object(m.Path,'exists',return_value=True),self.assertRaises(RuntimeError):m.native_source()
 def test_native_archive_rejects_traversal_before_extracting(self):
  import io,zipfile,hashlib,time
  b=io.BytesIO()
  with zipfile.ZipFile(b,'w')as z:z.writestr('chrome-linux64/../escape','PRIVATE')
  value=b.getvalue();response=io.BytesIO(value);response.geturl=lambda:'https://storage.googleapis.com/owned.zip'
  with tempfile.TemporaryDirectory() as folder,patch('urllib.request.urlopen',return_value=response):
   with self.assertRaises(RuntimeError):m.native_archive(Path(folder),'https://cdn.playwright.dev/owned.zip',hashlib.sha256(value).hexdigest(),time.monotonic()+5)
   self.assertFalse((Path(folder)/'browsers/escape').exists())
 def test_native_cleanup_refuses_unowned_path(self):
  s={'path':'/tmp/unrelated','runId':'123'}
  with patch.dict(os.environ,{'RUNNER_TEMP':'/owned'}),self.assertRaises(RuntimeError):m.native_owned_path(s)
 def test_native_supervisor_limits_and_no_token_forwarding(self):
  from types import SimpleNamespace
  with patch.dict(os.environ,{'GITHUB_RUN_ID':'123','GH_TOKEN':'PRIVATE','CINENEST_NATIVE_SMOKE':'true'},clear=True),patch.object(m,'native_context'),patch.object(m,'native_state',return_value={'createdAtEpoch':__import__('time').time()}),patch.object(m.os,'getuid',return_value=1001),patch.object(m.os,'getgid',return_value=1001),patch.object(m.subprocess,'run',return_value=SimpleNamespace(returncode=0)) as call:
   m.native_supervise();args=call.call_args.args[0];self.assertIn('--property=CPUQuota=50%',args);self.assertIn('--property=MemoryMax=1G',args);self.assertIn('--property=TasksMax=128',args);self.assertNotIn('PRIVATE',' '.join(args));self.assertNotIn('GH_TOKEN',' '.join(args))
 def native_cleanup_fixture(self,active):
  import io,contextlib,time
  from types import SimpleNamespace
  with tempfile.TemporaryDirectory() as folder:
   base=Path(folder);path=base/'cinenest-native-123-owned';path.mkdir();(path/'ownership.json').write_text(json.dumps({'runId':'123','uid':os.getuid()}));(path/'private-key').write_text('PRIVATE_MATERIAL');unrelated=base/'unrelated';unrelated.write_text('KEEP')
   state=base/'state.json';s={'path':str(path),'runId':'123','sha':'a'*40,'consumed':True,'startedEpoch':time.time(),'result':{'status':'FAIL','stage':'sandbox-launch'}};state.write_text(json.dumps(s));state.chmod(0o600)
   def command(args,**kwargs):return SimpleNamespace(returncode=0,stdout=('LoadState=loaded\nActiveState=active\nSubState=running\n'if active else'LoadState=not-found\nActiveState=inactive\nSubState=dead\n')if'show'in args else'',stderr='')
   output=io.StringIO()
   with patch.dict(os.environ,{'RUNNER_TEMP':str(base)}),patch.object(m,'NATIVE_STATE',state),patch.object(m,'native_state',return_value=s),patch.object(m.subprocess,'run',side_effect=command)as calls,contextlib.redirect_stdout(output):
    if active:
     with self.assertRaises(RuntimeError):m.native_cleanup()
    else:m.native_cleanup()
   self.assertEqual(path.exists(),active);self.assertEqual(unrelated.read_text(),'KEEP');self.assertNotIn('PRIVATE_MATERIAL',output.getvalue());self.assertEqual(len(calls.call_args_list),4)
   for call in calls.call_args_list:self.assertTrue(any(x in call.args[0]for x in ['cinenest-native-123.service','cinenest-native-123-supervise.service']))
 def test_native_cleanup_proves_unit_absence_and_removes_only_owned_files(self):self.native_cleanup_fixture(False)
 def test_native_cleanup_fails_closed_for_active_unit(self):self.native_cleanup_fixture(True)
 def test_native_atomic_state_update_keeps_identity_and_private_mode(self):
  with tempfile.TemporaryDirectory() as folder:
   state=Path(folder)/'state.json';s={'runId':'123','sha':'a'*40,'path':'/owned','requestSha256':'b'*64,'consumed':False};state.write_text(json.dumps(s));state.chmod(0o600)
   with patch.object(m,'NATIVE_STATE',state):
    s['consumed']=True;m.native_save(s);self.assertTrue(json.loads(state.read_text())['consumed']);self.assertEqual(state.stat().st_mode&0o777,0o600)
    bad=dict(s);bad['runId']='456'
    with self.assertRaises(RuntimeError):m.native_save(bad)
   self.assertEqual(json.loads(state.read_text())['runId'],'123');self.assertEqual(len(list(Path(folder).iterdir())),1)
 def test_native_expired_preparation_cannot_start_supervisor(self):
  import time
  with patch.object(m,'native_context'),patch.object(m,'native_state',return_value={'createdAtEpoch':time.time()-181}),patch.object(m.subprocess,'run',side_effect=AssertionError('No process allowed')),self.assertRaises(RuntimeError):m.native_supervise()
 def test_native_smoke_deadline_does_not_reset_source_reservation_clock(self):
  import inspect
  s=inspect.getsource(m.native_smoke);self.assertIn("s.get('startedEpoch',s['createdAtEpoch'])",s);self.assertIn("480-(time.time()-s['createdAtEpoch'])",s);self.assertNotIn("s['startedEpoch']=time.time()",s)
 def test_native_fresh_checkout_creates_private_state_once(self):
  import io,contextlib
  from types import SimpleNamespace
  with tempfile.TemporaryDirectory() as folder:
   base=Path(folder);state=base/'new-cache/state.json';n={'requestSha256':'b'*64};responses=[io.BytesIO(b'{"private":false}'),io.BytesIO(b'{"workflow_runs":[]}')]
   with patch.dict(os.environ,{'GITHUB_RUN_ID':'123','GITHUB_SHA':'a'*40,'RUNNER_TEMP':str(base),'GH_TOKEN':'TEST_ONLY'},clear=True),patch.object(m,'native_context',return_value=n),patch.object(m,'NATIVE_STATE',state),patch('urllib.request.urlopen',side_effect=responses)as requests,patch.object(m.subprocess,'run',return_value=SimpleNamespace(returncode=0,stdout='LoadState=not-found\nActiveState=inactive\nSubState=dead\n',stderr='')),contextlib.redirect_stdout(io.StringIO()):
    m.native_source();saved=json.loads(state.read_text());self.assertFalse(saved['consumed']);self.assertEqual(state.stat().st_mode&0o777,0o600);self.assertEqual(len(saved['beforeUnits']),2);self.assertTrue(Path(saved['path']).is_dir())
    with self.assertRaises(RuntimeError):m.native_source()
    self.assertEqual(requests.call_count,2)
 def test_native_actual_supervisor_limits_must_match_before_preparation(self):
  values={'cpu.max':'50000 100000','memory.max':'1073741824','memory.swap.max':'0','pids.max':'128'}
  def read(p,*args,**kwargs):return '0::/system.slice/cinenest-native-123-supervise.service' if str(p)=='/proc/self/cgroup' else values[p.name]
  with patch.dict(os.environ,{'GITHUB_RUN_ID':'123'}),patch.object(m.Path,'read_text',read),patch.object(m.os,'getuid',return_value=1001):
   self.assertTrue(m.native_supervisor_admission()['membershipVerified']);values['pids.max']='512'
   with self.assertRaises(RuntimeError):m.native_supervisor_admission()
 def test_native_fast_preparation_clamps_child_budget_and_reaches_unit_guard(self):
  from types import SimpleNamespace
  with tempfile.TemporaryDirectory() as folder:
   path=Path(folder);tls=path/'tls';tls.mkdir();state={'createdAtEpoch':1000.,'startedEpoch':1000.,'consumed':False,'runId':'123'}
   def command(args,**kwargs):
    self.assertIn('--property=RuntimeMaxSec=450',args);(path/'browser-smoke.json').write_text(json.dumps({'status':'FAIL','stage':'sandbox-launch'}));return SimpleNamespace(returncode=1,stderr='',stdout='')
   with patch.dict(os.environ,{'GITHUB_RUN_ID':'123'}),patch.object(m,'native_state',return_value=state),patch.object(m,'native_context',return_value={'browserArchive':m.NATIVE_ARCHIVE}),patch.object(m,'native_supervisor_admission',return_value={}),patch.object(m,'native_owned_path',return_value=path),patch.object(m,'native_save'),patch.object(m,'native_resource_gate',return_value={}),patch.object(m.utility,'run',side_effect=lambda args,**kw:'v24.22.0'if args==['node','--version']else''),patch.object(m,'hosted_packages',return_value=path/'tools/node_modules/playwright'),patch.object(m,'native_archive',return_value=path/'browsers/chromium-1234/chrome-linux64/chrome'),patch.object(m,'certificates',return_value=tls),patch.object(m,'hosted_nss',return_value=path/'browser-home'),patch.object(m.shutil,'which',return_value='/pinned/node'),patch.object(m.time,'time',return_value=1000.),patch.object(m.time,'monotonic',return_value=100.),patch.object(m.subprocess,'run',side_effect=command)as call:
    with self.assertRaisesRegex(RuntimeError,'Native sandbox/CA smoke failed'):m.native_smoke()
    self.assertEqual(call.call_count,1);self.assertTrue(state['consumed']);self.assertEqual(state['startedEpoch'],1000.)
 def test_nss_resolution_supports_trusted_ubuntu22_subdir_without_weakening_absence(self):
  import subprocess
  fn=m.HOSTED_SMOKE_JS[m.HOSTED_SMOKE_JS.index('function nssModulePath('):m.HOSTED_SMOKE_JS.index('async function libraryDiagnostics')]
  js="import assert from 'node:assert/strict';"+fn+"\nconst root='/usr/lib/x86_64-linux-gnu/',nss=root+'nss/';assert.deepEqual(nssModulePath('libsoftokn3.so',p=>p===nss+'libsoftokn3.so'),{file:nss+'libsoftokn3.so',location:'MULTIARCH_NSS'});assert.deepEqual(nssModulePath('libnssckbi.so',p=>p===root+'libnssckbi.so'),{file:root+'libnssckbi.so',location:'MULTIARCH_ROOT'});assert.deepEqual(nssModulePath('libsoftokn3.so',()=>false),{file:null,location:'UNKNOWN'});assert.throws(()=>nssModulePath('../PRIVATE',()=>true));assert.throws(()=>nssModulePath('/tmp/libsoftokn3.so',()=>true));"
  node=__import__('shutil').which('node') or '/home/hasitha-wijerathna/.local/toolchains/node-v24.22.0-linux-x64/bin/node'
  subprocess.run([node,'--input-type=module'],input=js,text=True,capture_output=True,check=True)
  self.assertIn("assert.equal(item.availability,'PRESENT');assert.equal(item.resolution.status,'PASS');",m.HOSTED_SMOKE_JS)
 def native_staff_good(self):
  import copy
  u=copy.deepcopy(json.loads((R/'knowledge/execution/status.json').read_text())['staffOidcVertical']);u['hostedQualification']['conditionalStaffSessionsConsumed']=0;u['hostedQualification'].pop('nativeStaffCompletion',None);u['hostedQualification'].pop('nativeStaffCompletionHistory',None)
  return u
 def test_native_staff_approved_placement_preserves_original_reservation(self):
  u=self.native_staff_good();a=m.native_staff_admission(u);self.assertEqual(a['sessionRequestSha256'],m.HOSTED_REQUEST);self.assertEqual(a['additionalStaffSessions'],0)
 def test_native_staff_rejects_authority_limits_and_placement_drift(self):
  import copy
  u=self.native_staff_good()
  for key,value in [('status','REQUESTED_NOT_APPROVED'),('requestSha256','0'*64),('source',''),('runner','ubuntu-24.04'),('placement','SANDBOXED_CONTAINER'),('sessionRequestSha256',m.NATIVE_STAFF_REQUEST),('maximumSecondsIncludingCleanup',901),('activeSeconds',661),('cleanupReserveSeconds',239),('preparationMaximumSeconds',1801),('additionalStaffSessions',1),('additionalSpending',1),('cloudSessions',1),('productionAuthorization','GO'),('qualifiedBrowserRunId',0)]:
   bad=copy.deepcopy(u);bad['hostedQualification']['nativeStaffPlacement'][key]=value
   with self.subTest(key=key),self.assertRaises(RuntimeError):m.native_staff_admission(bad)
 def test_native_staff_rejects_consumed_missing_or_unqualified_browser(self):
  import copy
  u=self.native_staff_good()
  for key,value in [('conditionalStaffSessionsConsumed',1),('nativeStaffPlacement',{}),('nativeBrowserQualification',{})]:
   bad=copy.deepcopy(u);bad['hostedQualification'][key]=value
   with self.subTest(key=key),self.assertRaises(RuntimeError):m.native_staff_admission(bad)
 def test_native_staff_fingerprint_enforcement(self):
  u=self.native_staff_good()
  with patch.object(m,'digest',return_value='0'*64),self.assertRaises(RuntimeError):m.native_staff_admission(u)
 def test_native_staff_cannot_rearm_browser_smoke(self):
  e,u=self.hosted_good();e['CINENEST_STAFF_NATIVE']='true';u=self.native_staff_good()
  self.assertEqual(m.hosted_context(e,'a'*40,u)['smokeSessionsConsumed'],1)
  e['CINENEST_STAFF_NATIVE']='false'
  with self.assertRaises(RuntimeError):m.hosted_context(e,'a'*40,u)
 def test_native_staff_cleanup_rejects_foreign_unit_before_systemctl(self):
  with tempfile.TemporaryDirectory() as tmp:
   path=Path(tmp);(path/'native-browser-unit.json').write_text(json.dumps({'unit':'unrelated','runId':'123','sha':'a'*40}))
   with patch.object(m,'hosted_state',return_value={'runId':'123','sha':'a'*40}),patch.object(m.subprocess,'run') as command,self.assertRaises(RuntimeError):m.native_staff_browser_cleanup(path)
   command.assert_not_called()
 def test_native_staff_cleanup_unknown_error_fails_closed(self):
  from types import SimpleNamespace
  with tempfile.TemporaryDirectory() as tmp:
   path=Path(tmp);(path/'native-browser-unit.json').write_text(json.dumps({'unit':'cinenest-native-123','runId':'123','sha':'a'*40}))
   with patch.object(m,'hosted_state',return_value={'runId':'123','sha':'a'*40}),patch.object(m.subprocess,'run',return_value=SimpleNamespace(returncode=1,stdout='',stderr='permission denied')),self.assertRaises(RuntimeError):m.native_staff_browser_cleanup(path)
   self.assertTrue((path/'native-browser-unit.json').exists())
 def test_native_staff_exact_absence_cleanup(self):
  from types import SimpleNamespace
  with tempfile.TemporaryDirectory() as tmp:
   path=Path(tmp);ref=path/'native-browser-unit.json';ref.write_text(json.dumps({'unit':'cinenest-native-123','runId':'123','sha':'a'*40}))
   with patch.object(m,'hosted_state',return_value={'runId':'123','sha':'a'*40}),patch.object(m.subprocess,'run',return_value=SimpleNamespace(returncode=1,stdout='',stderr='Unit cinenest-native-123 could not be found.')):m.native_staff_browser_cleanup(path)
   self.assertFalse(ref.exists())
 def test_native_staff_command_security_env_and_clamp(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp);(p/'session-started.json').write_text(json.dumps({'epoch':1000}))
   env={'CINENEST_CUSTOMER_CONTROL_KEY':'PRIVATE_SYNTHETIC_SECRET','CINENEST_STAFF_BROWSER_PLACEMENT':'NATIVE_NONROOT'}
   with patch.dict(os.environ,{'GITHUB_RUN_ID':'123'}),patch.object(m,'native_staff_artifacts',return_value=(p,p/'chrome')),patch.object(m.shutil,'which',return_value='/pinned/node'),patch.object(m.time,'time',return_value=1000):args,active=m.native_staff_browser_args(p,{'runId':'123'},env,p/'browser-home')
   self.assertEqual(active,450);text=' '.join(args);self.assertNotIn('PRIVATE_SYNTHETIC_SECRET',text);self.assertNotIn('--setenv=CINENEST_CUSTOMER_CONTROL_KEY',args);self.assertIn('--unit-env-exec',args)
   for x in ['NoNewPrivileges=yes','CapabilityBoundingSet=','MemoryMax=2G','MemorySwapMax=0','TasksMax=256','IPAddressDeny=any','IPAddressAllow=localhost','ProtectSystem=strict']:self.assertIn('--property='+x,args)
   self.assertEqual(args[-2:],['/pinned/node',str(R/'frontend/tests/staff-oidc-e2e.mjs')]);self.assertNotIn('--no-sandbox',text)
 def test_native_staff_expired_active_time_rejects_before_browser(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp);(p/'session-started.json').write_text(json.dumps({'epoch':1000}))
   with patch.object(m,'native_staff_artifacts',return_value=(p,p/'chrome')),patch.object(m.time,'time',return_value=1640),self.assertRaises(RuntimeError):m.native_staff_browser_args(p,{'runId':'123'},{},p/'browser-home')
 def test_native_staff_scope_keeps_smoke_job_and_default_ci_unchanged(self):
  import subprocess
  current=(R/'.github/workflows/foundation.yml').read_text();old=subprocess.check_output(['git','show','88f397935a35e7c9ca017a02cfe0eea3d044fa21:.github/workflows/foundation.yml'],cwd=R,text=True)
  self.assertEqual(current.split('\n  staff-oidc:\n')[0],old.split('\n  staff-oidc:\n')[0]);self.assertEqual(current.split('\n  staff-native-smoke:\n')[1],old.split('\n  staff-native-smoke:\n')[1]);self.assertIn('CINENEST_STAFF_NATIVE:',current)
 def test_stage_failure_diagnostics_excludes_raw_secrets_and_preserves_codes(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/'log';p.write_text('PRIVATE token=hidden https://user:secret@private.invalid/\n[ERROR] Could not transfer artifact PRIVATE\n[ERROR] DependencyResolutionException\n')
   result=m.stage_failure_diagnostics(p,1);self.assertEqual(result['exitCode'],1);self.assertIn('ARTIFACT_TRANSFER',result['events'][0]['codes']);self.assertNotIn('PRIVATE',json.dumps(result));self.assertNotIn('secret',json.dumps(result));self.assertFalse(result['rawTextIncluded'])
   p.write_text('UNRECOGNIZED PRIVATE');result=m.stage_failure_diagnostics(p,-9);self.assertEqual(result['classification'],'UNKNOWN');self.assertEqual(result['signal'],9)
 def test_ubuntu249_environment_assignments_never_include_bare_names_or_secrets(self):
  args=m.unit_environment({'PATH':'/pinned/bin','MAVEN_OPTS':'PRIVATE_VALUE','CINENEST_CUSTOMER_CONTROL_KEY':'PRIVATE_SECRET'})
  self.assertEqual(args,['--setenv=PATH=/pinned/bin']);self.assertNotIn('PRIVATE',' '.join(args))
 def test_unit_environment_receiver_denies_outside_owned_cgroup(self):
  with self.assertRaises(RuntimeError):m.unit_env_exec(['/pinned/node'])
 def test_unit_receiver_loads_private_stdin_without_argv_values(self):
  import io
  from types import SimpleNamespace
  values={'CINENEST_CUSTOMER_CONTROL_KEY':'PRIVATE_VALUE'}
  with patch.object(m.Path,'read_text',return_value='0::/system.slice/cinenest-native-123.service'),patch.object(m.os,'getuid',return_value=1001),patch.object(m.sys,'stdin',SimpleNamespace(buffer=io.BytesIO(json.dumps(values).encode()))),patch.object(m.shutil,'which',side_effect=lambda n:'/pinned/'+n),patch.dict(m.os.environ,{},clear=True),patch.object(m.os,'execvpe')as execute:
   m.unit_env_exec(['/pinned/node','owned.mjs']);self.assertEqual(execute.call_args.args[2]['CINENEST_CUSTOMER_CONTROL_KEY'],'PRIVATE_VALUE');self.assertNotIn('PRIVATE_VALUE',execute.call_args.args[1])
 def test_unit_receiver_refuses_tokens_injection_and_unknown_executable(self):
  import io
  from types import SimpleNamespace
  for values,target in [({'GH_TOKEN':'PRIVATE'},'/pinned/node'),({'LD_PRELOAD':'PRIVATE'},'/pinned/node'),({'SAFE':'yes'},'/bin/sh')]:
   with patch.object(m.Path,'read_text',return_value='0::/system.slice/cinenest-native-123.service'),patch.object(m.os,'getuid',return_value=1001),patch.object(m.sys,'stdin',SimpleNamespace(buffer=io.BytesIO(json.dumps(values).encode()))),patch.object(m.shutil,'which',side_effect=lambda n:'/pinned/'+n),self.assertRaises(RuntimeError):m.unit_env_exec([target])
 def test_staff_result_attribution_is_bounded_allowlisted_and_preserves_completed_groups(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp);(p/'browser-results.json').write_text(json.dumps({'status':'FAIL','groups':[{'id':m.GROUPS[0],'status':'PASS'}],'failedGroup':m.GROUPS[1],'operation':'FIRST_HTTPS_NAVIGATION','failureCode':'ERR_CERT_AUTHORITY_INVALID','actualStatus':401,'expectedStatus':200,'protocolStatuses':{'session:401':2,'PRIVATE_TOKEN':7},'secret':'PRIVATE_TOKEN','error':'RAW_PRIVATE'}))
   with patch.object(m,'ROOT',p):result=m.staff_result_diagnostics(p)
   self.assertEqual(result['groups'],[{'id':m.GROUPS[0],'status':'PASS'}]);self.assertEqual(result['actualStatus'],401);self.assertEqual(result['protocolStatuses'],{'session:401':2});self.assertNotIn('PRIVATE',json.dumps(result));self.assertNotIn('RAW',json.dumps(result))
 def test_staff_result_missing_or_malformed_diagnostics_are_unknown_not_pass(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)
   with patch.object(m,'ROOT',p):self.assertEqual(m.staff_result_diagnostics(p)['browser'],'UNKNOWN')
   (p/'browser-results.json').write_text('INVALID PRIVATE')
   with patch.object(m,'ROOT',p):self.assertEqual(m.staff_result_diagnostics(p)['browser'],'UNKNOWN')
 def test_failed_worker_publishes_sanitized_browser_result_before_raising_and_stops_unit(self):
  import io,contextlib
  from types import SimpleNamespace
  with tempfile.TemporaryDirectory(prefix='cinenest-customer-credential-') as tmp:
   path=Path(tmp);(path/'browser-results.json').write_text(json.dumps({'status':'FAIL','groups':[],'failedGroup':m.GROUPS[0],'operation':'FIRST_HTTPS_NAVIGATION','failureCode':'ERR_CERT_AUTHORITY_INVALID','actualStatus':401,'expectedStatus':200,'secret':'PRIVATE_SECRET'}))
   calls=[]
   def command(args,**kw):
    calls.append(args)
    if 'stdout' in kw and hasattr(kw['stdout'],'write'):kw['stdout'].write('[ERROR] MojoFailureException PRIVATE_SECRET\n');return SimpleNamespace(returncode=1)
    return SimpleNamespace(returncode=0,stdout='inactive\n',stderr='')
   output=io.StringIO()
   with patch.object(m,'ROOT',path),patch.object(m,'hosted_mode',return_value=True),patch.object(m,'tls_readiness'),patch.object(m,'hosted_runtime_browser'),patch.object(m.subprocess,'run',side_effect=command),contextlib.redirect_stdout(output),self.assertRaisesRegex(RuntimeError,'postgres-http-chromium failed'):
    m.stage('postgres-http-chromium',['./mvnw','test'],path,dict(os.environ),path,m.time.monotonic()+60)
   summary=json.loads(output.getvalue());self.assertEqual(summary['diagnostics']['staffResult']['actualStatus'],401);self.assertEqual(summary['diagnostics']['staffResult']['expectedStatus'],200);self.assertNotIn('PRIVATE_SECRET',output.getvalue());self.assertTrue((path/'postgres-http-chromium-failure.json').exists());self.assertFalse((path/'active-worker.json').exists());self.assertTrue(any('stop'in call for call in calls))
 def hosted_failure_report_fixture(self,cleanup_failure):
  import io,contextlib
  with tempfile.TemporaryDirectory(prefix='cinenest-customer-credential-') as tmp:
   path=Path(tmp);(path/'tls').mkdir();(path/'browser-results.json').write_text(json.dumps({'status':'FAIL','groups':[],'failedGroup':m.GROUPS[0],'operation':'FIRST_HTTPS_NAVIGATION','failureCode':'ERR_CERT_AUTHORITY_INVALID','actualStatus':401,'expectedStatus':200,'secret':'PRIVATE_SECRET'}));report=path/'summary.md';state={'runId':'12345','sha':'a'*40,'evidence':str(path),'staffConsumed':True,'initialImages':{}}
   output=io.StringIO()
   with patch.object(m,'ROOT',path),patch.object(m,'HOSTED_STATE',path/'browser-results.json'),patch.object(m,'hosted_state',return_value=state),patch.object(m,'native_staff_mode',return_value=False),patch.object(m,'hosted_save'),patch.object(m.subprocess,'run'),patch.object(m,'cleanup',side_effect=RuntimeError('PRIVATE_SECRET')if cleanup_failure else None),patch.dict(os.environ,{'GITHUB_STEP_SUMMARY':str(report)}),contextlib.redirect_stdout(output):
    if cleanup_failure:
     with self.assertRaisesRegex(RuntimeError,'Hosted cleanup incomplete'):m.hosted_cleanup()
    else:m.hosted_cleanup()
   value=json.loads(output.getvalue());self.assertEqual(value['staff'],'FAIL');self.assertEqual(value['runId'],'12345');self.assertEqual(value['sourceSha'],'a'*40);self.assertEqual(value['staffDiagnostics']['failureCode'],'ERR_CERT_AUTHORITY_INVALID');self.assertEqual(value['staffDiagnostics']['actualStatus'],401);self.assertEqual(value['staffDiagnostics']['expectedStatus'],200);self.assertEqual(value['cleanup'],'FAIL'if cleanup_failure else'PASS');self.assertIn('ERR_CERT_AUTHORITY_INVALID',report.read_text());self.assertNotIn('PRIVATE_SECRET',output.getvalue()+report.read_text());return value
 def test_unsuccessful_staff_result_is_published_to_stdout_and_step_summary(self):self.hosted_failure_report_fixture(False)
 def test_result_is_published_even_if_cleanup_raises_without_hiding_cleanup_failure(self):self.hosted_failure_report_fixture(True)
 def fresh_staff_good(self):
  import copy
  u=copy.deepcopy(json.loads((R/'knowledge/execution/status.json').read_text())['staffOidcVertical']);u['hostedQualification']['nativeStaffCompletion']['sessionsConsumed']=0;return u
 def test_fresh_authority_is_distinct_and_preserves_consumed_parent(self):
  u=self.fresh_staff_good();f=m.native_staff_completion(u);self.assertEqual(f['requestSha256'],m.FRESH_STAFF_REQUEST);self.assertNotEqual(m.consumption_path(f['requestSha256']),m.consumption_path(m.HOSTED_REQUEST));self.assertEqual(u['hostedQualification']['conditionalStaffSessionsConsumed'],1)
 def test_fresh_authority_rejects_missing_consumed_changed_parent_and_limits(self):
  import copy
  u=self.fresh_staff_good()
  for key,value in [('status','REQUESTED_NOT_APPROVED'),('source',''),('requestSha256','0'*64),('parentRequestSha256','0'*64),('sessionsAuthorized',2),('sessionsConsumed',1),('maximumSecondsIncludingCleanup',901),('activeSeconds',661),('cleanupReserveSeconds',239),('preparationMaximumSeconds',1801),('firstLaunchWithinSeconds',86401),('acceptedAtEpoch',0),('previousRunId',0),('previousReceiptSha256','0'*64),('cloudSessions',1),('additionalSpending',1),('productionAuthorization','GO')]:
   bad=copy.deepcopy(u);bad['hostedQualification']['nativeStaffCompletion'][key]=value
   with self.subTest(key=key),self.assertRaises(RuntimeError):m.native_staff_completion(bad)
  for path in ['counter','cleanup','receipt']:
   bad=copy.deepcopy(u)
   if path=='counter':bad['hostedQualification']['conditionalStaffSessionsConsumed']=0
   else:bad['hostedQualification']['nativeStaffCompletionHistory'][-1]['runtimeResult']['cleanup'if path=='cleanup'else'receiptSha256']='WRONG'
   with self.subTest(path=path),self.assertRaises(RuntimeError):m.native_staff_completion(bad)
 def test_fresh_session_authority_returns_new_marker_never_old_one(self):
  u=self.fresh_staff_good()
  with patch.object(m,'native_staff_mode',return_value=True),patch.object(m,'hosted_context'),patch.object(m,'hosted_state',return_value={'smoke':'PASS','staffConsumed':False}):self.assertEqual(m.hosted_session_authority(u),{'requestSha256':m.FRESH_STAFF_REQUEST,'maximumSeconds':900})
  with patch.object(m,'native_staff_mode',return_value=True),patch.object(m,'hosted_context'),patch.object(m,'hosted_state',return_value={'smoke':'PASS','staffConsumed':True}),self.assertRaises(RuntimeError):m.hosted_session_authority(u)
 def test_browser_startup_failure_codes_and_source_frames_publish_without_raw_text(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp);(p/'staff-browser.log').write_text('Error [ERR_MODULE_NOT_FOUND] PRIVATE_SECRET /private/path\n at file:///private/repo/frontend/tests/staff-oidc-e2e.mjs:24:16\n')
   with patch.object(m,'ROOT',p):value=m.staff_result_diagnostics(p)
   self.assertEqual(value['browser'],'UNKNOWN');self.assertEqual(value['browserProcessCodes'],['ERR_MODULE_NOT_FOUND']);self.assertEqual(value['browserFrames'],[{'line':24,'column':16}]);self.assertNotIn('PRIVATE',json.dumps(value));self.assertNotIn('/private',json.dumps(value))
 def test_private_tmp_retained_with_only_owned_evidence_and_readonly_tools_bound(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp);tools=p/'tools';(p/'session-started.json').write_text(json.dumps({'epoch':1000}))
   with patch.dict(os.environ,{'GITHUB_RUN_ID':'123'}),patch.object(m,'native_staff_artifacts',return_value=(tools,tools/'chrome')),patch.object(m.shutil,'which',return_value='/pinned/node'),patch.object(m.time,'time',return_value=1000):args,_=m.native_staff_browser_args(p,{'runId':'123'},{},p/'browser-home')
   self.assertIn('--property=PrivateTmp=yes',args);self.assertIn('--property=BindPaths='+str(p),args);self.assertIn('--property=BindReadOnlyPaths='+str(tools),args);self.assertNotIn('--property=BindPaths=/tmp',args);self.assertNotIn('--property=PrivateTmp=no',args);self.assertIn('--property=ProtectSystem=strict',args)
 def test_numeric_junit_assertion_is_retained_without_private_message(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp);report=p/'backend/target/surefire-reports/TEST-com.cinenest.StaffOidcJourneyIT.xml';report.parent.mkdir(parents=True);report.write_text('<testsuite tests="1" failures="1" errors="0" skipped="0"><testcase><failure message="PRIVATE_SECRET expected: 0 but was: 226">com.cinenest.StaffOidcJourneyIT.staffBrowserUsesNativeProtocolAndRestrictedDatabase(StaffOidcJourneyIT.java:113)</failure></testcase></testsuite>')
   with patch.object(m,'ROOT',p):result=m.staff_result_diagnostics(p)
   self.assertEqual(result['junitAssertions'],[{'expected':0,'actual':226}]);self.assertNotIn('PRIVATE',json.dumps(result));self.assertEqual(result['fixtureFrames'][0]['line'],113)
 def test_browser_unit_nonzero_status_is_retained_before_cleanup(self):
  from types import SimpleNamespace
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)
   with patch.object(m,'hosted_state',return_value={'runId':'123','sha':'a'*40}),patch.object(m,'native_staff_browser_args',return_value=(['owned-command'],30)),patch.object(m.subprocess,'run',return_value=SimpleNamespace(returncode=226)),patch.object(m,'native_staff_browser_cleanup')as cleanup:
    self.assertEqual(m.native_staff_browser_child(p,{},p/'browser-home'),226);cleanup.assert_called_once_with(p)
   with patch.object(m,'ROOT',p):self.assertEqual(m.staff_result_diagnostics(p)['browserUnit'],{'status':'EXITED','exitCode':226})
 def test_current_completion_requires_complete_immutable_consumed_history(self):
  import copy
  u=self.fresh_staff_good()
  for kind in ['missing','counter','receipt','request']:
   bad=copy.deepcopy(u)
   if kind=='missing':bad['hostedQualification'].pop('nativeStaffCompletionHistory')
   elif kind=='counter':bad['hostedQualification']['nativeStaffCompletionHistory'][0]['sessionsConsumed']=0
   elif kind=='receipt':bad['hostedQualification']['nativeStaffCompletionHistory'][0]['runtimeResult']['cleanup']='FAIL'
   else:bad['hostedQualification']['nativeStaffCompletionHistory'][0]['requestSha256']='0'*64
   with self.subTest(kind=kind),self.assertRaises(RuntimeError):m.native_staff_completion(bad)
 def test_current_completion_parent_pointer_cannot_substitute_old_receipt(self):
  import copy
  u=self.fresh_staff_good()
  for key,value in [('previousCompletionRequestSha256','0'*64),('previousCompletionRecordSha256','0'*64),('previousRunId',46601162525)]:
   bad=copy.deepcopy(u);bad['hostedQualification']['nativeStaffCompletion'][key]=value
   with self.subTest(key=key),self.assertRaises(RuntimeError):m.native_staff_completion(bad)
if __name__=='__main__':unittest.main()
