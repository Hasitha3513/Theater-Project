"""Offline authority/resource/SQL guards; never launches PostgreSQL or Chromium."""
import importlib.util,json,os,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('staff_runner',R/'scripts/verify-staff-oidc-e2e.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def venue_workflow_predecessor(value):
 # The current reviewed baseline includes all13 consumed hosted slots. Remove
 # ONLY the new exact venue regression step, then compare every remaining byte.
 step="      - name: Venue-code fixture regression\n        if: env.V42_FOCUSED != 'true' && steps.classify.outputs.category != 'INERT_ONLY'\n        run: python3 -B scripts/test-staff-oidc-e2e.py VenueCodeFixtureControls\n"
 if value.count(step)!=1:raise AssertionError('Exact admitted venue regression step missing or duplicated')
 return value.replace('af8993f35c5b0fa4c34c043fa67a454be2c95f6e8db3b94d988d7e35e9713c18','da4cdce8e4f64631e3c3ca7237c50eee8f4106e28dfd90086b2eb3afd3518cce').replace('part1-staff-hosted-af8993f3','part1-staff-hosted-da4cdce8').replace('da4cdce8e4f64631e3c3ca7237c50eee8f4106e28dfd90086b2eb3afd3518cce','82f5a283ac5477b9cda45d56d226b47d26d9c551e534c03198a7478926e5e605').replace('part1-staff-hosted-da4cdce8','part1-staff-hosted-82f5a283').replace('82f5a283ac5477b9cda45d56d226b47d26d9c551e534c03198a7478926e5e605','a4c12a1b9d1e24ad924e886b13da3d0cc3b77bf4fbce6c5b0a252bc459d04b75').replace('part1-staff-hosted-82f5a283','part1-staff-hosted-a4c12a1b').replace('a4c12a1b9d1e24ad924e886b13da3d0cc3b77bf4fbce6c5b0a252bc459d04b75','b801fad34ce957da11fb6414908d5063f3f93a277797cd900a9023d6c7dd66e9').replace('part1-staff-hosted-a4c12a1b','part1-staff-hosted-b801fad3').replace('b801fad34ce957da11fb6414908d5063f3f93a277797cd900a9023d6c7dd66e9','eed25889193bf7cc203ff5ce63a55b7c00c788954e014b7e0a74b0d91ad5f498').replace('part1-staff-hosted-b801fad3','part1-staff-hosted-eed25889').replace(step,'',1).replace('eed25889193bf7cc203ff5ce63a55b7c00c788954e014b7e0a74b0d91ad5f498','978fef49e5d2393ae369627feb35852ba2cff9d92eb79df612f614a5c7fd9cfa').replace('part1-staff-hosted-eed25889','part1-staff-hosted-978fef49').replace('978fef49e5d2393ae369627feb35852ba2cff9d92eb79df612f614a5c7fd9cfa','9e0966f080e96b16ae17a8d8c3c0f96a1f909549c52885db8f12863fec27f630').replace('part1-staff-hosted-978fef49','part1-staff-hosted-9e0966f0')
def reviewed_combined_binding_delta(functions):
    result=dict(functions)
    if 'staff_result_diagnostics' in result:result['staff_result_diagnostics']=result['staff_result_diagnostics'].replace("    broker=path/'broker-private.log'\n    if broker.is_file() and not broker.is_symlink() and broker.stat().st_size<=2*1024**2:\n        text=broker.read_text(errors='replace')[-65536:]\n        fixed={'HOSTED_RECEIVER_DISPATCH_CONTEXT_REJECTED':'Exact hosted identity/ref/first-attempt context required','HOSTED_RECEIVER_MODE_REJECTED':'Unknown hosted successor mode refused','LEGACY_RECEIVER_CGROUP_REJECTED':'Owned nonroot unit environment receiver required','HOSTED_RECEIVER_CGROUP_REJECTED':'Hosted browser exact cgroup rejected','HOSTED_RECEIVER_LIMITS_REJECTED':'Hosted browser identity or limits rejected','HOSTED_RECEIVER_ENV_REJECTED':'Hosted browser environment rejected'}\n        summary['browserReceiverCodes']=[k for k,v in fixed.items() if v in text]\n        codes=['ERR_MODULE_NOT_FOUND','MODULE_NOT_FOUND','ENOENT','EACCES','ENOEXEC','EPERM','ECONNREFUSED','ERR_CERT_AUTHORITY_INVALID','ERR_CERT_COMMON_NAME_INVALID','AssertionError','TypeError','SyntaxError']\n        summary['browserProcessCodes']=sorted(set(summary.get('browserProcessCodes',[])+[code for code in codes if re.search(r'\\b'+code+r'\\b',text)]))\n        summary['browserFrames']=(summary.get('browserFrames',[])+[{'line':int(line),'column':int(col)} for line,col in re.findall(r'/tests/staff-oidc-e2e\\.mjs:([0-9]{1,5}):([0-9]{1,5})',text)])[:4]\n",'')
    if 'main' in result:result['main']=result['main'].replace("    if arguments and arguments[0]=='--part1-hosted-browser-env':return ph_browser_env(arguments[1:])\n",'')
    if 'native_staff_browser_args' in result:result['native_staff_browser_args']=result['native_staff_browser_args'].replace("    receiver='--part1-hosted-browser-env' if env.get('CINENEST_STAFF_BROWSER_PLACEMENT')=='HOSTED_PART1' else '--unit-env-exec'\n",'').replace("args[at:at]=[sys.executable,str(Path(__file__).resolve()),receiver]","args[at:at]=[sys.executable,str(Path(__file__).resolve()),'--unit-env-exec']")
    if 'native_staff_browser_child' in result:result['native_staff_browser_child']=result['native_staff_browser_child'].replace("    if env.get('CINENEST_STAFF_BROWSER_PLACEMENT')=='HOSTED_PART1':payload.update({k:env[k] for k in PH_PUBLIC if k in env})\n",'')
    if 'ph_runtime_browser' in result:result['ph_runtime_browser']=result['ph_runtime_browser'].replace("    ca=path/'tls/ca.crt'\n    if path.is_symlink() or (path/'tls').is_symlink() or ca.is_symlink() or not ca.is_file() or ca.stat().st_uid!=os.getuid() or ca.stat().st_mode&0o077 or env.get('CINENEST_CUSTOMER_CA')!=str(ca) or env.get('NODE_EXTRA_CA_CERTS') not in (None,str(ca)) or 'NODE_TLS_REJECT_UNAUTHORIZED' in env:raise RuntimeError('Hosted browser exact private CA required')\n",'').replace("NODE_EXTRA_CA_CERTS=str(ca),",'').replace("CINENEST_NODE=str(wrapper),CINENEST_STAFF_OIDC_RUN=str(path),","CINENEST_NODE=str(wrapper),")
    if 'staff_result_diagnostics' in result:result['staff_result_diagnostics']=result['staff_result_diagnostics'].replace("    summary.update(fixture_database_diagnostics(path))\n",'')
    if 'staff_result_diagnostics' in result:result['staff_result_diagnostics']=result['staff_result_diagnostics'].replace("            summary['failureKind']=a.get('failureKind') if a.get('failureKind') in ['AssertionError','TimeoutError','UNAVAILABLE'] else'UNKNOWN'\n",'')
    if 'ph_admission' in result:result['ph_admission']=result['ph_admission'].replace("return dict(state,fixtureSqlAdmission=state.get('effectiveFixtureSqlAdmission',state['fixtureSqlAdmission']))",'return state')
    if 'staff_result_diagnostics' in result:result['staff_result_diagnostics']=result['staff_result_diagnostics'].replace("    expected_groups=PART1_GROUPS if ph_combined_mode() else GROUPS\n",'').replace('expected_groups','GROUPS')
    if 'tls_readiness' in result:result['tls_readiness']=result['tls_readiness'].replace("pdb_count('tlsConnections',2);",'')
    if 'ph_cleanup' in result:result['ph_cleanup']=result['ph_cleanup'].replace("'database':relay_database_diagnostics(path,s),",'')
    deltas={
      'ph_request':[("RELAY_RUNTIME_REQUEST if ph_combined_mode() else ","")],
      'ph_admission':[("    if ph_combined_mode():\n        if v['TRANSPORT_runtime_errors']():raise RuntimeError('Combined hosted authority missing, expired or consumed')\n        return state\n","")],
      'ph_history':[("    if ph_combined_mode():return ph_combined_history(history,run_id,sha)\n","")],
      'ph_source':[("    if ph_combined_mode():ph_combined_ci(opener,headers)\n","")],
      'ph_runtime_env':[("CINENEST_PART1_HOSTED_REQUEST=ph_request())","CINENEST_PART1_HOSTED_REQUEST=PH_REQUEST)")],
      'ph_stage':[("    runtime=name=='postgres-http-chromium'\n    if runtime and ph_combined_mode():remaining=min(remaining,900)\n    unit=","    runtime=name=='postgres-http-chromium';unit=")]
    }
    for name,pairs in deltas.items():
        if name in result:
            for current,previous in pairs:result[name]=result[name].replace(current,previous)
    return result

def reviewed_legacy_relay_delta(functions):
    # Remove ONLY separately Owner-admitted additions, then retain exact old-code assertions.
    result=reviewed_combined_binding_delta(functions)
    if 'ph_container_limits' in result:result['ph_container_limits']=result['ph_container_limits'].replace("    if PH_ACTIVE_RELAY is not None:\n        PH_ACTIVE_RELAY.authorize(path);PH_ACTIVE_RELAY.network=info\n        relay_validate_target(container,info,json.loads((path/'ownership.json').read_text()),ref)\n        return\n",'')
    if 'tls_readiness' in result:result['tls_readiness']=result['tls_readiness'].replace("    if PH_ACTIVE_RELAY is not None:\n        PH_ACTIVE_RELAY.authorize(evidence)\n        config=json.loads((evidence/'database-ownership.json').read_text());port=int(config['port'])\n        if config.get('transport')!='EXPLICIT_TEST_ADAPTER' or not 1<=port<=65535:raise RuntimeError('Relay TLS endpoint evidence differs')\n        valid=pdb_tls(port,evidence/'tls/ca.crt','localhost')\n        if valid!='PASS':raise RuntimeError('Relay TLS validation failed')\n        invalid=pdb_tls(port,evidence/'tls/ca.crt','unapproved.invalid')\n        if valid!='PASS' or invalid!='CERTIFICATE_REJECTED':raise RuntimeError('Relay TLS or hostname negative control failed')\n        utility.private_json(evidence/'tls-readiness.json',{'status':'PASS','certificateAndHostnameVerified':True,'invalidHostnameRejected':True,'sqlExecuted':False,'plaintextFallback':False,'automaticRetry':False});return\n",'')
    if 'ph_cleanup_resources' in result:result['ph_cleanup_resources']=result['ph_cleanup_resources'].replace(';relay_stop(path);ref=', ';ref=')
    if 'ph_cleanup' in result:result['ph_cleanup']=result['ph_cleanup'].replace("'relay':relay_diagnostics(path),",'')
    return result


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
  # This source successor must preserve the entire current approved CI, including
  # later independently approved hosted/container amendments, not an obsolete prefix.
  current=(R/'.github/workflows/foundation.yml').read_text()
  approved=subprocess.check_output(['git','show','5f492b52c53d53215f0b2a86f582c5499f5f8106:.github/workflows/foundation.yml'],cwd=R,text=True)
  self.assertEqual(venue_workflow_predecessor(current),approved)
  job=current.split('\n  staff-oidc:\n')[1]
  self.assertLess(job.index('--hosted-native-tools'),job.index('--hosted-execute'))
  self.assertIn('if: always()',job);self.assertNotIn('continue-on-error:',job);self.assertNotIn(': write',job);self.assertIn('timeout-minutes: 47',job)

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
  self.assertEqual(w.split('\n  staff-native-smoke:',1)[0].count("if: steps.browser_smoke.outputs.staff_allowed == 'true'"),4)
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
   with patch.dict(os.environ,{'GITHUB_RUN_ID':'123'}),patch.object(m,'native_state',return_value=state),patch.object(m,'native_context',return_value={'browserArchive':m.NATIVE_ARCHIVE}),patch.object(m,'native_supervisor_admission',return_value={}),patch.object(m,'native_owned_path',return_value=path),patch.object(m,'native_save'),patch.object(m,'native_resource_gate',return_value={}),patch.object(m.shutil,'disk_usage',return_value=SimpleNamespace(free=6*1024**3)),patch.object(m.utility,'run',side_effect=lambda args,**kw:'v24.22.0'if args==['node','--version']else''),patch.object(m,'hosted_packages',return_value=path/'tools/node_modules/playwright'),patch.object(m,'native_archive',return_value=path/'browsers/chromium-1234/chrome-linux64/chrome'),patch.object(m,'certificates',return_value=tls),patch.object(m,'hosted_nss',return_value=path/'browser-home'),patch.object(m.shutil,'which',return_value='/pinned/node'),patch.object(m.time,'time',return_value=1000.),patch.object(m.time,'monotonic',return_value=100.),patch.object(m.subprocess,'run',side_effect=command)as call:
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
  # Synthetic positive-unit fixture uses current source; historical live authority stays frozen.
  pins=u['hostedQualification']['nativeStaffPlacement']['sourceFilesSha256']
  u['hostedQualification']['nativeStaffPlacement']['sourceFilesSha256']={n:m.digest(R/n) for n in pins}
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
  approved=subprocess.check_output(['git','show','5f492b52c53d53215f0b2a86f582c5499f5f8106:.github/workflows/foundation.yml'],cwd=R,text=True);self.assertEqual(venue_workflow_predecessor(current),approved);self.assertEqual(venue_workflow_predecessor(current).split('\n  staff-native-smoke:\n')[1],approved.split('\n  staff-native-smoke:\n')[1]);self.assertIn('CINENEST_STAFF_NATIVE:',current)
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
  u=copy.deepcopy(json.loads((R/'knowledge/execution/status.json').read_text())['staffOidcVertical']);u['hostedQualification']['nativeStaffCompletion']['sessionsConsumed']=0
  pins=u['hostedQualification']['nativeStaffPlacement']['sourceFilesSha256'];u['hostedQualification']['nativeStaffPlacement']['sourceFilesSha256']={n:m.digest(R/n) for n in pins}
  return u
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
class OwnerLocalPart1Guards(unittest.TestCase):
 def good(self):return {'uid':1000,'availableScratchBytes':6*1024**3,'memAvailableBytes':10*1024**3,'chromiumSha256':m.NATIVE_BINARY_SHA,'playwrightVersion':'1.62.1','usernsRestricted':0,'sessionConsumed':False,'sandboxQualified':True}
 def test_old_live_admission_cannot_authorize_modified_sources(self):
  with self.assertRaises(RuntimeError):m.source_admission()
 def test_current_fixture_uses_exact_combined_profiles_and_restricted_configuration(self):
  text=(R/'backend/src/test/java/com/cinenest/StaffOidcJourneyIT.java').read_text()
  self.assertIn('.profiles("local-synthetic","synthetic-quotation","staff-oidc-qualification")',text)
  for value in ['p.put("spring.flyway.enabled",false)','p.put("spring.sql.init.mode","never")','p.put("spring.datasource.hikari.maximum-pool-size",2)','NOBYPASSRLS','sslmode=verify-full','config.put("ownerLocalCgroup"']:
   self.assertIn(value,text)
 def test_fixture_disables_all_ten_actual_polling_property_names(self):
  text=(R/'backend/src/test/java/com/cinenest/StaffOidcJourneyIT.java').read_text()
  expected=['cinenest.pricing.publication-worker.enabled','cinenest.booking.worker.enabled','cinenest.booking.extension-reservations.worker-enabled','cinenest.verification.worker-enabled','cinenest.identity.customer.delivery-worker.enabled','cinenest.notifications.worker-enabled','cinenest.bank.worker-enabled','cinenest.bank.ledger.worker-enabled','cinenest.access.worker-enabled','cinenest.iot.worker-enabled']
  for value in expected:self.assertIn('"'+value+'"',text)
  self.assertIn('p.put(flag,false)',text);self.assertIn('p.put("cinenest.deferred.enabled",false)',text)
 def test_current_fixture_has_distinct_pending_request_and_qualification_history(self):
  source=(R/'backend/src/test/java/com/cinenest/StaffOidcJourneyIT.java').read_text()
  for value in ['PENDING_REQUEST','PURCHASE','qualification_only','case "assert-rollback"','case "assert-workflows"','seedStaffWorkflows(owner)']:
   self.assertIn(value,source)
  self.assertNotIn('GRANT ALL',source);self.assertNotIn('ON ALL TABLES',source)
 def test_current_browser_group_order_matches_exact_thirteen_group_matrix(self):
  source=(R/'frontend/tests/staff-oidc-e2e.mjs').read_text();self.assertEqual(len(m.PART1_GROUPS),13)
  start=source.index('const expected = [');end=source.index('];',start)
  import re
  actual=re.findall(r'"([^"\n]+)"',source[start:end]);self.assertEqual(actual,m.PART1_GROUPS)
  self.assertIn('page.evaluate(async',source);self.assertNotIn('.route(',source)
 def test_fixture_sql_manifest_rejects_drift_and_freezes_exact_column_grants(self):
  source=(R/'backend/src/test/java/com/cinenest/StaffOidcJourneyIT.java').read_bytes();expected=__import__('hashlib').sha256(source).hexdigest()
  manifest=m.part1_fixture_sql_manifest(source,expected);self.assertGreaterEqual(len(manifest['columnGrants']),10)
  self.assertFalse(manifest['runtimeSchemaDDL'])
  with self.assertRaises(RuntimeError):m.part1_fixture_sql_manifest(source+b'UNAPPROVED',expected)
 def test_owner_local_marker_cannot_move_with_source_projection(self):
  old=m.part1_marker()
  with patch.object(m,'ROOT',Path('/tmp/alternate-source')):self.assertEqual(m.part1_marker(),old)
 def test_owner_local_preflight_rejects_unfrozen_sql_before_resource_inspection(self):
  for frozen in [{},{'status':'FROZEN_SOURCE_BOUND_RUNTIME_PREFLIGHT_REQUIRED','parentOwnerRequestSha256':m.PART1_REQUEST,'manifest':{}}]:
   with patch.object(m,'part1_admission',return_value={'fixtureSqlAdmission':frozen}),self.assertRaisesRegex(RuntimeError,'fixture SQL admission'):
    m.part1_local_preflight()
 def test_workflows_never_reactivate_revoked_staff_credentials(self):
  browser=(R/'frontend/tests/staff-oidc-e2e.mjs').read_text();fixture=(R/'backend/src/test/java/com/cinenest/StaffOidcJourneyIT.java').read_text()
  self.assertNotIn('prepare-workflow-login',browser+fixture);self.assertNotIn('revoked_at=NULL',fixture)
  self.assertLess(m.PART1_GROUPS.index('staff-booking-list-detail-and-scope-denial'),m.PART1_GROUPS.index('session-expiry-and-credential-revocation'))
 def test_owner_local_positive_policy(self):self.assertEqual(m.part1_local_policy_errors(self.good()),[])
 def test_owner_local_each_security_failure_closes_gate(self):
  for key,value in [('uid',0),('availableScratchBytes',0),('memAvailableBytes',0),('chromiumSha256','wrong'),('playwrightVersion','wrong'),('usernsRestricted',1),('sessionConsumed',True),('sessionConsumed',None),('sandboxQualified',False)]:
   bad=self.good();bad[key]=value
   with self.subTest(key=key,value=value):self.assertTrue(m.part1_local_policy_errors(bad))
 def test_owner_local_unknown_policy_fails_closed(self):self.assertGreaterEqual(len(m.part1_local_policy_errors({})),7)
 def test_owner_local_marker_separate_from_all_prior_requests(self):self.assertIn(m.PART1_REQUEST,str(m.part1_marker()));self.assertNotEqual(m.PART1_REQUEST,m.REQUEST)
 def test_owner_local_execution_is_not_an_old_session_fallback(self):
  with patch.object(m,'main',side_effect=AssertionError('Old authority must not run')),self.assertRaises(RuntimeError):m.part1_main(['--part1-execute'])
 def test_owner_local_browser_preserves_real_sandbox_and_tls(self):
  source=(R/'frontend/tests/staff-oidc-e2e.mjs').read_text();self.assertIn('ownerLocalStaffParent',source);self.assertIn('"OWNER_LOCAL"',source);self.assertIn('nativeStaffRenderer(browser)',source);self.assertNotIn('--no-sandbox',source);self.assertNotRegex(source,r'ignoreHTTPSErrors\s*:\s*true')

class OwnerLocalLauncherGuards(unittest.TestCase):
 def test_blocked_preflight_cannot_create_or_consume_session(self):
  with patch.object(m,'part1_admission',return_value={}),patch.object(m,'part1_local_preflight',return_value={'status':'BLOCKED'}),patch.object(m.utility,'new_evidence') as create,patch.object(m,'part1_consume') as consume:
   with self.assertRaises(RuntimeError):m.part1_run()
   create.assert_not_called();consume.assert_not_called()
 def test_existing_marker_rejects_before_preparation(self):
  from unittest.mock import Mock
  marker=Mock();marker.exists.return_value=True
  with patch.object(m,'part1_admission',return_value={}),patch.object(m,'part1_local_preflight',return_value={'status':'PASS'}),patch.object(m,'part1_marker',return_value=marker),patch.object(m,'part1_tools') as tools,patch.object(m.utility,'new_evidence') as create:
   with self.assertRaises(RuntimeError):m.part1_run()
   create.assert_not_called();tools.assert_not_called()
 def test_cleanup_reserve_cannot_be_spent_by_supervisor(self):
  with patch.object(m,'part1_operation',return_value={'startedEpoch':0,'deadlineEpoch':200}),patch.object(m.time,'time',return_value=100),patch.object(m.subprocess,'run') as run:
   with self.assertRaises(RuntimeError):m.part1_supervise('execute',Path('/tmp/unused'))
   run.assert_not_called()
 def test_runtime_supervisor_preserves_exact_caps_and_cleanup(self):
  from types import SimpleNamespace
  with patch.object(m,'part1_operation',return_value={'startedEpoch':0,'deadlineEpoch':2700}),patch.object(m.time,'time',return_value=100),patch.object(m.subprocess,'run',return_value=SimpleNamespace(returncode=0)) as run:
   m.part1_supervise('execute',Path('/tmp/cinenest-customer-credential-unit'))
   command=run.call_args.args[0]
   for value in ['CPUQuota=50%','MemoryMax=1G','MemorySwapMax=0','RuntimeMaxSec=1560','TimeoutStopSec=60','KillMode=control-group','NoNewPrivileges=yes']:self.assertIn('--property='+value,command)
   self.assertTrue(any(x.startswith('--property=ExecStopPost=') for x in command));self.assertLessEqual(run.call_args.kwargs['timeout'],1680)
 def test_worker_receiver_refuses_unowned_cgroup_before_stdin(self):
  with patch.object(m.Path,'read_text',return_value='0::/unrelated.scope'),patch.object(m.os,'getuid',return_value=1000),self.assertRaises(RuntimeError):m.part1_env_exec(['/not-authorized'])
 def test_source_projection_rejects_changed_bytes(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);project=root/'source/frontend';project.mkdir(parents=True);original=root/'original/frontend';original.mkdir(parents=True)
   (project/'input').write_bytes(b'approved');(original/'input').write_bytes(b'approved');h=__import__('hashlib').sha256(b'approved').hexdigest()
   (root/'projection.json').write_text(json.dumps({'sourcePin':'PIN','files':{'frontend/input':h}}))
   with patch.object(m,'ROOT',root/'original'),patch.object(m,'part1_pin',return_value='PIN'):
    self.assertEqual(m.part1_projection(root),root/'source')
    (project/'input').write_bytes(b'changed')
    with self.assertRaises(RuntimeError):m.part1_projection(root)
 def test_reports_require_actual_tests_without_skips(self):
  import time
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);reports=root/'backend/target/surefire-reports';reports.mkdir(parents=True);p=reports/'TEST-com.cinenest.StaffOidcJourneyIT.xml'
   with patch.object(m,'part1_projection',return_value=root):
    p.write_text('<testsuite name="com.cinenest.StaffOidcJourneyIT" tests="1" failures="0" errors="0" skipped="1"><testcase><skipped/></testcase></testsuite>')
    with self.assertRaises(RuntimeError):m.part1_reports(root,time.time()-1)
    p.write_text('<testsuite name="com.cinenest.StaffOidcJourneyIT" tests="1" failures="0" errors="0" skipped="0"><testcase/></testsuite>')
    self.assertEqual(m.part1_reports(root,time.time()-1)['StaffOidcJourneyIT']['tests'],1)
    with self.assertRaises(RuntimeError):m.part1_reports(root,time.time()+10)
 def test_prepare_time_and_full_cleanup_reserve_are_immutable(self):
  with patch.object(m,'part1_operation',return_value={'startedEpoch':0,'deadlineEpoch':2700}),patch.object(m.time,'time',return_value=901),patch.object(m.utility,'private_json') as write:
   with self.assertRaises(RuntimeError):m.part1_consume(Path('/tmp/unused'))
   write.assert_not_called()
 def test_unknown_local_mode_never_falls_back_to_historical_authority(self):
  with patch.object(m,'main',side_effect=AssertionError('Historical authority forbidden')),self.assertRaises(RuntimeError):m.part1_main(['--part1-unknown'])
 def test_runtime_environment_never_inherits_provider_secrets_and_uses_private_home(self):
  with tempfile.TemporaryDirectory(prefix='cinenest-customer-credential-') as tmp:
   with patch.dict(os.environ,{'AWS_SECRET_ACCESS_KEY':'NEVER_COPY','GOOGLE_APPLICATION_CREDENTIALS':'/private/credential','PLAYWRIGHT_MODULE_PATH':'/approved/playwright'}):
    env=m.part1_environment(Path(tmp))
   self.assertNotIn('AWS_SECRET_ACCESS_KEY',env);self.assertNotIn('GOOGLE_APPLICATION_CREDENTIALS',env)
   self.assertEqual(env['HOME'],str(Path(tmp)/'stage-home'));self.assertEqual(env['MAVEN_SKIP_RC'],'true');self.assertEqual(env['TMPDIR'],str(Path(tmp)/'tmp'))
 def test_stage_command_applies_worker_security_and_verifies_stop(self):
  from types import SimpleNamespace
  with tempfile.TemporaryDirectory(prefix='cinenest-customer-credential-') as tmp:
   p=Path(tmp);calls=[]
   def command(args,**kw):
    calls.append(args)
    return SimpleNamespace(returncode=0,stdout='LoadState=not-found\nActiveState=inactive\n',stderr='')
   with patch.object(m,'part1_operation',return_value={}),patch.object(m,'part1_projection',return_value=p),patch.object(m.subprocess,'run',side_effect=command):
    m.part1_stage('backend-compile',['./mvnw','-o','test-compile'],p,{},p,m.time.monotonic()+30)
   for value in ['CPUQuota=150%','MemoryMax=5G','MemorySwapMax=0','NoNewPrivileges=yes','CapabilityBoundingSet=','ProtectSystem=strict','PrivateDevices=yes','IPAddressDeny=any','IPAddressAllow=localhost','SystemCallArchitectures=native','SystemCallFilter=~@keyring @reboot @swap']:
    self.assertIn('--property='+value,calls[0])
   self.assertFalse((p/'active-worker.json').exists());self.assertTrue(any('show' in x for x in calls))
 def test_worker_reference_survives_unverified_stop(self):
  from types import SimpleNamespace
  with tempfile.TemporaryDirectory(prefix='cinenest-customer-credential-') as tmp:
   p=Path(tmp)
   def command(args,**kw):return SimpleNamespace(returncode=0,stdout='LoadState=loaded\nActiveState=active\n',stderr='')
   with patch.object(m,'part1_operation',return_value={}),patch.object(m,'part1_projection',return_value=p),patch.object(m.subprocess,'run',side_effect=command),self.assertRaisesRegex(RuntimeError,'stop unverified'):
    m.part1_stage('backend-compile',['./mvnw','-o','test-compile'],p,{},p,m.time.monotonic()+30)
   self.assertTrue((p/'active-worker.json').exists())
 def test_worker_environment_rejects_tool_injection_and_provider_credentials(self):
  good={'MAVEN_OPTS':'-Xmx384m -XX:ActiveProcessorCount=2','MAVEN_SKIP_RC':'true','CINENEST_STAFF_BROWSER_PLACEMENT':'OWNER_LOCAL'}
  self.assertEqual(m.part1_worker_environment_errors(good),[])
  for key,value in [('JAVA_TOOL_OPTIONS','-javaagent:untrusted'),('JDK_JAVA_OPTIONS','bad'),('AWS_SECRET_ACCESS_KEY','secret'),('GITHUB_TOKEN','secret'),('MAVEN_OPTS','-javaagent:untrusted'),('CINENEST_STAFF_BROWSER_PLACEMENT','OTHER')]:
   bad=dict(good);bad[key]=value
   with self.subTest(key=key):self.assertTrue(m.part1_worker_environment_errors(bad))
 def test_fresh_consume_time_preflight_is_mandatory(self):
  with patch.object(m,'part1_operation',return_value={'startedEpoch':1000,'deadlineEpoch':3700}),patch.object(m.time,'time',return_value=1001),patch.object(m,'part1_local_preflight',return_value={'status':'BLOCKED'}),patch.object(m.utility,'private_json') as write:
   with self.assertRaisesRegex(RuntimeError,'consume-time'):m.part1_consume(Path('/tmp/unused'))
   write.assert_not_called()
 def test_cleanup_cannot_target_another_preparation(self):
  with tempfile.TemporaryDirectory(prefix='cinenest-customer-credential-') as tmp:
   p=Path(tmp);op=p/'operation.json';op.write_text(json.dumps({'requestSha256':m.PART1_REQUEST,'path':'/tmp/another-session'}));op.chmod(0o600)
   with patch.object(m,'PART1_OPERATION',op),patch.object(m,'cleanup') as clean,patch.object(m.subprocess,'run') as run:
    with self.assertRaisesRegex(RuntimeError,'another session'):m.part1_cleanup(p)
    clean.assert_not_called();run.assert_not_called()
 def test_tools_use_original_dependency_check_without_recursion(self):
  with patch.object(m,'PART1_ORIGINAL_TOOLCHAIN',return_value={'java':'25'}),patch.object(m.utility,'toolchain',side_effect=AssertionError('Recursive toolchain')),patch.object(m.utility,'run',return_value='Apache Maven 3.9.16'):
   self.assertEqual(m.part1_tools()['java'],'25')

