"""Offline contracts only: no Docker, SQL, browser or provider execution."""
import copy
import ast
import importlib.util
import io
import gzip
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('hosted', Path(__file__).with_name('verify-hosted-containers.py'))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

class HostedBoundaries(unittest.TestCase):
    def setUp(self):
        self.env = {'GITHUB_ACTIONS':'true','RUNNER_ENVIRONMENT':'github-hosted','RUNNER_OS':'Linux','RUNNER_ARCH':'X64',
                    'GITHUB_REPOSITORY':'Hasitha3513/Theater-Project','GITHUB_EVENT_NAME':'workflow_dispatch','GITHUB_RUN_ATTEMPT':'1',
                    'CINENEST_HOSTED_REQUEST':m.REQUEST,'CINENEST_HOSTED_EXPECTED_SHA':'a'*40,'GITHUB_RUN_ID':'123'}
        self.state = {'status':'READY','authority':{'requestSha256':m.REQUEST,'status':'APPROVED'},
                      'runtime':{'sessions':1,'maximumSeconds':2700,'cleanupSeconds':600,'additionalSpending':0}}
        self.runs = [{'id':123,'display_title':'CineNest V49 '+m.REQUEST}]
        self.disk = [{'device':'8:1','filesystem':'ext4','free':20*m.GIB}]
    def test_exact_authority(self):
        m.authority(self.env,self.state,'a'*40,self.runs)
    def test_each_environment_boundary(self):
        for key in self.env:
            with self.subTest(key=key),self.assertRaises(ValueError):
                m.authority({**self.env,key:'unapproved'},self.state,'a'*40,self.runs)
    def test_absent_or_wrong_source(self):
        with self.assertRaises(ValueError):m.authority(self.env,self.state,'b'*40,self.runs)
    def test_consumed_other_run(self):
        with self.assertRaises(ValueError):m.authority(self.env,self.state,'a'*40,[{'id':122,'display_title':'CineNest V49 '+m.REQUEST},*self.runs])
    def test_ambiguous_or_missing_history(self):
        for runs in [[],self.runs*2]:
            with self.subTest(runs=runs),self.assertRaises(ValueError):m.authority(self.env,self.state,'a'*40,runs)
    def test_runtime_expansion(self):
        for key,value in [('sessions',2),('maximumSeconds',2701),('cleanupSeconds',599),('additionalSpending',1)]:
            d=copy.deepcopy(self.state);d['runtime'][key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):m.authority(self.env,d,'a'*40,self.runs)
    def test_unapproved_ready(self):
        for key,value in [('status','BLOCKED'),('authority',{'requestSha256':m.REQUEST,'status':'PENDING'})]:
            d={**self.state,key:value}
            with self.subTest(key=key),self.assertRaises(ValueError):m.authority(self.env,d,'a'*40,self.runs)
    def test_actual_capacity_and_shared_device(self):
        p=m.capacity(4,10*m.GIB,self.disk*3,{'CgroupVersion':'2'})
        self.assertEqual(p['uniqueBackingDevices'],1)
    def test_cpu_ram_and_cgroup_fail_closed(self):
        for cpu,ram,cg in [(3,12*m.GIB,'2'),(4,9*m.GIB,'2'),(4,12*m.GIB,'1')]:
            with self.subTest(cpu=cpu,ram=ram,cg=cg),self.assertRaises(ValueError):m.capacity(cpu,ram,self.disk,{'CgroupVersion':cg})
    def test_ram_backed_or_overlay_not_persistent(self):
        for filesystem in ['tmpfs','overlay','unknown']:
            with self.subTest(filesystem=filesystem),self.assertRaises(ValueError):m.capacity(4,12*m.GIB,[{**self.disk[0],'filesystem':filesystem}],{'CgroupVersion':'2'})
    def test_insufficient_disk(self):
        with self.assertRaises(ValueError):m.capacity(4,12*m.GIB,[{**self.disk[0],'free':12*m.GIB-1}],{'CgroupVersion':'2'})
    def image(self):
        return {'Id':'sha256:'+'a'*64,'Config':{'User':'10001:10001','Labels':{'com.cinenest.packaging.snapshot':'snapshot'},'Env':['NODE_ENV=production']}}
    def test_immutable_image_and_snapshot(self):
        self.assertEqual(m.image_contract(self.image(),'snapshot'),'sha256:'+'a'*64)
    def test_wrong_snapshot_or_mutable_tag(self):
        for info in [{**self.image(),'Id':'mutable:latest'},self.image()]:
            with self.assertRaises(ValueError):m.image_contract(info,'wrong')
    def test_root_user_and_embedded_password_rejected(self):
        for key,value in [('User','0'),('Env',['CINENEST_DB_PASSWORD=private'])]:
            info=self.image();info['Config'][key]=value
            with self.assertRaises(ValueError):m.image_contract(info,'snapshot')
    def test_cleanup_exact_identity(self):
        info={'Id':'id','Name':'/owned','Config':{'Labels':{m.LABEL:'owner'}}}
        m.safe_cleanup_identity(info,'owned','owner','id')
        for name,owner,identity in [('other','owner','id'),('owned','other','id'),('owned','owner','replaced')]:
            with self.assertRaises(ValueError):m.safe_cleanup_identity(info,name,owner,identity)
    def test_no_skipped_failed_missing_duplicate_results(self):
        rows=[{'id':x,'status':'PASS'} for x in m.GROUPS];self.assertTrue(m.complete(rows))
        for bad in [rows[:-1],rows+rows[:1],[{**x,'status':'NOT_RUN'} for x in rows],[{**x,'status':'FAIL'} for x in rows]]:
            self.assertFalse(m.complete(bad))
    def test_tar_path_refusal(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'image.tar'
            with tarfile.open(path,'w') as archive:
                row=tarfile.TarInfo('../escape');row.size=1;archive.addfile(row,io.BytesIO(b'x'))
            with self.assertRaises(ValueError):m.daemon_tar_bound(path)
    def test_tar_expansion_bound(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'image.tar';inner=io.BytesIO()
            with tarfile.open(fileobj=inner,mode='w') as layer:
                row=tarfile.TarInfo('app');row.size=100;layer.addfile(row,io.BytesIO(b'x'*100))
            data=inner.getvalue()
            with tarfile.open(path,'w') as outer:
                row=tarfile.TarInfo('layer/layer.tar');row.size=len(data);outer.addfile(row,io.BytesIO(data))
                manifest=json.dumps([{'Config':'config.json','Layers':['layer/layer.tar']}]).encode()
                row=tarfile.TarInfo('manifest.json');row.size=len(manifest);outer.addfile(row,io.BytesIO(manifest))
            self.assertGreater(m.daemon_tar_bound(path),path.stat().st_size+100)
    def test_child_exit_category_never_raw_secret(self):
        error=m.ChildFailure('mvnw',7,'secret-token has not been downloaded SQLState: 42501')
        self.assertEqual(error.details['exitCode'],7);self.assertEqual(error.details['category'],'OFFLINE_ARTIFACT_MISSING')
        self.assertEqual(error.details['sqlStates'],['42501']);self.assertNotIn('secret-token',json.dumps(error.details))
    def test_junit_failure_and_missing_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);directory=root/'backend/target/surefire-reports';directory.mkdir(parents=True)
            self.assertEqual(m.junit_summary(root),[])
            (directory/'TEST-com.cinenest.ProductionRuntimeIT.xml').write_text('<testsuite tests="1" failures="1" errors="0" skipped="0"><testcase><failure>private secret at ProductionRuntimeIT.java:15</failure></testcase></testsuite>')
            rows=m.junit_summary(root);self.assertEqual(rows[0]['failures'],1);self.assertEqual(rows[0]['fixtureLines'],['15']);self.assertNotIn('private secret',json.dumps(rows))
    def test_incomplete_junit_is_unknown(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory=Path(tmp)/'backend/target/surefire-reports';directory.mkdir(parents=True)
            (directory/'TEST-com.cinenest.CloudRunRuntimeIT.xml').write_text('broken')
            self.assertEqual(m.junit_summary(Path(tmp))[0]['status'],'UNREADABLE')
    def test_no_execute_is_inert(self):
        result=subprocess.run([sys.executable,'-B',str(m.ROOT/'scripts/verify-hosted-containers.py')],capture_output=True,text=True)
        self.assertEqual(result.returncode,2);self.assertIn('NOT_RUN',result.stdout)
    def test_replay_prepares_existing_pinned_jdbc_before_clone(self):
        source=(m.ROOT/'knowledge/execution/validate_execution.py').read_text().split('def HOSTED_main():',1)[1]
        self.assertLess(source.index('TRUSTED_BANK_prepare_jdbc();TRUSTED_BANK_jdbc_controls()'),source.index("with tempfile.TemporaryDirectory"))
    def test_preparation_failure_classification_and_redaction(self):
        error=m.ChildFailure('mvnw',1,'private-secret Non-resolvable parent POM [ERROR] Failed to execute goal org.test:plugin:1.0:compile')
        self.assertEqual(error.details['failureCodes'],['MAVEN_PARENT_RESOLUTION'])
        self.assertEqual(error.details['errorLineCount'],1);self.assertNotIn('private-secret',json.dumps(error.details))
        self.assertIn('dependency-preparation',m.GROUPS)
    def test_consumed_receipt_refuses_execution(self):
        state={**self.state,'qualification':{'runtime':'FAIL_CONSUMED_NO_RETRY'}}
        with self.assertRaises(ValueError):m.authority(self.env,state,'a'*40,self.runs)

    def test_preparation_tail_preserves_actionable_error(self):
        self.assertIn('Non-resolvable parent POM',' '.join(m.sanitized_preparation_tail('[ERROR] Non-resolvable parent POM: download failed')))
    def test_preparation_tail_redacts_urls_and_key_material(self):
        for value in ['https://user:private-value@example.test/path?token=private-value','ghp_ABCDEFGHIJKL','github_pat_ABCDEFGHIJKL','eyJhbGciOiJSUzI1NiJ9.eyJzdWIiOiJzZWNyZXQifQ.signature']:
            self.assertNotIn(value,' '.join(m.sanitized_preparation_tail('[ERROR] '+value)))
        self.assertNotIn('KEYDATA',' '.join(m.sanitized_preparation_tail('[ERROR] -----BEGIN PRIVATE KEY-----\nKEYDATA\n-----END PRIVATE KEY-----')))
    def test_preparation_tail_bounds_and_ansi(self):
        rows=m.sanitized_preparation_tail('\x1b[31m'+'[ERROR] '+('x'*1000)+'\n'+('\n'.join('[ERROR] '+str(i) for i in range(1000))))
        self.assertLessEqual(len(rows),20);self.assertTrue(all(len(x)<=240 for x in rows));self.assertNotIn('\x1b',''.join(rows))
    def test_preparation_tail_shell_fallback(self):
        self.assertIn('JAVA_HOME',' '.join(m.sanitized_preparation_tail('The JAVA_HOME environment variable is not defined correctly')))
    def test_reporting_gate_suppresses_spaced_secret_values(self):
        q=object.__new__(m.Qualification);q.deadline=1000;q.stage='dependency-preparation';q.passwords=[]
        for text in ['[ERROR] password = totally-private-value','Authorization: Bearer totally-private-value','secret: totally-private-value','Cookie: totally-private-value']:
            result=subprocess.CompletedProcess(['mvnw'],1,'',text)
            with self.subTest(text=text),patch.dict(os.environ,{'RUNNER_TEMP':'/tmp'}),patch.object(m.time,'time',return_value=100),patch.object(m.shutil,'disk_usage',return_value=unittest.mock.Mock(free=10*m.GIB)),patch.object(m.subprocess,'run',return_value=result):
                with self.assertRaises(m.ChildFailure) as failure:q.command(['mvnw'])
                self.assertNotIn('totally-private-value',json.dumps(failure.exception.details));self.assertNotIn('preparationTail',failure.exception.details)
    def test_only_pure_preparation_can_publish_tail(self):
        q=object.__new__(m.Qualification);q.deadline=1000;q.stage='postgres-v49-tls-restricted-role';q.passwords=['private-value']
        result=subprocess.CompletedProcess(['mvnw'],1,'','[ERROR] No usable report')
        with patch.dict(os.environ,{'RUNNER_TEMP':'/tmp'}),patch.object(m.time,'time',return_value=100),patch.object(m.shutil,'disk_usage',return_value=unittest.mock.Mock(free=10*m.GIB)),patch.object(m.subprocess,'run',return_value=result):
            with self.assertRaises(m.ChildFailure) as failure:q.command(['mvnw'])
            self.assertNotIn('preparationTail',failure.exception.details)
    def test_missing_junit_and_timeout_remain_distinct(self):
        source=Path(m.__file__).read_text();self.assertIn("'category':'TIMEOUT'",source);self.assertIn("'MISSING'",source)

    def test_both_exact_head_ci_required(self):
        rows=[{'head_sha':'a'*40,'path':p,'event':'pull_request','status':'completed','conclusion':'success'} for p in ['.github/workflows/foundation.yml','.github/workflows/ci.yml']]
        m.required_ci(rows,'a'*40)
        for bad in [rows[:1],[{**r,'head_sha':'b'*40} for r in rows],[{**rows[0],'conclusion':'failure'},rows[1]]]:
            with self.assertRaises(ValueError):m.required_ci(bad,'a'*40)
    def test_memory_and_test_failure_are_not_dependency_resolution(self):
        heap=m.ChildFailure('mvnw',1,'OutOfMemoryError: Java heap space')
        self.assertEqual(heap.details['failureCodes'],['JAVA_HEAP'])
        test=m.ChildFailure('mvnw',1,'There are test failures')
        self.assertEqual(test.details['category'],'TEST_FAILURE')

    def test_plugin_goal_cannot_copy_arbitrary_secret_text(self):
        error=m.ChildFailure('mvnw',1,'[ERROR] Failed to execute goal ghp_ABCDEFGHIJKL')
        self.assertNotIn('ghp_ABCDEFGHIJKL',json.dumps(error.details))
        valid=m.ChildFailure('mvnw',1,'Failed to execute goal org.apache.maven.plugins:maven-compiler-plugin:3.14.1:compile')
        self.assertEqual(valid.details['mavenGoals'],['org.apache.maven.plugins:maven-compiler-plugin:3.14.1:compile'])

    def test_preparation_junit_report_is_not_omitted(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory=Path(tmp)/'backend/target/surefire-reports';directory.mkdir(parents=True)
            (directory/'TEST-com.cinenest.pricing.internal.PublicationTimeTest.xml').write_text('<testsuite tests="3" failures="0" errors="0" skipped="0"><testcase/></testsuite>')
            rows=m.junit_summary(Path(tmp));self.assertEqual(rows[0]['tests'],3);self.assertEqual(rows[0]['suite'],'com.cinenest.pricing.internal.PublicationTimeTest')
    def test_preparation_missing_or_skipped_reports_block_pass(self):
        source=Path(m.__file__).read_text();self.assertIn('PREPARATION_JUNIT_NOT_PASS',source)
        self.assertIn("'tests':3,'failures':0,'errors':0,'skipped':0",source)
        self.assertIn("junitStatus'] = 'UNREADABLE'",source)

    def test_manifest_named_compressed_layer_is_counted_before_load(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'image.tar';inner=io.BytesIO()
            with tarfile.open(fileobj=inner,mode='w') as layer:
                row=tarfile.TarInfo('app');row.size=1024*1024;layer.addfile(row,io.BytesIO(b'x'*(1024*1024)))
            data=gzip.compress(inner.getvalue());manifest=json.dumps([{'Config':'config.json','Layers':['blobs/sha256/layer']}]).encode()
            with tarfile.open(path,'w') as outer:
                for name,content in [('manifest.json',manifest),('blobs/sha256/layer',data)]:
                    row=tarfile.TarInfo(name);row.size=len(content);outer.addfile(row,io.BytesIO(content))
            self.assertGreaterEqual(m.daemon_tar_bound(path),path.stat().st_size+32*1024**2+1024*1024)

    def test_no_new_or_changed_sql_literals(self):
        def sql(path):
            return {n.value for n in ast.walk(ast.parse(path.read_text())) if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.startswith(('ALTER ROLE ','ALTER SYSTEM ','SELECT '))}
        self.assertEqual(sql(Path(m.__file__))-sql(m.ROOT/'scripts/verify-cloud-run.py'),set())

    def test_actual_sql_fixture_and_strict_v49_probe(self):
        source=(m.ROOT/'backend/src/test/java/com/cinenest/ProductionRuntimeIT.java').read_text()
        self.assertIn('schema(flyway,true)',source)
        self.assertIn("self.private = Path('/tmp')/self.owner",Path(m.__file__).read_text())
        fixture=(m.ROOT/'backend/src/test/java/com/cinenest/CloudRunRuntimeIT.java').read_text()
        self.assertIn('migrationsExecuted).isEqualTo(48)',fixture);self.assertIn('isEqualTo("49")',fixture)
    def test_workflow_opt_in_deadline_and_read_only_permissions(self):
        source=(m.ROOT/'.github/workflows/foundation.yml').read_text().split('  hosted-containers:',1)[1]
        self.assertIn('inputs.hosted_containers',source);self.assertIn('timeout-minutes: 45',source)
        self.assertIn('contents: read',source);self.assertIn('actions: read',source)
        self.assertNotIn('id-token: write',source);self.assertIn('if: always()',source)
        self.assertIn('MemorySwapMax=0',source);self.assertIn('TasksMax=128',source)
    def test_builder_quota_matches_default_buildx_volume(self):
        source=Path(m.__file__).read_text()
        self.assertIn("volume = 'buildx_buildkit_'+self.builder+'0_state'",source)
        self.assertIn("x.get('Name') == volume",source)
        self.assertIn("self.quota('build', 8)",source);self.assertIn("self.quota('outputs', 2)",source)
        self.assertIn("'--keep-state'",source)
    def test_four_services_and_no_google_iam_emulation(self):
        source=Path(m.__file__).read_text()
        self.assertIn('len(apps) == 4',source);self.assertIn("'NOT_RUN_LOCAL_SCOPE'",source)
        self.assertNotIn('http://metadata.google.internal',source)
        self.assertNotIn("'prune'",source);self.assertNotIn("'--privileged'",source)
    def test_http_wait_does_not_double_subtract_legacy_reserve(self):
        q=object.__new__(m.Qualification);q.deadline=1000
        q.legacy=unittest.mock.Mock();q.legacy.http.return_value=(200,'UP',{})
        with patch.object(m.time,'time',return_value=100):
            self.assertEqual(q.wait_http(123,'/health/ready',200)[0],200)
        q.legacy.http.assert_called_once_with(123,'/health/ready')

    def test_replaced_container_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,{'RUNNER_TEMP':tmp,'GITHUB_RUN_ID':Path(tmp).name.replace('tmp','')}):
            q=m.Qualification(0,Path(tmp));q.containers={'owned':'original'}
            info={'Id':'replacement','Name':'/owned','Config':{'Labels':{m.LABEL:q.owner}}}
            q.docker=unittest.mock.Mock(return_value=json.dumps([info]))
            errors=q.cleanup();self.assertTrue(errors);self.assertEqual(q.docker.call_count,1)
            self.assertTrue(q.private.exists())
    def test_unmount_failure_preserves_loop_and_workspace(self):
        with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,{'RUNNER_TEMP':tmp,'GITHUB_RUN_ID':Path(tmp).name.replace('tmp','')}):
            q=m.Qualification(0,Path(tmp));q.mounts=[q.private/'build'];q.loops=[('/dev/loop123',q.private/'build.ext4')]
            q.command=unittest.mock.Mock(side_effect=RuntimeError('failure'))
            self.assertTrue(q.cleanup());self.assertEqual(q.command.call_count,1);self.assertTrue(q.private.exists())
    def test_inventory_difference_is_not_cleanup_pass(self):
        with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,{'RUNNER_TEMP':tmp,'GITHUB_RUN_ID':Path(tmp).name.replace('tmp','')}):
            q=m.Qualification(0,Path(tmp));q.before={'containers':['original']};q.inventory=unittest.mock.Mock(return_value={'containers':[]})
            self.assertIn('RESOURCE_INVENTORY_MISMATCH',q.cleanup())
    def test_reserve_prevents_work_command(self):
        q=object.__new__(m.Qualification);q.deadline=1000
        with patch.object(m.time,'time',return_value=401),patch.object(m.subprocess,'run') as run:
            with self.assertRaisesRegex(RuntimeError,'CLEANUP_RESERVE_REACHED'):q.command(['docker','info'])
            run.assert_not_called()

    def test_cleanup_on_initial_failure(self):
        with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,{'RUNNER_TEMP':tmp,'GITHUB_RUN_ID':Path(tmp).name.replace('tmp','')}):
            q=m.Qualification(0,Path(tmp));self.assertEqual(q.cleanup(),[]);self.assertFalse(q.private.exists())

