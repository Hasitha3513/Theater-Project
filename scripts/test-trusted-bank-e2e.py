"""Offline bank admission/resource-control refusal tests. No container or application startup."""
from pathlib import Path
import importlib.util,json,tempfile,unittest
from unittest.mock import patch
import sys
sys.dont_write_bytecode=True
P=Path(__file__).with_name('verify-trusted-bank-e2e.py');spec=importlib.util.spec_from_file_location('bank_qualification',P);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class Tests(unittest.TestCase):
 def test_exact_resource_helper_is_pinned(self):self.assertEqual(m.digest(m.HELPER),m.HELPER_SHA)
 def test_default_is_not_runtime(self):
  with patch.object(m.utility,'supervise',side_effect=AssertionError('Unexpected runtime')):self.assertEqual(m.main([]),0)
 def test_missing_sql_approval_is_refused(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'approval.json';p.write_text('{}');p.chmod(0o600)
   with patch.object(m,'source_admission',return_value={'sqlAdmission':{}}):
    with self.assertRaises(RuntimeError):m.sql_admission(str(p))
 def test_world_readable_sql_receipt_is_refused(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'approval.json';p.write_text('{}');p.chmod(0o644)
   with self.assertRaises(RuntimeError):m.sql_admission(str(p))
 def test_consumed_session_cannot_restart(self):
  with patch.object(m,'source_admission',return_value={'localSessionsConsumed':1}):
   with self.assertRaises(RuntimeError):m.consume_session(Path('/tmp/ignored'))
 def test_completion_rejects_missing_approval(self):
  with self.assertRaises(RuntimeError):m.completion_marker({})
 def test_completion_rejects_expired_approval(self):
  with patch.object(m,'source_pin',return_value='pin'):
   with self.assertRaises(RuntimeError):m.completion_marker({'completionSession':{'status':'APPROVED','source':'test','id':'TRUSTED_BANK_ROW_LOCK_CONTEXT_COMPLETION_1','sessions':1,'maximumSecondsIncludingCleanup':1800,'cloudExecution':False,'runtimeSourceSha256':'pin','sqlSha256':m.digest(m.MIGRATION),'recordedAtEpoch':1,'launchExpiresEpoch':2}})
 def test_exact_completion_preserves_prior_markers_and_refuses_drift(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);original=root/'consumed.json';original.write_text(json.dumps({'authoritySha256':m.AUTHORIZATION_SHA,'maximumSeconds':1800}))
   for sha in ['1cb9cd906114d1725e9e8ec3ff1db8bf05a4ace1e0a31f74ed47d5306bba40c0','ac2f04661442dae9480116bd3baa897087d04b1439abe7fc4968758b37e9bfbc']:
    q=root/('completion-'+sha)/'consumed.json';q.parent.mkdir();q.write_text(json.dumps({'authoritySha256':sha,'maximumSeconds':1800}))
   q=root/'completion-9ed4a558a6923c48726fadbd016bfc9ae86e4af5f2d609a3e614abc0835a85bd'/'consumed.json';q.parent.mkdir();q.write_text(json.dumps({'authoritySha256':'9ed4a558a6923c48726fadbd016bfc9ae86e4af5f2d609a3e614abc0835a85bd','maximumSeconds':900}))
   q=root/'completion-a7d7c687ef914ee3fa47f2762b751ce9e38e747f3561a8349e0f40f7370a20b6'/'consumed.json';q.parent.mkdir();q.write_text(json.dumps({'authoritySha256':'a7d7c687ef914ee3fa47f2762b751ce9e38e747f3561a8349e0f40f7370a20b6','maximumSeconds':900}))
   q=root/'completion-a16381274f4b0c634f5ba76cc9dece26f844ea13195dc6c741de79f18e5a92a0'/'consumed.json';q.parent.mkdir();q.write_text(json.dumps({'authoritySha256':'a16381274f4b0c634f5ba76cc9dece26f844ea13195dc6c741de79f18e5a92a0','maximumSeconds':900}))
   q=root/'completion-e6851e0f29e8f33cf74c0ca7ec85f99a0aa30471f44b68bad4653271cb5cd965'/'consumed.json';q.parent.mkdir();q.write_text(json.dumps({'authoritySha256':'e6851e0f29e8f33cf74c0ca7ec85f99a0aa30471f44b68bad4653271cb5cd965','maximumSeconds':900}))
   q=root/'completion-d68c0f937760eec4748b00a9746d23df039a4264c4bde296f4a80f0b5b1277bb'/'consumed.json';q.parent.mkdir();q.write_text(json.dumps({'authoritySha256':'d68c0f937760eec4748b00a9746d23df039a4264c4bde296f4a80f0b5b1277bb','maximumSeconds':900}))
   q=root/'completion-525e48f09767fdb03b7dcc0d7ffcaaa7632a11d86aa99c4b39ea271045b6ed40'/'consumed.json';q.parent.mkdir();q.write_text(json.dumps({'authoritySha256':'525e48f09767fdb03b7dcc0d7ffcaaa7632a11d86aa99c4b39ea271045b6ed40','maximumSeconds':900}))
   q=root/'completion-a6d912fa16abf11d8b39472d296047cb1ee56316653224b340453da1ebfcefb1'/'consumed.json';q.parent.mkdir();q.write_text(json.dumps({'authoritySha256':'a6d912fa16abf11d8b39472d296047cb1ee56316653224b340453da1ebfcefb1','maximumSeconds':900}))
   packet=root/'request.json';packet.write_text(json.dumps({'id':'TRUSTED_BANK_SESSION_REAUTH_COMPLETION_10','runtime':{'newSessions':1,'maximumSecondsIncludingCleanup':900},'sqlInputs':{p:m.digest(m.ROOT/p) for p in m.SQL_INPUTS}}))
   approval={'status':'APPROVED','source':'offline test only','id':'TRUSTED_BANK_SESSION_REAUTH_COMPLETION_10','sessions':1,'maximumSecondsIncludingCleanup':900,'cloudExecution':False,'runtimeSourceSha256':'pin','sqlSha256':m.digest(m.MIGRATION),'requestPath':str(packet),'requestSha256':m.digest(packet),'recordedAtEpoch':1000,'launchExpiresEpoch':2000}
   with patch.object(m,'source_pin',return_value='pin'),patch.object(m,'consumption_path',return_value=original),patch.object(m.time,'time',return_value=1100):
    marker=m.completion_marker({'completionSession':approval});self.assertFalse(marker.exists());self.assertTrue(original.exists())
    for key,value in [('runtimeSourceSha256','drift'),('maximumSecondsIncludingCleanup',1800),('launchExpiresEpoch',1050),('cloudExecution',True),('sessions',2)]:
     with self.assertRaises(RuntimeError):m.completion_marker({'completionSession':{**approval,key:value}})
    packet.write_text('{}')
    with self.assertRaises(RuntimeError):m.completion_marker({'completionSession':approval})
 def test_unsafe_custody_is_refused(self):
  with tempfile.TemporaryDirectory() as d:
   path=Path(d)/'link';path.symlink_to(Path(d),target_is_directory=True)
   with self.assertRaises(RuntimeError):m.utility.owned_path(path)
 def test_remote_docker_daemon_is_refused(self):
  with self.assertRaises(RuntimeError):m.utility.local_docker_environment({'DOCKER_HOST':'tcp://remote.invalid:2375'})
 def test_every_browser_group_is_required(self):self.assertEqual(len(m.BROWSER_GROUPS),11);self.assertEqual(len(set(m.BROWSER_GROUPS)),11)
if __name__=='__main__':unittest.main()