class Part1HostedSuccessorGuards(unittest.TestCase):
 def good(self):
  return dict(GITHUB_ACTIONS='true',RUNNER_ENVIRONMENT='github-hosted',GITHUB_REPOSITORY='Hasitha3513/Theater-Project',GITHUB_EVENT_NAME='workflow_dispatch',GITHUB_RUN_ATTEMPT='1',GITHUB_ACTOR='Hasitha3513',GITHUB_TRIGGERING_ACTOR='Hasitha3513',GITHUB_REF='refs/heads/'+m.PH_BRANCH,GITHUB_SHA='a'*40,GITHUB_RUN_ID='12345',CINENEST_PART1_EXPECTED_SHA='a'*40,CINENEST_PART1_HOSTED_REQUEST=m.PH_REQUEST)
 def test_exact_hosted_context(self):
  with patch.object(m,'ph_admission',return_value={'status':'READY'}):self.assertEqual(m.ph_context(self.good(),'a'*40),{'status':'READY'})
 def test_no_local_or_old_authority_transfer(self):
  self.assertNotEqual(m.PH_REQUEST,m.PART1_REQUEST);self.assertNotEqual(m.PH_REQUEST,m.HOSTED_REQUEST)
  self.assertNotIn(m.PH_REQUEST,str(m.part1_marker()))
 def test_wrong_actor_ref_scope_sha_and_replay_refused(self):
  for k,v in [('GITHUB_ACTIONS','false'),('RUNNER_ENVIRONMENT','self-hosted'),('GITHUB_REPOSITORY','other/repo'),('GITHUB_EVENT_NAME','pull_request'),('GITHUB_RUN_ATTEMPT','2'),('GITHUB_ACTOR','other'),('GITHUB_TRIGGERING_ACTOR','other'),('GITHUB_REF','refs/heads/main'),('GITHUB_SHA','b'*40),('CINENEST_PART1_HOSTED_REQUEST',m.PART1_REQUEST)]:
   e=self.good();e[k]=v
   with self.subTest(k=k),patch.object(m,'ph_admission',return_value={}),self.assertRaises(RuntimeError):m.ph_context(e,'a'*40)
 def test_checkout_drift_refused(self):
  with patch.object(m,'ph_admission',return_value={}),self.assertRaises(RuntimeError):m.ph_context(self.good(),'b'*40)
 def test_total_clock_and_reserve(self):
  with patch.object(m.time,'time',return_value=1000):
   self.assertEqual(m.ph_budget({'createdAtEpoch':900},120),2480)
   for start in [1001,-1700]:
    with self.assertRaises(RuntimeError):m.ph_budget({'createdAtEpoch':start})
 def test_runtime_reserve_before_mutation(self):
  with patch.object(m,'ph_state',return_value={'createdAtEpoch':0}),patch.object(m.time,'time',return_value=1000),patch.object(m,'ph_save') as save,self.assertRaises(RuntimeError):m.ph_consume('/invalid')
  save.assert_not_called()
 def test_actual_resource_image_and_apparmor_required(self):
  facts={'memAvailableKiB':8*1024**2,'apparmor':'Y'}
  with patch.object(m,'native_resource_gate',return_value=facts),patch.dict(m.os.environ,{'ImageOS':'ubuntu22','ImageVersion':'actual'}):self.assertEqual(m.ph_resources()['imageVersion'],'actual')
  for values in [{'memAvailableKiB':8*1024**2-1,'apparmor':'Y'},{'memAvailableKiB':8*1024**2,'apparmor':'UNKNOWN'}]:
   with patch.object(m,'native_resource_gate',return_value=values),patch.dict(m.os.environ,{'ImageOS':'ubuntu22'}),self.assertRaises(RuntimeError):m.ph_resources()
 def test_state_missing_or_public_refused(self):
  with tempfile.TemporaryDirectory() as t,patch.object(m,'ph_context',return_value={}):
   p=Path(t)/'state'
   with patch.object(m,'PH_STATE',p),self.assertRaises(RuntimeError):m.ph_state()
   p.write_text('{}');p.chmod(0o644)
   with patch.object(m,'PH_STATE',p),self.assertRaises(RuntimeError):m.ph_state()
 def test_state_other_run_refused(self):
  with tempfile.TemporaryDirectory() as t,patch.object(m,'ph_context',return_value={}),patch.dict(m.os.environ,self.good()):
   p=Path(t)/'state';p.write_text(json.dumps({'requestSha256':m.PH_REQUEST,'runId':'other','sha':'a'*40}));p.chmod(0o600)
   with patch.object(m,'PH_STATE',p),self.assertRaises(RuntimeError):m.ph_state()
 def test_state_identity_cannot_be_rewritten(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'state';p.write_text(json.dumps({'runId':'1'}));p.chmod(0o600)
   with patch.object(m,'PH_STATE',p),self.assertRaises(RuntimeError):m.ph_save({'runId':'2'})
 def test_unknown_hosted_entry_refused(self):
  with self.assertRaises(RuntimeError):m.ph_entry('restart')
 def test_exact_scope_registry_guard(self):
  v=__import__('runpy').run_path(str(R/'knowledge/execution/validate_execution.py'));self.assertEqual(v['PH_errors'](),[])
  import copy
  for key,value in [('status','REQUESTED'),('sourceSha256',{}),('localSession','TRANSFER'),('runtime',{}),('financial',{})]:
   s=copy.deepcopy(v['PH_RECORD']);s[key]=value;self.assertTrue(v['PH_errors'](s))
 def test_skipped_or_missing_report_never_passes(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);report=root/'backend/target/surefire-reports/TEST-com.cinenest.StaffOidcJourneyIT.xml';report.parent.mkdir(parents=True)
   with patch.object(m,'ROOT',root):
    with self.assertRaises(RuntimeError):m.ph_reports(0)
    report.write_text('<testsuite tests="1" failures="0" errors="0" skipped="1"><testcase/></testsuite>')
    with self.assertRaises(RuntimeError):m.ph_reports(0)
 def test_current_complete_report_required(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);report=root/'backend/target/surefire-reports/TEST-com.cinenest.StaffOidcJourneyIT.xml';report.parent.mkdir(parents=True);report.write_text('<testsuite name="com.cinenest.StaffOidcJourneyIT" tests="1" failures="0" errors="0" skipped="0"><testcase/></testsuite>')
   with patch.object(m,'ROOT',root):self.assertEqual(m.ph_reports(0)['StaffOidcJourneyIT']['tests'],1)
 def test_docker_creation_is_exact_and_aggregate_bounded(self):
  with tempfile.TemporaryDirectory(prefix='cinenest-customer-credential-') as t:
   p=Path(t);p.chmod(0o700);(p/'ownership.json').write_text(json.dumps({'name':p.name,'owner':'synthetic'}))
   with patch.dict(m.os.environ,self.good()),patch.object(m,'ph_state',return_value={'path':str(p)}),patch.object(m,'PH_ORIGINAL_RUN',return_value='ok') as run:
    self.assertEqual(m.ph_run(['docker','run','--detach','--pull=never',m.utility.IMAGE]),'ok');self.assertIn('--cgroup-parent=cinenest-part1-12345.slice',run.call_args.args[0]);self.assertIn('--network='+p.name+'-isolated',run.call_args.args[0])
    self.assertIn('--internal',run.call_args_list[0].args[0]);self.assertTrue((p/'isolated-network.json').exists())
    with self.assertRaises(RuntimeError):m.ph_run(['docker','run','arbitrary:latest'])
 def test_database_cannot_escape_aggregate_slice(self):
  with patch.object(m,'PH_CONTAINER_LIMITS'),patch.dict(m.os.environ,self.good()):
   with self.assertRaises(RuntimeError):m.ph_container_limits({'HostConfig':{'CgroupParent':'other'}})
   # Matching cgroup alone is insufficient: network isolation must independently verify.
   with patch.object(m,'ph_state',side_effect=RuntimeError('Network proof missing')),self.assertRaises(RuntimeError):m.ph_container_limits({'HostConfig':{'CgroupParent':m.ph_slice()}})
 def test_new_job_is_manual_exact_and_cleans(self):
  workflow=(R/'.github/workflows/foundation.yml').read_text();job=workflow.split('\n  part1-staff-hosted:',1)[1]
  self.assertIn("github.event_name == 'workflow_dispatch'",job);self.assertIn('runs-on: ubuntu-22.04',job);self.assertIn('timeout-minutes: 45',job);self.assertIn('persist-credentials: false',job);self.assertIn('if: always()',job)
  for phase in ['source','tools','prepare','execute','cleanup']:self.assertIn('--part1-hosted-entry '+phase,job)
  for banned in ['actions/upload-artifact','actions/cache','secrets.','--no-sandbox','continue-on-error']:self.assertNotIn(banned,job)
 def test_source_writes_no_local_marker(self):
  import inspect
  text=inspect.getsource(m.ph_source);self.assertNotIn('part1_marker',text);self.assertIn("history.get('total_count')!=1",text);self.assertIn("repo.get('private') is not False",text)
 def test_worker_does_not_receive_token_or_injection_authority(self):
  import inspect
  text=inspect.getsource(m.ph_app_env);self.assertNotIn("'GH_TOKEN'",text);self.assertIn('NoNewPrivs',text);self.assertIn('Seccomp',text);self.assertIn('CapEff',text);self.assertIn('MAVEN_OPTS',text)
 def test_security_boundaries_preserved_in_native_script_and_frontend(self):
  js=m.native_smoke_script();self.assertIn('chromiumSandbox:true',js);self.assertIn('renderer-pid-and-seccomp-sandbox',js);self.assertNotIn('--no-sandbox',js)
  frontend=(R/'frontend/tests/staff-oidc-e2e.mjs').read_text();self.assertIn('HOSTED_PART1',frontend);self.assertIn('assert.equal(group, "0::" + expectedGroup)',frontend);self.assertIn('assert.equal(status.Seccomp, "2")',frontend)
 def test_source_authority_requires_verified_checksums_not_flags(self):
  import inspect
  self.assertIn("v['PH_errors']()",inspect.getsource(m.ph_admission));self.assertIn("GITHUB_RUN_ATTEMPT':'1'",inspect.getsource(m.ph_context))
 def test_no_apt_or_global_security_change_in_new_tools(self):
  import inspect
  text=inspect.getsource(m.ph_tools);self.assertNotIn('apt-get',text);self.assertNotIn('sysctl',text);self.assertIn('certutil',text)

 def test_runtime_environment_is_exact_and_secret_free(self):
  with patch.object(m,'ph_state',return_value={'playwrightModule':'/private/playwright'}),patch.object(m,'ph_native_artifacts',return_value=(Path('/private'),Path('/private/chrome'))),patch.dict(m.os.environ,dict(self.good(),GH_TOKEN='MUST_NOT_PROPAGATE')):
   env=m.ph_runtime_env();self.assertEqual(env['CINENEST_PART1_HOSTED_REQUEST'],m.PH_REQUEST);self.assertEqual(env['CINENEST_STAFF_BROWSER_PLACEMENT'],'HOSTED_PART1');self.assertNotIn('GH_TOKEN',env)
 def test_native_browser_uses_actual_task_slice_and_bound_inputs(self):
  with patch.dict(m.os.environ,self.good()),patch.object(m,'PH_NATIVE_UNIT_ARGS',return_value=['sudo','--wait','node']):
   args=m.ph_native_unit_args(Path('/tmp/task'),100);self.assertIn('--slice=cinenest-part1-12345.slice',args);self.assertIn('--property=BindPaths=/tmp/task',args)

 def test_new_workflow_has_no_hidden_historical_jobs_or_classification(self):
  import yaml
  class Unique(yaml.SafeLoader):pass
  def mapping(loader,node,deep=False):
   result={}
   for key,value in node.value:
    k=loader.construct_object(key,deep=deep)
    if k in result:raise AssertionError('Duplicate YAML key '+str(k))
    result[k]=loader.construct_object(value,deep=deep)
   return result
  Unique.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,mapping)
  text=(R/'.github/workflows/foundation.yml').read_text();workflow=yaml.load(text,Loader=Unique);job=workflow['jobs']['part1-staff-hosted'];self.assertEqual(len(job['steps']),9)
  self.assertNotIn('classify',text.split('\n  part1-staff-hosted:',1)[1]);self.assertEqual(job['permissions'],{'contents':'read','actions':'read'})

 def test_stage_failure_diagnostics_redact_credentials_and_urls(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'private.log';p.write_text('TOKEN=secret Authorization: Bearer secret https://user:password@private.invalid/\nCould not transfer artifact PRIVATE status code: 403\nFinished with result: exit-code\n')
   result=m.ph_failure_diagnostics('backend-dependencies',p,1);text=json.dumps(result)
   self.assertEqual(result['httpStatuses'],[403]);self.assertEqual(result['stage'],'backend-dependencies');self.assertEqual(result['unitResult'],'exit-code');self.assertFalse(result['automaticRetry'])
   for secret in ['TOKEN','secret','Authorization','password','private.invalid','PRIVATE']:self.assertNotIn(secret,text)
 def test_unknown_failure_category_fails_closed(self):
  with self.assertRaises(RuntimeError):m.ph_failure_diagnostics('UNAUTHORIZED',Path('/nonexistent'),1)
 def test_opaque_failure_remains_unknown_not_invented(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'private.log';p.write_text('private unknown message')
   result=m.ph_failure_diagnostics('backend-dependencies',p,1);self.assertEqual(result['classification'],'UNKNOWN');self.assertEqual(result['httpStatuses'],[]);self.assertEqual(result['unitResult'],'UNKNOWN');self.assertFalse(result['rawTextIncluded'])

 def test_completed_hosted_authority_cannot_rearm_current_source(self):
  evidence={'PH_errors':lambda:[],'PH_RECORD':{'qualification':{'sourceTests':'PASS','securityReview':'PASS','hostedRun':{'hostedAttemptsConsumed':1}}}}
  with patch.object(m.runpy,'run_path',return_value=evidence),self.assertRaisesRegex(RuntimeError,'consumed'):m.ph_admission()

 def ci_packet(self):
  v=__import__('runpy').run_path(str(R/'knowledge/execution/validate_execution.py'));ci=json.loads((R/'knowledge/execution/status.json').read_text())['serverlessImplementation']['ciSqlQualification'];return v,ci
 def test_ci_binding_changes_only_four_admitted_source_fingerprints(self):
  import copy
  v,ci=self.ci_packet();prior=json.loads(v['PH_PRIOR_CI']['requestRaw']);expected=copy.deepcopy(prior);expected['sourceSha256'][m.SQL_INPUT]=m.digest(R/m.SQL_INPUT);expected['sourceSha256']['frontend/lib/staff-oidc-backend.ts']=m.digest(R/'frontend/lib/staff-oidc-backend.ts');expected['preservedHelperSha256']['scripts/verify-staff-oidc-e2e.py']=m.digest(R/'scripts/verify-staff-oidc-e2e.py');expected['preservedHelperSha256']['scripts/verify-customer-credential.py']=m.digest(R/'scripts/verify-customer-credential.py')
  actual=json.loads(ci['requestRaw']);self.assertEqual(actual,expected);self.assertEqual(actual['maximumSecondsIncludingCleanup'],900);self.assertEqual(actual['runtimeSessions'],1);self.assertEqual(actual['spending'],0);self.assertFalse(actual['cloudOperations']);self.assertEqual(actual['testsExpected'],14)
 def test_actual_serverless_packet_verifier_accepts_bound_source_offline(self):
  spec=importlib.util.spec_from_file_location('ci_packet_verifier',R/'scripts/verify-serverless.py');ci_runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(ci_runner);v,ci=self.ci_packet()
  env={'GITHUB_ACTIONS':'true','GITHUB_REPOSITORY':'Hasitha3513/Theater-Project','GITHUB_EVENT_NAME':'pull_request','RUNNER_ENVIRONMENT':'github-hosted','ImageOS':'ubuntu24'}
  with patch.dict(os.environ,env),patch('platform.machine',return_value='x86_64'),patch.object(os,'getuid',return_value=1001):self.assertEqual(ci_runner.verified_sql_packet(ci['requestRaw'].encode())['testsExpected'],14)
 def test_actual_serverless_verifier_still_rejects_source_drift(self):
  spec=importlib.util.spec_from_file_location('ci_packet_verifier_negative',R/'scripts/verify-serverless.py');ci_runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(ci_runner);v,ci=self.ci_packet();read=Path.read_bytes
  def changed(p):return b'UNAPPROVED' if p==R/m.SQL_INPUT else read(p)
  env={'GITHUB_ACTIONS':'true','GITHUB_REPOSITORY':'Hasitha3513/Theater-Project','GITHUB_EVENT_NAME':'pull_request','RUNNER_ENVIRONMENT':'github-hosted','ImageOS':'ubuntu24'}
  with patch.dict(os.environ,env),patch('platform.machine',return_value='x86_64'),patch.object(os,'getuid',return_value=1001),patch.object(Path,'read_bytes',changed),self.assertRaisesRegex(ValueError,'Runtime source drift'):ci_runner.verified_sql_packet(ci['requestRaw'].encode())
 def test_qualified_certificate_helper_bytes_are_unchanged(self):
  import subprocess
  old=subprocess.check_output(['git','show','8f345990e64cc678405ba5f93dd97babc4b0a186:scripts/verify-staff-oidc-e2e.py'],cwd=R,text=True);current=(R/'scripts/verify-staff-oidc-e2e.py').read_text()
  section=lambda text:text[text.index('def certificates('):text.index('def tls_readiness(')]
  self.assertEqual(section(current),section(old))

 def test_dependency_preparation_uses_actual_test_lifecycle_not_report_plugins(self):
  import inspect
  source=inspect.getsource(m.ph_main)
  self.assertIn("ph_stage('backend-dependencies',['./mvnw','-B','test-compile']",source)
  self.assertIn("ph_stage('backend-provider-dependencies',['./mvnw','-B','-Dtest=StaffOidcJourneyIT','test']",source)
  self.assertNotIn('dependency:go-offline',source);self.assertNotIn('-DskipTests',source)
 def test_provider_warmup_cannot_start_application_and_offline_runtime_remains(self):
  import inspect
  self.assertIn("if name=='backend-provider-dependencies' or ph_tooling():env.pop('CINENEST_STAFF_OIDC_RUN',None)",inspect.getsource(m.ph_stage))
  self.assertIn("['./mvnw','-o','-B','test-compile']",inspect.getsource(m.ph_prepare_inside))
  self.assertIn("utility.execute(path,str(path/'sql-approved.json'))",inspect.getsource(m.ph_main))

 def test_current_tree_unadmitted_csrf_mutation_is_rejected_in_memory(self):
  v=__import__('runpy').run_path(str(R/'knowledge/execution/validate_execution.py'));target=R/'frontend/lib/booking-cancellation-backend.ts';original=Path.read_bytes;bad=original(target).replace(b'x-csrf-token',b'x-ignored-token');self.assertNotEqual(bad,original(target))
  with patch.object(Path,'read_bytes',lambda p,*a,**k:bad if p==target else original(p,*a,**k)):self.assertTrue(v['PH_errors']())
 def test_current_tree_read_interface_cannot_hide_source_mutation(self):
  v=__import__('runpy').run_path(str(R/'knowledge/execution/validate_execution.py'));target=R/'frontend/lib/booking-cancellation-backend.ts';original=Path.read_text
  with patch.object(Path,'read_text',lambda p,*a,**k:original(p,*a,**k)+'UNAPPROVED' if p==target else original(p,*a,**k)):self.assertTrue(v['PH_errors']())

 def test_unapproved_migration_inventory_is_rejected_without_file_mutation(self):
  v=__import__('runpy').run_path(str(R/'knowledge/execution/validate_execution.py'));folder=R/'backend/src/main/resources/db/migration';glob=Path.glob
  with patch.object(Path,'glob',lambda p,*a,**k:iter([*glob(p,*a,**k),folder/'V27__unapproved.sql']) if p==folder else glob(p,*a,**k)):self.assertTrue(v['PH_errors']())

class FreshHostedAttemptControls(unittest.TestCase):
 def test_fresh_admission_preserves_consumed_history(self):
  v=__import__('runpy').run_path(str(R/'knowledge/execution/validate_execution.py'));record=v['PH_RECORD']
  self.assertEqual(record['qualification']['hostedRun']['hostedAttemptsConsumed'],1)
  self.assertNotEqual(record['runtimeAttempt']['requestSha256'],m.PH_REQUEST)
  self.assertEqual(record['runtimeAttempt']['attemptsConsumed'],1)
  import copy
  old=copy.deepcopy(record);old.pop('staffImageContextVerificationAttempt')
  with patch.object(m.runpy,'run_path',return_value={'PH_errors':lambda:[],'PH_RECORD':old}),self.assertRaisesRegex(RuntimeError,'consumed'):m.ph_admission()
  ready=copy.deepcopy(record);ready['staffImageContextVerificationAttempt'].update(status='READY',attemptsConsumed=0)
  with patch.object(m.runpy,'run_path',return_value={'PH_errors':lambda:[],'PH_RECORD':ready}):self.assertEqual(m.ph_admission(),ready)
 def test_missing_altered_and_consumed_fresh_authority_rejected(self):
  import copy
  v=__import__('runpy').run_path(str(R/'knowledge/execution/validate_execution.py'))
  for key,value in [('status','BLOCKED'),('attemptsConsumed',0),('requestSha256','0'*64),('requestRaw','{}')]:
   bad=copy.deepcopy(v['PH_RECORD']);bad['runtimeAttempt'][key]=value
   with self.subTest(key=key):self.assertTrue(v['PH_errors'](bad))
 def test_worker_guard_diagnostics_are_fixed_and_secret_safe(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'log';p.write_text('RuntimeError: Hosted worker isolation unverified\nsecret-token-must-not-escape\nFile \"/private/scripts/verify-staff-oidc-e2e.py\", line 1642\n')
   value=m.ph_failure_diagnostics('backend-toolchain',p,1)
   self.assertEqual(value['workerFailureCodes'],['WORKER_ISOLATION']);self.assertEqual(value['workerSourceLines'],[1642])
   self.assertNotIn('secret-token',json.dumps(value));self.assertNotIn('/private',json.dumps(value))
 def test_first_dispatch_is_exact_head_scoped(self):
  import inspect
  text=inspect.getsource(m.ph_source)
  self.assertIn("'&head_sha='+os.environ['GITHUB_SHA']",text)
  self.assertIn("history.get('total_count')!=1",text)
 def test_remote_request_history_prevents_replay_across_heads(self):
  ids={48343723272:('81219eaee4f51e338a474bb71e3864d87cdf44e8','failure'),48446589825:('00d48f9ac59b042024fb08143c339e95b0cd4d34','failure'),48459225727:('19978cd07e3f072e65476e709d5dc5e786a995b3','failure'),48464582666:('3bbab9e9318656a52e0ec6d1a2f107b0db7ebe53','success'),48473392685:('2368f53a65c1e44e9c9143ec09a1e53b816a7704','failure'),12345:('a'*40,None)}
  rows=[{'id':i,'head_sha':v[0],'conclusion':v[1],'head_branch':m.PH_BRANCH} for i,v in ids.items()]
  m.ph_history({'total_count':6,'workflow_runs':rows},'12345','a'*40)
  for altered in [rows[:-1],rows+[dict(rows[-1],id=999)],rows[:-1]+[dict(rows[-1],head_sha='b'*40)],rows[:3]+[dict(rows[3],conclusion='failure')]+rows[4:]]:
   with self.assertRaises(RuntimeError):m.ph_history({'total_count':len(altered),'workflow_runs':altered},'12345','a'*40)
 def test_exact_maven_and_java_child_versions_required(self):
  m.ph_maven_version('Apache Maven 3.9.16 (pinned)\nJava version: 25.0.4.1, vendor: Eclipse Adoptium')
  for text in ['Apache Maven 3.9.15\nJava version: 25.0.4.1','Apache Maven 3.9.16\nJava version: 25.0.5.1','']:
   with self.assertRaises(RuntimeError):m.ph_maven_version(text)
 def test_toolchain_before_dependency_acquisition(self):
  import inspect
  s=inspect.getsource(m.ph_main)
  self.assertLess(s.index("ph_stage('backend-toolchain'"),s.index("ph_stage('frontend-dependencies'"))
  self.assertLess(s.index("ph_stage('backend-dependencies'"),s.index("ph_stage('backend-provider-dependencies'"))
  self.assertIn('min(400,ph_budget(s,1800))',s)

class ToolingOnlyGuards(unittest.TestCase):
 def test_authority_separate_from_consumed_staff(self):
  with patch.dict(m.os.environ,{'CINENEST_PART1_TOOLING_ONLY':'true'}):
   self.assertEqual(m.ph_request(),m.PHT_REQUEST)
   import copy
   v=__import__('runpy').run_path(str(R/'knowledge/execution/validate_execution.py'));record=v['PH_RECORD'];self.assertEqual(record['toolingAttempt']['attemptsConsumed'],1);self.assertEqual(record['correctedToolingVerificationAttempt']['attemptsConsumed'],1)
   with self.assertRaisesRegex(RuntimeError,'consumed'):m.ph_admission()
   ready=copy.deepcopy(record);ready['correctedToolingVerificationAttempt'].update(status='READY',attemptsConsumed=0)
   with patch.object(m.runpy,'run_path',return_value={'PH_errors':lambda:[],'PH_RECORD':ready}):self.assertEqual(m.ph_admission(),ready)
   missing=copy.deepcopy(record);missing.pop('correctedToolingVerificationAttempt')
   with patch.object(m.runpy,'run_path',return_value={'PH_errors':lambda:[],'PH_RECORD':missing}),self.assertRaisesRegex(RuntimeError,'consumed'):m.ph_admission()
  old=copy.deepcopy(record);old.pop('staffImageContextVerificationAttempt')
  with patch.dict(m.os.environ,{'CINENEST_PART1_TOOLING_ONLY':'false'}),patch.object(m.runpy,'run_path',return_value={'PH_errors':lambda:[],'PH_RECORD':old}),self.assertRaisesRegex(RuntimeError,'consumed'):m.ph_admission()
  closed=copy.deepcopy(record);closed['staffImageContextVerificationAttempt'].update(status='CLOSED_CONSUMED',attemptsConsumed=1)
  with patch.dict(m.os.environ,{'CINENEST_PART1_TOOLING_ONLY':'false'}),patch.object(m.runpy,'run_path',return_value={'PH_errors':lambda:[],'PH_RECORD':closed}),self.assertRaisesRegex(RuntimeError,'consumed'):m.ph_admission()
 def test_tooling_history_cannot_rearm_prior_attempts(self):
  rows=[{'id':48343723272,'head_sha':'81219eaee4f51e338a474bb71e3864d87cdf44e8','head_branch':m.PH_BRANCH,'conclusion':'failure'},{'id':48446589825,'head_sha':'00d48f9ac59b042024fb08143c339e95b0cd4d34','head_branch':m.PH_BRANCH,'conclusion':'failure'},{'id':48459225727,'head_sha':'19978cd07e3f072e65476e709d5dc5e786a995b3','head_branch':m.PH_BRANCH,'conclusion':'failure'},{'id':12345,'head_sha':'a'*40,'head_branch':m.PH_BRANCH}]
  with patch.dict(m.os.environ,{'CINENEST_PART1_TOOLING_ONLY':'true'}):
   m.ph_history({'total_count':4,'workflow_runs':rows},'12345','a'*40)
   for h in [{'total_count':3,'workflow_runs':rows[:3]},{'total_count':5,'workflow_runs':rows+rows[-1:]}]:
    with self.assertRaises(RuntimeError):m.ph_history(h,'12345','a'*40)
 def test_maven_commands_cannot_start_services(self):
  p=Path('/tmp/cinenest-customer-credential-synthetic');prefix=[str(R/'backend/mvnw'),'--strict-checksums','-Dmaven.repo.local='+str(Path.home()/'.m2/repository'),m.ph_maven_options(p/'tmp')[1],'--settings',str(p/'maven-settings.xml'),'--global-settings',str(p/'maven-settings.xml'),'--toolchains',str(p/'maven-toolchains.xml')]
  with patch.object(m,'ph_state',return_value={'path':str(p)}),patch.object(m.utility,'owned_path',return_value=p):
   for goal in [['--version'],['-B','test-compile'],['-B','-Dtest=StaffOidcJourneyIT','test'],['-o','-B','test-compile'],['-o','-B','-Dtest=StaffOidcJourneyIT','test']]:m.ph_tooling_command(prefix+goal)
   for goal in [['spring-boot:run'],['flyway:migrate'],['-DCINENEST_STAFF_OIDC_RUN=true','test'],['test'],['clean'],['--version','arbitrary']]:
    with self.assertRaises(RuntimeError):m.ph_tooling_command(prefix+goal)
 def test_no_app_postgres_browser_or_oidc_entry_in_tooling_prepare(self):
  import inspect
  source=inspect.getsource(m.ph_tooling_prepare)
  for forbidden in ['utility.execute(', 'ph_tools(', 'hosted_pull(', 'ph_supervise(', 'ph_runtime_env(']:self.assertNotIn(forbidden,source)
  self.assertIn("env.pop('PLAYWRIGHT_MODULE_PATH',None)",source)
  fixture=(R/m.SQL_INPUT).read_text();self.assertIn('@EnabledIfEnvironmentVariable(named="CINENEST_STAFF_OIDC_RUN"',fixture)
  self.assertIn("or ph_tooling():env.pop('CINENEST_STAFF_OIDC_RUN',None)",inspect.getsource(m.ph_stage))
 def test_tooling_execution_phase_is_denied(self):
  with patch.dict(m.os.environ,{'CINENEST_PART1_TOOLING_ONLY':'true'}),patch.object(m,'ph_context'),patch.object(m,'ph_configure'):
   for args in [['--part1-hosted-execute'],['--part1-hosted-tools'],['--part1-hosted-browser-broker'],['--part1-hosted-inside','execute','/tmp/other']]:
    with self.assertRaisesRegex(RuntimeError,'Tooling-only phase denied'):m.ph_main(args)
 def test_http_worker_checkpoint_and_secret_redaction(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'log';p.write_text('PHT_CHECKPOINT=INPUT\nPHT_CHECKPOINT=ISOLATION\nPHT_CHECKPOINT=EXEC_REQUESTED\nHTTP request sent, awaiting response... 429 Too Many Requests\nERROR 403: Forbidden\nAuthorization: Bearer SECRET_MUST_NOT_ESCAPE\n')
   result=m.ph_failure_diagnostics('backend-toolchain',p,1)
   self.assertEqual(result['httpStatuses'],[403,429]);self.assertEqual(result['workerCheckpoints'],['INPUT','ISOLATION','EXEC_REQUESTED']);self.assertNotIn('SECRET_MUST',json.dumps(result))
 def test_tooling_workflow_isolated_and_no_retries(self):
  import yaml
  data=yaml.safe_load((R/'.github/workflows/foundation.yml').read_text());j=data['jobs']['part1-tooling-only']
  self.assertEqual(j['runs-on'],'ubuntu-22.04');self.assertEqual(j['timeout-minutes'],45)
  self.assertEqual(j['env']['CINENEST_PART1_TOOLING_ONLY'],'true');self.assertEqual(j['env']['CINENEST_PART1_HOSTED_REQUEST'],m.PHT_REQUEST)
  commands='\n'.join(x.get('run','') for x in j['steps']);self.assertNotIn('entry execute',commands);self.assertNotIn('entry tools',commands);self.assertIn('--retry 0',commands);self.assertNotIn('--retry 3',commands)
  self.assertTrue(j['steps'][-1]['if']=='always()');self.assertIn('inputs.part1_tooling_only',data['jobs']['verify']['if'])
 def test_forged_tooling_records_fail_governance(self):
  import copy
  v=__import__('runpy').run_path(str(R/'knowledge/execution/validate_execution.py'))
  for key,value in [('requestRaw','{}'),('status','UNAPPROVED'),('attemptsConsumed',0),('mode','STAFF')]:
   record=copy.deepcopy(v['PH_RECORD']);record['toolingAttempt'][key]=value;self.assertTrue(v['PH_errors'](record))

class HostedTempDirectoryRegression(unittest.TestCase):
 def test_cold_wrapper_readonly_temp_failure_and_owned_temp_recovery(self):
  import shutil,zipfile,hashlib,os,subprocess
  with tempfile.TemporaryDirectory(prefix='cinenest-wrapper-repro-') as t:
   p=Path(t);project=p/'project';(project/'.mvn/wrapper').mkdir(parents=True);wrapper=project/'mvnw';shutil.copyfile(R/'backend/mvnw',wrapper);wrapper.chmod(0o700)
   archive=p/'synthetic-distribution.zip'
   with zipfile.ZipFile(archive,'w') as z:
    info=zipfile.ZipInfo('apache-maven-3.9.16/bin/mvn');info.external_attr=0o100755<<16;z.writestr(info,'#!/bin/sh\nprintf "SYNTHETIC_TARGET_REACHED\\n"\n')
   props=project/'.mvn/wrapper/maven-wrapper.properties';url='https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.9.16/apache-maven-3.9.16-bin.zip'
   def configuration(h):props.write_text('distributionUrl='+url+'\ndistributionSha256Sum='+h+'\n')
   configuration(hashlib.sha256(archive.read_bytes()).hexdigest())
   bins=p/'bin';bins.mkdir()
   for name,text in [('mktemp','#!/bin/sh\nif [ -z "${TMPDIR-}" ]; then echo "mktemp: Read-only file system" >&2; exit 1; fi\nexec /usr/bin/mktemp "$@"\n'),('wget','#!/bin/sh\nwhile [ "$#" -gt 0 ]; do if [ "$1" = -O ]; then shift; exec /bin/cp "$SYNTHETIC_ARCHIVE" "$1"; fi; shift; done\nexit 1\n')]:
    f=bins/name;f.write_text(text);f.chmod(0o700)
   home=p/'home';home.mkdir();env={'HOME':str(home),'PATH':str(bins)+':/usr/bin:/bin','MVNW_VERBOSE':'true','SYNTHETIC_ARCHIVE':str(archive)}
   old=subprocess.run([str(wrapper),'--version'],env=env,cwd=project,capture_output=True,text=True,timeout=15)
   self.assertEqual(old.returncode,1);self.assertIn('cannot create temp dir',old.stderr);self.assertNotIn('SYNTHETIC_TARGET_REACHED',old.stdout)
   scratch=p/'scratch';scratch.mkdir(mode=0o700);env['TMPDIR']=str(scratch)
   fixed=subprocess.run([str(wrapper),'--version'],env=env,cwd=project,capture_output=True,text=True,timeout=15)
   self.assertEqual(fixed.returncode,0,fixed.stderr);self.assertIn('SYNTHETIC_TARGET_REACHED',fixed.stdout)
   other=p/'other-home';other.mkdir();env['HOME']=str(other);configuration('0'*64)
   tampered=subprocess.run([str(wrapper),'--version'],env=env,cwd=project,capture_output=True,text=True,timeout=15)
   self.assertEqual(tampered.returncode,1);self.assertIn('Failed to validate Maven distribution SHA-256',tampered.stdout+tampered.stderr)
 def test_private_scratch_rejects_symlinks_and_unsafe_permissions(self):
  import os
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)
   with patch.object(m.utility,'owned_path',return_value=p):
    scratch=m.ph_scratch(p);self.assertEqual(scratch.stat().st_mode&0o777,0o700)
    good={'TMPDIR':str(scratch),'MAVEN_OPTS':m.ph_maven_options(scratch)[0]};self.assertEqual(m.ph_verify_temporary_environment(p,good),scratch)
    for values in [dict(good,TMPDIR='/tmp'),dict(good,MAVEN_OPTS='-javaagent:unapproved'),{}]:
     with self.assertRaises(RuntimeError):m.ph_verify_temporary_environment(p,values)
    scratch.chmod(0o755)
    with self.assertRaises(RuntimeError):m.ph_scratch(p)
    scratch.rmdir();scratch.symlink_to(p,target_is_directory=True)
    with self.assertRaises(RuntimeError):m.ph_scratch(p)
 def test_temp_binding_preserves_jvm_and_filesystem_limits(self):
  import inspect
  scratch=Path('/tmp/cinenest-customer-credential-synthetic/tmp');opts,argline=m.ph_maven_options(scratch)
  self.assertEqual(opts,'-Xmx384m -XX:ActiveProcessorCount=2 -Djava.io.tmpdir='+str(scratch))
  self.assertEqual(argline,'-DargLine=-Xmx1024m -XX:ActiveProcessorCount=2 -Djava.io.tmpdir='+str(scratch))
  source=inspect.getsource(m.ph_stage);self.assertIn('ProtectSystem=strict',source);self.assertNotIn('PrivateTmp=',source);self.assertNotIn('ReadWritePaths=/tmp',source);self.assertIn('TMPDIR=str(scratch)',source)
  child=inspect.getsource(m.ph_app_env);self.assertIn('ph_verify_temporary_environment',child);guard=inspect.getsource(m.ph_verify_temporary_environment);self.assertIn("values.get('TMPDIR')!=str(scratch)",guard);self.assertIn("values.get('MAVEN_OPTS')!=ph_maven_options(scratch)[0]",guard)
 def test_readonly_wrapper_failure_is_distinguishable_and_redacted(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'log';p.write_text('mktemp: Read-only file system\ncannot create temp dir\nSECRET_MUST_NOT_ESCAPE\n')
   result=m.ph_failure_diagnostics('backend-toolchain',p,1)
   self.assertEqual(result['classification'],'ATTRIBUTED_FIXED_CODES');self.assertEqual(result['events'][0]['codes'],['FILESYSTEM_READ_ONLY']);self.assertEqual(result['events'][1]['codes'],['WRAPPER_TEMP_CREATION']);self.assertNotIn('SECRET_MUST',json.dumps(result))

class CorrectedToolingVerificationGuards(unittest.TestCase):
 def test_exact_new_request_keeps_all_consumed_authorities_closed(self):
  v=__import__('runpy').run_path(str(R/'knowledge/execution/validate_execution.py'));s=v['PH_RECORD'];q=json.loads(s['correctedToolingVerificationAttempt']['requestRaw'])
  self.assertEqual(q['baselineCommit'],'09506e73814f0dd024750dfe72aadb4f94655596');self.assertEqual(q['previousConsumedRunIds'],[48343723272,48446589825,48459225727]);self.assertEqual(q['attempts'],1);self.assertEqual(q['retries'],0)
  self.assertEqual(s['runtimeAttempt']['status'],'CLOSED_CONSUMED');self.assertEqual(s['toolingAttempt']['status'],'CLOSED_CONSUMED');self.assertEqual(s['correctedToolingVerificationAttempt']['status'],'CLOSED_CONSUMED')
 def test_missing_changed_expanded_or_consumed_verification_refused(self):
  import copy
  v=__import__('runpy').run_path(str(R/'knowledge/execution/validate_execution.py'))
  for key,value in [('status','UNAPPROVED'),('requestRaw','{}'),('requestSha256','0'*64),('attemptsConsumed',0),('mode','STAFF')]:
   record=copy.deepcopy(v['PH_RECORD']);record['correctedToolingVerificationAttempt'][key]=value;self.assertTrue(v['PH_errors'](record))
 def test_corrected_execution_code_identical_to_reviewed_baseline(self):
  import ast,subprocess
  old=subprocess.check_output(['git','show','09506e73814f0dd024750dfe72aadb4f94655596:scripts/verify-staff-oidc-e2e.py'],cwd=R,text=True);current=(R/'scripts/verify-staff-oidc-e2e.py').read_text()
  def functions(text):return {n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
  a,b=functions(old),functions(current)
  b=reviewed_legacy_relay_delta(b)
  for name in ['ph_scratch','ph_maven_options','ph_verify_temporary_environment','ph_stage','ph_app_env','ph_tooling_command','ph_tooling_prepare','ph_failure_diagnostics','ph_cleanup']:
   with self.subTest(name=name):self.assertEqual(a[name],b[name])

class StaffAfterToolingGuards(unittest.TestCase):
 def test_exact_owner_authority_and_qualified_history(self):
  v=__import__('runpy').run_path(str(R/'knowledge/execution/validate_execution.py'));s=v['PH_RECORD']
  self.assertNotEqual(s['staffE2EAfterToolingAttempt']['requestSha256'],m.PH_REQUEST)
  self.assertEqual(s['staffE2EAfterToolingAttempt']['ownerApproval'],'APPROVED')
  self.assertEqual(s['staffE2EAfterToolingAttempt']['status'],'CLOSED_CONSUMED')
  old=__import__('copy').deepcopy(s);old.pop('staffImageContextVerificationAttempt')
  with patch.object(m.runpy,'run_path',return_value={'PH_errors':lambda:[],'PH_RECORD':old}),self.assertRaisesRegex(RuntimeError,'consumed'):m.ph_admission()
  ready=__import__('copy').deepcopy(s);ready['staffImageContextVerificationAttempt'].update(status='READY',attemptsConsumed=0)
  with patch.object(m.runpy,'run_path',return_value={'PH_errors':lambda:[],'PH_RECORD':ready}):self.assertEqual(m.ph_admission(),ready)
  for key in ['runtimeAttempt','toolingAttempt','correctedToolingVerificationAttempt']:self.assertEqual(s[key]['status'],'CLOSED_CONSUMED')
 def test_missing_altered_consumed_and_unqualified_authority_rejected(self):
  import copy
  v=__import__('runpy').run_path(str(R/'knowledge/execution/validate_execution.py'))
  for key,value in [('status','BLOCKED'),('attemptsConsumed',0),('requestSha256','0'*64),('requestRaw','{}'),('ownerApproval','REQUESTED'),('ownerEvidenceSha256','0'*64),('qualifiedToolingRunId',0),('mode','TOOLING')]:
   bad=copy.deepcopy(v['PH_RECORD']);bad['staffE2EAfterToolingAttempt'][key]=value
   with self.subTest(key=key):self.assertTrue(v['PH_errors'](bad))
  bad=copy.deepcopy(v['PH_RECORD']);bad.pop('staffImageContextVerificationAttempt')
  with patch.object(m.runpy,'run_path',return_value={'PH_errors':lambda:[],'PH_RECORD':bad}):
   with self.assertRaises(RuntimeError):m.ph_admission()
  for key,value in [('id',0),('status','FAIL'),('cleanup','FAIL')]:
   bad=copy.deepcopy(v['PH_RECORD']);bad['qualification']['correctedToolingVerificationRun'][key]=value
   with patch.object(m.runpy,'run_path',return_value={'PH_errors':lambda:[],'PH_RECORD':bad}):
    with self.assertRaises(RuntimeError):m.ph_admission()
 def test_qualified_execution_functions_unchanged(self):
  import ast,subprocess
  old=subprocess.check_output(['git','show','7ad6f7ff95868dab2c1f5ce4d44fde75c87d7abd:scripts/verify-staff-oidc-e2e.py'],cwd=R,text=True);current=(R/'scripts/verify-staff-oidc-e2e.py').read_text()
  def functions(text):return {n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
  a,b=functions(old),functions(current)
  b=reviewed_legacy_relay_delta(b)
  for name in a.keys()-{'ph_request','ph_admission','ph_context','ph_budget','ph_history','ph_entry','ph_main','unit_environment','ph_container_limits'}:self.assertEqual(a[name],b[name],name)

class HostedImageContextRegression(unittest.TestCase):
 def test_actual_image_context_survives_supervisor_allowlist(self):
  import inspect
  source=inspect.getsource(m.ph_supervise)
  self.assertIn("'ImageOS','ImageVersion'",source)
  values={'ImageOS':'ubuntu22','ImageVersion':'20261207.385.1','GH_TOKEN':'secret','Authorization':'secret','ImageOs':'forged','UNKNOWN_MIXED':'unapproved'}
  result=m.unit_environment(values)
  self.assertEqual(result,['--setenv=ImageOS=ubuntu22','--setenv=ImageVersion=20261207.385.1'])
  copied={x[len('--setenv='):].split('=',1)[0]:x.split('=',2)[2] for x in result}
  facts={'memAvailableKiB':9000000,'apparmor':'Y'}
  with patch.dict(m.os.environ,copied,clear=True),patch.object(m,'native_resource_gate',return_value=facts.copy()):self.assertEqual(m.ph_resources()['imageOS'],'ubuntu22')
 def test_missing_wrong_image_and_disabled_apparmor_still_fail(self):
  for values,apparmor in [({},'Y'),({'ImageOS':'ubuntu24'},'Y'),({'ImageOS':'ubuntu22'},'N')]:
   with patch.dict(m.os.environ,values,clear=True),patch.object(m,'native_resource_gate',return_value={'memAvailableKiB':9000000,'apparmor':apparmor}),self.assertRaises(RuntimeError):m.ph_resources()
 def test_missing_image_reproduces_pre_fix_filter(self):
  import re
  old={k:v for k,v in {'ImageOS':'ubuntu22','ImageVersion':'20261207.385.1'}.items() if re.fullmatch('[A-Z][A-Z0-9_]*',k)}
  self.assertEqual(old,{})

class ImageVerificationAdmissionGuards(unittest.TestCase):
 def test_exact_new_authority_and_all_histories_preserved(self):
  import copy
  v=__import__('runpy').run_path(str(R/'knowledge/execution/validate_execution.py'));s=v['PH_RECORD']
  slot=s['staffImageContextVerificationAttempt'];self.assertEqual(slot['requestSha256'],m.PH_REQUEST);self.assertEqual(slot['previousStaffRunId'],48473392685)
  for key in ['runtimeAttempt','toolingAttempt','correctedToolingVerificationAttempt','staffE2EAfterToolingAttempt']:self.assertEqual(s[key]['status'],'CLOSED_CONSUMED')
  ready=copy.deepcopy(s);ready['staffImageContextVerificationAttempt'].update(status='READY',attemptsConsumed=0)
  with patch.object(m.runpy,'run_path',return_value={'PH_errors':lambda:[],'PH_RECORD':ready}):self.assertEqual(m.ph_admission(),ready)
 def test_missing_altered_or_consumed_authority_rejected(self):
  import copy
  v=__import__('runpy').run_path(str(R/'knowledge/execution/validate_execution.py'))
  for key,value in [('status','BLOCKED'),('requestSha256','0'*64),('requestRaw','{}'),('ownerApproval','REQUESTED'),('ownerEvidenceSha256','0'*64),('previousStaffRunId',0),('mode','TOOLING')]:
   bad=copy.deepcopy(v['PH_RECORD']);bad['staffImageContextVerificationAttempt'][key]=value
   with self.subTest(key=key):self.assertTrue(v['PH_errors'](bad))
  for slot in [{},{'status':'READY','requestSha256':'0'*64,'attemptsConsumed':0,'qualifiedToolingRunId':48464582666},{'status':'CLOSED_CONSUMED','requestSha256':m.PH_REQUEST,'attemptsConsumed':1,'qualifiedToolingRunId':48464582666}]:
   bad=copy.deepcopy(v['PH_RECORD']);bad['staffImageContextVerificationAttempt']=slot
   with patch.object(m.runpy,'run_path',return_value={'PH_errors':lambda:[],'PH_RECORD':bad}),self.assertRaises(RuntimeError):m.ph_admission()
 def test_all_reviewed_execution_functions_identical(self):
  import ast,subprocess
  old=subprocess.check_output(['git','show','3c78cc66650a6ae1f3088518129a28346dd745d5:scripts/verify-staff-oidc-e2e.py'],cwd=R,text=True);current=(R/'scripts/verify-staff-oidc-e2e.py').read_text()
  def functions(t):return {n.name:ast.get_source_segment(t,n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
  a,b=functions(old),functions(current)
  b=reviewed_legacy_relay_delta(b)
  for name in a.keys()-{'ph_request','ph_admission','ph_context','ph_budget','ph_history','ph_entry','ph_main','ph_container_limits'}:self.assertEqual(a[name],b[name],name)

class DatabaseEndpointDiagnosticsControls(unittest.TestCase):
 def sample(self):return {'State':{'Status':'running','Running':True,'ExitCode':0},'HostConfig':{'PortBindings':{'5432/tcp':[{'HostIp':'127.0.0.1','HostPort':''}]}},'NetworkSettings':{'Ports':{'5432/tcp':[{'HostIp':'127.0.0.1','HostPort':'32123'}]}}}
 def test_valid_running_loopback_mapping_accepted(self):
  d=m.ph_database_endpoint_diagnostics(self.sample(),{'Internal':True,'Driver':'bridge'});self.assertEqual(d['failureCodes'],[]);self.assertTrue(d['actualLoopbackBindingValid'])
 def test_missing_port_reproduces_failure_without_guessing_cause(self):
  c=self.sample();c['NetworkSettings']['Ports']={};d=m.ph_database_endpoint_diagnostics(c,{'Internal':True,'Driver':'bridge'})
  self.assertEqual(d['failureCodes'],['DB_LOOPBACK_BINDING_UNAVAILABLE']);self.assertFalse(d['actualPortKeyPresent']);self.assertTrue(d['configuredLoopbackPublish']);self.assertEqual(d['underlyingDockerCause'],'UNKNOWN')
 def test_missing_null_multiple_nonloopback_and_invalid_ports_fail_closed(self):
  import copy
  for bindings in [None,[],[{}],[{'HostIp':'0.0.0.0','HostPort':'32123'}],[{'HostIp':'127.0.0.1','HostPort':'0'}],[{'HostIp':'127.0.0.1','HostPort':'65536'}],[{'HostIp':'127.0.0.1','HostPort':'secret'}],[{'HostIp':'127.0.0.1','HostPort':'32123'}]*2]:
   c=self.sample();c['NetworkSettings']['Ports']['5432/tcp']=bindings
   with self.subTest(bindings=bindings):self.assertTrue(m.ph_database_endpoint_diagnostics(c,{'Internal':True})['failureCodes'])
 def test_stopped_oom_and_unknown_state_not_accepted(self):
  for state in [{'Status':'exited','Running':False,'ExitCode':1},{'Status':'running','Running':False},{'Status':'running','Running':True,'OOMKilled':True},{'Status':'secret','Running':True},{}]:
   c=self.sample();c['State']=state;self.assertTrue(m.ph_database_endpoint_diagnostics(c,{'Internal':True})['failureCodes'])
 def test_no_raw_state_errors_environment_or_credentials_escape(self):
  c=self.sample();c['State'].update(Error='private-secret',Status='private-secret',ExitCode='private-secret');c['Config']={'Env':['PASSWORD=private-secret']};c['NetworkSettings']['Ports']['5432/tcp']=[{'HostIp':'private-secret','HostPort':'private-secret'}]
  d=m.ph_database_endpoint_diagnostics(c,{'Internal':True,'Driver':'private-secret'});self.assertNotIn('private-secret',json.dumps(d));self.assertFalse(d['rawTextIncluded']);self.assertFalse(d['automaticRetry'])
 def test_existing_resource_and_internal_network_guards_preserved_exactly(self):
  import ast,subprocess
  old=subprocess.check_output(['git','show','7456ce68f3f39fdc96088afb26e210674817ccdd:scripts/verify-staff-oidc-e2e.py'],cwd=R,text=True)
  node=next(n for n in ast.parse(old).body if isinstance(n,ast.FunctionDef) and n.name=='ph_container_limits');before=ast.get_source_segment(old,node)
  import inspect
  after=inspect.getsource(m.ph_container_limits).replace("    if PH_ACTIVE_RELAY is not None:\n        PH_ACTIVE_RELAY.authorize(path);PH_ACTIVE_RELAY.network=info\n        relay_validate_target(container,info,json.loads((path/'ownership.json').read_text()),ref)\n        return\n",'');self.assertEqual(after.split('    diagnostic=')[0].rstrip(),before.rstrip());self.assertIn("utility.private_json(path/'postgres-http-chromium-failure.json',diagnostic)",after);self.assertIn("raise RuntimeError('Hosted database loopback endpoint unavailable')",after)

class DatabaseOnlyAdmissionControls(unittest.TestCase):
 def test_db_only_exact_owner_and_preserved_consumed_slots(self):
  import copy,runpy
  v=runpy.run_path(str(R/'knowledge/execution/validate_execution.py'));state=v['PH_RECORD'];slot=state['databaseProjectionVerificationAttempt']
  self.assertEqual(slot['requestSha256'],m.PDB_REQUEST);self.assertEqual(slot['ownerApproval'],'APPROVED')
  for k in ['runtimeAttempt','toolingAttempt','correctedToolingVerificationAttempt','staffE2EAfterToolingAttempt','staffImageContextVerificationAttempt','databaseEndpointDiagnosticAttempt','databaseEndpointSuccessorAttempt']:self.assertEqual(state[k]['status'],'CLOSED_CONSUMED')
  good=copy.deepcopy(state);good['databaseProjectionVerificationAttempt'].update(status='READY',attemptsConsumed=0);good['qualification']['databaseEndpointDiagnosticPreparation']={'result':'PASS','securityReview':'PASS'}
  with patch.dict(m.os.environ,{'CINENEST_PART1_DB_ONLY':'true'}),patch.object(m.runpy,'run_path',return_value={'PH_errors':lambda:[],'PH_RECORD':good}):self.assertEqual(m.ph_admission(),good)
 def test_db_missing_changed_consumed_or_unqualified_authority_refused(self):
  import copy,runpy
  state=runpy.run_path(str(R/'knowledge/execution/validate_execution.py'))['PH_RECORD']
  for field,value in [('status','REQUESTED'),('requestSha256','0'*64),('attemptsConsumed',1),('mode','STAFF')]:
   bad=copy.deepcopy(state);bad['databaseProjectionVerificationAttempt'][field]=value
   with patch.dict(m.os.environ,{'CINENEST_PART1_DB_ONLY':'true'}),patch.object(m.runpy,'run_path',return_value={'PH_errors':lambda:[],'PH_RECORD':bad}),self.assertRaises(RuntimeError):m.ph_admission()
  bad=copy.deepcopy(state);bad['qualification']['databaseEndpointDiagnosticPreparation']={'result':'PASS','securityReview':'FAIL'}
  with patch.dict(m.os.environ,{'CINENEST_PART1_DB_ONLY':'true'}),patch.object(m.runpy,'run_path',return_value={'PH_errors':lambda:[],'PH_RECORD':bad}),self.assertRaises(RuntimeError):m.ph_admission()
 def test_db_mode_cannot_launch_staff_tooling_browser_or_sql(self):
  with patch.dict(m.os.environ,{'CINENEST_PART1_DB_ONLY':'true'}),patch.object(m,'ph_context'),patch.object(m,'ph_configure') as app,patch.object(m.utility,'execute') as execute:
   for args in [['--part1-hosted-tools'],['--part1-hosted-prepare'],['--part1-hosted-execute'],['--part1-hosted-browser-broker'],['--part1-hosted-inside','execute','/tmp/x']]:
    with self.assertRaises(RuntimeError):m.ph_main(args)
   app.assert_not_called();execute.assert_not_called()
 def test_default_and_conflicting_modes_fail_closed(self):
  with patch.dict(m.os.environ,{},clear=True):self.assertFalse(m.ph_db_only());self.assertEqual(m.ph_request(),m.PH_REQUEST)
  e=Part1HostedSuccessorGuards().good();e.update(CINENEST_PART1_DB_ONLY='true',CINENEST_PART1_TOOLING_ONLY='true')
  with self.assertRaises(RuntimeError):m.ph_context(e,'a'*40)
 def test_db_budget_is_tighter_and_cleanup_remains_available(self):
  state={'createdAtEpoch':0,'dbStartedEpoch':0}
  with patch.dict(m.os.environ,{'CINENEST_PART1_DB_ONLY':'true'}),patch.object(m.time,'time',return_value=500),patch.object(m,'ph_state',return_value=state),patch.object(m,'PH_ORIGINAL_RUN',return_value='ok'):
   self.assertEqual(m.ph_budget(state),580)
   with self.assertRaises(RuntimeError):m.pdb_run(['docker','version'])
   self.assertEqual(m.pdb_cleanup_run(['docker','ps']), 'ok')
 def test_exact_ninth_dispatch_history_and_replay_refusal(self):
  old=[(48343723272,'81219eaee4f51e338a474bb71e3864d87cdf44e8','failure'),(48446589825,'00d48f9ac59b042024fb08143c339e95b0cd4d34','failure'),(48459225727,'19978cd07e3f072e65476e709d5dc5e786a995b3','failure'),(48464582666,'3bbab9e9318656a52e0ec6d1a2f107b0db7ebe53','success'),(48473392685,'2368f53a65c1e44e9c9143ec09a1e53b816a7704','failure'),(48478963143,'7456ce68f3f39fdc96088afb26e210674817ccdd','failure'),(48486981713,'cb3cacbe7781f0e261f4b13818989e4a6931fbbc','failure'),(48495930579,'e60871b9d8877cb247e9c934c040eed9eccc733b','failure'),(12345,'a'*40,None)]
  rows=[{'id':i,'head_sha':h,'conclusion':c,'head_branch':m.PH_BRANCH} for i,h,c in old]
  with patch.dict(m.os.environ,{'CINENEST_PART1_DB_ONLY':'true'}):
   m.ph_history({'total_count':9,'workflow_runs':rows},'12345','a'*40)
   for bad in [rows[:-1],rows+rows[-1:],rows[:-1]+[dict(rows[-1],head_sha='b'*40)]]:
    with self.assertRaises(RuntimeError):m.ph_history({'total_count':len(bad),'workflow_runs':bad},'12345','a'*40)
 def test_operation_limits_are_durable_and_no_fourth_inspection(self):
  state={'dbCounts':{}}
  with patch.object(m,'ph_state',return_value=state),patch.object(m,'ph_save'):
   for _ in range(3):m.pdb_count('containerInspections',3)
   with self.assertRaises(RuntimeError):m.pdb_count('containerInspections',3)
   self.assertEqual(state['dbCounts']['containerInspections'],3)
 def test_original_entrypoint_and_resource_contract_retained(self):
  import ast
  tree=ast.parse((R/'scripts/verify-customer-credential.py').read_text());execute=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='execute')
  entry=next(n for n in ast.walk(execute) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='entry' for t in n.targets));self.assertEqual(m.PDB_ENTRY,ast.literal_eval(entry.value))
  cmd=m.pdb_command(Path('/tmp/owned'),Path('/tmp/owned/tls'),{'name':'owned','owner':'synthetic'})
  for value in ['--pull=never','--cpus=1','--memory=1g','--memory-swap=1g','--pids-limit=128','--shm-size=16m','127.0.0.1::5432',m.utility.IMAGE]:self.assertIn(value,cmd)
  self.assertNotIn('--privileged',cmd);self.assertNotIn('--rm',cmd);self.assertNotIn('synthetic-password',str(cmd))
 def test_projection_and_log_filter_never_publish_secrets(self):
  for value in ['.Config.Env','.State.Error','.State.Health.Log']:self.assertNotIn(value,m.pdb_projection())
  self.assertEqual(m.pdb_log_codes('private-secret-token arbitrary exception'),[])
  self.assertEqual(m.pdb_log_codes("cp: cannot stat '/run/input-tls/server.key': No such file private-secret"),['TLS_INPUT_MISSING'])
  self.assertNotIn('private-secret',json.dumps(m.pdb_log_codes('FATAL: private-secret')))
 def test_docker_version_requires_actual_numeric_identity(self):
  good={k:{'Version':'29.1.0','Arch':'amd64','ApiVersion':'1.52'} for k in ['Client','Server']}
  self.assertEqual(m.pdb_version(json.dumps(good))['server']['version'],'29.1.0')
  good['Server']['Version']='secret'
  with self.assertRaises(RuntimeError):m.pdb_version(json.dumps(good))
 def test_failure_output_is_sanitized_and_nonzero(self):
  import io,contextlib
  out=io.StringIO()
  with patch.object(m,'pdb_diagnose',side_effect=RuntimeError('private-secret')),patch.object(m,'PH_STATE',Path('/missing/cinenest-db-state')),contextlib.redirect_stdout(out):self.assertEqual(m.pdb_main(['--part1-hosted-diagnose']),1)
  self.assertNotIn('private-secret',out.getvalue());self.assertIn('RuntimeError',out.getvalue())
 def test_reviewed_staff_execution_functions_unchanged(self):
  import ast,subprocess
  old=subprocess.check_output(['git','show','f156ada9219027517d9b99a4e8a7b6cbe0aa41d0:scripts/verify-staff-oidc-e2e.py'],cwd=R,text=True);new=(R/'scripts/verify-staff-oidc-e2e.py').read_text()
  def fs(t):return {n.name:ast.get_source_segment(t,n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
  a,b=fs(old),fs(new)
  b=reviewed_combined_binding_delta(b)
  b['ph_container_limits']=b['ph_container_limits'].replace("    if PH_ACTIVE_RELAY is not None:\n        PH_ACTIVE_RELAY.authorize(path);PH_ACTIVE_RELAY.network=info\n        relay_validate_target(container,info,json.loads((path/'ownership.json').read_text()),ref)\n        return\n",'')
  b['ph_cleanup_resources']=b['ph_cleanup_resources'].replace(';relay_stop(path);ref=', ';ref=')
  b['ph_cleanup']=b['ph_cleanup'].replace("'relay':relay_diagnostics(path),",'')
  b['tls_readiness']=b['tls_readiness'].replace("    if PH_ACTIVE_RELAY is not None:\n        PH_ACTIVE_RELAY.authorize(evidence)\n        config=json.loads((evidence/'database-ownership.json').read_text());port=int(config['port'])\n        if config.get('transport')!='EXPLICIT_TEST_ADAPTER' or not 1<=port<=65535:raise RuntimeError('Relay TLS endpoint evidence differs')\n        valid=pdb_tls(port,evidence/'tls/ca.crt','localhost')\n        if valid!='PASS':raise RuntimeError('Relay TLS validation failed')\n        invalid=pdb_tls(port,evidence/'tls/ca.crt','unapproved.invalid')\n        if valid!='PASS' or invalid!='CERTIFICATE_REJECTED':raise RuntimeError('Relay TLS or hostname negative control failed')\n        utility.private_json(evidence/'tls-readiness.json',{'status':'PASS','certificateAndHostnameVerified':True,'invalidHostnameRejected':True,'sqlExecuted':False,'plaintextFallback':False,'automaticRetry':False});return\n",'')
  for name in a.keys()-{'ph_request','ph_admission','ph_context','ph_budget','ph_history','ph_entry','ph_main'}:self.assertEqual(a[name],b[name],name)

class DatabaseOnlyIntegrationControls(unittest.TestCase):
 def fixture(self,path):
  owner={'owner':'o','name':'owned'};(path/'ownership.json').write_text(json.dumps(owner));(path/'state.json').write_text('{}')
  network={'Id':'n'*64,'Name':'owned-isolated','Internal':True,'Driver':'bridge','Labels':{'cinenest.part1-network-owner':'o'},'Containers':{}}
  container={'Id':'c'*64,'Name':'/owned','Config':{'Image':m.utility.IMAGE,'Labels':{m.utility.LABEL:'o'},'ExposedPorts':{'5432/tcp':{}}},'State':{'Status':'running','Running':True,'ExitCode':0,'HealthStatus':None},'HostConfig':{'NanoCpus':10**9,'Memory':2**30,'MemorySwap':2**30,'PidsLimit':128,'ShmSize':16*1024**2,'Tmpfs':{'/var/lib/postgresql':'rw,size=496m'},'CgroupParent':'cinenest-part1-12345.slice','Privileged':False,'RestartPolicy':{'Name':'no'},'NetworkMode':'owned-isolated','PortBindings':{'5432/tcp':[{'HostIp':'127.0.0.1','HostPort':''}]}},'NetworkSettings':{'Ports':{'5432/tcp':[{'HostIp':'127.0.0.1','HostPort':'32123'}]},'Networks':{'owned-isolated':{}},'SandboxID':'a'*64}}
  state={'requestSha256':m.PDB_REQUEST,'createdAtEpoch':m.time.time(),'path':str(path),'runId':'12345','sha':'a'*40,'dbCounts':{},'initialImages':{m.utility.IMAGE:True}}
  return state,network,container
 def run_fixture(self,path,failed=False):
  import contextlib,io
  state,network,container=self.fixture(path)
  if failed:container['State'].update(Status='exited',Running=False,ExitCode=1);container['NetworkSettings']['Ports']={}
  def run(args,**kw):
   if args[:2]==['docker','version']:return json.dumps({k:{'Version':'29.1.0','Arch':'amd64','ApiVersion':'1.52'} for k in ['Client','Server']})
   if args[:3]==['docker','network','inspect']:return json.dumps([network])
   if args[:3]==['docker','container','inspect']:return json.dumps(container)
   raise AssertionError('Unadmitted diagnostic command')
  def create(args,**kw):(path/'isolated-network.json').write_text(json.dumps({'id':network['Id']}));return container['Id']
  def certs(p,env):(p/'tls').mkdir();return p/'tls'
  def logs(p,identifier):m.pdb_count('containerLogReads',1);return {'classes':['TLS_INPUT_MISSING'] if failed else ['POSTGRES_READY'],'boundedBytes':0,'rawTextIncluded':False}
  with contextlib.ExitStack() as stack:
   for name,value in [('ph_state',state),('ph_resources',{'memAvailableKiB':9000000}),('hosted_pull','sha256:fixture')]:stack.enter_context(patch.object(m,name,return_value=value))
   stack.enter_context(patch.object(m,'ph_save',side_effect=lambda d:state.update(d)));stack.enter_context(patch.object(m.utility,'owned_path',return_value=path));stack.enter_context(patch.object(m,'pdb_run',side_effect=run));stack.enter_context(patch.object(m,'ph_run',side_effect=create));stack.enter_context(patch.object(m,'certificates',side_effect=certs));stack.enter_context(patch.object(m,'pdb_logs',side_effect=logs));stack.enter_context(patch.object(m.time,'sleep'))
   stack.enter_context(patch.dict(m.os.environ,{'GITHUB_RUN_ID':'12345','CINENEST_PART1_DB_ONLY':'true'}));probe=stack.enter_context(patch.object(m.subprocess,'run',return_value=type('Probe',(),{'returncode':0})()));tls=stack.enter_context(patch.object(m,'pdb_tls',side_effect=['PASS','CERTIFICATE_REJECTED']));app=stack.enter_context(patch.object(m.utility,'execute'));stack.enter_context(contextlib.redirect_stdout(io.StringIO()));m.pdb_diagnose();app.assert_not_called()
   if failed:probe.assert_not_called();tls.assert_not_called()
  return state
 def test_successful_db_only_flow_has_no_application_or_sql(self):
  with tempfile.TemporaryDirectory() as t:
   s=self.run_fixture(Path(t));self.assertEqual(s['dbResult']['endpointDiscovery'],'PASS');self.assertEqual(s['dbResult']['tls'],'PASS');self.assertEqual(s['dbResult']['invalidHostname'],'CERTIFICATE_REJECTED');self.assertFalse(s['dbResult']['sqlExecuted']);self.assertEqual(s['dbCounts']['containerInspections'],2);self.assertEqual(s['dbCounts']['tlsConnections'],2);self.assertEqual(s['dbContainerId'],'c'*64);self.assertEqual(s['dbNetworkId'],'n'*64)
 def test_failed_startup_retains_actual_state_and_fixed_cause_no_tls_or_app(self):
  with tempfile.TemporaryDirectory() as t:
   s=self.run_fixture(Path(t),True);self.assertEqual(s['dbResult']['containerStartup'],'FAIL');self.assertEqual(s['dbResult']['cause'],'VERIFIED_TLS_INPUT_FILES_MISSING_DURING_CONTAINER_ENTRYPOINT');self.assertEqual(s['dbResult']['endpointDiscovery'],'FAIL');self.assertEqual(s['dbResult']['staff'],'NOT_RUN')
 def test_cleanup_is_owned_bounded_and_idempotent(self):
  import contextlib,io
  with tempfile.TemporaryDirectory() as t:
   path=Path(t);state,network,container=self.fixture(path);(path/'isolated-network.json').write_text(json.dumps({'id':network['Id']}));(path/'tls').mkdir();(path/'db-startup-private.log').write_text('synthetic-private')
   state.update(dbConsumed=True,dbCreationReserved=True,dbContainerId=container['Id'],dbCounts={'containerInspections':2,'networkInspections':1})
   def command(args,**kw):
    if args[:3]==['docker','container','inspect']:return json.dumps(container)
    if args[:3]==['docker','network','inspect']:return json.dumps([network])
    return ''
   with patch.object(m,'PH_STATE',path/'state.json'),patch.object(m,'ph_state',return_value=state),patch.object(m,'ph_save',side_effect=lambda d:state.update(d)),patch.object(m.utility,'owned_path',return_value=path),patch.object(m,'pdb_cleanup_run',side_effect=command) as calls,patch.dict(m.os.environ,{'GITHUB_STEP_SUMMARY':''}),contextlib.redirect_stdout(io.StringIO()):
    m.pdb_cleanup();n=calls.call_count;m.pdb_cleanup();self.assertEqual(calls.call_count,n)
   self.assertEqual(state['cleanup'],'PASS');self.assertEqual(state['dbCounts']['containerInspections'],3);self.assertEqual(state['dbCounts']['networkInspections'],2);self.assertFalse((path/'tls').exists());self.assertFalse((path/'db-startup-private.log').exists())
 def test_workflow_has_no_application_dependency_or_artifact_steps(self):
  import yaml
  workflow=yaml.safe_load((R/'.github/workflows/foundation.yml').read_text());job=workflow['jobs']['part1-db-only'];self.assertEqual(job['timeout-minutes'],20);self.assertEqual(job['runs-on'],'ubuntu-22.04');self.assertEqual(job['permissions'],{'contents':'read','actions':'read'})
  commands=[step['run'] for step in job['steps'] if 'run' in step];self.assertEqual(len(commands),3)
  for command,phase in zip(commands,['source','diagnose','cleanup']):self.assertEqual(command,'python3 -B scripts/verify-staff-oidc-e2e.py --part1-hosted-entry '+phase)
  self.assertEqual(job['steps'][-1]['if'],'always()')
  for name,other in workflow['jobs'].items():
   if name!='part1-db-only':self.assertIn('inputs.part1_db_only',other['if'])

class DatabaseOnlySecurityControls(unittest.TestCase):
 def test_startup_log_read_is_byte_bounded_private_and_sanitized(self):
  import subprocess,stat
  real=m.subprocess.Popen
  def synthetic(args,**kw):return real([__import__('sys').executable,'-c',"import os;os.write(1,b'database system is ready to accept connections synthetic-private '+b'x'*70000)"],stdout=kw['stdout'],stderr=kw['stderr'])
  with tempfile.TemporaryDirectory() as t,patch.object(m.subprocess,'Popen',side_effect=synthetic),patch.object(m,'pdb_count') as count:
   path=Path(t);result=m.pdb_logs(path,'c'*64);self.assertLessEqual(result['boundedBytes'],65536);self.assertEqual(stat.S_IMODE((path/'db-startup-private.log').stat().st_mode),0o600);self.assertLessEqual((path/'db-startup-private.log').stat().st_size,65536);self.assertNotIn('synthetic-private',json.dumps(result));count.assert_called_once_with('containerLogReads',1)
 def test_foreign_cleanup_never_stops_or_removes_resources(self):
  import io,contextlib
  with tempfile.TemporaryDirectory() as t:
   path=Path(t);state,network,container=DatabaseOnlyIntegrationControls().fixture(path);container['Config']['Labels'][m.utility.LABEL]='foreign';state.update(dbCreationReserved=True,dbContainerId=container['Id'])
   with patch.object(m,'PH_STATE',path/'state.json'),patch.object(m,'ph_state',return_value=state),patch.object(m,'ph_save'),patch.object(m.utility,'owned_path',return_value=path),patch.object(m,'pdb_cleanup_run',return_value=json.dumps(container)) as calls,contextlib.redirect_stdout(io.StringIO()),self.assertRaises(RuntimeError):m.pdb_cleanup()
   self.assertEqual(state['cleanup'],'FAIL');self.assertEqual(calls.call_count,1);self.assertEqual(calls.call_args.args[0][:3],['docker','container','inspect'])
 def test_tls_certificate_rejection_has_no_plaintext_or_validation_fallback(self):
  import ssl,struct
  class Plain:
   def __enter__(self):return self
   def __exit__(self,*args):pass
   def sendall(self,data):self.sent=data
   def recv(self,n):return b'S'
  class Context:
   check_hostname=True;verify_mode=ssl.CERT_REQUIRED
   def wrap_socket(self,*args,**kwargs):raise ssl.SSLCertVerificationError('synthetic-private')
  plain=Plain();context=Context()
  with patch('socket.create_connection',return_value=plain),patch('ssl.create_default_context',return_value=context) as factory:
   self.assertEqual(m.pdb_tls(32123,Path('/tmp/synthetic-ca'),'bad.invalid'),'CERTIFICATE_REJECTED')
  self.assertTrue(context.check_hostname);self.assertEqual(context.verify_mode,ssl.CERT_REQUIRED);self.assertEqual(plain.sent,struct.pack('!II',8,80877103));factory.assert_called_once_with(cafile='/tmp/synthetic-ca')

class DatabaseOnlyEntrypointControls(unittest.TestCase):
 def routing_fixture(self,phases,fail=False,bad_memory=False):
  import contextlib,io,types
  active={'phase':None};messages=[];original=Path.read_text
  def text(path,*args,**kwargs):
   name=str(path)
   if name=='/proc/self/cgroup':return '0::/system.slice/cinenest-part1-12345.slice/cinenest-part1-parent-12345-'+active['phase']+'.service'
   if name.endswith('/cpu.max'):return '400000 100000'
   if name.endswith('/memory.max'):return str(7*1024**3 if bad_memory else 8*1024**3)
   if name.endswith('/memory.swap.max'):return '0'
   return original(path,*args,**kwargs)
  def transport(args,**kwargs):
   phase=args[-1];active['phase']=phase;values=json.loads(kwargs['input']);messages.append((phase,values,args))
   self.assertEqual(args[-2],'--part1-hosted-receive')
   with patch.object(m.sys,'stdin',types.SimpleNamespace(buffer=io.BytesIO(kwargs['input']))):code=m.ph_receive(phase)
   return types.SimpleNamespace(returncode=code)
  env=Part1HostedSuccessorGuards().good();env.update(CINENEST_PART1_DB_ONLY='true',CINENEST_PART1_HOSTED_REQUEST=m.PDB_REQUEST,GH_TOKEN='synthetic-private')
  with contextlib.ExitStack() as stack:
   stack.enter_context(patch.dict(m.os.environ,env,clear=True));stack.enter_context(patch.object(m,'ph_context',return_value={}));stack.enter_context(patch.object(m,'PH_STATE',Path('/missing/cinenest-db-entry-state')));stack.enter_context(patch.object(Path,'read_text',text));stack.enter_context(patch.object(m.subprocess,'run',side_effect=transport));stack.enter_context(patch.object(m.utility,'run',return_value=''));app=stack.enter_context(patch.object(m.utility,'execute'));source=stack.enter_context(patch.object(m,'ph_source'));diagnose=stack.enter_context(patch.object(m,'pdb_diagnose',side_effect=RuntimeError('synthetic-private') if fail else None));cleanup=stack.enter_context(patch.object(m,'pdb_cleanup'));out=io.StringIO();stack.enter_context(contextlib.redirect_stdout(out))
   if fail or bad_memory:
    with self.assertRaises(RuntimeError):m.ph_entry(phases[0])
   else:
    for phase in phases:self.assertEqual(m.ph_entry(phase),0)
   app.assert_not_called();self.assertNotIn('synthetic-private',out.getvalue())
   counts=(source.call_count,diagnose.call_count,cleanup.call_count)
  return messages,counts
 def test_actual_entry_receiver_main_routes_every_approved_db_phase(self):
  messages,counts=self.routing_fixture(['source','diagnose','cleanup']);self.assertEqual(counts,(1,1,1))
  for phase,values,args in messages:
   self.assertEqual(values['CINENEST_PART1_DB_ONLY'],'true');self.assertEqual(values['CINENEST_PART1_HOSTED_REQUEST'],m.PDB_REQUEST);self.assertIn('--property=RuntimeMaxSec=1200',args)
   if phase!='source':self.assertNotIn('GH_TOKEN',values)
 def test_new_diagnostic_phase_is_not_available_to_staff_authority(self):
  for db,phase in [('false','diagnose'),('true','execute'),('true','prepare'),('true','tools')]:
   with patch.dict(m.os.environ,{'CINENEST_PART1_DB_ONLY':db}),patch.object(m.subprocess,'run') as child,self.assertRaises(RuntimeError):m.ph_entry(phase)
   child.assert_not_called()
 def test_actual_receiver_resource_mismatch_stops_before_diagnostic(self):
  _,counts=self.routing_fixture(['diagnose'],bad_memory=True);self.assertEqual(counts,(0,0,0))
 def test_diagnostic_failure_propagates_through_entry_without_secret(self):
  _,counts=self.routing_fixture(['diagnose'],fail=True);self.assertEqual(counts,(0,1,0))

class DatabaseOnlyFailureCodeControls(unittest.TestCase):
 def test_distinct_safe_codes_without_exception_body_output(self):
  self.assertEqual(m.pdb_failure_code(RuntimeError('DB diagnostic Docker identity unavailable')),'DOCKER_IDENTITY_UNAVAILABLE')
  self.assertEqual(m.pdb_failure_code(RuntimeError('Actual available RAM below8GiB')),'MEMORY_FLOOR')
  self.assertEqual(m.pdb_failure_code(RuntimeError('DB diagnostic network isolation or ownership differs')),'NETWORK_ISOLATION')
  self.assertEqual(m.pdb_failure_code(RuntimeError('private-secret')),'UNCLASSIFIED_SAFE_STOP')
  self.assertNotIn('private-secret',m.pdb_failure_code(RuntimeError('private-secret')))

class DatabaseOnlyBindingSuccessorControls(unittest.TestCase):
 def test_amendment_preserves_every_unaffected_function(self):
  import ast,subprocess
  old=subprocess.check_output(['git','show','66db72aa8b50cbfbbb2c9fc1526599f7c802481a:scripts/verify-staff-oidc-e2e.py'],cwd=R,text=True);new=(R/'scripts/verify-staff-oidc-e2e.py').read_text()
  def functions(t):return {n.name:ast.get_source_segment(t,n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
  a,b=functions(old),functions(new)
  b=reviewed_legacy_relay_delta(b)
  added={'relay_selected','relay_execute','relay_authority','relay_validate_target','relay_pump','relay_description','relay_require_absent','relay_wait_database','relay_password_checks','relay_unit_arguments','relay_verify_unit','relay_child','relay_child_authority','relay_read_record','digest_bytes','relay_read_target','relay_serve','relay_child_entry','relay_stop','relay_failure_code','relay_diagnostics','ph_combined_mode','ph_combined_history','ph_combined_ci','relay_limits','relay_database_diagnostics','relay_launch_diagnostics','relay_unit_failure_facts'}
  self.assertEqual(set(b),set(a)|added)
  b['tls_readiness']=b['tls_readiness'].replace("    if PH_ACTIVE_RELAY is not None:\n        PH_ACTIVE_RELAY.authorize(evidence)\n        config=json.loads((evidence/'database-ownership.json').read_text());port=int(config['port'])\n        if config.get('transport')!='EXPLICIT_TEST_ADAPTER' or not 1<=port<=65535:raise RuntimeError('Relay TLS endpoint evidence differs')\n        valid=pdb_tls(port,evidence/'tls/ca.crt','localhost')\n        if valid!='PASS':raise RuntimeError('Relay TLS validation failed')\n        invalid=pdb_tls(port,evidence/'tls/ca.crt','unapproved.invalid')\n        if valid!='PASS' or invalid!='CERTIFICATE_REJECTED':raise RuntimeError('Relay TLS or hostname negative control failed')\n        utility.private_json(evidence/'tls-readiness.json',{'status':'PASS','certificateAndHostnameVerified':True,'invalidHostnameRejected':True,'sqlExecuted':False,'plaintextFallback':False,'automaticRetry':False});return\n",'')
  for name in set(a)-{'ph_main','ph_container_limits','ph_cleanup_resources','ph_cleanup','pdb_diagnose','pdb_cleanup','pdb_failure_code'}:self.assertEqual(a[name],b[name],name)
 def test_workflow_changes_only_request_and_concurrency_binding(self):
  import subprocess
  old=subprocess.check_output(['git','show','dba72f3ba5f535fba2ea740f2565f762be194127:.github/workflows/foundation.yml'],cwd=R,text=True);new=(R/'.github/workflows/foundation.yml').read_text()
  normalized=new.replace('          package-manager-cache: false\n','').replace(m.RELAY_RUNTIME_REQUEST,m.PH_REQUEST).replace('part1-staff-hosted-9e0966f0','part1-staff-hosted-2371c365').replace('          python3 -B scripts/test-staff-oidc-e2e.py SecureRelayOfflineControls SecureRelaySocketControls SecureRelayDatabaseControls CombinedTransportAdmissionControls\n','').replace('          python3 -B scripts/test-customer-credential.py\n','').replace('          python3 -B scripts/test-staff-oidc-e2e.py DockerProjectionOfflineControls\n','').replace(m.PDB_REQUEST,'9475b8edf005c91159e421ef2aeb6e0ad1ac897652bde31e5bb262e90e5d418e').replace('part1-db-only-b6b77251','part1-db-only-9475b8ed');self.assertEqual(old,normalized)
 def test_successor_integrity_and_predecessor_rearming_rejected(self):
  import copy,runpy
  v=runpy.run_path(str(R/'knowledge/execution/validate_execution.py'));state=v['PH_RECORD'];self.assertEqual(state['databaseProjectionVerificationAttempt']['requestSha256'],m.PDB_REQUEST);self.assertEqual(state['databaseEndpointDiagnosticAttempt']['status'],'CLOSED_CONSUMED')
  for field,value in [('status','UNAPPROVED'),('requestRaw','{}'),('requestSha256','0'*64),('ownerApproval','REQUESTED'),('ownerEvidenceSha256','0'*64),('mode','STAFF')]:
   bad=copy.deepcopy(state);bad['databaseProjectionVerificationAttempt'][field]=value
   with self.subTest(field=field):self.assertTrue(v['PH_errors'](bad))
  bad=copy.deepcopy(state);bad['databaseEndpointDiagnosticAttempt'].update(status='READY',attemptsConsumed=0);self.assertTrue(v['PH_errors'](bad))

class DockerProjectionOfflineControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  import shutil,subprocess
  if not shutil.which('docker'):raise AssertionError('Existing Docker CLI required for offline formatter contract')
  print('OFFLINE_FORMATTER_CLIENT='+subprocess.check_output(['docker','--version'],text=True).strip()+';realDaemonRequests=0')
 def fixture_data(self):
  return {'Id':'c'*64,'Name':'/owned','Config':{'Image':m.utility.IMAGE,'Labels':{m.utility.LABEL:'synthetic'},'ExposedPorts':{'5432/tcp':{}},'Env':['PASSWORD=synthetic-private']},'State':{'Status':'running','Running':True,'ExitCode':0,'OOMKilled':False,'Dead':False,'Restarting':False,'Error':'synthetic-private'},'HostConfig':{'NanoCpus':10**9,'Memory':2**30,'MemorySwap':2**30,'PidsLimit':128,'ShmSize':16*1024**2,'Tmpfs':{},'CgroupParent':'synthetic.slice','Privileged':False,'RestartPolicy':{'Name':'no'},'NetworkMode':'synthetic','PortBindings':{'5432/tcp':[{'HostIp':'127.0.0.1','HostPort':''}]}},'NetworkSettings':{'SandboxID':'a'*64,'Ports':{'5432/tcp':[{'HostIp':'127.0.0.1','HostPort':'32123'}]},'Networks':{'synthetic':{}}}}
 def replay(self,data,projection):
  import socketserver,http.server,threading,os,subprocess
  with tempfile.TemporaryDirectory(prefix='cn-format-') as t:
   path=Path(t);requests=[]
   class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_HEAD(self):
     requests.append(('HEAD',self.path));self.send_response(200);self.send_header('Api-Version','1.48');self.send_header('OSType','linux');self.send_header('Content-Length','0');self.end_headers()
    def do_GET(self):
     requests.append(('GET',self.path))
     valid=self.path.endswith('/containers/owned/json') or self.path.endswith('/_ping')
     body=(b'OK' if self.path.endswith('/_ping') else json.dumps(data).encode()) if valid else b'{}'
     self.send_response(200 if valid else 404);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
   server=socketserver.UnixStreamServer(str(path/'fixture.sock'),Handler);os.chmod(path/'fixture.sock',0o600);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();(path/'config').mkdir()
   env={k:os.environ[k] for k in ['PATH','LANG','LC_ALL'] if k in os.environ};env.update(DOCKER_HOST='unix://'+str(path/'fixture.sock'),DOCKER_CONFIG=str(path/'config'),DOCKER_API_VERSION='1.48')
   try:process=subprocess.run(['docker','container','inspect','owned','--format',projection],capture_output=True,text=True,env=env,timeout=10)
   finally:server.shutdown();server.server_close();thread.join(timeout=3)
   self.assertFalse(thread.is_alive());self.assertTrue(requests);self.assertTrue(all(method in ['HEAD','GET'] for method,_ in requests));self.assertTrue(all(url.endswith('/_ping') or url.endswith('/containers/owned/json') for _,url in requests))
   return process
 def test_actual_cli_projects_optional_health_and_network_data_as_valid_json(self):
  import copy
  for variant in ['no-health','health','stopped']:
   data=copy.deepcopy(self.fixture_data())
   if variant=='health':data['State']['Health']={'Status':'healthy','Log':[{'Output':'synthetic-private'}]}
   if variant=='stopped':data['State'].update(Status='exited',Running=False);data['NetworkSettings'].pop('SandboxID');data['NetworkSettings']['Ports']={};data['Config'].pop('ExposedPorts')
   with self.subTest(variant=variant):
    p=self.replay(data,m.pdb_projection());self.assertEqual(p.returncode,0);d=json.loads(p.stdout);self.assertEqual(d['Id'],data['Id']);self.assertEqual(d['State']['Running'],data['State']['Running']);self.assertEqual(d['State']['HealthStatus'],'healthy' if variant=='health' else None);self.assertNotIn('synthetic-private',p.stdout)
 def test_cleanup_projection_does_not_depend_on_health_or_network_metadata(self):
  data={'Id':'c'*64,'Name':'/owned','Config':{'Labels':{m.utility.LABEL:'synthetic'},'Env':['PASSWORD=synthetic-private']},'State':{'Running':True,'Error':'synthetic-private'}}
  p=self.replay(data,m.pdb_projection(cleanup=True));self.assertEqual(p.returncode,0);d=json.loads(p.stdout);self.assertEqual(set(d),{'Id','Name','Config','State'});self.assertEqual(d['Config'],{'Labels':{m.utility.LABEL:'synthetic'}});self.assertEqual(d['State'],{'Running':True});self.assertNotIn('synthetic-private',p.stdout)
 def test_old_formatter_defects_reproduce_with_actual_cli_without_daemon(self):
  import ast,subprocess
  old=subprocess.check_output(['git','show','e60871b9d8877cb247e9c934c040eed9eccc733b:scripts/verify-staff-oidc-e2e.py'],cwd=R,text=True);fn=next(n for n in ast.parse(old).body if isinstance(n,ast.FunctionDef) and n.name=='pdb_projection');projection=ast.literal_eval(fn.body[0].value)
  data=self.fixture_data();p=self.replay(data,projection);self.assertNotEqual(p.returncode,0);self.assertIn('Health',p.stderr)
  data['State']['Health']={'Status':'healthy'};p=self.replay(data,projection);self.assertEqual(p.returncode,0)
  with self.assertRaises(ValueError):json.loads(p.stdout)
 def test_foreign_ownership_is_rejected_after_real_cli_cleanup_projection(self):
  data={'Id':'c'*64,'Name':'/owned','Config':{'Labels':{m.utility.LABEL:'foreign'}},'State':{'Running':True}};p=self.replay(data,m.pdb_projection(cleanup=True));self.assertEqual(p.returncode,0)
  with tempfile.TemporaryDirectory() as t:
   path=Path(t);(path/'ownership.json').write_text(json.dumps({'name':'owned','owner':'synthetic'}))
   with patch.object(m,'pdb_count'),patch.object(m,'pdb_cleanup_run',return_value=p.stdout),self.assertRaisesRegex(RuntimeError,'foreign container'):m.pdb_container(path,cleanup=True)

class DockerProjectionCleanupRegressionControls(unittest.TestCase):
 def test_minimal_cleanup_metadata_uses_actual_owner_and_id_only(self):
  data={'Id':'c'*64,'Name':'/owned','Config':{'Labels':{m.utility.LABEL:'synthetic'}},'State':{'Running':False}}
  with tempfile.TemporaryDirectory() as t:
   path=Path(t);(path/'ownership.json').write_text(json.dumps({'name':'owned','owner':'synthetic'}))
   with patch.object(m,'pdb_count'),patch.object(m,'ph_state',return_value={'dbContainerId':'c'*64}),patch.object(m,'pdb_cleanup_run',return_value=json.dumps(data)) as inspect:
    self.assertEqual(m.pdb_container(path,cleanup=True),data);self.assertEqual(inspect.call_args.args[0][-1],m.pdb_projection(cleanup=True))
 def test_missing_running_or_mismatched_id_does_not_authorize_cleanup(self):
  import copy
  base={'Id':'c'*64,'Name':'/owned','Config':{'Labels':{m.utility.LABEL:'synthetic'}},'State':{'Running':False}}
  with tempfile.TemporaryDirectory() as t:
   path=Path(t);(path/'ownership.json').write_text(json.dumps({'name':'owned','owner':'synthetic'}))
   for running,id_value in [(None,'c'*64),(False,'d'*64),(False,'bad')]:
    data=copy.deepcopy(base);data['State']['Running']=running;data['Id']=id_value
    with patch.object(m,'pdb_count'),patch.object(m,'ph_state',return_value={'dbContainerId':'c'*64}),patch.object(m,'pdb_cleanup_run',return_value=json.dumps(data)),self.assertRaises(RuntimeError):m.pdb_container(path,cleanup=True)
 def test_optional_health_command_error_has_safe_class_without_raw_stderr(self):
  import subprocess
  error=subprocess.CalledProcessError(1,['docker','container','inspect'],stderr='template parsing error: map has no entry for key "Health" synthetic-private')
  code=m.pdb_failure_code(error);self.assertEqual(code,'INSPECT_OPTIONAL_HEALTH_TEMPLATE');self.assertNotIn('synthetic-private',code)


class DatabaseProjectionVerificationControls(unittest.TestCase):
 def test_previous_cleanup_containment_is_mandatory(self):
  import copy,runpy
  state=runpy.run_path(str(R/'knowledge/execution/validate_execution.py'))['PH_RECORD']
  for field,value in [('containment','UNKNOWN'),('classification','CLEANUP_VERIFIED'),('historicalCleanup','PASS')]:
   bad=copy.deepcopy(state);bad['qualification']['previousCleanupReconciliation'][field]=value
   with patch.dict(m.os.environ,{'CINENEST_PART1_DB_ONLY':'true'}),patch.object(m.runpy,'run_path',return_value={'PH_errors':lambda:[],'PH_RECORD':bad}),self.assertRaises(RuntimeError):m.ph_admission()
 def test_old_successor_cannot_be_rearmed(self):
  import copy,runpy
  v=runpy.run_path(str(R/'knowledge/execution/validate_execution.py'));bad=copy.deepcopy(v['PH_RECORD']);bad['databaseEndpointSuccessorAttempt'].update(status='READY',attemptsConsumed=0);self.assertTrue(v['PH_errors'](bad))

class SecureRelayOfflineControls(unittest.TestCase):
 def fixture(self):
  owner={'name':'owned','owner':'synthetic'};nid='b'*64;cid='c'*64
  network={'Id':nid,'Name':'owned-isolated','Internal':True,'EnableIPv6':False,'Driver':'bridge','Labels':{'cinenest.part1-network-owner':'synthetic'},'IPAM':{'Config':[{'Subnet':'172.20.0.0/16','Gateway':'172.20.0.1'}]},'Containers':{cid:{'Name':'owned','IPv4Address':'172.20.0.2/16'}}}
  container={'Id':cid,'Name':'/owned','Config':{'Image':m.utility.IMAGE,'Labels':{m.utility.LABEL:'synthetic'}},'State':{'Running':True},'HostConfig':{'PortBindings':{}},'NetworkSettings':{'Networks':{'owned-isolated':{'NetworkID':nid,'IPAddress':'172.20.0.2'}}}}
  return container,network,owner,{'id':nid}
 def test_exact_owned_target_and_inspection_not_modified(self):
  import copy
  c,n,o,r=self.fixture();before=copy.deepcopy((c,n));result=m.relay_validate_target(c,n,o,r);self.assertEqual(result,{'target':'172.20.0.2','targetPort':5432,'containerId':'c'*64,'networkId':'b'*64});self.assertEqual((c,n),before)
 def test_unrelated_and_unassigned_destinations_are_rejected_without_connection(self):
  import copy
  mutations=[lambda c,n:c.update(Id='bad'),lambda c,n:c['Config']['Labels'].update({m.utility.LABEL:'foreign'}),lambda c,n:n['Containers'].update({'d'*64:{'Name':'foreign','IPv4Address':'172.20.0.3/16'}}),lambda c,n:n.update(Internal=False),lambda c,n:n.update(Driver='host'),lambda c,n:n.update(EnableIPv6=True),lambda c,n:c['HostConfig'].update(PortBindings={'5432/tcp':[{'HostIp':'0.0.0.0'}]}),lambda c,n:c['NetworkSettings']['Networks'].update(extra={}),lambda c,n:c['NetworkSettings']['Networks']['owned-isolated'].update(NetworkID='d'*64),lambda c,n:c['NetworkSettings']['Networks']['owned-isolated'].update(IPAddress='8.8.8.8'),lambda c,n:c['NetworkSettings']['Networks']['owned-isolated'].update(IPAddress='172.21.0.2'),lambda c,n:c['NetworkSettings']['Networks']['owned-isolated'].update(IPAddress='172.20.0.1'),lambda c,n:n['Containers']['c'*64].update(IPv4Address='172.20.0.3/16'),lambda c,n:n['IPAM'].update(Config=[{'Subnet':'0.0.0.0/0'}])]
  for mutate in mutations:
   c,n,o,r=self.fixture();mutate(c,n)
   with self.subTest(case=mutations.index(mutate)),self.assertRaises(RuntimeError):m.relay_validate_target(c,n,o,r)
 def test_source_approval_cannot_create_runtime_authority(self):
  with patch.object(m,'RELAY_RUNTIME_REQUEST',None),patch.object(m,'relay_unit_arguments') as start,self.assertRaisesRegex(RuntimeError,'Separate verified relay runtime admission missing'):m.HostedRelayTransport()
  start.assert_not_called()
 def test_child_rejects_flags_without_compiled_runtime_anchors(self):
  with patch.object(m,'RELAY_RUNTIME_REQUEST',None),patch.dict(m.os.environ,{'CINENEST_RELAY_READY':'true','CINENEST_PART1_HOSTED_REQUEST':'forged'}),self.assertRaisesRegex(RuntimeError,'Separate verified relay runtime admission missing'):m.relay_child_authority()
 def test_lightweight_record_reader_is_integrity_checked(self):
  record=m.relay_read_record();self.assertEqual(record['transportSourceAuthority']['requestSha256'],m.RELAY_SOURCE_REQUEST);self.assertEqual(record['transportExecutionAttempt']['requestSha256'],m.RELAY_RUNTIME_REQUEST);self.assertEqual(record['transportExecutionAttempt']['ownerApproval'],'APPROVED')
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);(root/'knowledge/execution').mkdir(parents=True);(root/'knowledge/execution/validate_execution.py').write_text("PH_RECORD=json.loads('{}')\nPH_RECORD_SHA='forged'\n")
   with patch.object(m,'ROOT',root),self.assertRaises(RuntimeError):m.relay_read_record()
 def test_actual_child_cli_cannot_start_outside_approved_hosted_job(self):
  import subprocess,sys
  result=subprocess.run([sys.executable,'-B',str(R/'scripts/verify-staff-oidc-e2e.py'),'--part1-hosted-relay-child'],input=json.dumps({'public':{},'path':'/tmp/synthetic-private-body','targetSha256':'0'*64}),capture_output=True,text=True,timeout=5)
  self.assertNotEqual(result.returncode,0);self.assertEqual(json.loads(result.stdout)['code'],'RELAY_EXECUTION_EVIDENCE_REJECTED');self.assertNotIn('synthetic-private-body',result.stdout+result.stderr)
 def test_child_failure_is_sanitized(self):
  import contextlib,io
  out=io.StringIO()
  with patch.object(m,'relay_child',side_effect=RuntimeError('synthetic-private-password')),contextlib.redirect_stdout(out):self.assertEqual(m.relay_child_entry(),1)
  self.assertNotIn('synthetic-private-password',out.getvalue());self.assertFalse(json.loads(out.getvalue())['rawTextIncluded'])
 def test_resource_and_network_unit_properties_are_narrow(self):
  with patch.dict(m.os.environ,{'GITHUB_RUN_ID':'12345'}):unit,args,public=m.relay_unit_arguments(Path('/tmp/synthetic'),'172.20.0.2',30)
  self.assertEqual(unit,'cinenest-part1-relay-12345');self.assertIn('--slice=cinenest-part1-12345.slice',args);self.assertNotIn('--collect',args)
  for p in ['CPUQuota=10%','MemoryMax=64M','MemorySwapMax=0','TasksMax=32','NoNewPrivileges=yes','CapabilityBoundingSet=','PrivateDevices=yes','IPAddressDeny=any','IPAddressAllow=127.0.0.0/8 ::1/128 172.20.0.2/32','IPAccounting=yes','RestrictAddressFamilies=AF_INET AF_UNIX']:self.assertIn('--property='+p,args)
  self.assertFalse(any(k in public for k in ['GH_TOKEN','POSTGRES_PASSWORD','CINENEST_DB_PASSWORD','GOOGLE_APPLICATION_CREDENTIALS']))
  with self.assertRaises(RuntimeError):m.relay_unit_arguments(Path('/tmp/synthetic'),'127.0.0.1',30)
  with self.assertRaises(RuntimeError):m.relay_unit_arguments(Path('/tmp/synthetic'),'172.20.0.2',1801)
 def effective(self):
  return {'Description':'owned','User':str(m.os.getuid()),'NoNewPrivileges':'yes','PrivateDevices':'yes','CapabilityBoundingSet':'','MemoryMax':'67108864','MemorySwapMax':'0','TasksMax':'32','CPUQuotaPerSecUSec':'100ms','IPAccounting':'yes','IPIngressPackets':'0','IPEgressPackets':'0','IPAddressDeny':'0.0.0.0/0 ::/0','IPAddressAllow':'127.0.0.0/8 ::1/128 172.20.0.2/32','RestrictAddressFamilies':'AF_INET AF_UNIX'}
 def test_systemd249_mixed_alias_contract_rejects_old_argument_and_accepts_exact_numeric_policy(self):
  import ipaddress
  # Independent systemd v249 bus-unit-util.c654-760 contract: aliases are whole-value
  # branches; only the generic branch splits a numeric-prefix list. No live service.
  def parse(value):
   if value=='any':return {ipaddress.ip_network('0.0.0.0/0'),ipaddress.ip_network('::/0')}
   if value=='localhost':return {ipaddress.ip_network('127.0.0.0/8'),ipaddress.ip_network('::1/128')}
   return {ipaddress.ip_network(word,strict=False) for word in value.split()}
  with self.assertRaises(ValueError):parse('localhost 172.20.0.2/32')
  with patch.dict(m.os.environ,{'GITHUB_RUN_ID':'12345'}):_,args,_=m.relay_unit_arguments(Path('/tmp/synthetic'),'172.20.0.2',30)
  allow=[x.split('=',2)[2] for x in args if x.startswith('--property=IPAddressAllow=')];deny=[x.split('=',2)[2] for x in args if x.startswith('--property=IPAddressDeny=')]
  self.assertEqual(len(allow),1);self.assertEqual(parse(allow[0]),{ipaddress.ip_network('127.0.0.0/8'),ipaddress.ip_network('::1/128'),ipaddress.ip_network('172.20.0.2/32')});self.assertEqual(deny,['any']);self.assertEqual(parse(deny[0]),{ipaddress.ip_network('0.0.0.0/0'),ipaddress.ip_network('::/0')})
  self.assertNotIn('localhost ',allow[0]);self.assertIn('--property=NoNewPrivileges=yes',args);self.assertIn('--property=MemoryMax=64M',args)

 def test_effective_policy_mismatch_fails_closed(self):
  values=self.effective()
  with patch.object(m,'PH_ORIGINAL_RUN',return_value='\n'.join(k+'='+v for k,v in values.items())):m.relay_verify_unit('synthetic','172.20.0.2','owned')
  for key,value in [('NoNewPrivileges','no'),('PrivateDevices','no'),('MemoryMax','134217728'),('TasksMax','256'),('CPUQuotaPerSecUSec','1s'),('IPAddressDeny',''),('IPAddressAllow','0.0.0.0/0'),('RestrictAddressFamilies','AF_INET AF_UNIX AF_PACKET'),('IPAccounting','no'),('IPIngressPackets','18446744073709551615'),('IPEgressPackets','[not set]')]:
   bad=dict(values);bad[key]=value
   with patch.object(m,'PH_ORIGINAL_RUN',return_value='\n'.join(k+'='+v for k,v in bad.items())),self.subTest(key=key),self.assertRaises(RuntimeError):m.relay_verify_unit('synthetic','172.20.0.2','owned')
 def test_creation_requires_explicit_adapter_and_changes_only_publish(self):
  import ast,inspect
  with tempfile.TemporaryDirectory() as t:
   path=Path(t);owner={'name':'owned','owner':'synthetic'};(path/'ownership.json').write_text(json.dumps(owner));adapter=object.__new__(m.HostedRelayTransport);adapter.binding={'path':str(path)}
   old=m.pdb_command(path,path/'tls',owner)
   with patch.object(adapter,'authorize'):
    new=adapter.creation_command(old);expected=list(old);at=expected.index('--publish');del expected[at:at+2];self.assertEqual(new,expected);self.assertIn('--publish',old)
    legacy=list(old);legacy.insert(4,'--rm');self.assertIn('--rm',adapter.creation_command(legacy))
    with self.assertRaises(RuntimeError):adapter.creation_command(old+['--privileged'])
    with self.assertRaises(RuntimeError):adapter.creation_command([x.replace('127.0.0.1::5432','0.0.0.0::5432') for x in old])
   node=next(n for n in ast.walk(ast.parse(inspect.getsource(m.utility.execute))) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='entry' for t in n.targets));self.assertEqual(ast.literal_eval(node.value),m.PDB_ENTRY)
 def test_target_file_integrity_and_private_custody(self):
  import hashlib
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);ref=p/'relay-target.json';ref.write_text('{"target":"synthetic"}');ref.chmod(0o600);digest=hashlib.sha256(ref.read_bytes()).hexdigest();self.assertEqual(m.relay_read_target(p,digest),{'target':'synthetic'})
   ref.write_text('{"target":"altered"}')
   with self.assertRaises(RuntimeError):m.relay_read_target(p,digest)
   ref.chmod(0o644)
   with self.assertRaises(RuntimeError):m.relay_read_target(p,hashlib.sha256(ref.read_bytes()).hexdigest())
 def test_creation_and_inspected_identity_cannot_be_substituted(self):
  adapter=object.__new__(m.HostedRelayTransport);adapter.container_id=None
  state={}
  with patch.object(adapter,'authorize'),patch.object(m,'ph_state',return_value=state),patch.object(m,'ph_save',side_effect=lambda d:state.update(d)):
   adapter.container_created(Path('/tmp/synthetic'),'c'*64)
   with self.assertRaises(RuntimeError):adapter.container_created(Path('/tmp/synthetic'),'d'*64)
   with self.assertRaises(RuntimeError):adapter.endpoint(Path('/tmp/synthetic'),{'Id':'d'*64},{},0)
 def test_foreign_cleanup_does_not_stop_a_unit(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);(p/'relay-process.json').write_text(json.dumps({'unit':'foreign'}));(p/'relay-process.json').chmod(0o600)
   state={'runId':'123','path':str(p),'requestSha256':'a'*64,'sha':'b'*40}
   with patch.object(m,'ph_state',return_value=state),patch.object(m.subprocess,'run') as stop,self.assertRaises(RuntimeError):m.relay_stop(p)
   stop.assert_not_called()
 def test_existing_unit_is_never_reused(self):
  for response in ['LoadState=loaded','LoadState=masked','LoadState=error']:
   check=type('R',(),{'returncode':0,'stdout':response,'stderr':''})()
   with patch.object(m.subprocess,'run',return_value=check),self.assertRaises(RuntimeError):m.relay_require_absent('owned')
 def test_matching_name_with_foreign_description_is_not_stopped(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);state={'runId':'123','path':str(p),'requestSha256':'a'*64,'sha':'b'*40};ref=dict(state,unit='cinenest-part1-relay-123',description=m.relay_description(p,'123'));(p/'relay-process.json').write_text(json.dumps(ref));(p/'relay-process.json').chmod(0o600)
   check=type('R',(),{'returncode':0,'stdout':'LoadState=loaded\nDescription=foreign\nUser='+str(m.os.getuid()),'stderr':''})()
   with patch.object(m,'ph_state',return_value=state),patch.object(m.subprocess,'run',return_value=check) as run,self.assertRaises(RuntimeError):m.relay_stop(p)
   self.assertFalse(any(call.args[0][0]=='sudo' for call in run.call_args_list));self.assertTrue((p/'relay-process.json').exists())
 def test_retained_failed_unit_is_released_only_after_exact_ownership_check(self):
  from unittest.mock import Mock
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);state={'runId':'123','path':str(p),'requestSha256':'a'*64,'sha':'b'*40};ref=dict(state,unit='cinenest-part1-relay-123',description=m.relay_description(p,'123'));f=p/'relay-process.json';f.write_text(json.dumps(ref));f.chmod(0o600)
   loaded=type('R',(),{'returncode':0,'stdout':'LoadState=loaded\nActiveState=failed\nDescription='+ref['description']+'\nUser='+str(m.os.getuid()),'stderr':''})();absent=type('R',(),{'returncode':0,'stdout':'LoadState=not-found\nActiveState=inactive','stderr':''})()
   with patch.object(m,'ph_state',return_value=state),patch.object(m.subprocess,'run',side_effect=[loaded,absent,absent,absent]) as run:m.relay_stop(p)
   commands=[c.args[0] for c in run.call_args_list];self.assertEqual(commands[1],['sudo','-n','systemctl','reset-failed',ref['unit']]);self.assertEqual(commands[2],['sudo','-n','systemctl','stop',ref['unit']]);self.assertFalse(f.exists());self.assertEqual(json.loads((p/'relay-cleanup.json').read_text())['status'],'PASS')
 def test_failed_foreign_unit_is_never_reset_or_stopped(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);state={'runId':'123','path':str(p),'requestSha256':'a'*64,'sha':'b'*40};ref=dict(state,unit='cinenest-part1-relay-123',description=m.relay_description(p,'123'));f=p/'relay-process.json';f.write_text(json.dumps(ref));f.chmod(0o600)
   foreign=type('R',(),{'returncode':0,'stdout':'LoadState=loaded\nActiveState=failed\nDescription=foreign\nUser='+str(m.os.getuid()),'stderr':''})()
   with patch.object(m,'ph_state',return_value=state),patch.object(m.subprocess,'run',return_value=foreign) as run,self.assertRaises(RuntimeError):m.relay_stop(p)
   self.assertEqual(run.call_count,1);self.assertTrue(f.exists())

 def test_owned_cleanup_checks_listener_and_preserves_failure_evidence(self):
  import os
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);state={'runId':'123','path':str(p),'requestSha256':'a'*64,'sha':'b'*40};r=dict(state,unit='cinenest-part1-relay-123',description=m.relay_description(p,'123'));(p/'relay-process.json').write_text(json.dumps(r));(p/'relay-process.json').chmod(0o600)
   ready=dict(r,pid=99999999,startTicks='1',port=32123);(p/'relay-ready.json').write_text(json.dumps(ready));(p/'relay-ready.json').chmod(0o600)
   check=type('Stop',(),{'returncode':0,'stdout':'LoadState=not-found\nActiveState=inactive','stderr':''})()
   with patch.object(m,'ph_state',return_value=state),patch.object(m.subprocess,'run',return_value=check),patch.object(m,'PH_ORIGINAL_RUN',return_value='still-listening'),self.assertRaises(RuntimeError):m.relay_stop(p)
   self.assertTrue((p/'relay-process.json').exists())
   with patch.object(m,'ph_state',return_value=state),patch.object(m.subprocess,'run',return_value=check),patch.object(m,'PH_ORIGINAL_RUN',return_value=''):m.relay_stop(p)
   self.assertFalse((p/'relay-process.json').exists());self.assertTrue(json.loads((p/'relay-cleanup.json').read_text())['processAndListenerAbsent'])

class SecureRelaySocketControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  import subprocess,os
  cls.tmp=tempfile.TemporaryDirectory(prefix='cn-relay-tls-');cls.root=Path(cls.tmp.name)
  subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','1','-subj','/CN=localhost','-addext','subjectAltName=DNS:localhost,IP:127.0.0.1','-keyout',str(cls.root/'key.pem'),'-out',str(cls.root/'cert.pem')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True,timeout=15)
  os.chmod(cls.root/'key.pem',0o600)
 @classmethod
 def tearDownClass(cls):cls.tmp.cleanup()
 def tls_round_trip(self,hostname='localhost',trust=True):
  import socket,threading,ssl,time
  server=socket.socket();server.bind(('127.0.0.1',0));server.listen(1);server.settimeout(3);upstream_port=server.getsockname()[1];errors=[]
  context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);context.load_cert_chain(str(self.root/'cert.pem'),str(self.root/'key.pem'))
  def backend():
   try:
    raw,_=server.accept()
    with raw:
     with context.wrap_socket(raw,server_side=True) as peer:
      data=peer.recv(256);peer.sendall(data)
   except ssl.SSLError:pass
   except Exception as e:errors.append(type(e).__name__)
   finally:server.close()
  thread=threading.Thread(target=backend);thread.start();listener=socket.socket();listener.bind(('127.0.0.1',0));listener.listen(2);listener.settimeout(.1);port=listener.getsockname()[1];stop=threading.Event();result=[]
  def connect():return socket.create_connection(('127.0.0.1',upstream_port),timeout=2)
  worker=threading.Thread(target=lambda:result.append(m.relay_serve(listener,connect,time.time()+4,1,stop)));worker.start()
  client=ssl.create_default_context(cafile=str(self.root/'cert.pem')) if trust else ssl.create_default_context()
  try:
   with socket.create_connection(('127.0.0.1',port),timeout=2) as raw:
    with client.wrap_socket(raw,server_hostname=hostname) as secured:
     secured.sendall(b'SYNTHETIC_TLS_ONLY');self.assertEqual(secured.recv(256),b'SYNTHETIC_TLS_ONLY')
  finally:
   stop.set();worker.join(timeout=4);thread.join(timeout=4);self.assertFalse(worker.is_alive());self.assertFalse(thread.is_alive());self.assertFalse(errors)
  self.assertEqual(result[0]['accepted'],1);self.assertFalse(result[0]['tlsTerminated']);self.assertFalse(result[0]['trafficLogged'])
 def test_actual_end_to_end_private_tls_through_opaque_relay(self):self.tls_round_trip()
 def test_wrong_hostname_is_rejected_end_to_end(self):
  import ssl
  with self.assertRaises(ssl.SSLCertVerificationError):self.tls_round_trip(hostname='unapproved.invalid')
 def test_untrusted_certificate_is_rejected_end_to_end(self):
  import ssl
  with self.assertRaises(ssl.SSLCertVerificationError):self.tls_round_trip(trust=False)
 def test_stop_and_buffer_bounds_with_active_connections(self):
  import socket,threading,time
  a,b=socket.socketpair();c,d=socket.socketpair();stop=threading.Event();result=[];worker=threading.Thread(target=lambda:result.append(m.relay_pump(a,c,time.time()+3,stop)));worker.start()
  b.sendall(b'x'*16000);self.assertEqual(d.recv(16000),b'x'*16000);stop.set();worker.join(timeout=2);b.close();d.close();self.assertFalse(worker.is_alive());self.assertLessEqual(result[0],65536)
 def test_accept_limit_no_reconnect_and_cleanup(self):
  import socket,threading,time
  listener=socket.socket();listener.bind(('127.0.0.1',0));listener.listen(2);listener.settimeout(.1);port=listener.getsockname()[1];calls=[];peers=[];stop=threading.Event();result=[]
  def connect():
   calls.append(1);a,b=socket.socketpair();peers.append(b);return a
  thread=threading.Thread(target=lambda:result.append(m.relay_serve(listener,connect,time.time()+3,2,stop)));thread.start()
  clients=[socket.create_connection(('127.0.0.1',port),timeout=1) for _ in range(2)]
  limit=time.monotonic()+1
  while len(calls)<2 and time.monotonic()<limit:time.sleep(.01)
  for client in clients:client.close()
  for peer in peers:peer.close()
  thread.join(timeout=4);self.assertFalse(thread.is_alive());self.assertEqual(len(calls),2);self.assertEqual(result[0]['accepted'],2);self.assertLessEqual(result[0]['maximumConcurrentObserved'],2)
  with self.assertRaises(OSError):socket.create_connection(('127.0.0.1',port),timeout=.2)

 def test_four_stream_staff_limit_is_actual_and_cleanup_is_bounded(self):
  import socket,threading,time
  listener=socket.socket();listener.bind(('127.0.0.1',0));listener.listen(8);listener.settimeout(.1);port=listener.getsockname()[1];stop=threading.Event();calls=[];peers=[];results=[]
  def connect():
   a,b=socket.socketpair();peers.append(b);calls.append(1);return a
  thread=threading.Thread(target=lambda:results.append(m.relay_serve(listener,connect,time.time()+4,512,stop,maximum_concurrent=4)));thread.start();clients=[]
  try:
   clients=[socket.create_connection(('127.0.0.1',port),timeout=1) for _ in range(5)]
   deadline=time.monotonic()+2
   while len(calls)<4 and time.monotonic()<deadline:time.sleep(.01)
   self.assertEqual(len(calls),4);time.sleep(.1);self.assertEqual(len(calls),4)
  finally:
   stop.set()
   for x in clients+peers:x.close()
   thread.join(timeout=3)
  self.assertFalse(thread.is_alive());self.assertEqual(results[0]['maximumConcurrentObserved'],4);self.assertEqual(results[0]['maximumConcurrent'],4);self.assertEqual(results[0]['accepted'],4)
  with self.assertRaises(OSError):socket.create_connection(('127.0.0.1',port),timeout=.2)

class SecureRelayDatabaseControls(unittest.TestCase):
 def authentication_target(self,path,state):
  import hashlib
  state.update(requestSha256='a'*64,runId='123',sha='b'*40,path=str(path),relayNetworkId='d'*64,relayTransportReady='PASS')
  target={k:state[k] for k in ['requestSha256','runId','sha','path']};target.update(containerId=state['relayContainerId'],networkId=state['relayNetworkId'],targetPort=5432,target='172.20.0.2')
  m.utility.private_json(path/'relay-target.json',target);state['relayTargetSha256']=hashlib.sha256((path/'relay-target.json').read_bytes()).hexdigest();return target
 def test_readiness_is_bounded_and_not_inferred_from_logs(self):
  state={'relayContainerId':'c'*64,'dbCounts':{}}
  denied=type('Result',(),{'returncode':1})()
  with patch.object(m,'relay_authority',return_value=(state,{})),patch.object(m,'ph_state',return_value=state),patch.object(m,'ph_save',side_effect=lambda d:state.update(d)),patch.object(m.subprocess,'run',return_value=denied) as run,patch.object(m.time,'sleep'),self.assertRaisesRegex(RuntimeError,'process readiness failed'):m.relay_wait_database('c'*64)
  self.assertEqual(run.call_count,10);self.assertEqual(state['dbCounts']['readinessProbes'],10);self.assertNotEqual(state.get('relayDatabaseReady'),'PASS')
 def test_actual_process_readiness_is_bound_to_created_container(self):
  state={'relayContainerId':'c'*64,'dbCounts':{}};ok=type('Result',(),{'returncode':0})()
  with patch.object(m,'relay_authority',return_value=(state,{})),patch.object(m,'ph_state',return_value=state),patch.object(m,'ph_save',side_effect=lambda d:state.update(d)),patch.object(m.subprocess,'run',return_value=ok) as run:
   with self.assertRaises(RuntimeError):m.relay_wait_database('d'*64)
   run.assert_not_called();m.relay_wait_database('c'*64);m.relay_wait_database('c'*64)
  self.assertEqual(run.call_count,1);self.assertEqual(state['relayDatabaseReady'],'PASS')
 def test_authentication_checks_need_distinct_exact_authority(self):
  state={'relayContainerId':'c'*64,'relayDatabaseReady':'PASS'}
  with tempfile.TemporaryDirectory() as t,patch.object(m,'relay_authority',return_value=(state,{})),patch.object(m.subprocess,'run') as run,self.assertRaises(RuntimeError):m.relay_password_checks(Path(t),'c'*64,{'POSTGRES_PASSWORD':'synthetic-only'})
  run.assert_not_called()
 def test_authentication_positive_negative_and_secret_safe_accounting(self):
  import contextlib,io
  state={'relayContainerId':'c'*64,'relayDatabaseReady':'PASS','dbCounts':{}};responses=[type('R',(),{'returncode':0,'stdout':'1\n','stderr':''})(),type('R',(),{'returncode':2,'stdout':'','stderr':'password authentication failed; synthetic-private'})()]
  with tempfile.TemporaryDirectory() as t:
   path=Path(t);self.authentication_target(path,state);output=io.StringIO()
   with patch.object(m,'relay_authority',return_value=(state,{'authenticationProbes':2})),patch.object(m,'ph_state',return_value=state),patch.object(m,'ph_save',side_effect=lambda d:state.update(d)),patch.object(m.subprocess,'run',side_effect=responses) as run,contextlib.redirect_stdout(output):m.relay_password_checks(path,'c'*64,{'POSTGRES_PASSWORD':'synthetic-private'})
   self.assertEqual(state['dbCounts']['authenticationProbes'],2);self.assertEqual(run.call_count,2)
   for call in run.call_args_list:self.assertNotIn('synthetic-private',' '.join(call.args[0]));self.assertIn('sslmode=verify-full',' '.join(call.args[0]));self.assertIn('host=localhost hostaddr=172.20.0.2 ', ' '.join(call.args[0]));self.assertNotIn('hostaddr=127.0.0.1',' '.join(call.args[0]))
   self.assertEqual(run.call_args_list[0].kwargs['env']['PGPASSWORD'],'synthetic-private');self.assertNotEqual(run.call_args_list[1].kwargs['env']['PGPASSWORD'],'synthetic-private');self.assertEqual(output.getvalue(),'');self.assertNotIn('synthetic-private',(path/'database-authentication.json').read_text());self.assertEqual(json.loads((path/'database-authentication.json').read_text())['jdbc'],'NOT_INFERRED')
 def test_authentication_target_is_request_bound_and_tampering_stops_before_probes(self):
  import hashlib
  for field,value in [('containerId','e'*64),('networkId','e'*64),('requestSha256','e'*64),('runId','999'),('sha','e'*40),('path','/tmp/foreign'),('targetPort',5433),('target','127.0.0.1'),('target','203.0.113.1')]:
   with self.subTest(field=field),tempfile.TemporaryDirectory() as t:
    p=Path(t);state={'relayContainerId':'c'*64,'relayDatabaseReady':'PASS','dbCounts':{}};target=self.authentication_target(p,state);target[field]=value;(p/'relay-target.json').write_text(json.dumps(target));state['relayTargetSha256']=hashlib.sha256((p/'relay-target.json').read_bytes()).hexdigest()
    with patch.object(m,'relay_authority',return_value=(state,{'authenticationProbes':2})),patch.object(m.subprocess,'run') as run,self.assertRaises(RuntimeError):m.relay_password_checks(p,'c'*64,{'POSTGRES_PASSWORD':'synthetic'})
    run.assert_not_called();self.assertEqual(state['dbCounts'],{})
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);state={'relayContainerId':'c'*64,'relayDatabaseReady':'PASS','dbCounts':{}};self.authentication_target(p,state);(p/'relay-target.json').write_text('{}')
   with patch.object(m,'relay_authority',return_value=(state,{'authenticationProbes':2})),patch.object(m.subprocess,'run') as run,self.assertRaises(RuntimeError):m.relay_password_checks(p,'c'*64,{'POSTGRES_PASSWORD':'synthetic'})
   run.assert_not_called()
 def test_authentication_requires_verified_relay_and_network_before_probe(self):
  for field,value in [('relayTransportReady',None),('relayTransportReady','NOT_RUN'),('relayNetworkId',None),('relayNetworkId','foreign')]:
   with self.subTest(field=field),tempfile.TemporaryDirectory() as t:
    p=Path(t);state={'relayContainerId':'c'*64,'relayDatabaseReady':'PASS','dbCounts':{}};self.authentication_target(p,state);state[field]=value
    with patch.object(m,'relay_authority',return_value=(state,{'authenticationProbes':2})),patch.object(m.subprocess,'run') as run,self.assertRaises(RuntimeError):m.relay_password_checks(p,'c'*64,{'POSTGRES_PASSWORD':'synthetic'})
    run.assert_not_called();self.assertEqual(state['dbCounts'],{})

 def test_loopback_trust_cannot_create_authentication_pass(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);state={'relayContainerId':'c'*64,'relayDatabaseReady':'PASS','dbCounts':{}};self.authentication_target(p,state)
   # Wrong-password acceptance is always a failed negative control, never PASS.
   ok=type('R',(),{'returncode':0,'stdout':'1','stderr':''})()
   with patch.object(m,'relay_authority',return_value=(state,{'authenticationProbes':2})),patch.object(m,'ph_state',return_value=state),patch.object(m,'ph_save',side_effect=lambda d:state.update(d)),patch.object(m.subprocess,'run',return_value=ok),self.assertRaisesRegex(RuntimeError,'authentication check failed'):m.relay_password_checks(p,'c'*64,{'POSTGRES_PASSWORD':'synthetic'})
   self.assertEqual(state['dbCounts']['authenticationProbes'],2);self.assertFalse((p/'database-authentication.json').exists())

 def test_arbitrary_failure_is_not_reported_as_authentication_denial(self):
  state={'relayContainerId':'c'*64,'relayDatabaseReady':'PASS','dbCounts':{}};responses=[type('R',(),{'returncode':0,'stdout':'1','stderr':''})(),type('R',(),{'returncode':2,'stdout':'','stderr':'unrelated TLS failure'})()]
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);self.authentication_target(p,state)
   with patch.object(m,'relay_authority',return_value=(state,{'authenticationProbes':2})),patch.object(m,'ph_state',return_value=state),patch.object(m,'ph_save',side_effect=lambda d:state.update(d)),patch.object(m.subprocess,'run',side_effect=responses),self.assertRaises(RuntimeError):m.relay_password_checks(p,'c'*64,{'POSTGRES_PASSWORD':'synthetic'})
   self.assertFalse((p/'database-authentication.json').exists())
 def test_relay_tls_readiness_has_no_retry_or_plaintext_fallback(self):
  from unittest.mock import Mock
  adapter=Mock()
  for responses,expected_calls in [(['PASS','CERTIFICATE_REJECTED'],2),(['CERTIFICATE_REJECTED'],1),(['PASS','PASS'],2)]:
   with tempfile.TemporaryDirectory() as t:
    p=Path(t);(p/'database-ownership.json').write_text(json.dumps({'port':'32123','transport':'EXPLICIT_TEST_ADAPTER'}))
    with patch.object(m,'PH_ACTIVE_RELAY',adapter),patch.object(m,'pdb_count') as count,patch.object(m,'pdb_tls',side_effect=responses) as tls:
     if responses==['PASS','CERTIFICATE_REJECTED']:m.tls_readiness(p,0);self.assertTrue(json.loads((p/'tls-readiness.json').read_text())['invalidHostnameRejected'])
     else:
      with self.assertRaises(RuntimeError):m.tls_readiness(p,0)
      self.assertFalse((p/'tls-readiness.json').exists())
     self.assertEqual(tls.call_count,expected_calls);self.assertEqual(count.call_count,expected_calls)
 def test_diagnostic_codes_and_custody_never_expose_raw_errors(self):
  self.assertEqual(m.relay_failure_code(RuntimeError('Relay target integrity mismatch')),'RELAY_TARGET_INTEGRITY');self.assertEqual(m.relay_failure_code(RuntimeError('synthetic-private')),'RELAY_UNCLASSIFIED_SAFE_STOP')
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);f=p/'relay-failure.json';f.write_text(json.dumps({'code':'synthetic-private'}));f.chmod(0o600);self.assertNotIn('synthetic-private',json.dumps(m.relay_diagnostics(p)));f.chmod(0o644);self.assertEqual(m.relay_diagnostics(p)['code'],'RELAY_EVIDENCE_CUSTODY')
 def test_lightweight_reader_fits_approved_64mib_limit(self):
  import subprocess,sys
  code="import resource,runpy,json;resource.setrlimit(resource.RLIMIT_AS,(64*1024**2,64*1024**2));m=runpy.run_path('scripts/verify-staff-oidc-e2e.py');r=m['relay_read_record']();assert r['transportExecutionAttempt']['requestSha256']=='af8993f35c5b0fa4c34c043fa67a454be2c95f6e8db3b94d988d7e35e9713c18';print(next(x.split()[1] for x in open('/proc/self/status') if x.startswith('VmHWM:')))"
  result=subprocess.run([sys.executable,'-B','-c',code],cwd=R,capture_output=True,text=True,timeout=10);self.assertEqual(result.returncode,0);self.assertLess(int(result.stdout.strip()),65536)

class CombinedTransportAdmissionControls(unittest.TestCase):
 def test_exact_genuine_request_and_owner_binding(self):
  import hashlib,runpy
  v=runpy.run_path(str(R/'knowledge/execution/validate_execution.py'));a=v['PH_RECORD']['transportExecutionAttempt'];self.assertEqual(hashlib.sha256(a['requestRaw'].encode()).hexdigest(),m.RELAY_RUNTIME_REQUEST);self.assertEqual(hashlib.sha256(a['ownerEvidenceRaw'].encode()).hexdigest(),m.RELAY_RUNTIME_OWNER_EVIDENCE);self.assertEqual(v['TRANSPORT_record_errors'](v['PH_RECORD']),[])
 def test_altered_or_rearmed_approval_is_rejected(self):
  import copy,runpy
  v=runpy.run_path(str(R/'knowledge/execution/validate_execution.py'))
  for key,value in [('requestRaw','{}'),('ownerEvidenceRaw','forged'),('ownerApproval','REQUESTED'),('requestSha256','0'*64),('mode','DB_TRANSPORT_ONLY'),('maximumRelayConnections',513),('maximumConcurrentConnections',5),('authenticationProbes',3),('dispatchNotAfterEpoch',1797101429),('status','READY'),('attemptsConsumed',0),('dispatches',0)]:
   bad=copy.deepcopy(v['PH_RECORD']);bad['transportExecutionAttempt'][key]=value
   with self.subTest(key=key):self.assertTrue(v['TRANSPORT_record_errors'](bad))
 def test_runtime_requires_fresh_review_unconsumed_slot_and_fixed_expiry(self):
  import copy,runpy
  v=runpy.run_path(str(R/'knowledge/execution/validate_execution.py'));record=copy.deepcopy(v['PH_RECORD']);record['qualification']['roomCalendarSourcePreparation']={'result':'PASS'};record['transportExecutionAttempt'].update(status='READY',attemptsConsumed=0,dispatches=0);g=v['TRANSPORT_runtime_errors'].__globals__
  with patch.dict(g,{'PH_errors':lambda:[],'PH_RECORD':record}),patch.object(m.time,'time',return_value=1797015029):self.assertEqual(v['TRANSPORT_runtime_errors'](),[])
  for now in [1797015027, 1797101428, 1797101429]:
   with patch.dict(g,{'PH_errors':lambda:[],'PH_RECORD':record}),patch.object(m.time,'time',return_value=now):self.assertTrue(v['TRANSPORT_runtime_errors']())
  record['transportExecutionAttempt'].update(status='CLOSED_CONSUMED',attemptsConsumed=1,dispatches=1)
  with patch.dict(g,{'PH_errors':lambda:[],'PH_RECORD':record}):self.assertTrue(v['TRANSPORT_runtime_errors']())
 def test_staff_capacity_and_db_only_capacity_are_distinct(self):
  self.assertEqual(m.relay_limits({'mode':'STAFF_SYNTHETIC_WITH_TRANSPORT','maximumRelayConnections':512,'maximumConcurrentConnections':4}),(512,4));self.assertEqual(m.relay_limits({'mode':'DB_TRANSPORT_ONLY'}),(2,2))
  for a in [{'mode':'STAFF_SYNTHETIC_WITH_TRANSPORT','maximumRelayConnections':513,'maximumConcurrentConnections':4},{'mode':'STAFF_SYNTHETIC_WITH_TRANSPORT','maximumRelayConnections':512,'maximumConcurrentConnections':5},{'mode':'DB_TRANSPORT_ONLY','maximumRelayConnections':512},{'mode':'DB_TRANSPORT_ONLY','maximumConcurrentConnections':4},{'mode':'FORGED'}]:
   with self.subTest(a=a),self.assertRaises(RuntimeError):m.relay_limits(a)
 def test_connection_ceilings_and_unknown_parameters_fail_closed(self):
  import time,threading
  class Listener:
   def getsockname(self):return ('127.0.0.1',32123)
  for accepted,concurrent in [(513,4),(129,2),(512,5),(0,4)]:
   with self.subTest(accepted=accepted,concurrent=concurrent),self.assertRaises(RuntimeError):m.relay_serve(Listener(),lambda:None,time.time()+2,accepted,threading.Event(),maximum_concurrent=concurrent)
 def test_512_connection_budget_stops_without_513th_accept(self):
  import time,threading
  class Client:
   def close(self):pass
  class Listener:
   calls=0;closed=False
   def getsockname(self):return ('127.0.0.1',32123)
   def accept(self):self.calls+=1;return Client(),('127.0.0.1',32124)
   def close(self):self.closed=True
  listener=Listener()
  with patch.object(m,'relay_pump',return_value=0):result=m.relay_serve(listener,lambda:Client(),time.time()+8,512,threading.Event(),maximum_concurrent=4)
  self.assertEqual(listener.calls,512);self.assertEqual(result['accepted'],512);self.assertLessEqual(result['maximumConcurrentObserved'],4);self.assertTrue(result['stopped']);self.assertTrue(listener.closed)
 def test_single_new_history_slot_preserves_sixteen_consumed_runs(self):
  import ast,inspect,copy
  node=next(n for n in ast.walk(ast.parse(inspect.getsource(m.ph_combined_history))) if isinstance(n,ast.Dict));ids={ast.literal_eval(k):ast.literal_eval(v) for k,v in zip(node.keys,node.values) if isinstance(k,ast.Constant)}
  rows=[{'id':k,'head_sha':v[0],'conclusion':v[1],'head_branch':m.PH_BRANCH} for k,v in ids.items()]+[{'id':99999,'head_sha':'a'*40,'conclusion':None,'head_branch':m.PH_BRANCH}];history={'total_count':20,'workflow_runs':rows};m.ph_combined_history(history,'99999','a'*40)
  for bad in [dict(history,total_count=21),dict(history,workflow_runs=rows[:-1]),dict(history,workflow_runs=[dict(rows[0],head_sha='b'*40),*rows[1:]])]:
   with self.assertRaises(RuntimeError):m.ph_combined_history(bad,'99999','a'*40)
 def test_exact_head_ci_required_before_runtime_reservation(self):
  import io,copy
  from unittest.mock import Mock
  head='a'*40;rows=[{'name':n,'event':'pull_request','head_sha':head,'status':'completed','conclusion':'success'} for n in ['CineNest foundation','CineNest serverless qualification']]
  def response(rows):
   opener=Mock();opener.open.side_effect=lambda *a,**k:io.StringIO(json.dumps({'workflow_runs':rows}));return opener
  with patch.dict(m.os.environ,{'GITHUB_SHA':head}):
   m.ph_combined_ci(response(rows),{'Authorization':'Bearer synthetic-only'})
   for bad in [[],rows[:1],[dict(rows[0],head_sha='b'*40),rows[1]],[dict(rows[0],conclusion='failure'),rows[1]],[dict(rows[0],event='workflow_dispatch'),rows[1]],[dict(rows[0],status='in_progress'),rows[1]]]:
    with self.assertRaises(RuntimeError):m.ph_combined_ci(response(bad),{})
 def test_only_combined_mode_selects_relay_and_cache_writes_are_disabled(self):
  with patch.dict(m.os.environ,{'CINENEST_PART1_HOSTED_REQUEST':'forged'}),patch.object(m.runpy,'run_path',side_effect=AssertionError('No authority read for other modes')):self.assertFalse(m.relay_selected())
  text=(R/'.github/workflows/foundation.yml').read_text().split('\n  part1-staff-hosted:',1)[1].split('\n  part1-tooling-only:',1)[0];self.assertIn('package-manager-cache: false',text);self.assertNotIn('upload-artifact',text)
 def test_current_thirteen_group_diagnostics_and_legacy_eight_group_contract(self):
  for combined,expected in [(True,m.PART1_GROUPS),(False,m.GROUPS)]:
   with tempfile.TemporaryDirectory() as t:
    root=Path(t);path=root/'evidence';path.mkdir();f=path/'browser-results.json';f.write_text(json.dumps({'status':'PASS','groups':[{'id':x,'status':'PASS'} for x in expected],'private':'synthetic-private'}))
    with patch.object(m,'ROOT',root),patch.object(m,'ph_combined_mode',return_value=combined):result=m.staff_result_diagnostics(path)
    self.assertEqual([g['id'] for g in result['groups']],expected);self.assertNotIn('synthetic-private',json.dumps(result))
    f.write_text(json.dumps({'status':'FAIL','groups':[{'id':'forged','status':'PASS'}],'failedGroup':expected[-1]}))
    with patch.object(m,'ROOT',root),patch.object(m,'ph_combined_mode',return_value=combined):result=m.staff_result_diagnostics(path)
    self.assertEqual(result['groups'],[]);self.assertEqual(result['failedGroup'],expected[-1]);self.assertEqual(result['browser'],'FAIL')
 def test_stage_duration_is_bounded_and_original_limits_remain(self):
  import inspect
  text=inspect.getsource(m.ph_stage);self.assertIn("if runtime and ph_combined_mode():remaining=min(remaining,900)",text);self.assertIn('MemoryMax=',text);self.assertIn('IPAddressDeny=any',text)

 def test_database_result_distinguishes_actual_proofs_and_redacts_input(self):
  state={'relayContainerRunning':'PASS','relayDatabaseReady':'PASS','relayTransportReady':'PASS','relayContainerId':'c'*64,'relayNetworkId':'b'*64,'staff':'NOT_RUN','dbCounts':{'readinessProbes':1,'tlsConnections':2,'authenticationProbes':2}}
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);self.assertNotEqual(m.relay_database_diagnostics(p,state)['jdbc'],'PASS')
   for filename,fields in [('tls-readiness.json',['certificateAndHostnameVerified','invalidHostnameRejected']),('database-authentication.json',['validCredentialsAccepted','invalidCredentialsRejected'])]:
    data=dict(status='PASS',private='synthetic-private');data.update({k:True for k in fields});f=p/filename;f.write_text(json.dumps(data));f.chmod(0o600)
   result=m.relay_database_diagnostics(p,state);self.assertEqual(result['tls'],'PASS');self.assertEqual(result['authentication'],'PASS');self.assertNotIn('synthetic-private',json.dumps(result));self.assertNotEqual(result['jdbc'],'PASS')
   (p/'database-authentication.json').chmod(0o644);self.assertEqual(m.relay_database_diagnostics(p,state)['authentication'],'EVIDENCE_UNVERIFIED')

 def test_supervisor_capture_is_bounded_and_drains_without_raw_persistence(self):
  import os,json
  read,write=os.pipe();stream=os.fdopen(read,'rb');capture=m.RelayOutputCapture(stream)
  try:
   payload=(json.dumps({'relayFailure':'RuntimeError','code':'RELAY_TARGET_INTEGRITY','rawTextIncluded':False,'automaticRetry':False,'private':'synthetic-private'})+'\n').encode()+b'synthetic-private\n'*10000
   # Writer thread exercises a payload much larger than a pipe or capture buffer.
   import threading
   def writer():
    with os.fdopen(write,'wb') as f:f.write(payload)
   w=threading.Thread(target=writer);w.start();w.join(timeout=3);self.assertFalse(w.is_alive());result=capture.diagnostics(1)
   self.assertEqual(result['code'],'RELAY_TARGET_INTEGRITY');self.assertEqual(result['childClassification'],'RuntimeError');self.assertTrue(result['outputTruncated']);self.assertTrue(result['readerStopped']);self.assertLessEqual(len(capture.data),65536);self.assertNotIn('synthetic-private',json.dumps(result));self.assertFalse(result['rawTextIncluded'])
  finally:self.assertTrue(capture.close())
  self.assertEqual(len(capture.data),0)
 def test_supervisor_unknown_malformed_and_forged_messages_fail_closed(self):
  import json
  for raw in [b'synthetic-private',b'{malformed',b'['*1500+b']'*1500,json.dumps({'relayFailure':[],'code':{},'rawTextIncluded':False,'automaticRetry':False}).encode(),json.dumps({'relayFailure':'synthetic-private','code':'RELAY_TARGET_INTEGRITY','rawTextIncluded':False,'automaticRetry':False}).encode(),json.dumps({'relayFailure':'RuntimeError','code':'synthetic-private','rawTextIncluded':False,'automaticRetry':False}).encode(),json.dumps({'relayFailure':'RuntimeError','code':'RELAY_TARGET_INTEGRITY','rawTextIncluded':True,'automaticRetry':False}).encode()]:
   result=m.relay_launch_diagnostics(raw,1);self.assertEqual(result['code'],'RELAY_STARTUP_FAILED');self.assertEqual(result['childClassification'],'UNKNOWN');self.assertNotIn('synthetic-private',json.dumps(result))
  self.assertEqual(m.relay_launch_diagnostics(b'',-9)['supervisorExitCode'],-9);self.assertEqual(m.relay_launch_diagnostics(b'','synthetic-private')['supervisorExitCode'],'UNKNOWN');self.assertEqual(m.relay_launch_diagnostics(b'',0)['code'],'RELAY_STARTUP_FAILED')
 def test_reader_stop_is_deterministic_without_eof(self):
  import os
  read,write=os.pipe();capture=m.RelayOutputCapture(os.fdopen(read,'rb'))
  try:self.assertTrue(capture.close());self.assertFalse(capture.thread.is_alive())
  finally:os.close(write)
 def test_unit_failure_facts_are_narrow_and_never_infer_unavailable_cause(self):
  import subprocess
  raw='LoadState=loaded\nActiveState=failed\nResult=oom-kill\nExecMainCode=2\nExecMainStatus=9\nMemoryMax=67108864\nMemoryPeak=123456\nTasksMax=32\nCPUQuotaPerSecUSec=100ms\nUser='+str(m.os.getuid())+'\nIPAccounting=yes\nIPIngressPackets=0\nIPEgressPackets=18446744073709551615\nprivate=synthetic-private'
  with patch.object(m,'PH_ORIGINAL_RUN',return_value=raw) as run:result=m.relay_unit_failure_facts('cinenest-part1-relay-123')
  self.assertEqual(run.call_count,1);self.assertEqual(run.call_args.kwargs['timeout'],3);self.assertEqual(result['Result'],'oom-kill');self.assertEqual(result['ExecMainStatus'],9);self.assertEqual(result['IPEgressPackets'],'UNKNOWN');self.assertTrue(result['configuredUidMatches']);self.assertNotIn('synthetic-private',json.dumps(result))
  with patch.object(m,'PH_ORIGINAL_RUN',side_effect=subprocess.CalledProcessError(1,['systemctl'],stderr='synthetic-private')):self.assertEqual(m.relay_unit_failure_facts('cinenest-part1-relay-123'),{'status':'UNAVAILABLE','rawTextIncluded':False})
  with patch.object(m,'PH_ORIGINAL_RUN') as run,self.assertRaises(RuntimeError):m.relay_unit_failure_facts('foreign-unit')
  run.assert_not_called()
 def test_capture_cleanup_does_not_weaken_unit_ownership_or_wait(self):
  from unittest.mock import Mock
  adapter=object.__new__(m.HostedRelayTransport);adapter.process=Mock();adapter.capture=Mock();adapter.capture.close.return_value=True
  with patch.object(m,'relay_stop') as stop:adapter.close(Path('/tmp/synthetic'))
  stop.assert_called_once();adapter.process.wait.assert_called_once_with(timeout=10);adapter.capture.close.assert_called_once()
  adapter.capture.reset_mock();adapter.capture.close.return_value=True
  with patch.object(m,'relay_stop',side_effect=RuntimeError('foreign')),self.assertRaises(RuntimeError):adapter.close(Path('/tmp/synthetic'))
  adapter.capture.close.assert_called_once()
 def test_launch_summary_only_emits_allowlisted_fields(self):
  import json
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);data={'code':'RELAY_TARGET_INTEGRITY','childClassification':'RuntimeError','supervisorExitCode':1,'rawTextIncluded':False,'automaticRetry':False,'outputTruncated':False,'readerStopped':True,'parentFailureCode':'RELAY_STARTUP_FAILED','private':'synthetic-private','unit':{'status':'AVAILABLE','LoadState':'loaded','ActiveState':'failed','Result':'exit-code','ExecMainCode':1,'ExecMainStatus':1,'MemoryMax':67108864,'MemoryPeak':2000,'TasksMax':32,'IPIngressPackets':0,'IPEgressPackets':0,'configuredUidMatches':True,'cpuQuotaMatches':True,'ipAccountingEnabled':True,'private':'synthetic-private'}};f=p/'relay-launch-failure.json';f.write_text(json.dumps(data));f.chmod(0o600);result=m.relay_diagnostics(p);self.assertEqual(result['launch']['code'],'RELAY_TARGET_INTEGRITY');self.assertEqual(result['launch']['supervisorExitCode'],1);self.assertNotIn('synthetic-private',json.dumps(result))
 def test_closed_consumed_slot_cannot_be_rearmed_or_have_history_removed(self):
  import runpy,copy
  v=runpy.run_path(str(R/'knowledge/execution/validate_execution.py'));self.assertEqual(v['PH_RECORD']['previousCombinedExecutionAttempt']['status'],'CLOSED_CONSUMED')
  for mutate in [lambda r:r['previousCombinedExecutionAttempt'].update(status='READY',attemptsConsumed=0,dispatches=0),lambda r:r['qualification'].pop('combinedDatabaseStaffRun'),lambda r:r['previousRelayStartupExecutionAttempt'].update(status='READY',attemptsConsumed=0,dispatches=0),lambda r:r['qualification'].pop('relayStartupSuccessorRun'),lambda r:r['previousPrelaunchExecutionAttempt'].update(status='READY',attemptsConsumed=0,dispatches=0),lambda r:r['qualification'].pop('relayPrelaunchRun')]:
   bad=copy.deepcopy(v['PH_RECORD']);mutate(bad);self.assertTrue(v['TRANSPORT_record_errors'](bad))

 def test_prelaunch_supervisor_failures_are_fixed_classifications_without_raw_values(self):
  for phrase,category in [('sudo: The no new privileges flag is set','PRIVILEGE_BLOCKED'),('sudo: a password is required','PRIVILEGE_BLOCKED'),('Failed to connect to bus','MANAGER_BUS_UNAVAILABLE'),('Unknown assignment: synthetic-private','PROPERTY_REJECTED'),('Failed to parse IP address prefix: synthetic-private','PROPERTY_REJECTED'),('Failed to resolve user synthetic-private','IDENTITY_RESOLUTION_FAILED'),('Unit synthetic-private already exists','UNIT_COLLISION'),('Failed to execute synthetic-private','EXECUTABLE_UNAVAILABLE'),('No space left on device','LOCAL_STORAGE_EXHAUSTED'),('Cannot allocate memory','MEMORY_EXHAUSTED'),('Failed to start transient service unit','UNIT_CREATION_FAILED')]:
   raw=(phrase+' synthetic-private').encode();d=m.relay_launch_diagnostics(raw,1);self.assertEqual(d['supervisorFailureClass'],category);self.assertEqual(d['retainedOutputBytes'],len(raw));self.assertNotIn('synthetic-private',json.dumps(d));self.assertFalse(d['rawTextIncluded'])
  self.assertEqual(m.relay_launch_diagnostics(b'synthetic-private',1)['supervisorFailureClass'],'UNKNOWN')
 def test_collected_unit_defaults_are_not_policy_failure_evidence(self):
  with patch.object(m,'PH_ORIGINAL_RUN',return_value='LoadState=not-found\nActiveState=inactive\nResult=success\nExecMainStatus=0\n'):d=m.relay_unit_failure_facts('cinenest-part1-relay-123')
  self.assertEqual(d,{'status':'UNAVAILABLE','unitPresence':'NOT_FOUND','rawTextIncluded':False});self.assertNotIn('configuredUidMatches',d)
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);f=p/'relay-launch-failure.json';f.write_text(json.dumps({'unit':{'status':'AVAILABLE','LoadState':'not-found','Result':'success','ExecMainStatus':0,'configuredUidMatches':False}}));f.chmod(0o600);unit=m.relay_diagnostics(p)['launch']['unit'];self.assertEqual(unit['status'],'UNAVAILABLE');self.assertEqual(unit['unitPresence'],'NOT_FOUND');self.assertEqual(unit['Result'],'UNKNOWN');self.assertEqual(unit['ExecMainStatus'],'UNKNOWN');self.assertEqual(unit['configuredUidMatches'],'UNKNOWN')

 def test_new_slot_cannot_inherit_previous_preparation_or_override_old_history(self):
  import runpy,copy
  v=runpy.run_path(str(R/'knowledge/execution/validate_execution.py'));record=copy.deepcopy(v['PH_RECORD']);g=v['TRANSPORT_runtime_errors'].__globals__
  record['qualification'].pop('roomCalendarSourcePreparation',None)
  with patch.dict(g,{'PH_errors':lambda:[],'PH_RECORD':record}),patch.object(m.time,'time',return_value=record['transportExecutionAttempt']['approvedAtEpoch']+1):self.assertTrue(v['TRANSPORT_runtime_errors']())
  self.assertEqual(record['previousCombinedExecutionAttempt']['requestSha256'],'f3bbdaa80b4e40c8eb2996379a402e452010d4dfbfb58e5ddf5ccedba034d928');self.assertEqual(record['previousCombinedExecutionAttempt']['dispatches'],1)
  bad=copy.deepcopy(record);bad['transportExecutionAttempt']['requestSha256']=bad['previousCombinedExecutionAttempt']['requestSha256'];self.assertTrue(v['TRANSPORT_record_errors'](bad))

 def test_manager_and_preentry_failures_keep_safe_facts_without_messages(self):
  raw=b'Finished with result: oom-kill\nMain processes terminated with: code=killed/status=9/KILL\nMemoryError: synthetic-private\n'
  d=m.relay_launch_diagnostics(raw,1);self.assertEqual(d['managerResult'],'oom-kill');self.assertEqual(d['managerExitStatus'],9);self.assertEqual(d['managerExitLabel'],'KILL');self.assertEqual(d['pythonStartupClass'],'MemoryError');self.assertNotIn('synthetic-private',json.dumps(d))
  d=m.relay_launch_diagnostics(b'Main processes terminated with: code=exited/status=203/EXEC\n',1);self.assertEqual(d['managerExitStatus'],203);self.assertEqual(d['managerExitLabel'],'EXEC')
  d=m.relay_launch_diagnostics(b'Main processes terminated with: code=exited/status=999/PRIVATE\n',1);self.assertEqual(d['managerExitStatus'],'UNKNOWN');self.assertEqual(d['managerExitLabel'],'UNKNOWN')