class JavaMavenRecovery(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.home=self.root/'jdk25';(self.home/'bin').mkdir(parents=True)
        for name in ('java','javac'):(self.home/'bin'/name).write_text('fixture')
        (self.home/'release').write_text('JAVA_RUNTIME_VERSION="25.0.4.1+1-LTS"\nIMPLEMENTOR="Eclipse Adoptium"\n')
        props=self.root/'backend/.mvn/wrapper';props.mkdir(parents=True)
        (props/'maven-wrapper.properties').write_text('distributionUrl=https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.9.16/apache-maven-3.9.16-bin.zip\ndistributionSha256Sum=5af3b743dd8b876b5c45da33b676251e5f1687712644abb4ee519ca56e1d89ce\n')
        self.env={'JAVA_HOME':str(self.home),'PATH':'/system-java17/bin','MAVEN_USER_HOME':str(self.root/'m2')}
        self.java='    java.runtime.version = 25.0.4.1+1-LTS\n    java.vendor = Eclipse Adoptium\n    java.home = '+str(self.home)+'\n'
        self.maven='Apache Maven 3.9.16 (fixed)\nJava version: 25.0.4.1, vendor: Eclipse Adoptium, runtime: '+str(self.home)+'\n'
    def invoke(self,results):
        runner=unittest.mock.Mock(side_effect=results)
        result=m.prepare_toolchain(self.root,self.env,m.time.time()+190,runner=runner,sleeper=lambda _:None)
        return result,runner
    def test_absolute_java_and_nested_environment(self):
        result,runner=self.invoke([self.java,self.maven])
        self.assertEqual(runner.call_args_list[0].args[0][0],str(self.home/'bin/java'))
        for call in runner.call_args_list:
            env=call.args[1];self.assertEqual(env['JAVA_HOME'],str(self.home));self.assertTrue(env['PATH'].startswith(str(self.home/'bin')+os.pathsep));self.assertEqual(env['MAVEN_SKIP_RC'],'true');self.assertEqual(env['MAVEN_USER_HOME'],self.env['MAVEN_USER_HOME'])
        self.assertEqual(result,runner.call_args.args[1])
    def test_java17_release_rejected_before_spawn(self):
        (self.home/'release').write_text('JAVA_RUNTIME_VERSION="17.0.21+1"\nIMPLEMENTOR="Eclipse Adoptium"\n')
        with self.assertRaisesRegex(ValueError,'PINNED_JAVA_RELEASE_MISMATCH'):self.invoke([])
    def test_missing_or_relative_java_home_no_fallback(self):
        for home in ('','relative','/nonexistent-jdk'):
            with self.subTest(home=home),self.assertRaisesRegex(ValueError,'PINNED_JAVA_HOME_REQUIRED'):m.pinned_java_environment({**self.env,'JAVA_HOME':home})
    def test_java_child17_rejected(self):
        with self.assertRaisesRegex(ValueError,'JAVA_CHILD_RUNTIME_MISMATCH'):self.invoke([self.java.replace('25.0.4.1+1-LTS','17.0.21')])
    def test_java_child_home_mismatch_rejected(self):
        with self.assertRaisesRegex(ValueError,'JAVA_CHILD_HOME_MISMATCH'):self.invoke([self.java.replace(str(self.home),'/system-java17')])
    def test_maven_child17_rejected(self):
        with self.assertRaisesRegex(ValueError,'MAVEN_CHILD_RUNTIME_MISMATCH'):self.invoke([self.java,self.maven.replace('25.0.4.1','17.0.21')])
    def test_maven_child_home_mismatch_rejected(self):
        with self.assertRaisesRegex(ValueError,'MAVEN_CHILD_HOME_MISMATCH'):self.invoke([self.java,self.maven.replace(str(self.home),'/system-java17')])
    def test_wrong_maven_version_rejected(self):
        with self.assertRaisesRegex(ValueError,'MAVEN_CHILD_RUNTIME_MISMATCH'):self.invoke([self.java,self.maven.replace('3.9.16','3.9.9')])
    def test_exact_download_pin_cannot_change(self):
        p=self.root/'backend/.mvn/wrapper/maven-wrapper.properties';p.write_text(p.read_text().replace('5af3b','00000'))
        with self.assertRaisesRegex(ValueError,'MAVEN_DISTRIBUTION_PIN_MISMATCH'):self.invoke([self.java])
    def test_download_failure_retries_only_version(self):
        err=m.ChildFailure('mvnw',1,'wget: Failed to fetch https://registry.invalid/private-token')
        result,runner=self.invoke([self.java,err,self.maven])
        self.assertEqual(runner.call_count,3)
        self.assertEqual(runner.call_args.args[0][1:],['--version'])
        self.assertIn('MAVEN_WRAPPER_DOWNLOAD',err.details['failureCodes']);self.assertNotIn('private-token',json.dumps(err.details))
    def test_download_three_attempt_maximum(self):
        err=m.ChildFailure('mvnw',1,'wget: Failed to fetch')
        runner=unittest.mock.Mock(side_effect=[self.java,err,err,err,self.maven])
        with self.assertRaises(m.ChildFailure):m.prepare_toolchain(self.root,self.env,m.time.time()+190,runner=runner,sleeper=lambda _:None)
        self.assertEqual(runner.call_count,4)
    def test_checksum_failure_not_retried(self):
        err=m.ChildFailure('mvnw',1,'Error: Failed to validate Maven distribution SHA-256')
        runner=unittest.mock.Mock(side_effect=[self.java,err,self.maven])
        with self.assertRaises(m.ChildFailure):m.prepare_toolchain(self.root,self.env,m.time.time()+190,runner=runner)
        self.assertEqual(runner.call_count,2);self.assertIn('DISTRIBUTION_CHECKSUM',err.details['failureCodes'])
    def test_test_failure_not_retried(self):
        err=m.ChildFailure('mvnw',1,'There are test failures')
        runner=unittest.mock.Mock(side_effect=[self.java,err,self.maven])
        with self.assertRaises(m.ChildFailure):m.prepare_toolchain(self.root,self.env,m.time.time()+190,runner=runner)
        self.assertEqual(runner.call_count,2)
    def test_deadline_before_child(self):
        runner=unittest.mock.Mock()
        with self.assertRaisesRegex(ValueError,'TOOLCHAIN_DEADLINE'):m.prepare_toolchain(self.root,self.env,0,runner=runner)
        runner.assert_not_called()
    def test_child_timeout_kills_and_collects_group(self):
        process=unittest.mock.Mock(pid=123);process.communicate.side_effect=[subprocess.TimeoutExpired(['mvnw'],1),('','')]
        with patch.object(m.subprocess,'Popen',return_value=process) as spawn,patch.object(m.os,'killpg') as kill:
            with self.assertRaises(m.ChildFailure) as caught:m.version_command(['mvnw','--version'],self.env,1)
            self.assertEqual(caught.exception.details['category'],'TIMEOUT');kill.assert_called_once_with(123,m.signal.SIGTERM);self.assertTrue(spawn.call_args.kwargs['start_new_session'])
    def test_workflow_explicit_java_and_normal_ci_preparation(self):
        workflow=(Path(m.__file__).parents[1]/'.github/workflows/foundation.yml').read_text()
        self.assertIn('--setenv="JAVA_HOME=$JAVA_HOME"',workflow)
        normal=workflow.split('  hosted-containers:',1)[0]
        self.assertIn('--prepare-toolchain',normal)
        self.assertLess(normal.index('--prepare-toolchain'),normal.index('run: python3 scripts/verify-foundation.py\n'))
    def test_real_subprocess_fixture_propagates_guarded_environment(self):
        java=self.home/'bin/java'
        java.write_text('#!/bin/sh\nprintf \"    java.runtime.version = 25.0.4.1+1-LTS\\n    java.vendor = Eclipse Adoptium\\n    java.home = %s\\n\" \"$JAVA_HOME\"\n')
        java.chmod(0o700)
        wrapper=self.root/'backend/mvnw'
        wrapper.write_text('#!/bin/sh\ntest \"$MAVEN_SKIP_RC\" = true || exit 17\ncase \"$PATH\" in \"$JAVA_HOME/bin:\"*) ;; *) exit 18;; esac\nprintf \"Apache Maven 3.9.16\\nJava version: 25.0.4.1, vendor: Eclipse Adoptium, runtime: %s\\n\" \"$JAVA_HOME\"\n')
        wrapper.chmod(0o700)
        actual=m.prepare_toolchain(self.root,self.env,m.time.time()+10)
        self.assertEqual(actual['JAVA_HOME'],str(self.home))
    def test_real_subprocess_java17_fixture_rejected(self):
        java=self.home/'bin/java';java.write_text('#!/bin/sh\nprintf \"    java.runtime.version = 17.0.21\\n    java.vendor = Eclipse Adoptium\\n\"\n');java.chmod(0o700)
        with self.assertRaisesRegex(ValueError,'JAVA_CHILD_RUNTIME_MISMATCH'):m.prepare_toolchain(self.root,self.env,m.time.time()+10)
    def test_database_tests_reuse_guarded_environment(self):
        self.assertIn('env = dict(self.toolchain_env, CINENEST_CLOUD_RUN_DB_TEST=',Path(m.__file__).read_text())

class HttpDiagnosticRecovery(unittest.TestCase):
    def test_original_expectations_preserved(self):
        self.assertEqual(m.HTTP_EXPECTATIONS,{'FRONTEND_ROOT':{'customer':(200,),'staff':(200,)},'BACKEND_ANONYMOUS':{'customer':(401,403),'staff':(401,403)},'FRONTEND_SESSION':{'customer':(401,403),'staff':(503,)},'FRONTEND_CSRF':{'customer':(403,),'staff':(503,)},'BACKEND_INVALID_ORIGIN_TOKEN':{'customer':(401,403),'staff':(401,403)}})
    def test_each_expected_status_passes(self):
        for check,realms in m.HTTP_EXPECTATIONS.items():
            for realm,statuses in realms.items():
                for status in statuses:m.check_http_status(realm,check,status)
    def test_exact_staff_expected_actual_recorded(self):
        with self.assertRaises(m.HttpAssertion) as caught:m.check_http_status('staff','BACKEND_ANONYMOUS',503)
        self.assertEqual(caught.exception.details,{'realm':'staff','check':'BACKEND_ANONYMOUS','expected':[401,403],'actual':503})
        self.assertEqual(str(caught.exception),'HTTP_STATUS_MISMATCH')
    def test_wrong_status_never_passes(self):
        for check,realms in m.HTTP_EXPECTATIONS.items():
            for realm in realms:
                with self.assertRaises(m.HttpAssertion):m.check_http_status(realm,check,599)
    def test_untrusted_actual_never_logged(self):
        for actual in ['secret-body',{'Authorization':'secret-value'},True,None,600,99]:
            with self.assertRaises(m.HttpAssertion) as caught:m.check_http_status('staff','FRONTEND_SESSION',actual)
            self.assertIsNone(caught.exception.details['actual']);self.assertNotIn('secret',json.dumps(caught.exception.details))
    def test_unknown_realm_check_rejected(self):
        for realm,check in [('other','FRONTEND_ROOT'),('staff','secret-check')]:
            with self.assertRaisesRegex(ValueError,'UNKNOWN_HTTP_CHECK'):m.check_http_status(realm,check,200)
    def test_sanitized_controller_frame_numeric(self):
        try:m.check_http_status('staff','FRONTEND_ROOT',503)
        except m.HttpAssertion as error:
            self.assertIsInstance(m.controller_failure_line(error),int)
    def test_no_external_frame_leak(self):
        try:raise ValueError('secret')
        except ValueError as error:self.assertIsNone(m.controller_failure_line(error))
    def test_image_receipts_exclude_raw_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);(p/'backend-identity.json').write_text(json.dumps({'id':'sha256:'+'a'*64,'sourceCommit':'b'*40,'snapshot':'c'*64,'size':42,'password':'never-publish'}))
            rows=m.published_image_receipts(p);self.assertEqual(rows[0]['role'],'backend');self.assertNotIn('password',json.dumps(rows))
    def test_bad_image_identity_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);(p/'frontend-identity.json').write_text(json.dumps({'id':'unverified'}))
            self.assertEqual(m.published_image_receipts(p),[{'role':'frontend','status':'INVALID_RECEIPT'}])
    def test_malformed_receipt_never_masks_original_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);(p/'backend-identity.json').write_text('raw-secret-invalid-json')
            self.assertEqual(m.published_image_receipts(p),[{'role':'backend','status':'INVALID_RECEIPT'}])
    def test_missing_image_is_not_fabricated(self):
        with tempfile.TemporaryDirectory() as tmp:self.assertEqual(m.published_image_receipts(Path(tmp)),[])
    def test_publication_and_failed_group_are_bound(self):
        source=Path(m.__file__).read_text();self.assertIn("result['httpFailure'] = error.details",source);self.assertIn("result['builtImages'] = published_image_receipts(evidence)",source);self.assertIn("x['id'] == q.stage",source)

