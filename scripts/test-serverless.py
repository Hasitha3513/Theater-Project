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
        with patch('shutil.disk_usage',return_value=type('Disk',(),{'free':free})()),patch.object(Path,'read_text',return_value=memory),patch.object(runner,'pinned_image_id',return_value='sha256:'+'1'*64,side_effect=ValueError('mismatch') if image else None) as client,contextlib.redirect_stdout(output):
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
        failed,rows,_=self.preflight(image='sha256:other');self.assertTrue(failed);self.assertEqual(rows[-1]['errorType'],'ValueError');self.assertEqual(rows[-1]['preflightFailure'],'PINNED_IMAGE_IDENTITY')
    def test_incomplete_memory_is_not_pass(self):
        failed,rows,_=self.preflight(memory='unknown');self.assertTrue(failed);self.assertEqual(rows[-1]['errorType'],'StopIteration')
    def test_raw_error_never_logged(self):
        import io,contextlib
        output=io.StringIO()
        with patch('shutil.disk_usage',side_effect=OSError('SECRET_SENTINEL')),contextlib.redirect_stdout(output):
            with self.assertRaises(ValueError):runner.sql_preflight()
        self.assertNotIn('SECRET_SENTINEL',output.getvalue());self.assertIn('DISK_CAPACITY',output.getvalue())
class ImageIdentity(unittest.TestCase):
    def row(self):return {'Id':'sha256:'+'1'*64,'Os':'linux','Architecture':'amd64','RepoDigests':['postgres@'+runner.SQL_IMAGE.split('@')[1]]}
    def inspect(self,row):
        with patch.object(runner,'docker',return_value=json.dumps([row])):return runner.pinned_image_id()
    def test_config_id_may_differ_from_manifest(self):self.assertEqual(self.inspect(self.row()),'sha256:'+'1'*64)
    def test_index_style_id_also_supported(self):
        row=self.row();row['Id']=runner.SQL_IMAGE.split('@')[1];self.assertEqual(self.inspect(row),row['Id'])
    def test_wrong_manifest_denied(self):
        row=self.row();row['RepoDigests']=['postgres@sha256:'+'2'*64]
        with self.assertRaises(ValueError):self.inspect(row)
    def test_wrong_repository_denied(self):
        row=self.row();row['RepoDigests']=['unrelated@'+runner.SQL_IMAGE.split('@')[1]]
        with self.assertRaises(ValueError):self.inspect(row)
    def test_wrong_platform_denied(self):
        for key,value in [('Os','windows'),('Architecture','arm64'),('Id','not-a-digest')]:
            row=self.row();row[key]=value
            with self.assertRaises(ValueError):self.inspect(row)
    def test_unpinned_metadata_denied(self):
        row=self.row();row.pop('RepoDigests')
        with self.assertRaises(ValueError):self.inspect(row)
class ContainerImageBinding(unittest.TestCase):
    def test_container_must_match_pinned_config_reference_label_and_receipt(self):
        with tempfile.TemporaryDirectory() as d:
            e=Path(d)/('cinenest-serverless-sql-'+'a'*24);e.mkdir();(e/'ownership.json').write_text(json.dumps({'name':e.name,'nonce':'a'*24}))
            row={'Id':'owned-id','Image':'sha256:'+'1'*64,'Name':'/'+e.name,'Config':{'Image':runner.SQL_IMAGE,'Labels':{runner.SQL_LABEL:'a'*24}}}
            for field,value in [('Image','sha256:'+'2'*64),('reference','postgres:18.6'),('label','b'*24),('receipt','different-id'),('valid',None)]:
                import copy
                r=copy.deepcopy(row);receipt=e/'container.json'
                if receipt.exists():receipt.unlink()
                if field=='Image':r['Image']=value
                if field=='reference':r['Config']['Image']=value
                if field=='label':r['Config']['Labels'][runner.SQL_LABEL]=value
                if field=='receipt':receipt.write_text(json.dumps({'id':value}))
                with self.subTest(field=field),patch.object(runner,'pinned_image_id',return_value=row['Image']),patch.object(runner,'docker',side_effect=['owned-id',json.dumps([r])]) as client:
                    if field=='valid':self.assertEqual(runner.owned_info(e),row)
                    else:
                        with self.assertRaises(ValueError):runner.owned_info(e)
                    self.assertEqual(client.call_count,2)
class FreshCheckoutEvidence(unittest.TestCase):
    def test_absent_cache_parent_and_existing_cache_are_supported(self):
        for existing in [False,True]:
            with self.subTest(existing=existing),tempfile.TemporaryDirectory() as d:
                root=Path(d);request=root/'request.json';request.write_text('{}')
                if existing:(root/'.cache').mkdir(mode=0o750)
                class ReservationReached(RuntimeError):pass
                def consumed(cache,sha):
                    self.assertTrue(cache.is_dir());self.assertEqual(cache.parent,root/'.cache')
                    if existing:self.assertEqual((root/'.cache').stat().st_mode&0o777,0o750)
                    raise ReservationReached()
                with patch.object(runner,'ROOT',root),patch.object(runner,'verified_sql_packet',return_value={'kind':'MANDATORY_CI_SQL_ONLY'}),patch.object(runner,'sql_preflight'),patch.object(runner.subprocess,'run'),patch.object(runner,'consume_sql_once',side_effect=consumed):
                    with self.assertRaises(ReservationReached):runner.sql_execute(request)