class VenueCodeFixtureControls(unittest.TestCase):
 def test_actual_expression_rejects_old_lowercase_and_passes_locale_independent_java_contract(self):
  import re,subprocess,hashlib
  fixture=(R/'backend/src/test/java/com/cinenest/StaffOidcJourneyIT.java').read_text();old='"S"+venue.toString().replace("-","")';new=old+'.toUpperCase(java.util.Locale.ROOT)'
  self.assertEqual(fixture.count(new),1)
  schema=(R/'backend/src/main/resources/db/migration/V3__venue_room_catalog.sql').read_text();pattern=re.search(r"code VARCHAR\(64\).*?CHECK\(code ~ '([^']+)'\)",schema).group(1)
  source='''import java.util.*;public class VenueCodeContract {public static void main(String[] args){Set<String> codes=new HashSet<>();for(Locale locale:List.of(Locale.ROOT,Locale.US,Locale.forLanguageTag("tr-TR"))){Locale.setDefault(locale);for(String id:List.of("12345678-abcd-4abc-8def-123456789abc","abcdefab-cdef-4abc-8def-abcdefabcdef","00000000-0000-4000-8000-000000000000")){UUID venue=UUID.fromString(id);String old=OLD;String code=NEW;if(!code.matches("PATTERN")||code.length()>64||!code.equals("S"+id.replace("-","").toUpperCase(Locale.ROOT)))throw new AssertionError();if(id.contains("a")&&old.matches("PATTERN"))throw new AssertionError();if(locale.equals(Locale.ROOT)&&!codes.add(code))throw new AssertionError();}}System.out.println("PASS locale-independent UUID venue contract; old lowercase rejected");}}'''.replace('OLD',old).replace('NEW',new).replace('PATTERN',pattern)
  with tempfile.TemporaryDirectory(prefix='cinenest-venue-contract-') as t:
   p=Path(t);(p/'VenueCodeContract.java').write_text(source)
   compile=subprocess.run([str(Path(os.environ['JAVA_HOME'])/'bin/javac') if os.environ.get('JAVA_HOME') else 'javac','-J-Xmx256m','--release','25','-d',t,str(p/'VenueCodeContract.java')],capture_output=True,text=True,timeout=30);self.assertEqual(compile.returncode,0,compile.stderr)
   run=subprocess.run([str(Path(os.environ['JAVA_HOME'])/'bin/java') if os.environ.get('JAVA_HOME') else 'java','-Xmx128m','-XX:ActiveProcessorCount=2','-cp',t,'VenueCodeContract'],capture_output=True,text=True,timeout=10);self.assertEqual(run.returncode,0,run.stderr);self.assertIn('old lowercase rejected',run.stdout)
 def test_only_normalization_bytes_changed_and_sql_literals_grants_migrations_preserved(self):
  import subprocess,hashlib,copy,runpy
  f='backend/src/test/java/com/cinenest/StaffOidcJourneyIT.java';old=subprocess.check_output(['git','show','fa223970e573d6578b92534cce890aa6872b20a6:'+f],cwd=R);current=v_predecessor_fixture();a=b'"S"+venue.toString().replace("-","")';b=a+b'.toUpperCase(java.util.Locale.ROOT)';self.assertEqual(current,old.replace(a,b,1));self.assertEqual(hashlib.sha256(old).hexdigest(),'45a86367972e55cc54fb736294e8d8a3b09f4856db202ab8635e178fb6d77ac4')
  x=m.part1_fixture_sql_manifest(old,hashlib.sha256(old).hexdigest());y=m.part1_fixture_sql_manifest(current,hashlib.sha256(current).hexdigest());x.pop('fixtureSha256');y.pop('fixtureSha256');self.assertEqual(x,y)
  v=runpy.run_path(str(R/'knowledge/execution/validate_execution.py'));state=v['PH_RECORD'];self.assertEqual(v['PH_venue_fixture_errors'](state),[]);self.assertEqual(state['previousNumericRelayExecutionAttempt']['status'],'CLOSED_CONSUMED')
 def test_amendment_forgery_scope_expansion_and_runtime_rearm_fail_closed(self):
  import runpy,copy
  v=runpy.run_path(str(R/'knowledge/execution/validate_execution.py'));state=v['PH_RECORD']
  for key,value in [('status','REQUESTED'),('requestRaw','{}'),('ownerEvidenceRaw','forged'),('candidateSha256','0'*64),('fixture','unapproved.java')]:
   bad=copy.deepcopy(state);bad['venueCodeAmendment'][key]=value
   with self.subTest(key=key):self.assertTrue(v['PH_venue_fixture_errors'](bad))
  bad=copy.deepcopy(state);bad['venueEffectiveFixtureSqlAdmission']['manifest']['sqlLiterals'].append('GRANT ALL');self.assertTrue(v['PH_venue_fixture_errors'](bad))
  bad=copy.deepcopy(state);bad['previousNumericRelayExecutionAttempt'].update(status='READY',attemptsConsumed=0,dispatches=0);self.assertTrue(v['PH_venue_fixture_errors'](bad))