class PostgresReadinessRecovery(unittest.TestCase):
    def q(self):
        q=object.__new__(m.Qualification);q.pg='owned-db';q.owner='owner';q.containers={q.pg:'id'};q.deadline=10**12
        return q
    def info(self,**state):
        return json.dumps([{'Id':'id','Name':'/owned-db','Config':{'Labels':{m.LABEL:'owner'}},'State':{'Running':True,'OOMKilled':False,**state}}])
    def test_readiness_deadline_preserves_cleanup_reserve(self):
        q=self.q();q.deadline=600;q.docker=unittest.mock.Mock()
        with self.assertRaisesRegex(RuntimeError,'POSTGRES_TCP_READINESS_TIMEOUT'):q.wait_postgres_tcp()
        q.docker.assert_not_called()
    def test_tcp_not_socket_ready(self):
        q=self.q();q.docker=unittest.mock.Mock(side_effect=[self.info(),''])
        q.wait_postgres_tcp();args=q.docker.call_args.args
        self.assertIn('127.0.0.1',args);self.assertIn('-h',args);self.assertIn('-t',args);self.assertIn('-q',args);self.assertTrue(q.pg_probe['ready'])
    def test_transient_startup_retries_then_pass(self):
        q=self.q();q.docker=unittest.mock.Mock(side_effect=[self.info(),m.ChildFailure('docker',2,''),self.info(),m.ChildFailure('docker',1,''),self.info(),''])
        with patch.object(m.time,'sleep'):q.wait_postgres_tcp()
        self.assertEqual(q.pg_probe['attempts'],3);self.assertEqual(q.pg_probe['lastExitCode'],0)
    def test_exhaustion_cannot_advance(self):
        q=self.q();q.docker=unittest.mock.Mock(side_effect=[self.info(),m.ChildFailure('docker',2,''),self.info(),m.ChildFailure('docker',2,'')])
        with patch.object(m.time,'sleep'),self.assertRaisesRegex(RuntimeError,'POSTGRES_TCP_READINESS_TIMEOUT'):q.wait_postgres_tcp(attempts=2)
        self.assertFalse(q.pg_probe['ready']);self.assertEqual(q.pg_probe['lastExitCode'],2)
    def test_unexpected_exit_not_retried(self):
        q=self.q();q.docker=unittest.mock.Mock(side_effect=[self.info(),m.ChildFailure('docker',3,'secret')])
        with self.assertRaises(m.ChildFailure):q.wait_postgres_tcp()
        self.assertEqual(q.pg_probe['attempts'],1)
    def test_container_exit_oom_missing_state_deny(self):
        for state in ({'Running':False},{'OOMKilled':True},{'OOMKilled':None}):
            q=self.q();q.docker=unittest.mock.Mock(return_value=self.info(**state))
            with self.assertRaisesRegex(RuntimeError,'POSTGRES_NOT_RUNNING_OR_OOM_UNKNOWN'):q.wait_postgres_tcp()
    def test_wrong_container_identity_denied(self):
        q=self.q();q.docker=unittest.mock.Mock(return_value=self.info().replace('owned-db','other-db'))
        with self.assertRaises(ValueError):q.wait_postgres_tcp()
    def test_resource_reserve_errors_never_swallowed(self):
        q=self.q();q.docker=unittest.mock.Mock(side_effect=[self.info(),RuntimeError('CLEANUP_RESERVE_REACHED')])
        with self.assertRaisesRegex(RuntimeError,'CLEANUP_RESERVE_REACHED'):q.wait_postgres_tcp()
    def test_suboperation_allowlist_never_raw(self):
        self.assertEqual(m.safe_pg_suboperation('TLS_ENABLE'),'TLS_ENABLE')
        for v in ('password=secret',{'token':'secret'},None):self.assertEqual(m.safe_pg_suboperation(v),'UNKNOWN')
    def test_failed_child_reports_fixed_pg_suboperation(self):
        q=object.__new__(m.Qualification);q.deadline=10**12;q.stage='postgres-v49-tls-restricted-role';q.passwords=['synthetic'];q.pg_suboperation='TLS_RELOAD'
        completed=subprocess.CompletedProcess(['docker'],2,'','secret-output')
        with patch.dict(os.environ,{'RUNNER_TEMP':'/tmp'}),patch.object(m.shutil,'disk_usage',return_value=type('Disk',(),{'free':3*m.GIB})()),patch.object(m.subprocess,'run',return_value=completed):
            with self.assertRaises(m.ChildFailure) as caught:q.command(['docker','exec'])
        self.assertEqual(caught.exception.details['suboperation'],'TLS_RELOAD');self.assertNotIn('secret-output',json.dumps(caught.exception.details))
    def test_sql_and_http_expectations_preserved(self):
        self.assertEqual(m.HTTP_EXPECTATIONS['FRONTEND_SESSION']['staff'],(503,));self.assertEqual(m.HTTP_EXPECTATIONS['BACKEND_ANONYMOUS']['staff'],(401,403))
        source=Path(m.__file__).read_text();self.assertIn('self.wait_postgres_tcp()',source);self.assertNotIn('except RuntimeError:\n                time.sleep(1)',source)
    def test_db_failure_probe_publication_bound(self):
        source=Path(m.__file__).read_text();self.assertIn("result['postgresSuboperation']",source);self.assertIn("result['postgresReadiness'] = q.pg_probe",source);self.assertIn("not in {'command','docker','sql'}",source)

