"""Offline admission guards only. Does not start PostgreSQL,Chromium or containers."""
from pathlib import Path
import importlib.util,json,unittest,tempfile,os,sys
sys.dont_write_bytecode=True
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('cinema_runner',ROOT/'scripts/verify-booking-cinema-e2e.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class CinemaGuards(unittest.TestCase):
 def test_default_starts_no_resource(self):
  with patch.object(m.utility,'new_evidence',side_effect=AssertionError('No evidence/resource on default')):self.assertEqual(m.main([]),0)
 def test_qualified_helper_and_resource_boundaries(self):
  self.assertEqual(m.digest(m.HELPER),m.HELPER_SHA);self.assertEqual(m.utility.MAX_SECONDS,1800);self.assertEqual(m.utility.ACTIVE_SECONDS,1680);self.assertIn('postgres:18.6@sha256:',m.utility.IMAGE)
 def test_complete_groups_without_duplicate_names(self):self.assertEqual(len(m.BROWSER_GROUPS),16);self.assertEqual(len(set(m.BROWSER_GROUPS)),16)
 def test_exact_sql_inventory(self):self.assertEqual(len(m.SQL_INPUTS),6);self.assertIn('V48__customer_booking_cinema_integration.sql',m.SQL_INPUTS[0])
 def test_missing_receipt_fails_before_resource(self):
  with self.assertRaises(RuntimeError):m.sql_admission('/nonexistent/cinema.json')
 def test_public_receipt_fails_before_parsing(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/'sql.json';p.write_text('{}');p.chmod(0o644)
   with self.assertRaises(RuntimeError):m.sql_admission(p)
 def test_unapproved_sql_refused(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/'sql.json';p.write_text(json.dumps({'status':'REQUESTED_NOT_APPROVED'}));p.chmod(0o600)
   with patch.object(m,'source_admission',return_value={'sqlAdmission':{}}):
    with self.assertRaises(RuntimeError):m.sql_admission(p)
 def test_session_refuses_missing_sql(self):
  with patch.object(m,'source_admission',return_value={'localSessionsUsed':0}),patch.object(m,'APPROVED_SQL_RECEIPT',None):
   with self.assertRaises(RuntimeError):m.consume_session('/not-used')
 def test_session_refuses_consumed_state(self):
  with patch.object(m,'source_admission',return_value={'localSessionsUsed':1}):
   with self.assertRaises(RuntimeError):m.consume_session('/not-used')
 def test_marker_does_not_reuse_previous_authority(self):self.assertIn(m.AUTHORIZATION_SHA,str(m.consumption_path()));self.assertNotIn('trusted-bank-sessions',str(m.consumption_path()))
if __name__=='__main__':unittest.main()
