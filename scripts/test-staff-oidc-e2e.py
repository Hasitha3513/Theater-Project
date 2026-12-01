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
  node='/home/hasitha-wijerathna/.local/toolchains/node-v24.22.0-linux-x64/bin/node'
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
  normal=normal.replace(block,'').replace("    if: ${{ !(github.event_name == 'workflow_dispatch' && inputs.staff_oidc) }}\n",'',1);old=subprocess.check_output(['git','show',m.source_admission()['baseline']+':.github/workflows/foundation.yml'],cwd=R,text=True);self.assertEqual(normal.rstrip(),old.rstrip())
  job=s.split('\n  staff-oidc:\n')[1];self.assertLess(job.index('--hosted-smoke'),job.index('--hosted-execute'));self.assertIn('if: always()',job);self.assertNotIn('continue-on-error:',job);self.assertNotIn(': write',job);self.assertIn('timeout-minutes: 55',job)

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
  self.assertIn('--setenv=PATH=/pinned/node:/usr/bin',args);self.assertIn('--setenv=HOME=/home/runner',args);self.assertIn('--setenv=CINENEST_CUSTOMER_CONTROL_KEY',args);self.assertNotIn('PRIVATE_DO_NOT_LOG',' '.join(args));self.assertNotIn('PRIVATE_DATABASE_VALUE',' '.join(args))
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
  js=fn+"\nimport assert from 'node:assert/strict';const d=safeDiagnostic({message:'PRIVATE token=SECRET https://evil.invalid/cb?code=PRIVATE zygote_host_impl_linux.cc:221 No such file or directory signal=SIGTRAP'});assert.deepEqual(d,{file:'zygote_host_impl_linux.cc',line:221,errno:'ENOENT',signal:'SIGTRAP'});assert.equal(JSON.stringify(d).includes('PRIVATE'),false);"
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
if __name__=='__main__':unittest.main()