class FixtureDatabaseDiagnosticControls(unittest.TestCase):
 def test_fixed_sqlstate_table_constraint_and_seed_context_without_secrets(self):
  import xml.etree.ElementTree as ET
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);report=root/'backend/target/surefire-reports';report.mkdir(parents=True);tree=ET.Element('testsuite');error=ET.SubElement(tree,'testcase');error=ET.SubElement(error,'error',message='PRIVATE password=never SQL state [23514]; relation "venue" violates check constraint "venue_code_check"');error.text='at com.cinenest.StaffOidcJourneyIT.seedStaffWorkflows(StaffOidcJourneyIT.java:39) PRIVATE_TOKEN';ET.ElementTree(tree).write(report/'TEST-com.cinenest.StaffOidcJourneyIT.xml')
   with patch.object(m,'ROOT',root):d=m.fixture_database_diagnostics(root)
   self.assertEqual(d['databaseFailures'],[{'sqlStates':['23514'],'tables':['cinenest_rooms.venue'],'constraints':['venue_code_check'],'operation':'SEED_STAFF_WORKFLOWS','fixtureLines':[39]}]);self.assertNotIn('PRIVATE',json.dumps(d));self.assertNotIn('password',json.dumps(d));self.assertFalse(d['rawTextIncluded'])
 def test_unknown_identifiers_values_and_malformed_reports_are_not_disclosed(self):
  import xml.etree.ElementTree as ET
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);report=root/'backend/target/surefire-reports';report.mkdir(parents=True);p=report/'TEST-com.cinenest.StaffOidcJourneyIT.xml';tree=ET.Element('testsuite');e=ET.SubElement(tree,'error',message='SQLState: SECRT table "private_secret" constraint "private_secret"');e.text='INSERT secret bearer=PRIVATE';ET.ElementTree(tree).write(p)
   with patch.object(m,'ROOT',root):d=m.fixture_database_diagnostics(root)
   self.assertEqual(d['databaseFailures'],[{'sqlStates':['UNKNOWN'],'tables':[],'constraints':[],'operation':'UNKNOWN','fixtureLines':[]}]);self.assertNotIn('secret',json.dumps(d));p.write_text('<broken')
   with patch.object(m,'ROOT',root):self.assertEqual(m.fixture_database_diagnostics(root)['databaseFailures'],[])

