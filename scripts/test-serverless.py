#!/usr/bin/env python3
"""Offline cost/transport-envelope regressions; no runtime session is launched."""
import importlib.util,unittest,sys,json,hashlib,tempfile
from unittest.mock import patch
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def module(name,path):
    s=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
cost=module('serverless_cost','scripts/serverless-cost-model.py')
class CostControls(unittest.TestCase):
    def test_retained_infrastructure_is_not_free(self):
        a=cost.estimate(0);b=cost.estimate(0,retained_cloud_sql=False)
        self.assertAlmostEqual(a['grossBeforeTaxUSD']-b['grossBeforeTaxUSD'],58.51,places=2)
    def test_zero_and_growth(self):
        self.assertGreater(cost.estimate(0)['grossBeforeTaxUSD'],0)
        self.assertGreater(cost.estimate(1000)['grossBeforeTaxUSD'],cost.estimate(100)['grossBeforeTaxUSD'])
    def test_unknown_email_not_fabricated(self):self.assertAlmostEqual(cost.estimate(100,email=10)['grossBeforeTaxUSD']-cost.estimate(100)['grossBeforeTaxUSD'],10,places=2)
    def test_invalid_load(self):
        for n in [-1,1.5,100001]:
            with self.assertRaises(ValueError):cost.estimate(n)
    def test_zero_idle_not_zero_db_time_claim(self):self.assertGreater(cost.estimate(0)['databaseActiveHoursAssumed'],0)


runner=module('serverless_verify','scripts/verify-serverless.py')
class RuntimeBoundaries(unittest.TestCase):
    def test_missing_owner_authority_refuses_before_docker(self):
        with patch.object(runner,'docker') as client:
            with self.assertRaises(ValueError):runner.verified_sql_packet(b'{}')
            client.assert_not_called()
    def test_foreign_cleanup_is_refused_before_docker(self):
        with tempfile.TemporaryDirectory() as d,patch.object(runner,'docker') as client:
            with self.assertRaises(ValueError):runner.sql_cleanup(Path(d))
            client.assert_not_called()
    def test_single_use_reservation_cannot_restart(self):
        with tempfile.TemporaryDirectory() as d:
            cache=Path(d);marker=runner.consume_sql_once(cache,'a'*64)
            self.assertEqual(json.loads(marker.read_text())['consumed'],1)
            with self.assertRaises(FileExistsError):runner.consume_sql_once(cache,'a'*64)
            self.assertEqual(marker.stat().st_mode&0o777,0o600)
    def test_bad_owned_name_does_not_inspect_or_delete(self):
        with tempfile.TemporaryDirectory() as d,patch.object(runner,'docker') as client:
            p=Path(d);(p/'ownership.json').write_text(json.dumps({'name':'unrelated','nonce':'x'}))
            with self.assertRaises(ValueError):runner.owned_info(p)
            client.assert_not_called()
    def test_linked_cleanup_is_refused_before_docker(self):
        with tempfile.TemporaryDirectory() as d,patch.object(runner,'docker') as client:
            root=Path(d);(root/'target').mkdir();(root/'link').symlink_to(root/'target',target_is_directory=True)
            with self.assertRaises(ValueError):runner.sql_cleanup(root/'link')
            client.assert_not_called()
class PreflightDiagnostics(unittest.TestCase):
    def preflight(self,free=2*1024**3,memory='MemAvailable: 6291456 kB',image=None):
        import io,contextlib
        output=io.StringIO()
        with patch('shutil.disk_usage',return_value=type('Disk',(),{'free':free})()),patch.object(Path,'read_text',return_value=memory),patch.object(runner,'docker',return_value=image or runner.SQL_IMAGE.split('@')[1]) as client,contextlib.redirect_stdout(output):
            try:runner.sql_preflight();failed=False
            except ValueError:failed=True
        return failed,[json.loads(line) for line in output.getvalue().splitlines()],client
    def test_unchanged_positive_preflight(self):
        failed,rows,client=self.preflight();self.assertFalse(failed);self.assertEqual(len(rows),3);client.assert_called_once()
    def test_low_disk_stops_before_image(self):
        failed,rows,client=self.preflight(free=1);self.assertTrue(failed);self.assertEqual(rows[-1]['preflightFailure'],'DISK_CAPACITY');client.assert_not_called()
    def test_low_memory_stops_before_image(self):
        failed,rows,client=self.preflight(memory='MemAvailable: 1 kB');self.assertTrue(failed);self.assertEqual(rows[-1]['preflightFailure'],'MEMORY_CAPACITY');client.assert_not_called()
    def test_image_mismatch_is_not_guessed(self):
        failed,rows,_=self.preflight(image='sha256:other');self.assertTrue(failed);self.assertFalse(rows[-2]['expectedIdentityMatched']);self.assertEqual(rows[-1]['preflightFailure'],'PINNED_IMAGE_IDENTITY')
    def test_incomplete_memory_is_not_pass(self):
        failed,rows,_=self.preflight(memory='unknown');self.assertTrue(failed);self.assertEqual(rows[-1]['errorType'],'StopIteration')
    def test_raw_error_never_logged(self):
        import io,contextlib
        output=io.StringIO()
        with patch('shutil.disk_usage',side_effect=OSError('SECRET_SENTINEL')),contextlib.redirect_stdout(output):
            with self.assertRaises(ValueError):runner.sql_preflight()
        self.assertNotIn('SECRET_SENTINEL',output.getvalue());self.assertIn('DISK_CAPACITY',output.getvalue())
if __name__=='__main__':unittest.main()
