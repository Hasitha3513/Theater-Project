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
if __name__=='__main__':unittest.main()