class HostedBrowserReceiverControls(unittest.TestCase):
 def facts(self):
  state={'runId':'123','sha':'a'*40,'path':'/tmp/cinenest-customer-credential-test','consumed':True,'smoke':'PASS','browserOwnerUid':1001};ref={'unit':'cinenest-native-123','runId':'123','sha':'a'*40};values={'CINENEST_STAFF_BROWSER_PLACEMENT':'HOSTED_PART1','CINENEST_STAFF_OIDC_RUN':state['path'],'CINENEST_STAFF_BROWSER_CONFIG':state['path']+'/staff-browser-config.json'};group='0::/cinenest.slice/cinenest-part1.slice/cinenest-part1-123.slice/cinenest-native-123.service';status={'NoNewPrivs':'1','Seccomp':'2','CapEff':'0000000000000000'};limits={'cpu':1,'memory':2147483648,'swap':0,'tasks':256};args=['/pinned/node',str(R/'frontend/tests/staff-oidc-e2e.mjs')];return [state,ref,values,group,1001,status,limits,args,'/pinned/node']
 def test_approved_hosted_placement_is_distinct_from_legacy_and_exactly_accepted(self):
  import inspect,re
  facts=self.facts();self.assertEqual(m.ph_browser_identity_errors(*facts),[]);self.assertNotRegex(facts[3],r'0::/system.slice/(?:cinenest-customer-credential-[A-Za-z0-9_-]+-worker-[a-z-]+|cinenest-native-[0-9]+)\.service');self.assertIn('0::/system.slice/',inspect.getsource(m.unit_env_exec))
 def test_wrong_owner_slice_run_reference_caps_limits_or_command_are_rejected(self):
  import copy
  cases=[(0,'consumed',False),(0,'smoke','FAIL'),(0,'runId','124'),(1,'sha','b'*40),(2,'CINENEST_STAFF_OIDC_RUN','/tmp/foreign'),(2,'CINENEST_STAFF_BROWSER_PLACEMENT','OWNER_LOCAL'),(5,'NoNewPrivs','0'),(5,'Seccomp','0'),(5,'CapEff','0001'),(6,'cpu',2),(6,'memory',2147483649),(6,'swap',1),(6,'tasks',257)]
  for index,key,value in cases:
   facts=copy.deepcopy(self.facts());facts[index][key]=value
   with self.subTest(index=index,key=key):self.assertTrue(m.ph_browser_identity_errors(*facts))
  for index,value in [(3,'0::/system.slice/cinenest-native-123.service'),(3,'0::/cinenest.slice/cinenest-part1.slice/cinenest-part1-999.slice/cinenest-native-123.service'),(4,0),(4,1002),(7,['/pinned/node','unapproved.mjs'])]:
   facts=self.facts();facts[index]=value;self.assertTrue(m.ph_browser_identity_errors(*facts))
 def test_forbidden_environment_and_missing_genuine_session_never_execute(self):
  import io
  from types import SimpleNamespace
  for values in [{'GH_TOKEN':'synthetic-never-output'},{'NODE_OPTIONS':'synthetic-never-output'},{'LD_PRELOAD':'synthetic-never-output'}]:
   with patch.object(m.sys,'stdin',SimpleNamespace(buffer=io.BytesIO(json.dumps(values).encode()))),patch.object(m,'ph_state') as state,patch.object(m.os,'execvpe') as execute,self.assertRaises(RuntimeError):m.ph_browser_env(['/pinned/node','unapproved'])
   state.assert_not_called();execute.assert_not_called()
  with patch.object(m.sys,'stdin',SimpleNamespace(buffer=io.BytesIO(b'{}'))),patch.object(m,'ph_state',side_effect=RuntimeError('Genuine session unavailable')),patch.object(m.os,'execvpe') as execute,self.assertRaises(RuntimeError):m.ph_browser_env(['/pinned/node','unapproved'])
  execute.assert_not_called()
 def test_broker_receives_same_run_and_config_before_worker_environment_copy(self):
  from unittest.mock import Mock
  with tempfile.TemporaryDirectory(prefix='cinenest-browser-receiver-') as t:
   p=Path(t);(p/'tls').mkdir();(p/'tls/ca.crt').write_text('SYNTHETIC_PUBLIC_CA');(p/'tls/ca.crt').chmod(0o600);env={'CINENEST_CUSTOMER_CA':str(p/'tls/ca.crt')};child=Mock()
   with patch.object(m,'hosted_nss',return_value=p/'browser-home'),patch.object(m.subprocess,'Popen',return_value=child) as launch:self.assertIs(m.ph_runtime_browser(p,env),child)
   self.assertEqual(launch.call_args.kwargs['env']['NODE_EXTRA_CA_CERTS'],str(p/'tls/ca.crt'));self.assertEqual(launch.call_args.kwargs['env']['CINENEST_STAFF_OIDC_RUN'],str(p));self.assertEqual(env['CINENEST_STAFF_BROWSER_CONFIG'],str(p/'staff-browser-config.json'));self.assertEqual(env['CINENEST_STAFF_BROWSER_PLACEMENT'],'HOSTED_PART1')
 def test_only_dedicated_cli_uses_hosted_receiver(self):
  with patch.object(m,'ph_browser_env',return_value=37) as receiver:self.assertEqual(m.main(['--part1-hosted-browser-env','/pinned/node','fixture.mjs']),37)
  receiver.assert_called_once_with(['/pinned/node','fixture.mjs'])
 def test_hosted_command_and_payload_use_dedicated_receiver_without_tokens(self):
  from types import SimpleNamespace
  with tempfile.TemporaryDirectory(prefix='cinenest-browser-wiring-') as t:
   p=Path(t);(p/'session-started.json').write_text(json.dumps({'epoch':1000}));env={'CINENEST_STAFF_BROWSER_PLACEMENT':'HOSTED_PART1'}
   with patch.dict(m.os.environ,{'GITHUB_RUN_ID':'123'}),patch.object(m,'native_staff_artifacts',return_value=(p/'tools',p/'tools/browsers/chrome')),patch.object(m,'native_unit_args',side_effect=m.ph_native_unit_args),patch.object(m.shutil,'which',return_value='/pinned/node'),patch.object(m.time,'time',return_value=1001):args,active=m.native_staff_browser_args(p,{'runId':'123'},env,p/'browser-home')
   self.assertIn('--part1-hosted-browser-env',args);self.assertNotIn('--unit-env-exec',args);self.assertIn('--slice=cinenest-part1-123.slice',args);self.assertIn('--property=NoNewPrivileges=yes',args);self.assertLessEqual(active,450)
   env.update({k:'synthetic-public' for k in m.PH_PUBLIC});env['GH_TOKEN']='synthetic-private-token'
   with patch.object(m,'hosted_state',return_value={'runId':'123','sha':'a'*40}),patch.object(m,'native_staff_browser_args',return_value=(['owned-command'],30)),patch.object(m.subprocess,'run',return_value=SimpleNamespace(returncode=1)) as run,patch.object(m,'native_staff_browser_cleanup'):self.assertEqual(m.native_staff_browser_child(p,env,p/'browser-home'),1)
   payload=json.loads(run.call_args.kwargs['input']);self.assertTrue(set(m.PH_PUBLIC)<=set(payload));self.assertNotIn('GH_TOKEN',payload);self.assertNotIn('synthetic-private-token',json.dumps(payload))
 def test_actual_hosted_dispatcher_routes_receiver_before_context(self):
  with patch.object(m,'ph_browser_env',return_value=37) as receive,patch.object(m,'ph_context',side_effect=AssertionError('Must read bounded payload before source-context evaluation')):self.assertEqual(m.ph_main(['--part1-hosted-browser-env','/pinned/node','fixture.mjs']),37)
  receive.assert_called_once_with(['/pinned/node','fixture.mjs'])
 def test_executable_cli_reaches_strict_receiver_and_never_exposes_input(self):
  import subprocess,sys
  result=subprocess.run([sys.executable,'-B',str(R/'scripts/verify-staff-oidc-e2e.py'),'--part1-hosted-browser-env','/pinned/node','fixture.mjs'],input=json.dumps({'GH_TOKEN':'synthetic-private-never-output'}),capture_output=True,text=True,timeout=15)
  self.assertNotEqual(result.returncode,0);self.assertIn('Hosted browser environment rejected',result.stderr);self.assertNotIn('Exact hosted identity/ref/first-attempt context required',result.stderr);self.assertNotIn('synthetic-private-never-output',result.stdout+result.stderr)
 def test_actual_broker_log_reports_only_known_node_codes_and_source_positions(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);(p/'broker-private.log').write_text('PRIVATE value=never ERR_MODULE_NOT_FOUND at /secret/tests/staff-oidc-e2e.mjs:14:3')
   with patch.object(m,'ROOT',p):d=m.staff_result_diagnostics(p)
   self.assertEqual(d['browserProcessCodes'],['ERR_MODULE_NOT_FOUND']);self.assertEqual(d['browserFrames'],[{'line':14,'column':3}]);self.assertNotIn('PRIVATE',json.dumps(d));self.assertNotIn('/secret',json.dumps(d));self.assertNotIn('value=',json.dumps(d))
 def test_broker_diagnostics_allow_only_fixed_failure_codes(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);(p/'broker-private.log').write_text('PRIVATE token=never Owned nonroot unit environment receiver required\n')
   with patch.object(m,'ROOT',p):d=m.staff_result_diagnostics(p)
   self.assertEqual(d['browserReceiverCodes'],['LEGACY_RECEIVER_CGROUP_REJECTED']);self.assertNotIn('PRIVATE',json.dumps(d));self.assertNotIn('token=',json.dumps(d))