class ServerlessWrapperPreparation(unittest.TestCase):
    def test_default_wrapper_home_matches_sql_child(self):
        with patch.object(m.sys,'argv',['verify','--prepare-toolchain','--maven-default-home']),patch.object(m,'prepare_toolchain') as prepare:
            self.assertEqual(m.main(),0)
            self.assertNotIn('MAVEN_USER_HOME',prepare.call_args.args[1])
            self.assertEqual(prepare.call_args.args[1].get('HOME'),os.environ.get('HOME'))
    def test_foundation_cache_selection_preserved(self):
        with patch.object(m.sys,'argv',['verify','--prepare-toolchain']),patch.object(m,'prepare_toolchain') as prepare:
            self.assertEqual(m.main(),0)
            self.assertEqual(prepare.call_args.args[1]['MAVEN_USER_HOME'],str(m.ROOT/'.cache/maven'))
    def test_default_cache_flag_cannot_select_runtime(self):
        for args in (['verify','--maven-default-home'],['verify','--execute','--maven-default-home']):
            with patch.object(m.sys,'argv',args),self.assertRaisesRegex(ValueError,'DEFAULT_WRAPPER_ONLY_PREPARATION'):m.main()
    def test_serverless_prepares_before_pure_tests_without_test_changes(self):
        source=(Path(m.__file__).parents[1]/'.github/workflows/ci.yml').read_text()
        self.assertIn('--prepare-toolchain --maven-default-home',source)
        self.assertLess(source.index('--prepare-toolchain --maven-default-home'),source.index('-Dtest=PublicationTimeTest test'))
        self.assertNotIn('MAVEN_USER_HOME:',source)
        self.assertIn('timeout-minutes: 30',source)