class BoundaryDiagnostics(unittest.TestCase):
    def test_errno_without_private_filename(self):
        result=runner.failure_diagnostic(FileNotFoundError(2,'SECRET','PRIVATE_PATH'))
        self.assertEqual(result,{'boundary':'FAIL','errorType':'FileNotFoundError','errno':2});self.assertNotIn('PRIVATE',json.dumps(result))
    def test_subprocess_status_without_command_or_output(self):
        result=runner.failure_diagnostic(runner.subprocess.CalledProcessError(7,['SECRET'],output='TOKEN'))
        self.assertEqual(result,{'boundary':'FAIL','errorType':'CalledProcessError','returncode':7})
class FixedFailureCodes(unittest.TestCase):
    def test_known_check_maps_to_fixed_code_without_raw_message(self):
        reason='Database process must be non-root';result=runner.failure_diagnostic(ValueError(reason))
        self.assertEqual(result['checkCode'],runner.SAFE_BOUNDARY_REASONS[reason]);self.assertNotIn(reason,json.dumps(result))
    def test_unknown_value_is_not_logged(self):
        self.assertEqual(runner.failure_diagnostic(ValueError('SECRET_SENTINEL')),{'boundary':'FAIL','errorType':'ValueError'})
    def test_subprocess_stderr_and_stage_value_are_not_inferred(self):
        result=runner.failure_diagnostic(runner.subprocess.CalledProcessError(3,['PRIVATE_COMMAND'],stderr='TOKEN'))
        self.assertEqual(result,{'boundary':'FAIL','errorType':'CalledProcessError','returncode':3})
class MavenFailureCategories(unittest.TestCase):
    def test_offline_plugin_failure_keeps_private_uri_out(self):
        text='PluginResolutionException Cannot access central PRIVATE_URI in offline mode; has not been downloaded from it before TOKEN'
        self.assertEqual(runner.maven_failure_codes(text),['OFFLINE_ARTIFACT_MISSING','PLUGIN_RESOLUTION'])
    def test_unknown_is_not_a_guessed_permission_failure(self):self.assertEqual(runner.maven_failure_codes('PRIVATE_SECRET'),['UNKNOWN'])
    def test_test_and_fork_failures_stay_distinct(self):
        self.assertEqual(runner.maven_failure_codes('There are test failures'),['TEST_ASSERTION_FAILURE'])
        self.assertEqual(runner.maven_failure_codes('SurefireBooterForkException'),['FORK_FAILURE'])
class HostedOfflineDependencyPreparation(unittest.TestCase):
    def test_real_surefire_provider_warmup_precedes_offline_sql(self):
        workflow=(ROOT/'.github/workflows/ci.yml').read_text()
        warm='./backend/mvnw -f backend/pom.xml -B -Dtest=PublicationTimeTest test'
        self.assertIn(warm,workflow)
        self.assertLess(workflow.index(warm),workflow.index('python3 -B scripts/verify-serverless.py --qualify-mandatory-ci-sql'))
        self.assertNotIn('-DskipTests test-compile',workflow)
        self.assertIn("'./mvnw','-B','-o'",(ROOT/'scripts/verify-serverless.py').read_text())

class InactiveBackendTemplate(unittest.TestCase):
    FLAGS = ['CINENEST_PRICING_PUBLICATION_WORKER_ENABLED','CINENEST_BOOKING_WORKER_ENABLED','CINENEST_BOOKING_EXTENSION_RESERVATIONS_WORKER_ENABLED','CINENEST_VERIFICATION_WORKER_ENABLED','CINENEST_IDENTITY_CUSTOMER_DELIVERY_WORKER_ENABLED','CINENEST_NOTIFICATIONS_WORKER_ENABLED','CINENEST_BANK_WORKER_ENABLED','CINENEST_BANK_LEDGER_WORKER_ENABLED','CINENEST_ACCESS_WORKER_ENABLED','CINENEST_IOT_WORKER_ENABLED']
    def template(self):return (ROOT/'deployment/serverless/backend.template.yaml').read_text()
    def test_customer_inactive_model_and_deferred_disabled(self):
        text=self.template();self.assertIn('value: INSTANCE_CPU',text);self.assertNotIn('value: EVENT_DRIVEN',text);self.assertNotIn('value: NO_BACKGROUND_WORKERS',text)
        self.assertIn("- name: CINENEST_DEFERRED_ENABLED\n              value: 'false'",text)
    def test_all_ten_actual_polling_configuration_flags_disabled(self):
        text=self.template()
        for flag in self.FLAGS:
            with self.subTest(flag=flag):self.assertIn('- name: '+flag+"\n              value: 'false'",text)
    def test_request_billing_resources_and_non_deployable_notice(self):
        text=self.template()
        for fragment in ['# OFFLINE TEMPLATE.',"run.googleapis.com/cpu-throttling: 'true'","autoscaling.knative.dev/minScale: '0'","autoscaling.knative.dev/maxScale: '2'",'containerConcurrency: 4',"cpu: '1'",'memory: 2Gi',"- name: CINENEST_DB_POOL_MAX\n              value: '2'",'/health/ready','/health/live','sslmode=verify-full']:
            with self.subTest(fragment=fragment):self.assertIn(fragment,text)
    def test_validator_activation_and_staff_contract_not_weakened(self):
        code=(ROOT/'backend/src/main/java/com/cinenest/foundation/internal/ProductionRuntimeConfiguration.java').read_text()
        self.assertIn('if(deferred!=workers.equals("EVENT_DRIVEN"))throw new IllegalArgumentException();',code)
        self.assertIn('if(!realm.equals("staff"))throw new IllegalArgumentException();',code)
        self.assertIn('"CINENEST_SERVERLESS_QUALIFICATION_REF","CINENEST_DB_NETWORK_APPROVAL_REF","CINENEST_ORIGIN_SECURITY_APPROVAL_REF"',code)

if __name__=='__main__':unittest.main()