class HostedNodeApiTrustControls(unittest.TestCase):
 def test_missing_unrelated_or_untrusted_ca_fails_before_broker_spawn(self):
  from unittest.mock import Mock
  with tempfile.TemporaryDirectory(prefix='cn-node-ca-guard-') as t:
   p=Path(t);(p/'tls').mkdir();ca=p/'tls/ca.crt';ca.write_text('SYNTHETIC_PUBLIC_CA');ca.chmod(0o600)
   for env in [{},{'CINENEST_CUSTOMER_CA':'/unapproved/ca'},{'CINENEST_CUSTOMER_CA':str(ca),'NODE_EXTRA_CA_CERTS':'/unapproved/ca'},{'CINENEST_CUSTOMER_CA':str(ca),'NODE_TLS_REJECT_UNAUTHORIZED':'0'}]:
    with self.subTest(envKeys=list(env)),patch.object(m.subprocess,'Popen') as launch,self.assertRaisesRegex(RuntimeError,'Hosted browser exact private CA required'):m.ph_runtime_browser(p,env)
    launch.assert_not_called()
   env={'CINENEST_CUSTOMER_CA':str(ca)};ca.chmod(0o644)
   with patch.object(m.subprocess,'Popen') as launch,self.assertRaises(RuntimeError):m.ph_runtime_browser(p,env)
   launch.assert_not_called();ca.chmod(0o600)
   with patch.object(m.os,'getuid',return_value=0),patch.object(m.subprocess,'Popen') as launch,self.assertRaises(RuntimeError):m.ph_runtime_browser(p,env)
   launch.assert_not_called();target=p/'other.crt';ca.rename(target);ca.symlink_to(target)
   with patch.object(m.subprocess,'Popen') as launch,self.assertRaises(RuntimeError):m.ph_runtime_browser(p,env)
   launch.assert_not_called()
 def test_failure_kind_only_preserves_fixed_safe_classes(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)
   for kind,expected in [('TimeoutError','TimeoutError'),('AssertionError','AssertionError'),('PRIVATE_TOKEN_VALUE','UNKNOWN')]:
    (p/'browser-results.json').write_text(json.dumps({'status':'FAIL','failureKind':kind,'groups':[]}))
    with patch.object(m,'ROOT',p):d=m.staff_result_diagnostics(p)
    self.assertEqual(d['failureKind'],expected);self.assertNotIn('PRIVATE_TOKEN_VALUE',json.dumps(d))
 def test_real_node_requires_private_ca_and_still_rejects_wrong_hostname(self):
  import subprocess,ssl,socket,threading,shutil
  node=shutil.which('node');self.assertIsNotNone(node)
  with tempfile.TemporaryDirectory(prefix='cn-node-ca-tls-unit-') as t:
   p=Path(t);subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','1','-subj','/CN=localhost','-addext','subjectAltName=DNS:localhost','-keyout',str(p/'key.pem'),'-out',str(p/'cert.pem')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True,timeout=15)
   context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);context.load_cert_chain(str(p/'cert.pem'),str(p/'key.pem'))
   def probe(trust,hostname):
    server=socket.socket();server.bind(('127.0.0.1',0));server.listen(1);server.settimeout(5);port=server.getsockname()[1];errors=[]
    def serve():
     try:
      raw,_=server.accept()
      with raw:
       with context.wrap_socket(raw,server_side=True) as peer:peer.recv(4096);peer.sendall(b'HTTP/1.1 200 OK\r\nContent-Length: 2\r\nConnection: close\r\n\r\nOK')
     except ssl.SSLError:pass
     except Exception as e:errors.append(type(e).__name__)
     finally:server.close()
    worker=threading.Thread(target=serve);worker.start();env={k:os.environ[k] for k in ['PATH','HOME','LANG','LC_ALL'] if k in os.environ}
    if trust:env['NODE_EXTRA_CA_CERTS']=str(p/'cert.pem')
    js="const https=require('node:https');https.get({host:'127.0.0.1',port:Number(process.argv[1]),servername:process.argv[2]},r=>{r.resume();console.log(r.statusCode);}).on('error',e=>{console.log(['DEPTH_ZERO_SELF_SIGNED_CERT','SELF_SIGNED_CERT_IN_CHAIN','UNABLE_TO_VERIFY_LEAF_SIGNATURE','ERR_TLS_CERT_ALTNAME_INVALID'].includes(e.code)?e.code:'UNCLASSIFIED');process.exitCode=1;});"
    try:r=subprocess.run([node,'-e',js,str(port),hostname],env=env,capture_output=True,text=True,timeout=8)
    finally:worker.join(6);self.assertFalse(worker.is_alive());self.assertFalse(errors)
    return r.returncode,r.stdout.strip()
   code,kind=probe(False,'localhost');self.assertNotEqual(code,0);self.assertIn(kind,['DEPTH_ZERO_SELF_SIGNED_CERT','SELF_SIGNED_CERT_IN_CHAIN','UNABLE_TO_VERIFY_LEAF_SIGNATURE'])
   self.assertEqual(probe(True,'localhost'),(0,'200'));code,kind=probe(True,'unapproved.invalid');self.assertNotEqual(code,0);self.assertEqual(kind,'ERR_TLS_CERT_ALTNAME_INVALID')