class StaffSessionBuildManifest(unittest.TestCase):
    def setup_manifest(self, root):
        updates = {}
        for name in ('frontend/lib/backend.ts','frontend/tests/ui.test.mjs'):
            p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(name)
            updates[name]=m.digest(p.read_bytes())
        return {'hostedV49Containers':{'buildSourceSha256':dict(updates)},
                'hostedV49StaffSessionCompletion':{'buildSourceUpdates':dict(updates),'buildSourceSha256':dict(updates)}}
    def test_exact_projection_and_hashes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);s=self.setup_manifest(root)
            self.assertEqual(m.current_build_manifest(root,s),s['hostedV49StaffSessionCompletion']['buildSourceSha256'])
    def test_undeclared_update_denied(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);s=self.setup_manifest(root);s['hostedV49StaffSessionCompletion']['buildSourceUpdates']['other']='a'*64
            with self.assertRaisesRegex(ValueError,'BUILD_UPDATE_SCOPE'):m.current_build_manifest(root,s)
    def test_deleted_manifest_entry_denied(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);s=self.setup_manifest(root);s['hostedV49StaffSessionCompletion']['buildSourceSha256'].pop('frontend/lib/backend.ts')
            with self.assertRaisesRegex(ValueError,'BUILD_MANIFEST_PROJECTION'):m.current_build_manifest(root,s)
    def test_changed_actual_source_denied(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);s=self.setup_manifest(root);(root/'frontend/lib/backend.ts').write_text('unapproved')
            with self.assertRaisesRegex(ValueError,'BUILD_SOURCE_FINGERPRINT'):m.current_build_manifest(root,s)
    def test_symlink_source_denied(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);s=self.setup_manifest(root);p=root/'frontend/lib/backend.ts';p.unlink();p.symlink_to(root/'frontend/tests/ui.test.mjs')
            with self.assertRaisesRegex(ValueError,'BUILD_SOURCE_FINGERPRINT'):m.current_build_manifest(root,s)
    def test_active_state_and_staff_expectation_preserved(self):
        source=Path(m.__file__).read_text();self.assertIn("['hostedV49StaffSessionCompletion']",source)
        self.assertIn('current_build_manifest(ROOT,',source)
        self.assertEqual(m.HTTP_EXPECTATIONS['FRONTEND_SESSION']['staff'],(503,))