def v_predecessor_fixture():
 import runpy
 v=runpy.run_path(str(R/'knowledge/execution/validate_execution.py'));return v['PH_booking_predecessor_fixture'](v['PH_RECORD'])


class BookingInventoryAmendmentControls(unittest.TestCase):
 def test_exact_approved_current_candidates_and_effective_sql(self):
  import runpy,hashlib
  v=runpy.run_path(str(R/'knowledge/execution/validate_execution.py'));r=v['PH_RECORD'];self.assertEqual(v['PH_booking_errors'](r),[])
  for name,c in r['bookingInventoryAmendment']['candidates'].items():self.assertEqual(hashlib.sha256((R/name).read_bytes()).hexdigest(),r['roomCalendarAmendment']['candidates'].get(name,c)['candidateSha256'])
  self.assertNotEqual(r['fixtureSqlAdmission']['manifest']['fixtureSha256'],r['effectiveFixtureSqlAdmission']['manifest']['fixtureSha256']);self.assertEqual(r['fixtureSqlAdmission']['manifest']['migrations'],r['effectiveFixtureSqlAdmission']['manifest']['migrations'])
 def test_missing_forged_approval_candidate_and_sql_expansion_refused(self):
  import runpy,copy
  v=runpy.run_path(str(R/'knowledge/execution/validate_execution.py'))
  for key,value in [('status','REQUESTED'),('ownerApproval','NONE'),('requestRaw','{}'),('ownerEvidenceRaw','forged'),('editablePathsExactly',[])]:
   r=copy.deepcopy(v['PH_RECORD']);r['bookingInventoryAmendment'][key]=value;self.assertTrue(v['PH_booking_errors'](r))
  r=copy.deepcopy(v['PH_RECORD']);r['effectiveFixtureSqlAdmission']['manifest']['sqlLiterals'].append('GRANT ALL');self.assertTrue(v['PH_booking_errors'](r))
 def test_predecessor_nodeca_cannot_be_rearmed(self):
  import runpy,copy
  v=runpy.run_path(str(R/'knowledge/execution/validate_execution.py'));r=copy.deepcopy(v['PH_RECORD']);r['previousNodeCaExecutionAttempt'].update(status='READY',dispatches=0,attemptsConsumed=0);self.assertTrue(v['TRANSPORT_record_errors'](r))
 def test_exact_identifier_privileges_and_negative_authorization_columns(self):
  source=(R/m.SQL_INPUT).read_text()
  self.assertIn('GRANT UPDATE(account_id) ON cinenest_identity.account_scope TO staff_oidc_runtime',source);self.assertIn('GRANT UPDATE(grant_id) ON cinenest_identity.access_grant TO staff_oidc_runtime',source)
  for c in ['account_id','permission','scope_kind','venue_id','state','valid_from','valid_until','revision']:self.assertIn("NOT has_column_privilege(current_user,'cinenest_identity.access_grant','"+c+"','UPDATE')",source)
  self.assertIn("NOT has_column_privilege(current_user,'cinenest_identity.account_scope','venue_id','UPDATE')",source);self.assertNotIn('GRANT ALL',source);self.assertNotIn('ON ALL TABLES',source)
 def test_two_inventory_actions_use_same_operational_grant_security(self):
  source=(R/'backend/src/main/java/com/cinenest/identity/internal/DatabaseScopedAuthorization.java').read_text()
  self.assertIn('if(Set.of("inventory.read","inventory.block.create").contains(action))',source);self.assertIn('if(CredentialEpochSessions.operational(caller))return matchedOperationalGrant(actor,venue,action,lock).isPresent()',source)
  for check in ['!actor.equals(credential.account())','!accountClass.equals(credential.accountClass())','!member(actor, venue, lock)',"scope_kind = 'VENUE' AND state = 'ACTIVE'",'valid_from <= clock_timestamp() AND valid_until > clock_timestamp()','ORDER BY grant_id FOR UPDATE','isActualTransactionActive()']:self.assertIn(check,source)
 def test_hold_denial_does_not_replace_real_overlap_rejections(self):
  source=(R/'frontend/tests/staff-oidc-e2e.mjs').read_text()
  for check in ['staffWorkflowCall(page, blocks, "POST", conflict)).status, 409','staffWorkflowCall(page, blocks, "POST", held)).status, 409','staffWorkflowCall(page, "/api/holds", "POST", hold)).status, 403']:self.assertIn(check,source)
 def test_roomblock_profile_and_production_guards_unchanged(self):
  import hashlib
  self.assertEqual(hashlib.sha256((R/'backend/src/main/java/com/cinenest/booking/internal/RoomBlocks.java').read_bytes()).hexdigest(),'1e0974225fc775b14f869ab2299c77c5e63b59af0caf5b81af450aea1306abd4')
 def test_new_runtime_slot_has_immutable_limits_and_no_local_transfer(self):
  import runpy,json
  r=runpy.run_path(str(R/'knowledge/execution/validate_execution.py'))['PH_RECORD'];q=json.loads(r['bookingInventoryAmendment']['requestRaw']);self.assertEqual(q['execution']['maximumDispatches'],1);self.assertEqual(q['execution']['maximumRuntimeCleanupSeconds'],1800);self.assertEqual(q['financial']['maximumAdditionalSpendingUSD'],0);self.assertEqual(q['execution']['ownerLocalSession'],'PRESERVE_UNUSED_NO_TRANSFER');self.assertEqual(len(q['preserveConsumedRunIds']),17)


class DuplicateCookieAmendmentControls(unittest.TestCase):
 def test_exact_user_reply_and_two_candidates_verified(self):
  import runpy,hashlib
  v=runpy.run_path(str(R/'knowledge/execution/validate_execution.py'));r=v['PH_RECORD'];self.assertEqual(v['PH_cookie_errors'](r),[])
  for n,c in r['duplicateCookieAmendment']['candidates'].items():self.assertEqual(hashlib.sha256((R/n).read_bytes()).hexdigest(),c['candidateSha256'])
 def test_forged_reply_missing_approval_extra_paths_and_candidate_drift_refused(self):
  import runpy,copy
  v=runpy.run_path(str(R/'knowledge/execution/validate_execution.py'))
  for k,value in [('status','REQUESTED'),('ownerApproval','NONE'),('ownerEvidenceRaw','{}'),('requestRaw','{}'),('editablePathsExactly',[])]:
   r=copy.deepcopy(v['PH_RECORD']);r['duplicateCookieAmendment'][k]=value;self.assertTrue(v['PH_cookie_errors'](r))
  r=copy.deepcopy(v['PH_RECORD']);n=next(iter(r['duplicateCookieAmendment']['candidates']));r['duplicateCookieAmendment']['candidates'][n]['candidateSha256']='0'*64;self.assertTrue(v['PH_cookie_errors'](r))
 def test_prior_booking_attempt_cannot_be_rearmed(self):
  import runpy,copy
  v=runpy.run_path(str(R/'knowledge/execution/validate_execution.py'));r=copy.deepcopy(v['PH_RECORD']);r['previousBookingInventoryExecutionAttempt'].update(status='READY',dispatches=0,attemptsConsumed=0);self.assertTrue(v['TRANSPORT_record_errors'](r))
 def test_mandatory_ci_rejects_staff_frontend_source_drift(self):
  spec=importlib.util.spec_from_file_location('cookie_ci_verifier_negative',R/'scripts/verify-serverless.py');runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner);ci=json.loads((R/'knowledge/execution/status.json').read_text())['serverlessImplementation']['ciSqlQualification'];read=Path.read_bytes
  def changed(p):return b'UNAPPROVED' if p==R/'frontend/lib/staff-oidc-backend.ts' else read(p)
  env={'GITHUB_ACTIONS':'true','GITHUB_REPOSITORY':'Hasitha3513/Theater-Project','GITHUB_EVENT_NAME':'pull_request','RUNNER_ENVIRONMENT':'github-hosted','ImageOS':'ubuntu24'}
  with patch.dict(os.environ,env),patch('platform.machine',return_value='x86_64'),patch.object(os,'getuid',return_value=1001),patch.object(Path,'read_bytes',changed),self.assertRaisesRegex(ValueError,'Runtime source drift'):runner.verified_sql_packet(ci['requestRaw'].encode())
 def test_new_client_denial_precedes_transport_catch_and_preserves_other_refusals(self):
  source=(R/'frontend/lib/staff-oidc-backend.ts').read_text();start=source.index('export async function forwardStaffOidc');body=source[start:];self.assertLess(body.index('return empty(400)'),body.index('staffTransport(request)'));self.assertIn('return empty(503)',body);self.assertIn('return empty(404)',body);self.assertIn('return empty(405)',body);self.assertIn('if (cookies.length > 1) return empty(400)',body);self.assertIn('throw Error("unavailable")',source)


class RoomCalendarAmendmentControls(unittest.TestCase):
 def record(self):
  import runpy
  return runpy.run_path(str(R/'knowledge/execution/validate_execution.py'))
 def test_exact_approved_candidates_and_scope(self):
  import hashlib
  v=self.record();r=v['PH_RECORD'];self.assertEqual(v['PH_room_errors'](r),[]);a=r['roomCalendarAmendment'];self.assertEqual(len(a['editablePathsExactly']),19);self.assertEqual(len(a['additionalPathsExactly']),4)
  for n,c in a['candidates'].items():self.assertEqual(hashlib.sha256((R/n).read_bytes()).hexdigest(),c['candidateSha256'])
 def test_authority_missing_or_modified_is_rejected(self):
  import copy
  v=self.record()
  for field,value in [('requestRaw','{}'),('ownerEvidenceRaw','{}'),('ownerApproval','PENDING'),('requestSha256','0'*64),('editablePathsExactly',[]),('additionalPathsExactly',[]),('candidates',{})]:
   bad=copy.deepcopy(v['PH_RECORD']);bad['roomCalendarAmendment'][field]=value
   with self.subTest(field=field):self.assertTrue(v['PH_room_errors'](bad))
 def test_previous_cookie_attempt_cannot_be_rearmed(self):
  import copy
  v=self.record();bad=copy.deepcopy(v['PH_RECORD']);bad['previousDuplicateCookieExecutionAttempt'].update(status='READY',dispatches=0,attemptsConsumed=0);self.assertTrue(v['TRANSPORT_record_errors'](bad))
 def test_existing_sandbox_resource_and_no_retry_limits_unchanged(self):
  v=self.record();q=json.loads(v['PH_RECORD']['roomCalendarAmendment']['requestRaw']);r=q['futureRuntime'];self.assertEqual((r['maxCpu'],r['maxRamGiB'],r['totalMinutes'],r['runtimeAndCleanupMinutes'],r['cleanupReserveSeconds'],r['additionalSpendingUsd']),(4,8,45,30,120,0));self.assertIs(r['automaticRetries'],False);self.assertIs(r['secondDispatch'],False);self.assertEqual(len(q['priorConsumedRunIds']),19)
 def test_new_sql_is_explicit_read_only_and_denies_writes(self):
  v=self.record();q=json.loads(v['PH_RECORD']['roomCalendarAmendment']['requestRaw']);self.assertEqual(len(q['fixtureReadColumns']),26);self.assertIn('purchase_snapshot',q['fixtureReadColumns']);self.assertIn('quotation',q['fixtureReadColumns']);self.assertEqual(q['sqlDeltaReview']['removedSqlLiterals'],[]);self.assertEqual(len(q['sqlDeltaReview']['addedSqlLiterals']),2)
 def test_new_source_inventory_is_complete(self):
  v=self.record();r=v['PH_RECORD'];self.assertEqual(len(r['orderedPaths']),20)
  for n in r['roomCalendarAmendment']['additionalPathsExactly']:self.assertIn(n,r['sourceSha256'])


 def test_software_complete_requires_genuine_current_run_and_verified_cleanup(self):
  import copy
  v=self.record();r=v['PH_RECORD'];p=r['qualification']['roomCalendarRun'];self.assertEqual((p['id'],p['status'],p['cleanup']),(48920410127,'PASS','PASS'));self.assertEqual((r['transportExecutionAttempt']['status'],r['transportExecutionAttempt']['attemptsConsumed'],r['transportExecutionAttempt']['dispatches']),('CLOSED_CONSUMED',1,1))
  for field,value in [('status','FAIL_STOPPED'),('cleanup','FAIL'),('id',0),('sourceSha','0'*40),('attemptsConsumed',0),('sandboxGroupsPassed',0)]:
   bad=copy.deepcopy(r);bad['qualification']['roomCalendarRun'][field]=value
   with self.subTest(field=field):self.assertTrue(v['TRANSPORT_record_errors'](bad))
 def test_unexecuted_browser_or_database_result_cannot_be_complete(self):
  import copy
  v=self.record()
  for phase in ['browser','jdbc','tls','authentication']:
   bad=copy.deepcopy(v['PH_RECORD']);p=bad['qualification']['roomCalendarRun']
   if phase=='browser':p['diagnostics']['groups'][0]['status']='NOT_RUN'
   else:p['database'][phase]='NOT_RUN'
   with self.subTest(phase=phase):self.assertTrue(v['TRANSPORT_record_errors'](bad))

if __name__=='__main__':unittest.main()