class LiveGatewayFailureContract(unittest.TestCase):
    def fixture(self):
        from types import SimpleNamespace
        q=object.__new__(m.Qualification);q.owner='owned';q.containers={'owned-customer-backend':'id'}
        info={'Id':'id','Name':'/owned-customer-backend','Config':{'Labels':{m.LABEL:'owned'}},'State':{'Running':True,'Paused':False}}
        q.docker=unittest.mock.Mock(side_effect=[json.dumps([info]),'',''])
        q.legacy=SimpleNamespace(http=unittest.mock.Mock(side_effect=[(502,'',{}),(401,'',{})]));q.wait_http=unittest.mock.Mock();q.record=unittest.mock.Mock()
        return q
    def test_real_gateway502_then_recovery401_contract(self):
        q=self.fixture();q.verify_gateway_failure(1234,'owned-customer-backend')
        self.assertEqual([call.args[0] for call in q.docker.call_args_list],['inspect','pause','unpause'])
        self.assertTrue(q.docker.call_args_list[-1].kwargs['cleanup']);q.record.assert_called_once_with('upstream-gateway-failure')
    def test_wrong_status_fails_without_weakening_and_unpauses(self):
        q=self.fixture();q.legacy.http.return_value=(503,'',{});q.legacy.http.side_effect=None
        with self.assertRaises(m.HttpAssertion) as caught:q.verify_gateway_failure(1234,'owned-customer-backend')
        self.assertEqual(caught.exception.details['expected'],[502]);self.assertEqual(caught.exception.details['actual'],503)
        self.assertEqual(q.docker.call_args.args[0],'unpause');q.record.assert_not_called()
    def test_http_error_always_unpauses_and_never_passes(self):
        q=self.fixture();q.legacy.http.side_effect=TimeoutError('synthetic-private-message')
        with self.assertRaises(TimeoutError):q.verify_gateway_failure(1234,'owned-customer-backend')
        self.assertEqual(q.docker.call_args.args[0],'unpause');q.record.assert_not_called()

if __name__=='__main__':unittest.main()
