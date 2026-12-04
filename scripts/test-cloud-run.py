"""Offline refusal/result contracts. These do not start containers or authorize a runtime."""
import importlib.util
from pathlib import Path
import unittest
import sys
sys.dont_write_bytecode = True
from unittest.mock import patch

spec=importlib.util.spec_from_file_location('cloud_run',Path(__file__).with_name('verify-cloud-run.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class Boundaries(unittest.TestCase):
    def test_loopback_relay_rejects_public_or_invalid_targets(self):
        for address in ['8.8.8.8','0.0.0.0','224.0.0.1','::1','169.254.1.1']:
            with self.subTest(address=address),self.assertRaises(ValueError):m.InternalNetworkRelay(address)
    def test_loopback_relay_preserves_bytes_and_closes_all_listeners(self):
        import asyncio,socket,socketserver,threading
        class Echo(socketserver.BaseRequestHandler):
            def handle(self):
                while data:=self.request.recv(65536):self.request.sendall(data)
        class Server(socketserver.ThreadingTCPServer):
            daemon_threads=True
        server=Server(('127.0.0.1',0),Echo);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        original=asyncio.open_connection;targets=[];relay=m.InternalNetworkRelay('127.0.0.1')
        async def connect(host,port):
            targets.append((host,port));return await original('127.0.0.1',server.server_address[1])
        try:
            with patch('asyncio.open_connection',side_effect=connect):
                relay.start();self.assertEqual(set(relay.ports),{5432,8081,8080})
                for target,port in relay.ports.items():
                    with socket.create_connection(('127.0.0.1',port),timeout=2) as client:
                        payload=b'opaque-TLS-like-\x00\xff';client.sendall(payload);self.assertEqual(client.recv(1024),payload)
                self.assertEqual(set(targets),{('127.0.0.1',5432),('127.0.0.1',8081),('127.0.0.1',8080)})
                relay.close();self.assertFalse(relay.thread.is_alive())
                for port in relay.ports.values():
                    with socket.socket() as probe:self.assertNotEqual(probe.connect_ex(('127.0.0.1',port)),0)
        finally:
            relay.close();server.shutdown();server.server_close();thread.join(2)

    def test_postgres_statements_reach_psql_stdin(self):
        docker=unittest.mock.Mock(return_value='ALTER SYSTEM\n')
        self.assertEqual(m.postgres_sql(docker,'synthetic-secret','owned-db',"ALTER SYSTEM SET ssl='on';"),'ALTER SYSTEM')
        args=docker.call_args.args
        self.assertEqual(args[:3],('exec','-i','-e'))
        self.assertIn('ON_ERROR_STOP=1',args)
        self.assertEqual(docker.call_args.kwargs['input'],"ALTER SYSTEM SET ssl='on';")
        self.assertEqual(docker.call_args.kwargs['timeout'],20)
    def test_postgres_statement_failure_is_not_suppressed(self):
        docker=unittest.mock.Mock(side_effect=RuntimeError('SQL rejected'))
        with self.assertRaisesRegex(RuntimeError,'SQL rejected'):m.postgres_sql(docker,'synthetic-secret','owned-db','invalid SQL')

    def test_tls_reload_waits_for_authenticated_connection(self):
        probe=unittest.mock.Mock(side_effect=[RuntimeError('server does not support SSL, but SSL was required'),'18.6|t\n'])
        with patch.object(m.time,'sleep') as sleep:
            self.assertEqual(m.wait_postgres_tls(probe,m.time.monotonic()+500),'18.6|t\n')
            self.assertEqual(probe.call_count,2);sleep.assert_called_once_with(0.25)
    def test_tls_wait_does_not_mask_bad_certificate_or_authentication(self):
        for message in ['certificate verify failed','password authentication failed']:
            with self.subTest(message=message),patch.object(m.time,'sleep') as sleep:
                with self.assertRaisesRegex(RuntimeError,message):m.wait_postgres_tls(unittest.mock.Mock(side_effect=RuntimeError(message)),m.time.monotonic()+500)
                sleep.assert_not_called()
    def test_tls_wait_is_bounded_and_requires_real_tls_result(self):
        with patch.object(m.time,'monotonic',side_effect=[100,131]):
            with self.assertRaisesRegex(RuntimeError,'deadline exceeded'):m.wait_postgres_tls(unittest.mock.Mock(),1000)
        with self.assertRaisesRegex(RuntimeError,'Unexpected PostgreSQL'):m.wait_postgres_tls(lambda:'18.6|f',m.time.monotonic()+500)

    def test_complete_requires_every_executed_group(self):
        results=[{'id':k,'status':'PASS'} for k in m.EXPECTED]
        self.assertTrue(m.complete(results))
        self.assertFalse(m.complete(results[:-1]))
        self.assertFalse(m.complete(results+[results[0]]))
        for status in ['NOT_RUN','SKIPPED','ERROR','FAIL']:
            changed=[dict(r) for r in results];changed[0]['status']=status
            self.assertFalse(m.complete(changed))
    def test_duplicate_cannot_replace_missing_result(self):
        results=[{'id':k,'status':'PASS'} for k in m.EXPECTED]
        results[-1]=dict(results[0]);self.assertFalse(m.complete(results))
    def test_supervisor_is_capped_not_just_declared(self):
        self.assertTrue(m.allowed_limits('50000 100000','1073741824'))
        for cpu,mem in [('max 100000','1073741824'),('50001 100000','1073741824'),('50000 100000','max'),('50000 100000','1073741825'),('0 100000','1')]:
            self.assertFalse(m.allowed_limits(cpu,mem))
    def test_default_cli_never_executes(self):
        with patch('sys.argv',['verify-cloud-run.py']),patch.object(m,'execute') as execute:
            self.assertEqual(m.main(),0);execute.assert_not_called()
    def test_execution_requires_absolute_evidence(self):
        with patch('sys.argv',['verify-cloud-run.py','--execute','--evidence','relative']),patch.object(m,'execute') as execute:
            with self.assertRaises(SystemExit):m.main()
            execute.assert_not_called()
    def test_wrong_docker_endpoint_refused_before_inspection(self):
        with patch.dict('os.environ',{'DOCKER_HOST':'tcp://remote:2375'}),patch.object(m,'docker') as docker:
            with self.assertRaises(RuntimeError):m.preflight()
            docker.assert_not_called()
    def test_consumed_approval_refuses_before_runtime_inspection(self):
        import json
        state={'cloudRunPackaging':{'status':'READY','productionAuthorization':'NONE','qualification':{'sessionsRemaining':0}}}
        with patch.dict('os.environ',{'DOCKER_HOST':'unix:///var/run/docker.sock'}),patch.object(Path,'read_text',return_value=json.dumps(state)),patch.object(m,'docker') as docker:
            with self.assertRaisesRegex(RuntimeError,'authorization consumed'):m.preflight()
            docker.assert_not_called()

    def test_images_are_immutable_and_postgres_is_existing_pin(self):
        self.assertRegex(m.POSTGRES,r'^postgres:18\.6@sha256:[a-f0-9]{64}$')
        self.assertRegex(m.BUILDER,r'^moby/buildkit@sha256:[a-f0-9]{64}$')
        spec=Path(__file__).with_name('verify-foundation.py').read_text()
        self.assertIn(m.POSTGRES,spec)
    def test_external_knowledge_imports_are_packaged(self):
        import re
        root=Path(__file__).resolve().parents[1]
        references=set()
        for source in (root/'frontend').rglob('*'):
            if source.suffix not in {'.tsx','.ts','.mjs','.css'} or any(x in source.parts for x in ['node_modules','.next']):continue
            for ref in re.findall(r"[\"']((?:\.\./)+knowledge/[^\"']+)[\"']",source.read_text()):
                path=(source.parent/ref).resolve()
                self.assertTrue(path.is_file(),ref)
                references.add(path.relative_to(root/'knowledge').parts[0])
        self.assertTrue(references)
        dockerfile=(root/'frontend/Dockerfile').read_text()
        for directory in references:
            self.assertIn('COPY knowledge/'+directory+'/ /source/knowledge/'+directory+'/',dockerfile)

    def test_timeout_evidence_never_echoes_password(self):
        import subprocess
        args=['docker','-e','CINENEST_DB_PASSWORD=unit-secret']
        error=subprocess.TimeoutExpired(args,1,stderr='unit-secret')
        with patch.object(m.subprocess,'run',side_effect=error):
            with self.assertRaisesRegex(RuntimeError,'timed out') as caught:m.call(args)
        self.assertNotIn('unit-secret',str(caught.exception))
        self.assertNotIn('unit-secret',str(m.TRACE[-1]))
        self.assertIsNone(caught.exception.__cause__)
    def test_failed_command_evidence_redacts_password(self):
        import subprocess
        args=['docker','-e','CINENEST_DB_PASSWORD=unit-secret']
        result=subprocess.CompletedProcess(args,1,stdout='unit-secret',stderr='unit-secret')
        with patch.object(m.subprocess,'run',return_value=result):
            with self.assertRaises(RuntimeError) as caught:m.call(args)
        self.assertNotIn('unit-secret',str(caught.exception))
        self.assertNotIn('unit-secret',str(m.TRACE[-1]))

    def test_no_cloud_mutation_surface(self):
        source=Path(__file__).with_name('verify-cloud-run.py').read_text()
        for forbidden in ["['gcloud'",'system prune','volume prune','network prune','image prune']:
            self.assertNotIn(forbidden,source)
    def test_deadline_reserves_cleanup_before_commands(self):
        with patch.object(m.time,'monotonic',return_value=100),patch.object(m.subprocess,'run') as run:
            with self.assertRaisesRegex(RuntimeError,'Cleanup reserve'):m.call(['true'],deadline=330)
            run.assert_not_called()



def deployment_fixture():
    """Synthetic configuration only: these identities, grants, images and secrets do not exist."""
    p=m.DEPLOYMENT_PROJECT;number=m.DEPLOYMENT_NUMBER;region=m.DEPLOYMENT_REGION
    runtime='cinenest-test-runtime@'+p+'.iam.gserviceaccount.com';deployer='cinenest-test-deployer@'+p+'.iam.gserviceaccount.com'
    repo='projects/'+p+'/locations/'+region+'/repositories/test-only';base=region+'.docker.pkg.dev/'+p+'/test-only/'
    secret_names=['test-only-db-user','test-only-db-password','test-only-db-ca']
    def probe(path,port,startup=False):return {'timeoutSeconds':5 if startup else 2,'periodSeconds':5 if startup else 10,'failureThreshold':60 if startup else 3,'httpGet':{'path':path,'port':port}}
    front={'name':'frontend','image':base+'frontend@sha256:'+'a'*64,'ports':[{'containerPort':8080}],'env':[{'name':'CINENEST_AUTH_ORIGIN','value':'http://127.0.0.1:8081'},{'name':'HOSTNAME','value':'0.0.0.0'}],'startupProbe':probe('/healthz',8080,True),'livenessProbe':probe('/healthz',8080),'resources':{'limits':{'cpu':'1','memory':'512Mi'}}}
    back={'name':'backend','image':base+'backend@sha256:'+'b'*64,'env':[{'name':'PORT','value':'8081'},{'name':'CINENEST_BIND_ADDRESS','value':'0.0.0.0'},{'name':'CINENEST_DB_URL','value':'jdbc:postgresql://'+m.DEPLOYMENT_DNS+':5432/test_only?sslmode=verify-full&sslrootcert=/run/secrets/db-ca.pem'},{'name':'CINENEST_DB_POOL_MAX','value':'2'},*[{'name':key,'valueFrom':{'secretKeyRef':{'name':name,'key':'1'}}} for key,name in zip(['CINENEST_DB_USER','CINENEST_DB_PASSWORD'],secret_names)]],'volumeMounts':[{'name':'database-ca','mountPath':'/run/secrets'}],'startupProbe':probe('/health/ready',8081,True),'livenessProbe':probe('/health/live',8081),'resources':{'limits':{'cpu':'1','memory':'1Gi'}}}
    annotations={'run.googleapis.com/execution-environment':'gen2','run.googleapis.com/container-dependencies':'{"frontend":["backend"]}','run.googleapis.com/network-interfaces':'[{"network":"default","subnetwork":"default"}]','run.googleapis.com/vpc-access-egress':'private-ranges-only','autoscaling.knative.dev/maxScale':'1'}
    manifest={'apiVersion':'serving.knative.dev/v1','kind':'Service','metadata':{'name':'cinenest-test-only','namespace':number,'labels':{'cloud.googleapis.com/location':region},'annotations':{'run.googleapis.com/ingress':'internal'}},'spec':{'template':{'metadata':{'annotations':annotations},'spec':{'serviceAccountName':runtime,'containerConcurrency':4,'containers':[front,back],'volumes':[{'name':'database-ca','secret':{'secretName':secret_names[2],'items':[{'key':'1','path':'db-ca.pem'}]}}]}}}}
    attachment='projects/synthetic-producer/regions/'+region+'/serviceAttachments/test-only'
    network='projects/'+p+'/global/networks/default'
    role={'name':'test_only_runtime',**{k:False for k in ['superuser','createDb','createRole','replication','bypassRls','databaseOwner','schemaOwner','cloudSqlSuperuser','memberOfMigrationRole','ddlAllowed']},'login':True,'migrationHistoryReadable':True}
    bindings=[{'member':'serviceAccount:'+runtime,'role':'roles/secretmanager.secretAccessor','resource':'projects/'+p+'/secrets/'+s} for s in secret_names]
    bindings += [{'member':'serviceAccount:'+deployer,'role':'roles/run.developer','resource':'projects/'+p+'/locations/'+region+'/services/cinenest-test-only'},{'member':'serviceAccount:'+deployer,'role':'roles/iam.serviceAccountUser','resource':'projects/'+p+'/serviceAccounts/'+runtime},{'member':'serviceAccount:'+deployer,'role':'roles/artifactregistry.reader','resource':repo}]
    inventory={'project':{'projectId':p,'projectNumber':number},'sql':{'name':m.DEPLOYMENT_INSTANCE,'region':region,'databaseInstalledVersion':'POSTGRES_18_6','state':'RUNNABLE','dnsName':m.DEPLOYMENT_DNS+'.','pscServiceAttachmentLink':attachment,'settings':{'ipConfiguration':{'ipv4Enabled':False,'sslMode':'ENCRYPTED_ONLY','pscConfig':{'pscEnabled':True},'serverCaMode':'GOOGLE_MANAGED_CAS_CA'}}},'psc':[{'IPAddress':'10.40.32.2','pscConnectionStatus':'ACCEPTED','region':'projects/'+p+'/regions/'+region,'network':network,'target':attachment}],'dnsZone':{'visibility':'private','dnsName':'us-east1.sql.goog.','privateVisibilityConfig':{'networks':[{'networkUrl':network}]}},'dns':[{'name':m.DEPLOYMENT_DNS+'.','type':'A','rrdatas':['10.40.32.2']}],'subnets':[{'selfLink':'projects/'+p+'/regions/'+region+'/subnetworks/default','network':network,'purpose':'PRIVATE','ipCidrRange':'10.142.0.0/20'}],'serviceAccounts':[{'email':runtime,'disabled':False},{'email':deployer,'disabled':False}],'deployerIdentity':deployer,'repositories':[{'name':repo,'format':'DOCKER'}],'images':[{'uri':front['image'],'status':'AVAILABLE'},{'uri':back['image'],'status':'AVAILABLE'}],'secrets':[{'name':'projects/'+p+'/secrets/'+name,'versions':[{'version':'1','state':'ENABLED'}]} for name in secret_names+['test-only-migrator-password']],'databaseRoles':{'evidenceKind':'SYNTHETIC_TEST_ONLY','runtime':role,'migrationRole':'test_only_migrator','schemaVersion':'45'},'declaredIamBindings':bindings}
    return {'schemaVersion':1,'mode':'OFFLINE_ONLY','evidenceKind':'SYNTHETIC_TEST_ONLY','deployment':manifest,'inventory':inventory,'capacity':{'maxInstances':1,'concurrency':4,'poolMax':2,'maxOverlappingInstances':2,'databaseMaxConnections':20,'reservedConnections':4,'maximumCpu':'2','maximumMemoryBytes':2*1024**3},'rollback':{'backendImage':base+'backend@sha256:'+'c'*64,'frontendImage':base+'frontend@sha256:'+'d'*64,'schemaVersion':'45','migrationAction':'NONE'},'approvalReferences':{k:'SYNTHETIC_TEST_ONLY_NOT_APPROVAL' for k in ['configuration','capacity','sharedIdentity','databaseRoles','rollback']},'sharedIdentityAcknowledged':True,'migrationContract':{'role':'test_only_migrator','databaseName':'test_only','passwordSecretRef':{'name':'test-only-migrator-password','version':'1'},'mountedInService':False,'executionAuthorization':'NONE','custodyReference':'SYNTHETIC_TEST_ONLY_NOT_APPROVAL'},'applicationSigning':{'mode':'PENDING_SEPARATE_IDENTITY_APPROVAL','secretReferences':[]}}


class DeploymentContracts(unittest.TestCase):
    def test_synthetic_complete_contract_never_grants_live_readiness(self):
        report=m.deployment_report(deployment_fixture());self.assertEqual(report['status'],'OFFLINE_CONTRACT_VALID',report)
        for field in ['cloudRunConnectivity','effectiveIamVerification','liveSqlRoleVerification','rollbackExecution']:self.assertEqual(report[field],'NOT_RUN')
        self.assertEqual(report['productionAuthorization'],'NONE');self.assertFalse(report['deploymentExecuted']);self.assertEqual(report['evidenceKind'],'SYNTHETIC_TEST_ONLY');self.assertEqual(report['approvalProvenance'],'NOT_INDEPENDENTLY_VERIFIED')
    def test_missing_resources_are_blocked_and_never_faked(self):
        d=deployment_fixture()
        for name in ['serviceAccounts','repositories','images','secrets']:d['inventory'][name]=[]
        d['inventory']['databaseRoles']={};d['approvalReferences']={}
        report=m.deployment_report(d);self.assertEqual(report['status'],'BLOCKED');self.assertEqual(report['secretPayloads'],'NOT_READ')
    def test_each_missing_required_reference_blocks(self):
        for key in deployment_fixture()['approvalReferences']:
            d=deployment_fixture();del d['approvalReferences'][key]
            with self.subTest(reference=key):self.assertEqual(m.deployment_report(d)['status'],'BLOCKED')
    def test_new_dispatch_preserves_original_mode_and_routes_equals_syntax_inertly(self):
        with patch('sys.argv',['verify-cloud-run.py']),patch.object(m,'main',return_value=7) as old,patch.object(m,'deployment_main') as offline:
            self.assertEqual(m.connectivity_entrypoint(),7);old.assert_called_once();offline.assert_not_called()
        with patch('sys.argv',['verify-cloud-run.py','--validate-deployment=/absolute/config.json']),patch.object(m,'main') as old,patch.object(m,'deployment_main',return_value=8) as offline:
            self.assertEqual(m.connectivity_entrypoint(),8);offline.assert_called_once();old.assert_not_called()

    def test_no_network_or_container_commands_in_offline_cli(self):
        import tempfile,json,contextlib,io
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/'config.json';source.write_text(json.dumps(deployment_fixture()))
            with patch.object(m,'execute') as execute,patch.object(m,'docker') as docker,patch.object(m,'call') as call,patch.object(m.urllib.request,'urlopen') as network,contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(m.deployment_main(['--validate-deployment',str(source),'--evidence',str(root/'evidence')]),0)
            for mocked in [execute,docker,call,network]:mocked.assert_not_called()
            report=json.loads((root/'evidence/deployment-contract.json').read_text());self.assertEqual(report['productionAuthorization'],'NONE')
    def test_cli_rejects_runtime_combination_without_echoing_argument_values(self):
        import contextlib,io
        output=io.StringIO()
        with patch.object(m,'execute') as execute,contextlib.redirect_stderr(output):
            with self.assertRaises(SystemExit):m.deployment_main(['--validate-deployment','/missing','--evidence','/tmp/no-write','--execute','private-sentinel-never-echo'])
        execute.assert_not_called();self.assertNotIn('private-sentinel-never-echo',output.getvalue())
    def test_cli_rejects_relative_input_and_checkout_evidence(self):
        import io,contextlib
        for args in [['--validate-deployment','relative','--evidence','/tmp/no-write'],['--validate-deployment','/missing','--evidence',str(m.ROOT/'qualification')]]:
            with self.subTest(args=args),contextlib.redirect_stderr(io.StringIO()),self.assertRaises(SystemExit):m.deployment_main(args)
    def test_cli_refuses_duplicate_json_members_symlink_oversize_and_nonfinite(self):
        import tempfile,contextlib,io,json
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);payload=root/'payload.json';link=root/'link.json';link.symlink_to(payload)
            for index,text in enumerate(['{"mode":"OFFLINE_ONLY","mode":"PRODUCTION"}','{"mode":NaN}','x'*262145]):
                payload.write_text(text)
                with contextlib.redirect_stdout(io.StringIO()):self.assertEqual(m.deployment_main(['--validate-deployment',str(payload),'--evidence',str(root/str(index))]),1)
            payload.write_text(json.dumps(deployment_fixture()))
            with contextlib.redirect_stdout(io.StringIO()):self.assertEqual(m.deployment_main(['--validate-deployment',str(link),'--evidence',str(root/'symlink')]),1)
    def test_invalid_credential_material_is_not_echoed(self):
        import json
        d=deployment_fixture();back=d['deployment']['spec']['template']['spec']['containers'][1];back['env'][2]['value']='jdbc:postgresql://user:private-sentinel-never-echo@outside.invalid/db?sslmode=disable';back['env'].append({'name':'private-sentinel-never-echo','value':'private-sentinel-never-echo'})
        report=m.deployment_report(d);self.assertEqual(report['status'],'FAIL');self.assertNotIn('private-sentinel-never-echo',json.dumps(report))
    def test_cli_preserves_prior_evidence(self):
        import tempfile,json,io,contextlib
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/'config.json';source.write_text(json.dumps(deployment_fixture()));out=root/'evidence';out.mkdir();target=out/'deployment-contract.json';target.write_text('historical evidence')
            with contextlib.redirect_stderr(io.StringIO()),self.assertRaises(SystemExit):m.deployment_main(['--validate-deployment',str(source),'--evidence',str(out)])
            self.assertEqual(target.read_text(),'historical evidence')
    def test_refuses_privileged_annotations_feature_activation_and_extra_actions(self):
        for field in ['invoker-iam-disabled','cloudsql-instances','binary-authorization-breakglass']:
            d=deployment_fixture();d['deployment']['metadata']['annotations']['run.googleapis.com/'+field]='true'
            with self.subTest(annotation=field):self.assertEqual(m.deployment_report(d)['status'],'FAIL')
        for name in ['CINENEST_IDENTITY_ENABLED','CINENEST_BANK_ENABLED','JAVA_TOOL_OPTIONS','SPRING_APPLICATION_JSON']:
            d=deployment_fixture();d['deployment']['spec']['template']['spec']['containers'][1]['env'].append({'name':name,'value':'true'})
            with self.subTest(environment=name):self.assertEqual(m.deployment_report(d)['status'],'FAIL')
        for key in ['productionAuthorization','cloudCommands','signingSecretValue']:
            d=deployment_fixture();d[key]='private-sentinel-never-echo';report=m.deployment_report(d)
            with self.subTest(extra=key):
                self.assertEqual(report['status'],'FAIL');self.assertNotIn('private-sentinel-never-echo',str(report))
    def test_dns_zone_and_psc_are_bound_to_the_selected_private_network_and_region(self):
        d=deployment_fixture();d['inventory']['dnsZone']['visibility']='public';self.assertEqual(m.deployment_report(d)['status'],'FAIL')
        d=deployment_fixture();d['inventory']['dnsZone']['privateVisibilityConfig']['networks'][0]['networkUrl']='projects/foreign/global/networks/default';self.assertEqual(m.deployment_report(d)['status'],'FAIL')
        d=deployment_fixture();d['inventory']['psc'][0]['region']='projects/'+m.DEPLOYMENT_PROJECT+'/regions/us-west1';self.assertEqual(m.deployment_report(d)['status'],'FAIL')

    def test_wrong_subnet_address_family_or_insufficient_range_is_rejected(self):
        for cidr in ['8.8.8.0/24','10.142.0.0/28','::1/128','not-a-network']:
            d=deployment_fixture();d['inventory']['subnets'][0]['ipCidrRange']=cidr
            with self.subTest(cidr=cidr):self.assertEqual(m.deployment_report(d)['status'],'FAIL')
    def test_each_privileged_database_role_attribute_is_rejected(self):
        for key in ['superuser','createDb','createRole','replication','bypassRls','databaseOwner','schemaOwner','cloudSqlSuperuser','memberOfMigrationRole','ddlAllowed']:
            d=deployment_fixture();d['inventory']['databaseRoles']['runtime'][key]=True
            with self.subTest(attribute=key):self.assertEqual(m.deployment_report(d)['status'],'FAIL')
    def test_unrelated_existing_identities_and_secret_versions_do_not_fabricate_availability(self):
        d=deployment_fixture();d['inventory']['serviceAccounts']=[{'email':'980464067041-compute@developer.gserviceaccount.com','disabled':False}]
        self.assertEqual(m.deployment_report(d)['status'],'BLOCKED')
        d=deployment_fixture();d['inventory']['secrets'][0]['versions']=[{'version':'2','state':'ENABLED'}]
        self.assertEqual(m.deployment_report(d)['status'],'BLOCKED')
    def test_template_is_the_unchanged_qualified_approval_placeholder_contract(self):
        import hashlib
        template=m.ROOT/'deployment/cloud-run/service.template.yaml'
        self.assertEqual(hashlib.sha256(template.read_bytes()).hexdigest(),'8f927369858fc20c3894e37d40f34dade51a9b90e9d5ec2dd34fa2e23af9f7d5')
        self.assertIn('__PINNED_SECRET_VERSION__',template.read_text())

    def test_missing_and_conflicting_evidence_remain_distinct(self):
        d=deployment_fixture();d['inventory']['databaseRoles']={}
        self.assertEqual(m.deployment_report(d)['status'],'BLOCKED')
        d['inventory']['databaseRoles']={'schemaVersion':'44'}
        self.assertEqual(m.deployment_report(d)['status'],'FAIL')
    def test_migration_credentials_remain_separate_and_not_executable(self):
        for key,value in [('role','postgres'),('databaseName','other_db'),('mountedInService',True),('executionAuthorization','GRANTED')]:
            d=deployment_fixture();d['migrationContract'][key]=value
            with self.subTest(field=key):self.assertEqual(m.deployment_report(d)['status'],'FAIL')
        for key,value in [('name','test-only-db-password'),('version','latest')]:
            d=deployment_fixture();d['migrationContract']['passwordSecretRef'][key]=value
            with self.subTest(secret=key):self.assertEqual(m.deployment_report(d)['status'],'FAIL')
        d=deployment_fixture();d['migrationContract']['password']='private-sentinel-never-echo';r=m.deployment_report(d)
        self.assertEqual(r['status'],'FAIL');self.assertNotIn('private-sentinel-never-echo',str(r))
    def test_runtime_cannot_be_granted_migration_secret_access(self):
        d=deployment_fixture();d['inventory']['declaredIamBindings'].append({'member':d['inventory']['declaredIamBindings'][0]['member'],'role':'roles/secretmanager.secretAccessor','resource':'projects/'+m.DEPLOYMENT_PROJECT+'/secrets/test-only-migrator-password'})
        self.assertEqual(m.deployment_report(d)['status'],'FAIL')
    def test_no_signing_secrets_or_signing_approval_are_invented(self):
        for key,value in [('mode','PRODUCTION_APPROVED'),('secretReferences',[{'name':'imaginary-jwt-key','version':'1'}])]:
            d=deployment_fixture();d['applicationSigning'][key]=value
            with self.subTest(field=key):self.assertEqual(m.deployment_report(d)['status'],'FAIL')

    def test_synthetic_role_evidence_cannot_be_relabelled_as_live(self):
        d=deployment_fixture();d['evidenceKind']='CONTROL_PLANE_SNAPSHOT';r=m.deployment_report(d)
        self.assertEqual(r['evidenceKind'],'SYNTHETIC_TEST_ONLY');self.assertEqual(r['liveSqlRoleVerification'],'NOT_RUN')

    def test_input_size_cap_survives_a_stale_filesystem_stat(self):
        import tempfile,io,contextlib,os,json
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/'large.json';payload=json.dumps(deployment_fixture());source.write_text(payload+' '*(262145-len(payload)));original=Path.stat
            def stale(path,*args,**kwargs):
                result=original(path,*args,**kwargs)
                if path==source:
                    values=list(result);values[6]=1;return os.stat_result(values)
                return result
            with patch.object(Path,'stat',stale),contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(m.deployment_main(['--validate-deployment',str(source),'--evidence',str(root/'out')]),1)
    def test_evidence_creation_is_exclusive_even_if_exists_probe_is_stale(self):
        import tempfile,json,io,contextlib
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/'config.json';source.write_text(json.dumps(deployment_fixture()));out=root/'out';out.mkdir();target=out/'deployment-contract.json';target.write_text('preserved original');exists=Path.exists
            with patch.object(Path,'exists',lambda p:False if p==target else exists(p)),contextlib.redirect_stderr(io.StringIO()),self.assertRaises(SystemExit):
                m.deployment_main(['--validate-deployment',str(source),'--evidence',str(out)])
            self.assertEqual(target.read_text(),'preserved original')

    def test_missing_input_is_a_redacted_failure(self):
        import tempfile,contextlib,io,json
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            with contextlib.redirect_stdout(io.StringIO()):self.assertEqual(m.deployment_main(['--validate-deployment',str(root/'missing'),'--evidence',str(root/'out')]),1)
            result=json.loads((root/'out/deployment-contract.json').read_text());self.assertEqual(result['status'],'FAIL');self.assertEqual(result['cloudRunConnectivity'],'NOT_RUN')


def _contract_negative_test(path,value):
    def test(self):
        d=deployment_fixture();target=d
        for part in path[:-1]:target=target[part]
        target[path[-1]]=value
        report=m.deployment_report(d);self.assertIn(report['status'],['FAIL','BLOCKED'],report)
    return test

_pod=('deployment','spec','template','spec');_ann=('deployment','spec','template','metadata','annotations');_back=_pod+('containers',1);_front=_pod+('containers',0)
for _name,_path,_value in [
 ('project',('deployment','metadata','namespace'),'111111111111'),('region',('deployment','metadata','labels','cloud.googleapis.com/location'),'us-west1'),('public_ingress',('deployment','metadata','annotations','run.googleapis.com/ingress'),'all'),('first_generation',_ann+('run.googleapis.com/execution-environment',),'gen1'),('all_egress',_ann+('run.googleapis.com/vpc-access-egress',),'all-traffic'),('foreign_subnet',_ann+('run.googleapis.com/network-interfaces',),'[{"network":"foreign","subnetwork":"default"}]'),('missing_dependency',_ann+('run.googleapis.com/container-dependencies',),'{}'),('default_runtime',_pod+('serviceAccountName',),'980464067041-compute@developer.gserviceaccount.com'),('same_deployer',('inventory','deployerIdentity'),'cinenest-test-runtime@'+m.DEPLOYMENT_PROJECT+'.iam.gserviceaccount.com'),('disabled_sa',('inventory','serviceAccounts',0,'disabled'),True),('mutable_image',_back+('image',),'us-east1-docker.pkg.dev/'+m.DEPLOYMENT_PROJECT+'/test-only/backend:latest'),('foreign_image',_front+('image',),'us-east1-docker.pkg.dev/foreign/test-only/frontend@sha256:'+'a'*64),('wrong_instance',('inventory','sql','name'),'other-instance'),('wrong_sql_version',('inventory','sql','databaseInstalledVersion'),'POSTGRES_18_7'),('public_sql',('inventory','sql','settings','ipConfiguration','ipv4Enabled'),True),('plaintext_server',('inventory','sql','settings','ipConfiguration','sslMode'),'ALLOW_UNENCRYPTED_AND_ENCRYPTED'),('psc_disabled',('inventory','sql','settings','ipConfiguration','pscConfig','pscEnabled'),False),('psc_pending',('inventory','psc',0,'pscConnectionStatus'),'PENDING'),('dns_wrong_ip',('inventory','dns',0,'rrdatas'),['8.8.8.8']),('wrong_subnet_link',('inventory','subnets',0,'selfLink'),'projects/foreign/regions/us-east1/subnetworks/default'),('url_no_verify',_back+('env',2,'value'),'jdbc:postgresql://'+m.DEPLOYMENT_DNS+':5432/test_only?sslmode=require&sslrootcert=/run/secrets/db-ca.pem'),('url_duplicate_mode',_back+('env',2,'value'),'jdbc:postgresql://'+m.DEPLOYMENT_DNS+':5432/test_only?sslmode=verify-full&sslmode=disable&sslrootcert=/run/secrets/db-ca.pem'),('url_public_host',_back+('env',2,'value'),'jdbc:postgresql://8.8.8.8:5432/test_only?sslmode=verify-full&sslrootcert=/run/secrets/db-ca.pem'),('latest_secret',_back+('env',4,'valueFrom','secretKeyRef','key'),'latest'),('zero_secret',_back+('env',5,'valueFrom','secretKeyRef','key'),'0'),('unavailable_secret',('inventory','secrets',0,'versions',0,'state'),'DISABLED'),('ca_latest',_pod+('volumes',0,'secret','items',0,'key'),'latest'),('ca_path',_pod+('volumes',0,'secret','items',0,'path'),'other.pem'),('missing_shared_ack',('sharedIdentityAcknowledged',),False),('runtime_postgres',('inventory','databaseRoles','runtime','name'),'postgres'),('runtime_superuser',('inventory','databaseRoles','runtime','superuser'),True),('runtime_ddl',('inventory','databaseRoles','runtime','ddlAllowed'),True),('runtime_owner',('inventory','databaseRoles','runtime','schemaOwner'),True),('runtime_migration_member',('inventory','databaseRoles','runtime','memberOfMigrationRole'),True),('same_sql_role',('inventory','databaseRoles','migrationRole'),'test_only_runtime'),('missing_history_grant',('inventory','databaseRoles','runtime','migrationHistoryReadable'),False),('stale_schema',('inventory','databaseRoles','schemaVersion'),'44'),('role_string_false',('inventory','databaseRoles','runtime','superuser'),'false'),('oversized_pool',('capacity','poolMax'),33),('insufficient_connections',('capacity','databaseMaxConnections'),4),('missing_rollout_reserve',('capacity','maxOverlappingInstances'),1),('boolean_capacity',('capacity','maxInstances'),True),('over_cpu_budget',('capacity','maximumCpu'),'1'),('over_memory_budget',('capacity','maximumMemoryBytes'),100),('unbounded_concurrency',_pod+('containerConcurrency',),0),('unbounded_scale',_ann+('autoscaling.knative.dev/maxScale',),'0'),('probe_exceeds_period',_back+('startupProbe','timeoutSeconds'),6),('startup_budget',_back+('startupProbe','failureThreshold'),121),('db_dependent_liveness',_back+('livenessProbe','httpGet','path'),'/health/ready'),('role_admin_grant',('inventory','declaredIamBindings',0,'role'),'roles/owner'),('project_secret_grant',('inventory','declaredIamBindings',0,'resource'),'projects/'+m.DEPLOYMENT_PROJECT),('wildcard_principal',('inventory','declaredIamBindings',0,'member'),'allUsers'),('rollback_schema',('rollback','schemaVersion'),'44'),('rollback_migration',('rollback','migrationAction'),'MIGRATE'),('rollback_mutable',('rollback','backendImage'),'backend:latest'),('production_mode',('mode',),'PRODUCTION'),('forged_evidence',('evidenceKind',),'VERIFIED_PRODUCTION')]:
    setattr(DeploymentContracts,'test_reject_'+_name,_contract_negative_test(_path,_value))



_runtime_spec=importlib.util.spec_from_file_location('cloud_runtime_artifact',Path(__file__).with_name('verify-cloud-connectivity.py'))
runtime_artifact=importlib.util.module_from_spec(_runtime_spec);_runtime_spec.loader.exec_module(runtime_artifact)

class RuntimeActivationBoundaries(unittest.TestCase):
    def ready_state(self):
        return {'status':'READY','productionAuthorization':'NONE','part1':{'completed':4,'total':7},'authority':{'requestSha256':runtime_artifact.APPROVAL_SHA256},'review':{'answer':'Approve task-only review exception','verifiedByteIdenticalFullReviewReuse':100,'taskScopedChangedFileReview':14,'fullCurrentKbReviewClaimed':False,'taskOnly':True},'sqlFingerprints':runtime_artifact.SQL_FILES,'qualification':{'status':'OFFLINE_TESTS_PASS'}}
    def evidence(self):
        from datetime import datetime,timezone
        return {'localActivation':'PASS','localFailureControls':'PASS','sourceGovernance':'PASS','hostedExactSourceCI':'PASS','cloudSessionConsumed':False,'remainingUsd':1,'priorReservedUsd':4,'preparationStartedAt':datetime.now(timezone.utc).isoformat()}
    def test_artifact_eligibility_never_means_cloud_pass(self):
        result=runtime_artifact.runtime_ready(self.ready_state(),self.evidence())
        self.assertEqual(result['status'],'ELIGIBLE_CONDITIONAL_OPERATION');self.assertEqual(result['cloudRunConnectivity'],'NOT_RUN');self.assertEqual(result['productionAuthorization'],'NONE')
    def test_each_required_gate_missing_blocks(self):
        for key in self.evidence():
            e=self.evidence();e.pop(key)
            with self.subTest(key=key):self.assertEqual(runtime_artifact.runtime_ready(self.ready_state(),e)['status'],'BLOCKED')
    def test_consumed_session_cannot_be_reused(self):
        e=self.evidence();e['cloudSessionConsumed']=True;self.assertEqual(runtime_artifact.runtime_ready(self.ready_state(),e)['status'],'BLOCKED')
    def test_modified_approval_or_sql_is_denied(self):
        import copy
        for key,value in [('authority',{'requestSha256':'0'*64}),('sqlFingerprints',{}),('productionAuthorization','GO'),('part1',{'completed':7,'total':7})]:
            state=copy.deepcopy(self.ready_state());state[key]=value
            with self.subTest(key=key):self.assertTrue(runtime_artifact.admission_errors(state))
    def test_review_exception_cannot_expand_or_claim_full_review(self):
        state=self.ready_state();state['review']['fullCurrentKbReviewClaimed']=True;self.assertTrue(runtime_artifact.admission_errors(state))
    def test_historical_migration_inventory_is_44(self):
        # Qualify the frozen V45 artifact against its actual historical inputs;
        # current V46+ migrations must still be refused by that old contract.
        import tempfile,shutil
        with tempfile.TemporaryDirectory() as root:
            target=Path(root)/'backend/src/main/resources/db/migration';target.mkdir(parents=True)
            source=m.ROOT/'backend/src/main/resources/db/migration'
            for path in source.glob('V*__*.sql'):
                if int(path.name.split('__',1)[0][1:])<=45:shutil.copy2(path,target/path.name)
            with patch.object(runtime_artifact,'ROOT',Path(root)):
                self.assertEqual(len(runtime_artifact.migration_inventory(Path(root))),44)
                later=next(source.glob('V46__*.sql'));shutil.copy2(later,target/later.name)
                with self.assertRaisesRegex(ValueError,'Historical migration inventory changed'):
                    runtime_artifact.migration_inventory(Path(root))
    def test_symlink_artifacts_rejected(self):
        import tempfile
        with tempfile.TemporaryDirectory() as root:
            p=Path(root);(p/'source').write_text('synthetic-only');(p/'link').symlink_to(p/'source')
            with self.assertRaises(ValueError):runtime_artifact.fingerprint(p/'link')
    def image(self):return 'us-east1-docker.pkg.dev/'+runtime_artifact.PROJECT+'/cinenest-runtime/diagnostics@sha256:'+'a'*64
    def versions(self):return dict.fromkeys(['runtimeUsername','runtimePassword','migrationPassword','databaseCa'],'1')
    def test_migration_job_identity_and_secret_are_separate(self):
        obj=runtime_artifact.job_document('MIGRATE',self.image(),self.versions());pod=obj['spec']['template']['spec']['template']['spec'];self.assertTrue(pod['serviceAccountName'].startswith('cinenest-migrator@'));self.assertEqual(pod['maxRetries'],0);self.assertEqual(pod['timeoutSeconds'],'600');self.assertNotIn('cinenest-qualification-db-password',str(pod));self.assertEqual(obj['spec']['template']['metadata']['annotations']['run.googleapis.com/vpc-access-egress'],'private-ranges-only')
    def test_probe_job_cannot_access_migration_secret(self):
        obj=runtime_artifact.job_document('PROBE',self.image(),self.versions(),'https://cinenest-connectivity-qualification-980464067041.us-east1.run.app');self.assertNotIn('cinenest-qualification-migration-password',str(obj));self.assertEqual(obj['spec']['template']['metadata']['annotations']['run.googleapis.com/vpc-access-egress'],'all-traffic')
    def test_mutable_or_foreign_image_rejected(self):
        for image in ['diagnostics:latest',self.image().replace(runtime_artifact.PROJECT,'foreign'),self.image()+'x']:
            with self.subTest(image=image),self.assertRaises(ValueError):runtime_artifact.job_document('MIGRATE',image,self.versions())
    def test_latest_or_unexpected_secret_version_rejected(self):
        for value in ['latest','0','2']:
            v=self.versions();v['runtimePassword']=value
            with self.subTest(version=value),self.assertRaises(ValueError):runtime_artifact.job_document('MIGRATE',self.image(),v)
    def test_probe_url_cannot_leak_bearer_identity(self):
        for url in ['http://cinenest-connectivity-qualification-x.run.app','https://attacker.example','https://user:secret@cinenest-connectivity-qualification-x.run.app','https://cinenest-connectivity-qualification-x.run.app/path','https://cinenest-connectivity-qualification-x.run.app?token=secret']:
            with self.subTest(url=url),self.assertRaises(ValueError):runtime_artifact.job_document('PROBE',self.image(),self.versions(),url)
    def test_java_harness_does_not_expose_arbitrary_sql_mode_or_exception(self):
        source=runtime_artifact.JAVA_SOURCE;self.assertNotIn('args[0].equals("SQL")',source);self.assertNotIn('printStackTrace',source);self.assertIn('sslmode=verify-full',source);self.assertNotIn('sslmode=require',source)
    def test_context_refuses_overwrite_before_reading_secrets(self):
        import tempfile
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(ValueError):runtime_artifact.prepare_context(Path(root),Path(root),Path(root))

# Approved single-line template successor. Replay the complete historical check
# against only the removed cap line;any other byte change still fails its old hash.
_historical_template_check=DeploymentContracts.test_template_is_the_unchanged_qualified_approval_placeholder_contract
def _bounded_service_cap_successor(self):
    target=m.ROOT/'deployment/cloud-run/service.template.yaml'
    data=target.read_bytes();line=b"    run.googleapis.com/maxScale: '__APPROVED_MAX_INSTANCES__'\n"
    self.assertEqual(data.count(line),1)
    original=Path.read_bytes
    with patch.object(Path,'read_bytes',lambda p:data.replace(line,b'',1) if p==target else original(p)):
        _historical_template_check(self)
DeploymentContracts.test_template_is_the_unchanged_qualified_approval_placeholder_contract=_bounded_service_cap_successor

class RuntimeServiceCapBoundary(unittest.TestCase):
    def test_only_the_approved_cap_is_accepted(self):
        d=deployment_fixture();d['deployment']['metadata']['annotations']['run.googleapis.com/maxScale']='1'
        self.assertEqual(m.deployment_report(d)['status'],'OFFLINE_CONTRACT_VALID')
        for value in ['0','2',True,'latest']:
            d['deployment']['metadata']['annotations']['run.googleapis.com/maxScale']=value
            with self.subTest(value=value):self.assertEqual(m.deployment_report(d)['status'],'FAIL')

def _expired_preparation_window_test(self):
    from datetime import datetime,timezone,timedelta
    now=datetime.now(timezone.utc)
    for value in [(now-timedelta(minutes=61)).isoformat(),(now+timedelta(minutes=1)).isoformat(),'invalid',now.replace(tzinfo=None).isoformat(),None]:
        e=self.evidence();e['preparationStartedAt']=value
        with self.subTest(start=value):self.assertEqual(runtime_artifact.runtime_ready(self.ready_state(),e)['status'],'BLOCKED')
RuntimeActivationBoundaries.test_expired_or_invalid_preparation_window_is_denied=_expired_preparation_window_test

# Preserve every historical assertion;adapt only the approved DNS presentation.
_hostname_prior_fixture=deployment_fixture
def deployment_fixture():
    d=_hostname_prior_fixture()
    back=next(x for x in d['deployment']['spec']['template']['spec']['containers'] if x['name']=='backend')
    env=next(x for x in back['env'] if x['name']=='CINENEST_DB_URL')
    env['value']=env['value'].replace(m.DEPLOYMENT_DNS+':5432',m.DEPLOYMENT_DNS+'.:5432')
    return d
_hostname_prior_template_check=DeploymentContracts.test_template_is_the_unchanged_qualified_approval_placeholder_contract
def _exact_hostname_template_successor(self):
    target=m.ROOT/'deployment/cloud-run/service.template.yaml';data=target.read_bytes()
    exact=(m.DEPLOYMENT_DNS+'.:5432').encode();old=(m.DEPLOYMENT_DNS+':5432').encode()
    self.assertEqual(data.count(exact),1);self.assertNotIn(old,data)
    original=Path.read_bytes
    with patch.object(Path,'read_bytes',lambda p:data.replace(exact,old,1) if p==target else original(p)):
        _hostname_prior_template_check(self)
DeploymentContracts.test_template_is_the_unchanged_qualified_approval_placeholder_contract=_exact_hostname_template_successor

class ExactCertificateHostnameBoundaries(unittest.TestCase):
    def test_only_exact_metadata_hostname_is_accepted(self):
        d=deployment_fixture();self.assertEqual(m.deployment_report(d)['status'],'OFFLINE_CONTRACT_VALID')
        back=next(x for x in d['deployment']['spec']['template']['spec']['containers'] if x['name']=='backend')
        env=next(x for x in back['env'] if x['name']=='CINENEST_DB_URL');original=env['value']
        for host in [m.DEPLOYMENT_DNS,'wrong.example',m.DEPLOYMENT_DNS+'..']:
            env['value']=original.replace(m.DEPLOYMENT_DNS+'.',host)
            with self.subTest(host=host):self.assertEqual(m.deployment_report(d)['status'],'FAIL')
    def test_job_and_java_keep_exact_hostname_and_verify_full(self):
        exact=m.DEPLOYMENT_DNS+'.:5432';self.assertIn(exact,runtime_artifact.JAVA_SOURCE);self.assertNotIn(m.DEPLOYMENT_DNS+':5432',runtime_artifact.JAVA_SOURCE)
        image='us-east1-docker.pkg.dev/'+runtime_artifact.PROJECT+'/cinenest-runtime/diagnostics@sha256:'+'a'*64
        job=runtime_artifact.job_document('MIGRATE',image,dict.fromkeys(['runtimeUsername','runtimePassword','migrationPassword','databaseCa'],'1'))
        env=job['spec']['template']['spec']['template']['spec']['containers'][0]['env'];url=next(x['value'] for x in env if x['name']=='CINENEST_DB_URL');self.assertIn(exact,url);self.assertIn('sslmode=verify-full',url)
    def test_actual_template_preserves_certificate_dns_dot(self):
        data=(m.ROOT/'deployment/cloud-run/service.template.yaml').read_text();self.assertEqual(data.count(m.DEPLOYMENT_DNS+'.:5432'),1);self.assertNotIn(m.DEPLOYMENT_DNS+':5432',data)
    def test_pinned_jdbc_verifier_rejects_stripped_and_invalid_names(self):
        import tempfile,subprocess,hashlib
        relative=Path('org/postgresql/postgresql/42.7.13/postgresql-42.7.13.jar')
        candidates=[m.ROOT/'.cache/m2'/relative,Path.home()/'.m2/repository'/relative]
        jar=next((p for p in candidates if p.is_file()),candidates[0])
        self.assertEqual(hashlib.sha256(jar.read_bytes()).hexdigest(),runtime_artifact.DEPENDENCIES['org/postgresql/postgresql/42.7.13/postgresql-42.7.13.jar'])
        with tempfile.TemporaryDirectory() as tmp:
            source=Path(tmp)/'HostnameCheck.java';source.write_text('import org.postgresql.ssl.PGjdbcHostnameVerifier; class HostnameCheck { public static void main(String[] args) { var v=PGjdbcHostnameVerifier.INSTANCE; String host="'+m.DEPLOYMENT_DNS+'."; if(!v.verifyHostName(host,host)||v.verifyHostName(host.substring(0,host.length()-1),host)||v.verifyHostName("wrong.example",host))throw new AssertionError(); System.out.println("EXACT_NAME_AND_NEGATIVES:PASS"); } }')
            result=subprocess.run(['java','-cp',str(jar),str(source)],capture_output=True,text=True,timeout=30)
            self.assertEqual(result.returncode,0,result.stderr);self.assertIn('EXACT_NAME_AND_NEGATIVES:PASS',result.stdout)



class ManagedRoleConfirmationRegression(unittest.TestCase):
    def fixture(self,phase='DELEGATED'):
        from datetime import datetime,timezone,timedelta
        import uuid
        now=datetime.now(timezone.utc); nonce=str(uuid.uuid4())
        user={'name':runtime_artifact.MANAGED_PRINCIPAL,'type':'CLOUD_IAM_USER'}
        sql={'nonce':nonce,'observedAt':now.isoformat(),'currentUser':'cloudsqlsuperuser','sessionUser':user['name'],'database':'postgres','tls':True,'member':True,'canSet':True,'runtimeAdmin':True,'migratorAdmin':True,'restricted':True,'edges':[{'role':'cloudsqlsuperuser','member':user['name'],'grantor':'provider_fixture','admin':False,'inherit':False,'set':False}]}
        context={'project':runtime_artifact.MANAGED_PROJECT,'instance':runtime_artifact.MANAGED_INSTANCE,'principal':user['name'],'nonce':nonce,'sslmode':'verify-full','host':'ddc7a2d85eb1.18o4rx1o80d5g.us-east1.sql.goog.','hostaddr':'10.40.32.2','caSha256':'b9c1735f6619bc814020948a0da2e8970efa76f7d885fd28dbe1c21a85193f46','operation':{'id':str(uuid.uuid4()),'status':'DONE','phase':phase,'completedAt':(now-timedelta(seconds=1)).isoformat()},'revokerArmed':True,'probeSha256':runtime_artifact.AUTHORITY_PROBE_SHA256,'probePassed':True}
        if phase=='REVOKED':
            sql.update(currentUser=user['name'],member=False,canSet=False,runtimeAdmin=False,migratorAdmin=False,edges=[])
        return user,sql,context,now
    def result(self,parts,phase='DELEGATED'):
        return runtime_artifact.managed_role_confirmation(*parts[:3],phase,parts[3])
    def test_original_optional_metadata_assertion_regression(self):
        f=self.fixture();self.assertEqual(f[0].get('databaseRoles',[]),[])
        with self.assertRaises(AssertionError):assert f[0].get('databaseRoles',[])==['cloudsqlsuperuser']
        self.assertIsNone(runtime_artifact.managed_role_metadata(f[0]));self.assertEqual(self.result(f)['status'],'CONFIRMED')
    def test_api_metadata_alone_never_proves_authority(self):
        f=self.fixture();f[0]['databaseRoles']=['cloudsqlsuperuser'];self.assertEqual(runtime_artifact.managed_role_confirmation(f[0],{},f[2],'DELEGATED',f[3])['status'],'DENIED')
    def test_explicit_empty_or_conflicting_metadata_denied(self):
        for roles in [[],['other'],['cloudsqlsuperuser','cloudsqlsuperuser'],None,'cloudsqlsuperuser']:
            f=self.fixture();f[0]['databaseRoles']=roles;self.assertEqual(self.result(f)['status'],'DENIED')
    def test_explicit_matching_metadata_requires_sql(self):
        f=self.fixture();f[0]['databaseRoles']=['cloudsqlsuperuser'];self.assertEqual(self.result(f)['status'],'CONFIRMED')
        f[1]['member']=False;self.assertEqual(self.result(f)['status'],'DENIED')
    def test_current_session_and_effective_role_are_distinct(self):
        for key,value in [('currentUser','cinenest44@gmail.com'),('sessionUser','postgres'),('database','cinenest_connectivity_qualification')]:
            f=self.fixture();f[1][key]=value;self.assertEqual(self.result(f)['status'],'DENIED')
    def test_missing_revoked_or_unusable_authority_denied(self):
        for key in ['member','canSet','runtimeAdmin','migratorAdmin','tls']:
            for value in [False,None,'true',1]:
                f=self.fixture();f[1][key]=value;self.assertEqual(self.result(f)['status'],'DENIED')
    def test_stored_options_not_confused_with_effective_provider_rights(self):
        f=self.fixture();self.assertEqual(self.result(f)['status'],'CONFIRMED')
        self.assertFalse(f[1]['edges'][0]['set']);f[1]['canSet']=False;self.assertEqual(self.result(f)['status'],'DENIED')
    def test_wrong_grant_scope_and_identity_denied(self):
        for key in ['project','instance','principal','host','hostaddr','sslmode','caSha256']:
            f=self.fixture();f[2][key]='wrong';self.assertEqual(self.result(f)['status'],'DENIED')
        for key in ['name','type','project','instance']:
            f=self.fixture();f[0][key]='wrong';self.assertEqual(self.result(f)['status'],'DENIED')
    def test_stale_future_or_pre_update_sql_denied(self):
        from datetime import timedelta
        for seconds in [-11,1,-2]:
            f=self.fixture();f[1]['observedAt']=(f[3]+timedelta(seconds=seconds)).isoformat();self.assertEqual(self.result(f)['status'],'DENIED')
    def test_nonce_replay_denied(self):
        import uuid
        f=self.fixture();f[1]['nonce']=str(uuid.uuid4());self.assertEqual(self.result(f)['status'],'DENIED')
    def test_unfinished_or_failed_operation_denied(self):
        for key,value in [('status','PENDING'),('error',{'code':'denied'}),('phase','REVOKED'),('id','')]:
            f=self.fixture();f[2]['operation'][key]=value;self.assertEqual(self.result(f)['status'],'DENIED')
    def test_reviewed_noop_probe_and_independent_revoker_mandatory(self):
        for key,value in [('revokerArmed',False),('probePassed',False),('probeSha256','0'*64)]:
            f=self.fixture();f[2][key]=value;self.assertEqual(self.result(f)['status'],'DENIED')
    def test_readonly_query_has_only_nonsecret_catalogs(self):
        import uuid
        q=runtime_artifact.managed_role_query(str(uuid.uuid4()));self.assertTrue(q.startswith('SELECT '))
        for text in ['pg_auth_members','admin_option','inherit_option','set_option','current_user','session_user','clock_timestamp()']:self.assertIn(text,q)
        for text in ['pg_authid','rolpassword','ALTER ','GRANT ','REVOKE ','PASSWORD']:self.assertNotIn(text,q)
        with self.assertRaises(ValueError):runtime_artifact.managed_role_query("';GRANT x--")
    def test_actual_revocation_required_not_empty_optional_metadata(self):
        f=self.fixture('REVOKED');self.assertEqual(self.result(f,'REVOKED')['status'],'CONFIRMED')
        for key in ['member','canSet','runtimeAdmin','migratorAdmin']:
            bad=self.fixture('REVOKED');bad[1][key]=True;self.assertEqual(self.result(bad,'REVOKED')['status'],'DENIED')
    def test_revocation_requires_restricted_login_and_no_edges(self):
        f=self.fixture('REVOKED');f[1]['restricted']=False;self.assertEqual(self.result(f,'REVOKED')['status'],'DENIED')
        f=self.fixture('REVOKED');f[1]['edges']=self.fixture()[1]['edges'];self.assertEqual(self.result(f,'REVOKED')['status'],'DENIED')
    def test_failed_entry_revokes_without_running_action(self):
        calls=[]
        with self.assertRaises(RuntimeError):runtime_artifact.managed_role_lifecycle(lambda:calls.append('grant'),lambda:{'status':'DENIED'},lambda:calls.append('revoke'),lambda:{'status':'CONFIRMED'},lambda:calls.append('action'))
        self.assertEqual(calls,['grant','revoke'])
    def test_grant_or_action_exception_still_revokes(self):
        for where in ['grant','action']:
            calls=[]
            def step(name):
                calls.append(name)
                if name==where:raise RuntimeError('injected failure')
            with self.assertRaises(RuntimeError):runtime_artifact.managed_role_lifecycle(lambda:step('grant'),lambda:{'status':'CONFIRMED'},lambda:step('revoke'),lambda:{'status':'CONFIRMED'},lambda:step('action'))
            self.assertEqual(calls[-1],'revoke')
    def test_unverified_revocation_never_returns_success(self):
        with self.assertRaises(RuntimeError):runtime_artifact.managed_role_lifecycle(lambda:None,lambda:{'status':'CONFIRMED'},lambda:None,lambda:{'status':'DENIED'},lambda:'done')



class ManagedAssignmentMetadataRegression(unittest.TestCase):
    fixture=ManagedRoleConfirmationRegression.fixture
    def test_actual_catalog_assignment_replaces_optional_api_lookup(self):
        f=self.fixture();f[1]['currentUser']=runtime_artifact.MANAGED_PRINCIPAL;f[1]['tls']=False
        self.assertEqual(runtime_artifact.managed_assignment_roles(f[1],f[2]['nonce'],f[3]),['cloudsqlsuperuser'])
        self.assertEqual(runtime_artifact.managed_role_confirmation(f[0],f[1],f[2],'DELEGATED',f[3])['status'],'DENIED')
    def test_revoked_assignment_catalog_is_empty(self):
        f=self.fixture('REVOKED');self.assertEqual(runtime_artifact.managed_assignment_roles(f[1],f[2]['nonce'],f[3]),[])
    def test_unknown_concurrent_membership_is_preserved_by_refusal(self):
        f=self.fixture('REVOKED');f[1]['edges']=[{'role':'other','member':runtime_artifact.MANAGED_PRINCIPAL,'grantor':'operator','admin':False,'inherit':True,'set':True}]
        with self.assertRaises(ValueError):runtime_artifact.managed_assignment_roles(f[1],f[2]['nonce'],f[3])
    def test_missing_stale_wrong_identity_catalog_cannot_be_empty_assignment(self):
        from datetime import timedelta
        for field,value in [('edges',None),('currentUser','postgres'),('sessionUser','postgres'),('nonce','wrong'),('observedAt',(self.fixture()[3]-timedelta(minutes=1)).isoformat()),('member',True)]:
            f=self.fixture('REVOKED');f[1][field]=value
            with self.assertRaises(ValueError):runtime_artifact.managed_assignment_roles(f[1],f[2]['nonce'],f[3])
    def test_catalog_query_includes_actual_role_options_and_no_secret_fields(self):
        import uuid
        q=runtime_artifact.managed_assignment_query(str(uuid.uuid4()));self.assertIn('WHERE m.rolname=session_user',q);self.assertNotIn("WHERE r.rolname='cloudsqlsuperuser'",q)
        for name in ['pg_authid','rolpassword','GRANT ','REVOKE ','ALTER ']:self.assertNotIn(name,q)



class ManagedAssignmentSequencingRegression(unittest.TestCase):
    def test_bounded_observation_retries_visibility_not_grants(self):
        ticks=[0.0];observations=iter([[],[],['cloudsqlsuperuser']]);calls=[]
        def fetch():calls.append('read');return next(observations)
        result=runtime_artifact.wait_managed_assignment(fetch,['cloudsqlsuperuser'],1,lambda:ticks[0],lambda t:ticks.__setitem__(0,ticks[0]+t))
        self.assertEqual(result,['cloudsqlsuperuser']);self.assertEqual(calls,['read']*3)
    def test_missing_authority_times_out_without_positive_default(self):
        ticks=[0.0]
        with self.assertRaises(TimeoutError):runtime_artifact.wait_managed_assignment(lambda:[],['cloudsqlsuperuser'],1,lambda:ticks[0],lambda t:ticks.__setitem__(0,ticks[0]+t))
        self.assertEqual(ticks[0],1)
    def test_invalid_snapshot_not_retried_or_accepted(self):
        for value in [None,['other'],'cloudsqlsuperuser']:
            with self.assertRaises(ValueError):runtime_artifact.wait_managed_assignment(lambda:value,['cloudsqlsuperuser'])
    def test_invalid_or_unbounded_deadlines_denied(self):
        for timeout in [0,16,True,float('inf'),float('nan'),'10']:
            with self.assertRaises(ValueError):runtime_artifact.wait_managed_assignment(lambda:[],[],timeout)



import datetime
import hashlib
import json
import os
import stat
import tempfile
from unittest.mock import Mock
staging_contract = runtime_artifact
SYNTHETIC_SQL = {name: ('-- SYNTHETIC_TEST_ONLY ' + name + '\nSELECT 1;\n').encode() for name in runtime_artifact.SQL_FILES}
APPROVED = {name: hashlib.sha256(data).hexdigest() for name, data in SYNTHETIC_SQL.items()}
MANIFEST = json.dumps(APPROVED)
NOW = datetime.datetime(2026, 11, 22, 8, 30, tzinfo=datetime.timezone.utc)
TOKEN = 'SYNTHETIC_CANARY_NOT_A_CREDENTIAL_123456789'


class SqlManifestStagingRegression(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.src = self.root / 'source'
        self.src.mkdir()
        for name in APPROVED:
            (self.src / name).write_bytes(SYNTHETIC_SQL[name])

    def stage(self, manifest=MANIFEST):
        return staging_contract.stage_approved_sql(self.src, self.root, manifest, APPROVED)

    def rejects(self, manifest=MANIFEST):
        with self.assertRaises((ValueError, OSError)):
            with self.stage(manifest):
                self.fail('Unsafe staging accepted')
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), ['source'])

    def test_exact_seven_ordered_files_and_private_permissions(self):
        with self.stage() as (directory, names):
            self.assertEqual(names, tuple(APPROVED))
            self.assertEqual(stat.S_IMODE(directory.stat().st_mode), 0o700)
            for name in names:
                self.assertEqual(stat.S_IMODE((directory / name).stat().st_mode), 0o600)
                self.assertEqual(hashlib.sha256((directory / name).read_bytes()).hexdigest(), APPROVED[name])
        self.assertFalse(directory.exists())
        self.assertEqual(set(p.name for p in self.src.iterdir()), set(APPROVED))

    def test_original_glob_regression_catches_psql_omission(self):
        omitted = set(APPROVED) - {p.name for p in self.src.glob('*.sql.proposed')}
        self.assertEqual(omitted, {'01-protected-credentials-and-migrator-login.psql.proposed'})

    def test_missing_psql_file(self):
        (self.src / '01-protected-credentials-and-migrator-login.psql.proposed').unlink()
        self.rejects()

    def test_extra_sql_file(self):
        (self.src / '99-unapproved.sql.proposed').write_text('SELECT 1')
        self.rejects()

    def test_extra_psql_file(self):
        (self.src / '99-unapproved.psql.proposed').write_text('SELECT 1')
        self.rejects()

    def test_checksum_failure_cleans_partial_copy(self):
        (self.src / list(APPROVED)[3]).write_text('CHANGED')
        self.rejects()

    def test_duplicate_manifest_entry(self):
        name = next(iter(APPROVED))
        self.rejects(MANIFEST[:-1] + ',' + json.dumps(name) + ':' + json.dumps(APPROVED[name]) + '}')

    def test_order_mismatch(self):
        self.rejects(json.dumps(dict(reversed(list(APPROVED.items())))))

    def test_changed_manifest_hash(self):
        bad = dict(APPROVED)
        bad[next(iter(bad))] = '0' * 64
        self.rejects(json.dumps(bad))

    def test_extra_manifest_entry(self):
        self.rejects(json.dumps(dict(APPROVED, **{'extra.sql.proposed': '0' * 64})))

    def test_manifest_path_traversal(self):
        bad = dict(APPROVED)
        digest = bad.pop(next(iter(bad)))
        bad['../unapproved.sql.proposed'] = digest
        self.rejects(json.dumps(bad))

    def test_symlink_input_denied(self):
        name = next(iter(APPROVED))
        data = (self.src / name).read_bytes()
        (self.root / 'original').write_bytes(data)
        (self.src / name).unlink()
        (self.src / name).symlink_to(self.root / 'original')
        with self.assertRaises(OSError):
            with self.stage():
                self.fail('Symlink accepted')
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), ['original', 'source'])

    def test_injected_partial_write_failure(self):
        original = staging_contract.os.open
        def opened(path, flags, *args, **kwargs):
            if flags & os.O_WRONLY and str(path).endswith(list(APPROVED)[2]):
                raise OSError('Synthetic failure')
            return original(path, flags, *args, **kwargs)
        with patch.object(staging_contract.os, 'open', opened):
            self.rejects()

    def test_rejected_execution_removes_staging(self):
        with self.assertRaises(RuntimeError):
            with self.stage() as (directory, _):
                raise RuntimeError('Rejected before authority acquisition')
        self.assertFalse(directory.exists())


class IamTokenExpiryRegression(unittest.TestCase):
    def setUp(self):
        self.wall = [NOW]
        self.monotonic = [100.0]

    def credential(self, seconds=600, token=TOKEN, principal=staging_contract.PRINCIPAL):
        expiry = (NOW + datetime.timedelta(seconds=seconds)).strftime('%Y-%m-%dT%H:%M:%SZ')
        return staging_contract.ProtectedIamCredential(token, expiry, principal, lambda: self.wall[0], lambda: self.monotonic[0])

    def helper_result(self, token=TOKEN, principal=staging_contract.PRINCIPAL, expiry=None):
        return Mock(returncode=0, stdout=json.dumps({'credential': {'access_token': token,
                   'token_expiry': expiry or (NOW + datetime.timedelta(minutes=10)).strftime('%Y-%m-%dT%H:%M:%SZ')},
                   'configuration': {'properties': {'core': {'account': principal}}}}))

    def test_valid_token_used_once_and_cleared(self):
        credential = self.credential()
        self.assertNotIn(TOKEN, repr(credential))
        self.assertEqual(credential.use(lambda value: {'authenticated': value == TOKEN}), {'authenticated': True})
        self.assertIsNone(credential._token)
        with self.assertRaises(RuntimeError):
            credential.use(lambda _: 'unexpected')

    def test_expired_and_near_expiry_rejected(self):
        for seconds in [-1, 0, 149, 150]:
            with self.assertRaises(ValueError):
                self.credential(seconds)

    def test_expiry_checked_immediately_before_authentication(self):
        credential = self.credential()
        self.wall[0] += datetime.timedelta(seconds=500)
        send = Mock()
        with self.assertRaises(RuntimeError):
            credential.use(send)
        send.assert_not_called()
        self.assertIsNone(credential._token)

    def test_monotonic_elapsed_prevents_wallclock_rollback_extension(self):
        credential = self.credential()
        self.monotonic[0] += 500
        with self.assertRaises(RuntimeError):
            credential.use(lambda _: 'unexpected')

    def test_wallclock_rollback_denied(self):
        credential = self.credential()
        self.wall[0] -= datetime.timedelta(seconds=1)
        with self.assertRaises(RuntimeError):
            credential.use(lambda _: 'unexpected')

    def test_invalid_or_missing_expiry(self):
        for value in ['', 'UNKNOWN', '2026-11-22T08:40:00+05:30']:
            with self.assertRaises(ValueError):
                staging_contract.ProtectedIamCredential(TOKEN, value, staging_contract.PRINCIPAL)

    def test_wrong_identity_denied(self):
        with self.assertRaises(ValueError):
            self.credential(principal='other@example.invalid')
        for field in ['impersonate_service_account', 'credential_file_override', 'access_token_file']:
            result = self.helper_result()
            data = json.loads(result.stdout)
            data['configuration']['properties']['auth'] = {field: 'SYNTHETIC_UNAPPROVED_OVERRIDE'}
            result.stdout = json.dumps(data)
            with self.assertRaises(RuntimeError):
                staging_contract.acquire_protected_iam('API', Mock(return_value=result), lambda: NOW, lambda: 100)
        with patch.dict(os.environ, {'CLOUDSDK_AUTH_ACCESS_TOKEN': TOKEN}):
            runner = Mock()
            with self.assertRaises(RuntimeError):
                staging_contract.acquire_protected_iam('API', runner, lambda: NOW, lambda: 100)
            runner.assert_not_called()

    def test_malformed_token_denied_without_echo(self):
        for token in [TOKEN + '\n', TOKEN + '\x00', TOKEN + ' ', TOKEN + chr(34), TOKEN + chr(92), 'short']:
            with self.assertRaises(ValueError) as caught:
                self.credential(token=token)
            self.assertNotIn(TOKEN, str(caught.exception))

    def test_unbounded_duration_denied(self):
        for value in [True, float('inf'), float('nan'), -1, 121, '120']:
            with self.assertRaises(ValueError):
                self.credential().check(value)

    def test_cli_acquisition_no_secret_arguments_or_output_files(self):
        runner = Mock(return_value=self.helper_result())
        credential = staging_contract.acquire_protected_iam('SQL', runner, lambda: NOW, lambda: 100)
        self.assertNotIn(TOKEN, repr(credential))
        self.assertEqual(runner.call_count, 1)
        for call in runner.call_args_list:
            self.assertNotIn(TOKEN, repr(call.args))
            self.assertNotIn('--output-file', repr(call.args))
            self.assertTrue(call.kwargs['capture_output'])
        self.assertIn('--force-auth-refresh', runner.call_args_list[0].args[0])
        self.assertIn('--scopes=https://www.googleapis.com/auth/sqlservice.login', runner.call_args_list[0].args[0])

    def test_sql_pair_does_not_compare_independently_refreshed_tokens(self):
        api_token = 'SYNTHETIC_API_TOKEN_123456789'
        sql_token = 'SYNTHETIC_SQL_TOKEN_987654321'
        def sdk(args, **kwargs):
            # The installed SDK independently refreshes each scoped credential.
            return self.helper_result(sql_token if any(a.startswith('--scopes=') for a in args) else api_token)
        runner = Mock(side_effect=sdk)
        api = staging_contract.acquire_protected_iam('API', runner, lambda: NOW, lambda: 100)
        sql = staging_contract.acquire_protected_iam('SQL', runner, lambda: NOW, lambda: 100)
        self.assertEqual(api.use(lambda value: value == api_token), True)
        self.assertEqual(sql.use(lambda value: value == sql_token), True)
        self.assertEqual(runner.call_count, 2)  # Exactly one call per purpose.
        self.assertTrue(all(call.args[0][1:3] == ['config', 'config-helper'] for call in runner.call_args_list))

    def test_failed_cli_hides_secret_bearing_error(self):
        runner = Mock(side_effect=RuntimeError(TOKEN))
        with self.assertRaises(RuntimeError) as caught:
            staging_contract.acquire_protected_iam('API', runner, lambda: NOW, lambda: 100)
        self.assertNotIn(TOKEN, str(caught.exception))

    def test_missing_expiry_from_cli_denied(self):
        result = self.helper_result()
        data = json.loads(result.stdout)
        data['credential']['token_expiry'] = ''
        result.stdout = json.dumps(data)
        with self.assertRaises(RuntimeError):
            staging_contract.acquire_protected_iam('API', Mock(return_value=result), lambda: NOW, lambda: 100)

    def test_401_or_unknown_mutation_outcome_never_replayed(self):
        for kind in ['MUTATION', 'READ_ONLY']:
            acquire = Mock(side_effect=self.credential)
            send = Mock(side_effect=RuntimeError('401 ' + TOKEN))
            with self.assertRaises(RuntimeError) as caught:
                staging_contract.authenticated_operation(acquire, send, kind)
            self.assertEqual(acquire.call_count, 1)
            self.assertEqual(send.call_count, 1)
            self.assertNotIn(TOKEN, str(caught.exception))

    def test_secret_in_return_value_denied(self):
        for value in [TOKEN, {'output': TOKEN}, TOKEN.encode()]:
            with self.assertRaises(RuntimeError) as caught:
                self.credential().use(lambda _: value)
            self.assertNotIn(TOKEN, str(caught.exception))

    def test_failed_authentication_uses_fresh_revoker_credential(self):
        calls = []
        action_credential = self.credential()
        revoke_credential = self.credential()
        self.wall[0] += datetime.timedelta(seconds=500)
        def revoke():
            self.wall[0] = NOW
            revoke_credential.use(lambda _: calls.append('fresh_revoke'))
        with self.assertRaises(RuntimeError):
            runtime_artifact.managed_role_lifecycle(
                lambda: calls.append('grant'), lambda: {'status': 'CONFIRMED'},
                revoke, lambda: {'status': 'CONFIRMED'},
                lambda: action_credential.use(lambda _: calls.append('unsafe_action')))
        self.assertEqual(calls, ['grant', 'fresh_revoke'])





class SqlBundleInstallationRegression(unittest.TestCase):
    setUp = SqlManifestStagingRegression.setUp

    def install(self):
        with patch.dict(runtime_artifact.SQL_FILES, APPROVED, clear=True):
            return runtime_artifact.install_approved_sql(self.src, self.destination, MANIFEST)

    def make_destination(self):
        self.destination = self.root / 'destination'
        self.destination.mkdir(mode=0o700)

    def test_complete_manifest_installation_includes_psql(self):
        self.make_destination()
        result = self.install()
        self.assertEqual(result['orderedFiles'], list(APPROVED))
        self.assertEqual({p.name for p in self.destination.iterdir()}, set(APPROVED))
        self.assertFalse(list(self.root.glob('cinenest-approved-sql-*')))

    def test_existing_sql_output_never_overwritten(self):
        self.make_destination()
        preserved = self.destination / next(iter(APPROVED))
        preserved.write_text('PRESERVE_EXISTING')
        with self.assertRaises(ValueError):
            self.install()
        self.assertEqual(preserved.read_text(), 'PRESERVE_EXISTING')

    def test_partial_installation_failure_removes_only_own_outputs(self):
        self.make_destination()
        retained = self.destination / 'public-helper.py'
        retained.write_text('PRESERVE_HELPER')
        link = runtime_artifact.os.link
        calls = []
        def fail_later(*args, **kwargs):
            calls.append(args)
            if len(calls) == 3:
                raise OSError('Synthetic installation failure')
            return link(*args, **kwargs)
        with patch.object(runtime_artifact.os, 'link', fail_later):
            with self.assertRaises(OSError):
                self.install()
        self.assertEqual(list(self.destination.iterdir()), [retained])
        self.assertFalse(list(self.root.glob('cinenest-approved-sql-*')))

    def test_insecure_destination_rejected(self):
        self.make_destination()
        self.destination.chmod(0o755)
        with self.assertRaises(ValueError):
            self.install()

    def test_explicit_remote_command_has_no_extension_glob(self):
        command = runtime_artifact.sql_staging_command()
        self.assertIn('install_approved_sql', command)
        self.assertNotIn('*.sql', command)
        self.assertNotIn(TOKEN, command)

    def test_changed_contract_or_wrong_order_cannot_install(self):
        self.make_destination()
        for manifest in [json.dumps(dict(reversed(list(APPROVED.items())))),
                         json.dumps(dict(APPROVED, **{'bad.psql.proposed': '0' * 64}))]:
            with patch.dict(runtime_artifact.SQL_FILES, APPROVED, clear=True):
                with self.assertRaises(ValueError):
                    runtime_artifact.install_approved_sql(self.src, self.destination, manifest)
            self.assertEqual(list(self.destination.iterdir()), [])


class RuntimeSafetyArtifactRegression(unittest.TestCase):
    def fixture(self):
        controller = "def preflight(v):return v['managed_confirmation_errors']()\ndef setup():\n return 'managed-role-source.sha256 *.sql.proposed cinenest-runtime/; cd cinenest-runtime;'\n"
        helpers = "E=Path('/tmp/cinenest-role-confirmation-fix-20261122/cloud-candidate');\n" + 'def auth():\n pass\ndef api():\n pass\ndef operation(op):\n pass\ndef private_sql(mode):\n pass\ndef role_context(result):\n pass\n'
        private = "fd=None;protected=[];authority_facts=None\ntry:\n token=request.pop('iamToken');protected.append(token);mode='probe'\n fd=os.memfd_create('cinenest-protected-passfile',0);value=1\n if mode=='credentials':\n  assert len(passwords)==2\nfinally:\n if fd is not None:os.close(fd)\n protected.clear()\n"
        return controller, helpers, private

    def test_offline_artifact_generation_and_remote_expiry_guard(self):
        files = runtime_artifact.runtime_safety_artifacts(*self.fixture())
        self.assertEqual(set(files), {'cloud-session.py', 'cloud-helpers.py', 'private-sql-helper.py'})
        self.assertIn("M['sql_staging_command']()", files['cloud-session.py'])
        self.assertNotIn('*.sql.proposed', files['cloud-session.py'])
        self.assertIn('iamTokenExpiry', files['cloud-helpers.py'])
        self.assertIn('E=Path(__file__).resolve().parent;', files['cloud-helpers.py'])
        self.assertNotIn('/tmp/cinenest-role-confirmation-fix-20261122/cloud-candidate', files['cloud-helpers.py'])
        private = files['private-sql-helper.py']
        self.assertLess(private.index('credential.check(maximum)'), private.index('fd=os.memfd_create'))
        self.assertIn('credential.close()', private)
        self.assertNotIn('token_time>1200', files['cloud-helpers.py'])

    def test_unknown_or_duplicate_predecessor_shape_denied(self):
        controller, helpers, private = self.fixture()
        for changed in [controller.replace('*.sql.proposed', 'unknown'), controller + controller]:
            with self.assertRaises(ValueError):
                runtime_artifact.runtime_safety_artifacts(changed, helpers, private)

    def test_generated_api_failure_never_replays_mutation(self):
        files = runtime_artifact.runtime_safety_artifacts(*self.fixture())
        credential = Mock()
        def use(sender, required_seconds):
            self.assertEqual(required_seconds, 30)
            return sender(TOKEN)
        credential.use.side_effect = use
        acquire = Mock(return_value=credential)
        urllib_request = Mock()
        urllib_error = __import__('urllib.error', fromlist=['HTTPError'])
        urllib_request.urlopen.side_effect = urllib_error.HTTPError('https://example.invalid', 401, 'Unauthorized', {}, None)
        scope = {'M': {'authenticated_operation': runtime_artifact.authenticated_operation,
                       'acquire_protected_iam': acquire,
                       'ProtectedRequestFailure': runtime_artifact.ProtectedRequestFailure}, 'urllib': Mock(request=urllib_request, error=urllib_error),
                 'json': json, 'deadline': None, 'time': __import__('time'),
                 'Path': Path, '__file__': str(Path.cwd() / 'synthetic-helper.py')}
        exec(files['cloud-helpers.py'], scope)
        with self.assertRaises(RuntimeError):
            scope['api']('PUT', 'https://example.invalid', {'public': 'fixture'})
        self.assertEqual(acquire.call_count, 1)
        self.assertEqual(urllib_request.urlopen.call_count, 1)

    def test_generation_never_executes_controller_or_cloud_calls(self):
        with patch.object(runtime_artifact.subprocess, 'run', side_effect=AssertionError('Unexpected subprocess')):
            files = runtime_artifact.runtime_safety_artifacts(*self.fixture())
        for name, text in files.items():
            compile(text, name, 'exec')


class PrivateGoogleAccessRegression(unittest.TestCase):
    def setUp(self):
        import copy
        self.copy = copy.deepcopy
        self.url = runtime_artifact.SUBNET_URL
        self.subnet = {'id': runtime_artifact.SUBNET_ID, 'name': 'default', 'selfLink': self.url,
                       'region': self.url.rsplit('/subnetworks/', 1)[0],
                       'network': self.url.split('/regions/')[0] + '/global/networks/default',
                       'ipCidrRange': '10.142.0.0/20', 'fingerprint': 'old', 'privateIpGoogleAccess': False}
        self.calls, self.journal, self.persisted = [], {}, []
        self.guard = runtime_artifact.PrivateGoogleAccessGuard(self.api, self.wait, self.journal,
                         lambda: self.persisted.append(self.copy(self.journal)))
    def api(self, method, url, body=None):
        self.calls.append((method, url, body))
        if method == 'GET':
            self.assertEqual(url, self.url)
            return self.copy(self.subnet)
        self.assertEqual(method, 'POST');self.assertTrue(url.startswith(self.url + '/setPrivateIpGoogleAccess?requestId='))
        import uuid
        self.assertNotEqual(uuid.UUID(url.split('requestId=')[1]).int, 0)
        self.assertEqual(set(body), {'privateIpGoogleAccess'})
        self.assertEqual(self.persisted[-1][('rollback' if body['privateIpGoogleAccess'] is False else 'enable')]['phase'], 'UNCERTAIN')
        self.subnet.update(privateIpGoogleAccess=body['privateIpGoogleAccess'], fingerprint='new' if body['privateIpGoogleAccess'] else 'restored')
        return {'selfLink': self.url.rsplit('/subnetworks/', 1)[0] + '/operations/test',
                'targetLink': self.url, 'targetId': runtime_artifact.SUBNET_ID, 'status': 'PENDING'}
    def wait(self, op):
        return dict(op, status='DONE')
    def mutations(self):
        return [c for c in self.calls if c[0] != 'GET']
    def test_already_enabled_is_noop_and_never_rolled_back(self):
        self.subnet['privateIpGoogleAccess'] = True;self.guard.enable(True);self.guard.rollback()
        self.assertEqual(self.mutations(), []);self.assertEqual(self.journal, {})
    def test_psc_only_path_does_not_require_network_mutation(self):
        self.guard.enable(False);self.assertEqual(self.mutations(), [])
    def test_disabled_uses_dedicated_post_and_verified_completion(self):
        self.guard.enable(True);self.assertTrue(self.subnet['privateIpGoogleAccess']);self.assertEqual(self.journal['enable']['phase'], 'VERIFIED');self.assertEqual(len(self.mutations()), 1)
    def test_invalid_patch_or_unknown_capsule_is_refused(self):
        with self.assertRaises(ValueError):runtime_artifact.subnet_recovery_artifacts('api("PATCH",foreign,{})', '', '')
    def test_permission_denial_propagates_and_prevents_retry(self):
        original=self.guard.api
        self.guard.api=lambda method,*a: (_ for _ in ()).throw(PermissionError('DENIED')) if method=='POST' else original(method,*a)
        with self.assertRaises(PermissionError):self.guard.enable(True)
        with self.assertRaises(RuntimeError):self.guard.enable(True)
        self.assertEqual(self.journal['enable']['phase'], 'UNCERTAIN')
    def test_timeout_is_not_blindly_retried(self):
        self.guard.wait=lambda op:(_ for _ in ()).throw(TimeoutError('operation deadline'))
        with self.assertRaises(TimeoutError):self.guard.enable(True)
        with self.assertRaises(RuntimeError):self.guard.enable(True)
        with self.assertRaises(RuntimeError):self.guard.rollback()
        self.assertEqual(len(self.mutations()),1)
    def test_operation_failure_and_wrong_scope_are_rejected(self):
        for override in [{'error':{'errors':[{'code':'FAILED'}]}},{'targetLink':'https://foreign/subnet'},{'targetId':'other'},{'status':'RUNNING'}]:
            with self.subTest(override=override):
                self.setUp();self.guard.wait=lambda op,extra=override:dict(op,status='DONE',**extra) if 'status' not in extra else dict(op,**extra)
                with self.assertRaises(RuntimeError):self.guard.enable(True)
    def test_duplicate_completed_command_does_not_resend(self):
        self.guard.enable(True);request=self.journal['enable']['requestId'];self.guard.enable(True)
        self.assertEqual(len(self.mutations()),1);self.assertEqual(self.journal['enable']['requestId'],request)
    def test_before_state_drift_is_rejected_without_mutation(self):
        original=self.guard.api
        def changing(method,*args):
            result=original(method,*args)
            if len(self.calls)==1:self.subnet['fingerprint']='concurrent'
            return result
        self.guard.api=changing
        with self.assertRaises(RuntimeError):self.guard.enable(True)
        self.assertEqual(self.mutations(),[])
    def test_after_state_drift_is_not_certified_or_rolled_back(self):
        def changed(op):self.subnet['description']='other operator';return dict(op,status='DONE')
        self.guard.wait=changed
        with self.assertRaises(RuntimeError):self.guard.enable(True)
        with self.assertRaises(RuntimeError):self.guard.rollback()
        self.assertEqual(len(self.mutations()),1)
    def test_rollback_uses_same_scoped_method_and_is_idempotent(self):
        self.guard.enable(True);self.guard.rollback();self.guard.rollback()
        self.assertFalse(self.subnet['privateIpGoogleAccess']);self.assertEqual(len(self.mutations()),2)
    def test_rollback_preserves_concurrent_state(self):
        self.guard.enable(True);self.subnet['fingerprint']='concurrent'
        with self.assertRaises(RuntimeError):self.guard.rollback()
        self.assertEqual(len(self.mutations()),1)
    def test_unrelated_subnet_or_missing_state_is_rejected(self):
        for key,value in [('id','foreign'),('name','other'),('network','foreign'),('region','us-west1'),('ipCidrRange','10.0.0.0/24'),('privateIpGoogleAccess',None),('selfLink',self.url.replace('googleapis.com','evil.test'))]:
            with self.subTest(key=key):
                self.setUp();self.subnet[key]=value
                with self.assertRaises(ValueError):self.guard.enable(True)
                self.assertEqual(self.mutations(),[])
    def test_actual_www_compute_resource_links_are_supported(self):
        for key in ['selfLink','region','network']:self.subnet[key]=self.subnet[key].replace('compute.googleapis.com','www.googleapis.com')
        self.guard.enable(True);self.assertEqual(self.journal['enable']['phase'],'VERIFIED')
    def test_persistence_failure_precedes_mutation(self):
        self.guard.persist=lambda:(_ for _ in ()).throw(OSError('disk full'))
        with self.assertRaises(OSError):self.guard.enable(True)
        self.assertEqual(self.mutations(),[])


class RetainedQualificationStateRegression(unittest.TestCase):
    def roles(self):
        return [dict(name='cinenest_qualification_'+name,login=False,superuser=False,createdb=False,createrole=False,replication=False,bypassrls=False,connectionLimit=-1,validUntil=None) for name in ['runtime','migrator']]
    def now(self):
        import datetime
        return datetime.datetime(2026,11,24,2,tzinfo=datetime.timezone.utc)
    def test_original_and_exact_retained_nologin_states(self):
        roles=self.roles();self.assertEqual(runtime_artifact.qualification_role_baseline(roles,self.now()),'ORIGINAL_NOLOGIN')
        roles[0]['connectionLimit']=6;roles[1].update(connectionLimit=2,validUntil='2026-11-24T01:05:24.905886Z')
        self.assertEqual(runtime_artifact.qualification_role_baseline(roles,self.now()),'RETAINED_REVOKED_NOLOGIN')
    def test_login_or_elevated_role_is_never_normalized(self):
        for field in ['login','superuser','createdb','createrole','replication','bypassrls']:
            roles=self.roles();roles[0][field]=True
            with self.assertRaises(ValueError):runtime_artifact.qualification_role_baseline(roles,self.now())
    def test_unknown_limits_future_expiry_missing_or_duplicate_roles_rejected(self):
        for rolechange in [{'connectionLimit':7},{'validUntil':'2027-01-01T00:00:00Z'},{'login':'false'}]:
            roles=self.roles();roles[0].update(rolechange)
            with self.assertRaises(ValueError):runtime_artifact.qualification_role_baseline(roles,self.now())
        with self.assertRaises(ValueError):runtime_artifact.qualification_role_baseline(self.roles()[:1],self.now())
        with self.assertRaises(ValueError):runtime_artifact.qualification_role_baseline([self.roles()[0]]*2,self.now())
    def policy(self):return {'version':1,'etag':'verified','bindings':[]}
    def pin(self,policy):
        import hashlib,json
        return hashlib.sha256(json.dumps(policy,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    def test_retained_service_ids_require_exact_policy_pin(self):
        for name,uid in runtime_artifact.RETAINED_SERVICE_IDS.items():
            doc={'email':name+'@'+runtime_artifact.PROJECT+'.iam.gserviceaccount.com','uniqueId':uid,'projectId':runtime_artifact.PROJECT}
            self.assertTrue(runtime_artifact.retained_qualification_resource(name,doc,self.policy(),self.pin(self.policy())))
            with self.assertRaises(ValueError):runtime_artifact.retained_qualification_resource(name,dict(doc,uniqueId='replacement'),self.policy(),self.pin(self.policy()))
    def test_foreign_or_public_registry_and_policy_drift_rejected(self):
        doc={'name':'projects/'+runtime_artifact.PROJECT+'/locations/us-east1/repositories/cinenest-runtime','format':'DOCKER','createTime':'2026-11-24T00:56:40.643736Z','labels':{'cinenest-task':'runtime-20261122'}}
        self.assertTrue(runtime_artifact.retained_qualification_resource('repository',doc,self.policy(),self.pin(self.policy())))
        for changed in [dict(doc,name='foreign'),dict(doc,format='MAVEN'),dict(doc,createTime='recreated')]:
            with self.assertRaises(ValueError):runtime_artifact.retained_qualification_resource('repository',changed,self.policy(),self.pin(self.policy()))
        public=dict(self.policy(),bindings=[{'role':'roles/artifactregistry.reader','members':['allUsers']}])
        with self.assertRaises(ValueError):runtime_artifact.retained_qualification_resource('repository',doc,public,self.pin(public))
        with self.assertRaises(ValueError):runtime_artifact.retained_qualification_resource('repository',doc,dict(self.policy(),etag='drift'),self.pin(self.policy()))


class SubnetCapsuleRegression(unittest.TestCase):
    # Minimal SYNTHETIC_TEST_ONLY fragments of the retained controller contract.
    # No credentials, executable cloud session, runtime receipt or SQL is included.
    def fixture(self):
        return '''def preflight():
 assert not v['sql_staging_token_errors'](),v['sql_staging_token_errors']()
 fresh=json.loads((E/'fresh-session-authorization.requested.json').read_text());approved={}
 qualified=[r['values'] for r in rows[1]['rows'] if r['values'][0]['value'].startswith('cinenest_qualification_')];assert len(qualified)==2 and all(all(r[i]['value']=='false' for i in range(1,7)) and r[7]['value']=='-1' and r[8].get('nullValue') for r in qualified)
 for name,cmd in [('fresh-disks',[])]:
  assert not any(x in [VM+'-boot',service,'cinenest-connectivity-migration','cinenest-connectivity-probe',repo,'secret'] for x in items)
  if name=='fresh-sas':assert not any(x['email'].split('@')[0] in ['cinenest-runtime','cinenest-deployer','cinenest-connectivity-probe','cinenest-migrator'] for x in items)
def prepare_cloud_resources():
 for name in ['cinenest-runtime','cinenest-deployer','cinenest-connectivity-probe','cinenest-migrator']:
  _,out,_=gc('create-sa-'+name,[])
 gc('create-repository',['artifacts','repositories','create',repo,'--repository-format=docker','--location=us-east1','--labels=cinenest-task=runtime-20261122']);state['createdRepo']=True;save();binding('url','role','member')
 before=api('GET',subnet_url);state['subnetBefore']=before;save()
 if not before.get('privateIpGoogleAccess'):
  operation(api('PATCH',subnet_url,{'privateIpGoogleAccess':True,'fingerprint':before['fingerprint']}));state['pgaChanged']=True;state['subnetAfterFingerprint']=api('GET',subnet_url)['fingerprint'];save()
def cleanup():
 if state.get('pgaChanged'):
  def restore():
   x=api('GET',subnet_url);assert x['fingerprint']==state['subnetAfterFingerprint'],'Concurrent subnet change;preserve for owner review';operation(api('PATCH',subnet_url,{'privateIpGoogleAccess':False,'fingerprint':x['fingerprint']}))
  clean('private-google-access',restore)
'''
    def test_generated_controller_routes_enable_and_cleanup_through_guard(self):
        result=runtime_artifact.subnet_recovery_artifacts(self.fixture(),'# synthetic helper\n','# synthetic private helper\n')
        text=result['cloud-session.py'];compile(text,'synthetic-controller','exec')
        self.assertNotIn("api('PATCH',subnet_url",text)
        self.assertIn('guard.enable(required=True)',text)
        self.assertIn("state['subnetChange'],save).rollback()",text)
        self.assertIn("v['subnet_recovery_errors']()",text)
        self.assertIn("'retained-resource-pins.json' in fresh['publicInputSha256']",text)
        self.assertIn("policy=iam(url)",text)
        self.assertNotIn("api('POST',url+':getIamPolicy'",text)
        self.assertNotIn("gc('create-repository'",text)
        self.assertIn("if name in state['retainedResources']:",text)
        self.assertIn("M['qualification_role_baseline']",text)
        self.assertEqual(result['cloud-helpers.py'],'# synthetic helper\n')
        self.assertEqual(result['private-sql-helper.py'],'# synthetic private helper\n')
    def test_generation_has_no_subprocess_cloud_or_credential_side_effects(self):
        with patch.object(runtime_artifact,'acquire_protected_iam',side_effect=AssertionError('credential acquisition prohibited')):
            result=runtime_artifact.subnet_recovery_artifacts(self.fixture(),'','')
        self.assertEqual(set(result),{'cloud-session.py','cloud-helpers.py','private-sql-helper.py'})
    def test_changed_or_duplicate_predecessor_is_denied(self):
        for text in [self.fixture().replace("api('PATCH',subnet_url", "api('POST',subnet_url"), self.fixture()*2]:
            with self.assertRaises(ValueError):runtime_artifact.subnet_recovery_artifacts(text,'','')
    def test_architecture_preserves_application_sql_and_credential_boundaries(self):
        import ast,inspect
        functions=[runtime_artifact._subnet_snapshot,runtime_artifact.qualification_role_baseline,runtime_artifact.retained_qualification_resource,runtime_artifact.subnet_recovery_artifacts]
        for func in functions:
            tree=ast.parse(inspect.getsource(func))
            names={n.id for n in ast.walk(tree) if isinstance(n,ast.Name)}
            self.assertFalse(names & {'subprocess','psycopg','psycopg2','DriverManager','acquire_protected_iam'})
        guard=inspect.getsource(runtime_artifact.PrivateGoogleAccessGuard._transition)
        self.assertNotIn("'PATCH'",guard);self.assertIn("'/setPrivateIpGoogleAccess?requestId='",guard)



class RetainedPolicyArtifactRegression(unittest.TestCase):
    def test_only_exact_fingerprinted_pin_artifact_is_admitted(self):
        import json,hashlib
        pins={name:'a'*64 for name in ['repository','cinenest-runtime','cinenest-deployer']}
        raw=json.dumps(pins).encode();digest=hashlib.sha256(raw).hexdigest()
        self.assertEqual(runtime_artifact.approved_retained_policy_pins(raw,digest),pins)
        for changed in [raw+b' ',b'{}',raw*300]:
            with self.assertRaises(ValueError):runtime_artifact.approved_retained_policy_pins(changed,digest)
    def test_duplicate_or_unknown_pins_cannot_be_self_approved(self):
        import hashlib,json
        for raw in [b'{"repository":"a","repository":"b"}',json.dumps({'foreign':'a'*64}).encode()]:
            with self.assertRaises(ValueError):runtime_artifact.approved_retained_policy_pins(raw,hashlib.sha256(raw).hexdigest())


class SshTrustPath(unittest.TestCase):
    def setUp(self):
        import tempfile
        self.temp=tempfile.TemporaryDirectory(prefix='cinenest SSH test ')
        self.addCleanup(self.temp.cleanup)
        self.directory=Path(self.temp.name)/'private';self.directory.mkdir(mode=0o700)
        self.target=self.directory/'known_hosts'
    def option(self):return runtime_artifact.private_known_hosts_option(self.directory,self.target)
    def test_config_parser_quotes_spaces(self):
        self.assertEqual(self.option(),'UserKnownHostsFile="'+str(self.target)+'"')
    def test_actual_openssh_entry_limit_proves_grouping(self):
        import subprocess,shutil
        ssh=shutil.which('ssh');self.assertIsNotNone(ssh,'Installed OpenSSH required;test must not silently skip')
        def probe(values):return subprocess.run([ssh,'-G','-F','/dev/null','-o','CanonicalizeHostname=no','-o','UserKnownHostsFile='+values,'synthetic-host.invalid'],capture_output=True,text=True,timeout=10)
        unquoted=probe(' '.join([str(self.target)]*32));self.assertNotEqual(unquoted.returncode,0);self.assertIn('too many userknownhostsfile entries',unquoted.stderr)
        quoted=probe(' '.join([self.option().split('=',1)[1]]*32));self.assertEqual(quoted.returncode,0,quoted.stderr)
        excess=probe(' '.join([self.option().split('=',1)[1]]*64));self.assertNotEqual(excess.returncode,0)
        plain=Path(self.temp.name.replace(' ','_'))/'private'
        self.assertIn('"',runtime_artifact.private_known_hosts_option(plain,plain/'known_hosts'))
        self.assertEqual(probe('"'+str(plain/'known_hosts')+'"').returncode,0)
    def test_no_trust_file_created_or_modified(self):
        self.assertFalse(self.target.exists());self.option();self.assertFalse(self.target.exists())
        self.target.write_text('synthetic-existing-trust\n');self.target.chmod(0o600);before=self.target.read_bytes();self.option();self.assertEqual(before,self.target.read_bytes())
    def test_rejects_multiple_and_outside_paths(self):
        for target in [self.directory/'other',self.directory.parent/'known_hosts',str(self.target)+' /tmp/foreign','known_hosts']:
            with self.subTest(target=str(target)),self.assertRaises(ValueError):runtime_artifact.private_known_hosts_option(self.directory,target)
    def test_rejects_expansion_quotes_backslashes_and_controls(self):
        for value in ['x\n','x\r','x\0','x\t','x\x7f','x"','x\\','x%h','x${HOME}','x~','x*','x?','x[0]']:
            d=self.directory/value
            with self.subTest(value=value),self.assertRaises(ValueError):runtime_artifact.private_known_hosts_option(d,d/'known_hosts')
    def test_rejects_dotdot_and_symlinks(self):
        with self.assertRaises(ValueError):runtime_artifact.private_known_hosts_option(str(self.directory)+'/../private',self.target)
        alias=Path(self.temp.name)/'alias';alias.symlink_to(self.directory,target_is_directory=True)
        with self.assertRaises(ValueError):runtime_artifact.private_known_hosts_option(alias,alias/'known_hosts')
        self.target.symlink_to(self.directory/'other')
        with self.assertRaises(ValueError):self.option()
    def test_rejects_public_directory_or_trust_file(self):
        self.directory.chmod(0o755)
        with self.assertRaises(ValueError):self.option()
        self.directory.chmod(0o700);self.target.write_text('synthetic');self.target.chmod(0o644)
        with self.assertRaises(ValueError):self.option()
    def test_nonroot_readiness(self):
        self.assertTrue(runtime_artifact.ssh_readiness_result(0,'1000\n/usr/bin/python3\n/usr/bin/tar\n',''))
    def test_root_empty_and_incomplete_readiness_denied(self):
        for out in ['','0\n/usr/bin/python3\n/usr/bin/tar','1000\n','x\npython\ntar']:
            with self.subTest(out=out),self.assertRaisesRegex(RuntimeError,'SSH_READY:NON_ROOT_TOOLING_REQUIRED'):runtime_artifact.ssh_readiness_result(0,out,'')
    def test_errors_redacted_without_accepting_presented_host_key(self):
        for err,reason in [('REMOTE HOST IDENTIFICATION HAS CHANGED! secret-value /private/path','HOST_KEY_REJECTED'),('Permission denied secret-value','AUTHENTICATION_DENIED'),('timeout secret-value','TRANSPORT_OR_CLIENT_FAILURE')]:
            with self.subTest(reason=reason),self.assertRaisesRegex(RuntimeError,'^SSH_READY:'+reason+'$'):runtime_artifact.ssh_readiness_result(255,'',err)
    @staticmethod
    def capsule():
        return '''def prepare(v, M, keydir, key, username, VM, E):
 assert not v['subnet_recovery_errors'](),v['subnet_recovery_errors']()
 opts=['-i',str(key),'-o','IdentitiesOnly=yes','-o','BatchMode=yes','-o','ConnectTimeout=10','-o','UserKnownHostsFile='+str(keydir/'known_hosts'),'-o','GlobalKnownHostsFile=/dev/null','-o','StrictHostKeyChecking=accept-new'];ssh=['ssh',*opts,username+'@'+VM]
 for i in range(1):
  code,out,err=0,'1000\\n/python\\n/tar',''
  if code==0 and out.splitlines()[0]!='0':break
 assert code==0
 files=[E/'client.tar.gz']
 return ssh,['scp',*opts,*map(str,files)]
'''
    def test_artifacts_compile_and_share_ssh_scp_options(self):
        import types
        result=runtime_artifact.ssh_trust_path_artifacts(self.capsule(),'# helper\n','# private\n');namespace={};exec(result['cloud-session.py'],namespace)
        v={'ssh_trust_path_errors':lambda:[]};ssh,scp=namespace['prepare'](v,runtime_artifact.__dict__,self.directory,self.directory/'id','synthetic','synthetic-vm',self.directory)
        self.assertEqual(ssh[1:-1],scp[1:-1]);self.assertIn(self.option(),ssh);self.assertNotIn('assert code==0',result['cloud-session.py'])
        self.assertEqual(result['private-sql-helper.py'],'# private\n')
    def test_failure_stops_before_copy_or_admin(self):
        capsule=self.capsule().replace("code,out,err=0,'1000\\n/python\\n/tar',''","code,out,err=255,'','host key verification failed'")
        namespace={};exec(runtime_artifact.ssh_trust_path_artifacts(capsule,'','')['cloud-session.py'],namespace)
        with self.assertRaisesRegex(RuntimeError,'HOST_KEY_REJECTED'):namespace['prepare']({'ssh_trust_path_errors':lambda:[]},runtime_artifact.__dict__,self.directory,self.directory/'id','synthetic','synthetic-vm',self.directory)
    def test_unknown_duplicate_or_weakened_capsule_denied(self):
        for text in [self.capsule().replace('UserKnownHostsFile','OtherKnownHostsFile'),self.capsule()+self.capsule(),self.capsule().replace('accept-new','no'),self.capsule().replace("['scp',*opts,","['scp',")]:
            with self.subTest(text=text[:20]),self.assertRaises(ValueError):runtime_artifact.ssh_trust_path_artifacts(text,'','')


class Sql00RevisionRegression(unittest.TestCase):
    @staticmethod
    def roles():
        return [dict(name='cinenest_qualification_'+n,login=False,superuser=False,createdb=False,createrole=False,replication=False,bypassrls=False,connectionLimit=v,validUntil=None) for n,v in [('runtime',6),('migrator',2)]]
    def test_exact_qualified_sql_and_historical_manifest_preserved(self):
        import hashlib
        self.assertEqual(hashlib.sha256(runtime_artifact.SQL00_REVISION_SQL.encode()).hexdigest(),runtime_artifact.SQL00_REVISION_SHA256)
        self.assertEqual(runtime_artifact.SQL_FILES['00-activation-authority-probe.sql.proposed'],'cd2a892c70da4197cacc61e815419ed7014de0f441606c2cc40b851a78c28c2d')
        self.assertEqual([n for n in runtime_artifact.SQL_FILES if runtime_artifact.SQL_FILES[n]!=runtime_artifact.SQL00_REVISION_FILES[n]],['00-activation-authority-probe.sql.proposed'])
    def test_revision_manifest_accepts_exact_order(self):
        import json
        self.assertEqual(runtime_artifact.require_sql00_revision_manifest(json.dumps(runtime_artifact.SQL00_REVISION_FILES)),runtime_artifact.SQL00_REVISION_FILES)
    def test_old_changed_missing_extra_and_reordered_manifests_denied(self):
        expected=runtime_artifact.SQL00_REVISION_FILES
        cases=[runtime_artifact.SQL_FILES,dict(list(expected.items())[1:]),dict(expected,foreign='0'*64),dict(reversed(list(expected.items())))]
        for value in cases:
            with self.subTest(value=value),self.assertRaises(ValueError):runtime_artifact.require_sql00_revision_manifest(value)
        changed=dict(expected);changed[next(n for n in expected if n.startswith('01-'))]='0'*64
        with self.assertRaises(ValueError):runtime_artifact.require_sql00_revision_manifest(changed)
    def test_duplicate_manifest_denied(self):
        with self.assertRaises(ValueError):runtime_artifact.require_sql00_revision_manifest('{"duplicate":"a","duplicate":"b"}')
    def test_retained_inactive_pairs_and_original_pair(self):
        from datetime import datetime,timezone
        now=datetime(2026,11,26,tzinfo=timezone.utc)
        for validity in [(None,None),(None,'2026-11-24T00:00:00Z'),('2026-11-24T00:00:00Z',None),('2026-11-24T00:00:00Z','2026-11-24T00:00:00Z')]:
            rows=self.roles()
            for row,value in zip(rows,validity):row['validUntil']=value
            self.assertEqual(runtime_artifact.sql00_role_baseline(rows,now),'RETAINED_REVOKED_NOLOGIN')
        rows=self.roles()
        for r in rows:r['connectionLimit']=-1
        self.assertEqual(runtime_artifact.sql00_role_baseline(rows,now),'ORIGINAL_NOLOGIN')
    def test_active_elevated_and_wrong_limit_denied(self):
        from datetime import datetime,timezone
        now=datetime.now(timezone.utc)
        for field,value in [('login',True),('superuser',True),('createdb',True),('createrole',True),('replication',True),('bypassrls',True),('connectionLimit',7),('connectionLimit',True)]:
            rows=self.roles();rows[0][field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):runtime_artifact.sql00_role_baseline(rows,now)
    def test_future_infinite_naive_and_malformed_validity_denied(self):
        from datetime import datetime,timezone
        for value in ['2099-01-01T00:00:00Z','infinity','-infinity','2026-11-24',7]:
            rows=self.roles();rows[1]['validUntil']=value
            with self.subTest(value=value),self.assertRaises(ValueError):runtime_artifact.sql00_role_baseline(rows,datetime.now(timezone.utc))
    def test_missing_duplicate_extra_role_and_fields_denied(self):
        from datetime import datetime,timezone
        for rows in [self.roles()[:1],self.roles()+self.roles()[:1],[self.roles()[0]]*2,[dict(self.roles()[0],extra=True),self.roles()[1]]]:
            with self.subTest(rows=rows),self.assertRaises(ValueError):runtime_artifact.sql00_role_baseline(rows,datetime.now(timezone.utc))
    def test_preparation_refuses_missing_history_and_existing_destination(self):
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);legacy=root/'legacy';legacy.mkdir();dest=root/'new'
            with self.assertRaises(ValueError):runtime_artifact.prepare_sql00_revision_inputs(legacy,dest)
            self.assertFalse(dest.exists());dest.mkdir()
            with self.assertRaises(ValueError):runtime_artifact.prepare_sql00_revision_inputs(legacy,dest)
    def test_install_refuses_old_manifest_before_writing(self):
        import tempfile,json
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);destination=root/'private';destination.mkdir(mode=0o700)
            with self.assertRaises(ValueError):runtime_artifact.install_sql00_revision(root,destination,json.dumps(runtime_artifact.SQL_FILES))
            self.assertEqual(list(destination.iterdir()),[])
    def test_new_authority_evidence_requires_new_probe(self):
        f=ManagedRoleConfirmationRegression().fixture()
        self.assertEqual(runtime_artifact.sql00_managed_role_confirmation(*f[:3],'DELEGATED',f[3])['status'],'DENIED')
        f[2]['probeSha256']=runtime_artifact.SQL00_REVISION_SHA256
        self.assertEqual(runtime_artifact.sql00_managed_role_confirmation(*f[:3],'DELEGATED',f[3])['status'],'CONFIRMED')
        f[2]['probePassed']=False
        self.assertEqual(runtime_artifact.sql00_managed_role_confirmation(*f[:3],'DELEGATED',f[3])['status'],'DENIED')
    def test_revoked_missing_stale_or_wrong_authority_denied(self):
        from datetime import timedelta
        for field,value in [('runtimeAdmin',False),('migratorAdmin',False),('member',False),('observedAt','2020-01-01T00:00:00Z')]:
            f=ManagedRoleConfirmationRegression().fixture();f[2]['probeSha256']=runtime_artifact.SQL00_REVISION_SHA256;f[1][field]=value
            self.assertEqual(runtime_artifact.sql00_managed_role_confirmation(*f[:3],'DELEGATED',f[3])['status'],'DENIED')
        f=ManagedRoleConfirmationRegression().fixture('REVOKED');f[2]['probeSha256']=runtime_artifact.SQL00_REVISION_SHA256
        self.assertEqual(runtime_artifact.sql00_managed_role_confirmation(*f[:3],'REVOKED',f[3])['status'],'CONFIRMED')
    def test_remote_command_uses_new_closed_installer(self):
        command=runtime_artifact.sql00_staging_command();self.assertIn('install_sql00_revision',command);self.assertNotIn("['install_approved_sql']",command)
    @staticmethod
    def capsule():
        controller="""def preflight(v,M,E,CACHE,fresh,roles,now):
 assert not v['ssh_trust_path_errors'](),v['ssh_trust_path_errors']()
 assert fresh['sqlTemplatesSha256']==json.loads((CACHE/'execution-authorization.requested.json').read_text())['sqlTemplatesSha256']
 manifests=json.loads((E/'approved-sql-hashes.json').read_text());assert all(hashlib.sha256((CACHE/n).read_bytes()).hexdigest()==h for n,h in manifests.items())
 M['qualification_role_baseline'](roles,now)
def setup(M,E,CACHE):
 files=[CACHE/n for n in json.loads((E/'approved-sql-hashes.json').read_text())]
 assert state.get('authorityProbe')=='PASS'
 return M['sql_staging_command']()
"""
        helpers="""def enter(M):
 result=private_sql('probe' if self.n==1 else 'authority')
 value=M['AUTHORITY_PROBE_SHA256']
 M['managed_role_confirmation']()
def leave(M):
 M['managed_role_confirmation']()
"""
        private="""files=json.loads((E/'approved-sql-hashes.json').read_text());assert all(hashlib.sha256((E/n).read_bytes()).hexdigest()==h for n,h in files.items())
"""
        return controller,helpers,private
    def test_artifacts_bind_revision_root_and_effective_confirmation(self):
        result=runtime_artifact.sql00_revision_artifacts(*self.capsule());controller=result['cloud-session.py'];helpers=result['cloud-helpers.py'];private=result['private-sql-helper.py']
        self.assertIn("SQLROOT=E/'sql-inputs'",controller);self.assertNotIn('[CACHE/n for n',controller);self.assertIn("fresh['sql00RevisionApprovalSha256']",controller);self.assertIn("M['sql00_role_baseline']",controller)
        self.assertIn("assert state.get('authorityProbe')=='PASS'",controller);self.assertEqual(helpers.count("M['sql00_managed_role_confirmation']"),2);self.assertIn("M['SQL00_REVISION_SHA256']",helpers);self.assertIn('require_sql00_revision_manifest',private)
    def test_unknown_predecessor_or_skipped_probe_denied(self):
        c,h,p=self.capsule()
        for args in [(c.replace('ssh_trust_path_errors','other'),h,p),(c,h.replace("result=private_sql('probe' if self.n==1 else 'authority')",'pass'),p),(c.replace("assert state.get('authorityProbe')=='PASS'",'pass'),h,p),(c,h,p+p)]:
            with self.assertRaises(ValueError):runtime_artifact.sql00_revision_artifacts(*args)



class Sql00ActorRegression(unittest.TestCase):
    def fixture(self,phase='DELEGATED'):
        f=ManagedRoleConfirmationRegression().fixture(phase)
        f[2]['probeSha256']=runtime_artifact.SQL00_ACTOR_SHA256
        f[1]['actorFlags']=dict(superuser=False,createdb=phase=='DELEGATED',createrole=phase=='DELEGATED',replication=False,bypassrls=False)
        f[1]['restricted']=phase=='REVOKED'
        return f
    def confirmed(self,f,phase='DELEGATED'):
        return runtime_artifact.sql00_actor_managed_role_confirmation(*f[:3],phase,f[3])['status']
    def test_exact_sql_hash_and_two_immutable_predecessors(self):
        import hashlib
        self.assertEqual(hashlib.sha256(runtime_artifact.SQL00_ACTOR_SQL.encode()).hexdigest(),'4bdfcf360c8c93b7569b83319c623f26425c7c41ce6ba7268f33efe9dd2c624c')
        self.assertEqual(runtime_artifact.SQL00_REVISION_FILES['00-activation-authority-probe.sql.proposed'],'07d9b1a1199efe212697f443c2be1fcab8d47d7ce531006463807ee60c8ab884')
        self.assertEqual([n for n in runtime_artifact.SQL_FILES if runtime_artifact.SQL_FILES[n]!=runtime_artifact.SQL00_ACTOR_FILES[n]],['00-activation-authority-probe.sql.proposed'])
    def test_manifest_exact_and_changed_legacy_denials(self):
        import json
        value=runtime_artifact.SQL00_ACTOR_FILES
        self.assertEqual(runtime_artifact.require_sql00_actor_manifest(json.dumps(value)),value)
        for bad in [runtime_artifact.SQL_FILES,runtime_artifact.SQL00_REVISION_FILES,dict(reversed(list(value.items()))),dict(list(value.items())[1:]),dict(value,extra='0'*64)]:
            with self.assertRaises(ValueError):runtime_artifact.require_sql00_actor_manifest(bad)
        with self.assertRaises(ValueError):runtime_artifact.require_sql00_actor_manifest('{"x":"a","x":"b"}')
    def test_delegated_actor_all_four_permitted_attribute_pairs(self):
        for db,role in [(False,False),(False,True),(True,False),(True,True)]:
            f=self.fixture();f[1]['actorFlags'].update(createdb=db,createrole=role)
            f[1]['restricted']=not (db or role)
            self.assertEqual(self.confirmed(f),'CONFIRMED')
    def test_forbidden_actor_attributes_always_denied(self):
        for phase in ['DELEGATED','REVOKED']:
            for key in ['superuser','replication','bypassrls']:
                f=self.fixture(phase);f[1]['actorFlags'][key]=True
                self.assertEqual(self.confirmed(f,phase),'DENIED')
    def test_revoked_actor_cannot_retain_admin_flags(self):
        self.assertEqual(self.confirmed(self.fixture('REVOKED'),'REVOKED'),'CONFIRMED')
        for key in ['createdb','createrole']:
            f=self.fixture('REVOKED');f[1]['actorFlags'][key]=True
            self.assertEqual(self.confirmed(f,'REVOKED'),'DENIED')
    def test_missing_extra_and_nonboolean_flags_denied(self):
        for flags in [None,{},dict(self.fixture()[1]['actorFlags'],extra=False),dict(self.fixture()[1]['actorFlags'],createdb=1)]:
            f=self.fixture();f[1]['actorFlags']=flags;self.assertEqual(self.confirmed(f),'DENIED')
        f=self.fixture();del f[1]['actorFlags'];self.assertEqual(self.confirmed(f),'DENIED')
    def test_unbound_phase_cannot_confer_authority(self):
        for key,value in [('member',False),('canSet',False),('runtimeAdmin',False),('migratorAdmin',False),('sessionUser','foreign'),('currentUser','foreign'),('tls',False),('observedAt','2020-01-01T00:00:00Z')]:
            f=self.fixture();f[1][key]=value;self.assertEqual(self.confirmed(f),'DENIED')
        f=self.fixture();f[2]['revokerArmed']=False;self.assertEqual(self.confirmed(f),'DENIED')
    def test_inconsistent_or_unknown_aggregate_flags_denied(self):
        for value in [True,None,'false',0]:
            f=self.fixture();f[1]['restricted']=value;self.assertEqual(self.confirmed(f),'DENIED')
    def test_all_predecessor_probe_hashes_denied(self):
        for value in [runtime_artifact.AUTHORITY_PROBE_SHA256,runtime_artifact.SQL00_REVISION_SHA256,'0'*64]:
            f=self.fixture();f[2]['probeSha256']=value;self.assertEqual(self.confirmed(f),'DENIED')
    def test_successful_probe_still_required(self):
        f=self.fixture();f[2]['probePassed']=False;self.assertEqual(self.confirmed(f),'DENIED')
    def test_revocation_requires_actual_restricted_role_and_no_membership(self):
        for key,value in [('restricted',False),('member',True),('canSet',True)]:
            f=self.fixture('REVOKED');f[1][key]=value;self.assertEqual(self.confirmed(f,'REVOKED'),'DENIED')
    def test_readonly_query_includes_non_sensitive_actor_flags(self):
        q=runtime_artifact.sql00_actor_role_query('00000000-0000-4000-8000-000000000001')
        for key in ['actorFlags','rolcreatedb','rolcreaterole','rolsuper','rolreplication','rolbypassrls']:self.assertIn(key,q)
        self.assertNotIn('pg_authid',q);self.assertNotIn('rolpassword',q);self.assertTrue(q.startswith('SELECT'))
        with self.assertRaises(ValueError):runtime_artifact.sql00_actor_role_query('invalid')
    def test_actor_phase_values_closed(self):
        for phase in [None,'READY','PRODUCTION']:
            with self.assertRaises(ValueError):runtime_artifact.sql00_actor_flags(self.fixture()[1]['actorFlags'],phase)
    @staticmethod
    def capsule():
        result=runtime_artifact.sql00_revision_artifacts(*Sql00RevisionRegression.capsule())
        private=result['private-sql-helper.py']+"\ndef diagnostic(contract,nonce):\n return contract['managed_role_query'](nonce)\ndef confirmed(contract,nonce):\n return contract['managed_role_query'](nonce)\n"
        controller=result['cloud-session.py']+"\ndef preflight_actor(rows,M,USER):\n assert all(v['value']=='false' for v in rows[3]['rows'][0]['values'])\n"
        helpers='class Synthetic:\n'+'\n'.join(' '+line for line in result['cloud-helpers.py'].splitlines())+'\n'
        helpers=helpers.replace(' def enter(M):\n'," def enter(M):\n  assert state['bursts']<3 and managed_roles()==[]\n")
        return controller,helpers,private
    def test_capsule_binds_new_manifest_query_confirmation_and_source(self):
        result=runtime_artifact.sql00_actor_artifacts(*self.capsule());c=result['cloud-session.py'];h=result['cloud-helpers.py'];p=result['private-sql-helper.py']
        self.assertIn("v['sql00_actor_errors']",c);self.assertIn("fresh['sql00ActorApprovalSha256']",c);self.assertIn("M['require_sql00_actor_manifest']",c);self.assertIn("assert state.get('authorityProbe')=='PASS'",c)
        self.assertEqual(h.count("M['sql00_actor_managed_role_confirmation']"),2);self.assertEqual(p.count("contract['sql00_actor_role_query']"),2)
    def test_unknown_capsule_or_skipped_probe_denied(self):
        c,h,p=self.capsule()
        for args in [(c.replace('sql00_retained_errors','foreign'),h,p),(c,h,p+p),(c.replace("assert state.get('authorityProbe')=='PASS'",'pass'),h,p),(c,h.replace("result=private_sql('probe' if self.n==1 else 'authority')",'pass'),p)]:
            with self.assertRaises(ValueError):runtime_artifact.sql00_actor_artifacts(*args)
    def test_existing_destination_or_unverified_history_not_overwritten(self):
        import tempfile
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp);dest=p/'dest';dest.mkdir()
            with self.assertRaises(ValueError):runtime_artifact.prepare_sql00_actor_inputs(p,dest)
            with self.assertRaises(ValueError):runtime_artifact.install_sql00_actor(p,dest,runtime_artifact.SQL00_REVISION_FILES)
            self.assertEqual(list(dest.iterdir()),[])



class Sql00ActorPregrantRegression(unittest.TestCase):
    def fixture(self):
        f=Sql00ActorRegression().fixture('REVOKED')
        keys=['nonce','project','instance','principal','sslmode','host','hostaddr','caSha256']
        return f[1],{k:f[2][k] for k in keys},f[3]
    def test_fresh_restricted_private_actor_accepted(self):
        f=self.fixture();self.assertEqual(runtime_artifact.require_sql00_actor_pregrant(*f),'RESTRICTED_BEFORE_GRANT')
    def test_stale_wrong_identity_membership_and_tls_denied(self):
        for key,value in [('observedAt','2020-01-01T00:00:00Z'),('currentUser','cloudsqlsuperuser'),('sessionUser','foreign'),('tls',False),('restricted',False),('member',True),('canSet',True),('runtimeAdmin',True),('migratorAdmin',True),('edges',[{}])]:
            f=self.fixture();f[0][key]=value
            with self.assertRaises(ValueError):runtime_artifact.require_sql00_actor_pregrant(*f)
        f=self.fixture();f[0]['actorFlags']['createdb']=True
        with self.assertRaises(ValueError):runtime_artifact.require_sql00_actor_pregrant(*f)
    def test_transport_scope_nonce_and_missing_flags_denied(self):
        for key,value in [('project','foreign'),('instance','foreign'),('principal','foreign'),('sslmode','require'),('host','invalid.example'),('hostaddr','127.0.0.1'),('caSha256','0'*64),('nonce','00000000-0000-4000-8000-000000000001')]:
            f=self.fixture();f[1][key]=value
            with self.assertRaises(ValueError):runtime_artifact.require_sql00_actor_pregrant(*f)
        f=self.fixture();del f[0]['actorFlags']
        with self.assertRaises(ValueError):runtime_artifact.require_sql00_actor_pregrant(*f)
    def test_capsule_proves_pregrant_and_preflight_before_any_grant(self):
        result=runtime_artifact.sql00_actor_artifacts(*Sql00ActorRegression.capsule());h=result['cloud-helpers.py'];c=result['cloud-session.py']
        self.assertIn("M['require_sql00_actor_pregrant']",h);self.assertLess(h.index("before=private_sql('revocation')"),h.index("result=private_sql('probe'"));self.assertIn("actor=[r['values']",c)
    def test_missing_pregrant_boundary_refused(self):
        c,h,p=Sql00ActorRegression.capsule();h=h.replace("  assert state['bursts']<3 and managed_roles()==[]\n",'')
        with self.assertRaises(ValueError):runtime_artifact.sql00_actor_artifacts(c,h,p)


class ExecutionMonitoringRegression(unittest.TestCase):
    def fixture(self, job='cinenest-connectivity-migration'):
        from unittest.mock import Mock
        import copy
        mod = runtime_artifact
        class Clock:
            seconds = 0
            def now(self): return self.seconds
            def sleep(self, seconds): self.seconds += seconds
        clock=Clock(); resource=mod.monitoring_job_resource(job); name=resource+'/executions/'+job+'-abc12'
        proof=lambda principal,permissions:{'principal':principal,'resource':resource,'permissions':list(permissions),'transport':'KEYLESS_EXACT_REQUEST','jobUid':'synthetic-job-uid'}
        test=Mock(return_value=proof(mod.MONITORING_PRINCIPAL,mod.MONITORING_PERMISSIONS))
        cleanup=Mock(return_value=proof(mod.PRINCIPAL,mod.JOB_CLEANUP_PERMISSIONS))
        created={'name':name,'taskCount':1,'createTime':'2026-11-26T00:00:00Z'}
        success=dict(created,succeededCount=1,conditions=[{'type':'Completed','state':'CONDITION_SUCCEEDED'}])
        launch=Mock(return_value=created); read=Mock(return_value=success);events=[]
        guard=mod.JobExecutionMonitor(job,mod.MONITORING_PRINCIPAL,test,cleanup,launch,read,1800,lambda:True,events.append,clock.now,clock.sleep,expected_job_uid='synthetic-job-uid')
        return guard,clock,test,cleanup,launch,read,events,created,success
    def test_correct_effective_permissions_and_actual_execution_success(self):
        f=self.fixture();self.assertEqual(f[0].execute()['state'],'SUCCEEDED');f[4].assert_called_once();self.assertEqual(f[6][0]['existingExecutionRead'],'NOT_CLAIMED_RESOURCE_PERMISSION_TEST_ONLY')
    def test_wrong_principal_fails_before_launch(self):
        f=self.fixture();f[2].return_value['principal']='foreign'
        with self.assertRaises(ValueError):f[0].execute()
        f[4].assert_not_called()
    def test_wrong_resource_fails_before_launch(self):
        f=self.fixture();f[2].return_value['resource']='projects/other/locations/us-east1/jobs/foreign'
        with self.assertRaises(ValueError):f[0].execute()
        f[4].assert_not_called()
    def test_missing_or_condition_denied_permissions_never_launch(self):
        for missing in runtime_artifact.MONITORING_PERMISSIONS:
            f=self.fixture();f[2].return_value['permissions'].remove(missing)
            with self.assertRaises(TimeoutError):f[0].execute()
            f[4].assert_not_called();self.assertLessEqual(f[1].seconds,120)
    def test_cleanup_authority_separately_required(self):
        for key,value in [('principal','foreign'),('permissions',[])]:
            f=self.fixture();f[3].return_value[key]=value
            with self.assertRaises((ValueError,TimeoutError)):f[0].execute()
            f[4].assert_not_called()
    def test_permission_propagation_has_bounded_read_only_retry(self):
        f=self.fixture();good=f[2].return_value;f[2].side_effect=[dict(good,permissions=[]),runtime_artifact.ProtectedRequestFailure(403),good]
        self.assertEqual(f[0].execute()['state'],'SUCCEEDED');self.assertEqual(f[1].seconds,4);f[4].assert_called_once()
    def test_wrong_execution_name_rejected(self):
        f=self.fixture();f[5].return_value=dict(f[8],name=f[7]['name'].replace('us-east1','us-west1'))
        with self.assertRaises(ValueError):f[0].execute()
        f[4].assert_called_once()
    def test_unknown_status_never_claims_success(self):
        f=self.fixture();f[5].return_value=dict(f[7],conditions=[{'type':'Completed','state':'UNRECOGNIZED'}])
        with self.assertRaises(runtime_artifact.ExecutionMonitoringError) as caught:f[0].execute()
        self.assertEqual(caught.exception.state,'UNKNOWN');f[4].assert_called_once()
    def test_creation_success_transient_monitor_failure_does_not_cancel_or_rerun(self):
        f=self.fixture();f[5].side_effect=[runtime_artifact.ProtectedRequestFailure(403),TimeoutError(),ConnectionError(),f[8]]
        self.assertEqual(f[0].execute()['state'],'SUCCEEDED');f[4].assert_called_once();self.assertEqual(len([e for e in f[6] if e['event']=='STATUS_READ_RETRY']),3)
    def test_monitor_failure_exhaustion_keeps_execution_reference(self):
        f=self.fixture();f[5].side_effect=runtime_artifact.ProtectedRequestFailure(403)
        with self.assertRaises(runtime_artifact.ExecutionMonitoringError) as caught:f[0].execute()
        self.assertEqual(caught.exception.execution,f[7]['name']);f[4].assert_called_once();self.assertEqual(f[1].seconds,240)
    def test_uncertain_creation_never_replayed(self):
        f=self.fixture();f[4].side_effect=TimeoutError()
        with self.assertRaises(runtime_artifact.ExecutionMonitoringError):f[0].execute()
        with self.assertRaises(RuntimeError):f[0].execute()
        f[4].assert_called_once();f[5].assert_not_called()
    def test_terminal_failed_and_cancelled_are_not_success(self):
        for reason,expected in [('ExecutionFailed','FAILED'),('Cancelled','CANCELLED')]:
            f=self.fixture();f[5].return_value=dict(f[7],conditions=[{'type':'Completed','state':'CONDITION_FAILED','reason':reason}]);self.assertEqual(f[0].execute()['state'],expected)
    def test_statuses_and_inconsistent_success_counts(self):
        f=self.fixture();base=f[7];state=runtime_artifact.execution_state
        self.assertEqual(state(base),'CREATED');self.assertEqual(state(dict(base,conditions=[{'type':'Started','state':'CONDITION_PENDING'}])),'STARTING');self.assertEqual(state(dict(base,runningCount=1)),'RUNNING')
        for value in [None,{},dict(f[8],succeededCount=0),dict(f[8],failedCount=1),dict(f[8],taskCount=True),dict(base,failedCount=1),dict(base,conditions=[{},None])]:self.assertEqual(state(value),'UNKNOWN')
    def test_wrong_parent_or_closed_scope_denied(self):
        for job in ['foreign','projects/foreign/locations/us-east1/jobs/cinenest-connectivity-migration','projects/'+runtime_artifact.PROJECT+'/locations/us-west1/jobs/cinenest-connectivity-migration']:
            with self.assertRaises(ValueError):runtime_artifact.monitoring_job_resource(job)
        f=self.fixture();f[5].return_value=dict(f[8],job='foreign')
        with self.assertRaises(ValueError):f[0].execute()
    def test_cost_expiry_and_no_extra_monitor_budget(self):
        f=self.fixture();f[0].cost_check=lambda:False
        with self.assertRaises(TimeoutError):f[0].execute()
        f[4].assert_not_called()
        f=self.fixture();f[1].seconds=1000
        with self.assertRaises(TimeoutError):f[0].execute()
        f[4].assert_not_called()
        for bound in [0,241,True,float('inf')]:
            with self.assertRaises(ValueError):self.fixture()[0].execute(bound)
    def test_unauthorized_transport_not_retried(self):
        f=self.fixture();f[5].side_effect=runtime_artifact.ProtectedRequestFailure(401)
        with self.assertRaises(runtime_artifact.ProtectedRequestFailure):f[0].execute()
        self.assertEqual(f[5].call_count,1)
    def test_keyless_expiry_identity_and_no_credential_echo(self):
        from datetime import datetime,timezone,timedelta
        mod=runtime_artifact;now=datetime(2026,11,26,tzinfo=timezone.utc);expiry=(now+timedelta(minutes=15)).isoformat();token='SYNTHETIC_TEST_ONLY_TOKEN'
        c=mod.DeployerCredential(token,expiry,mod.MONITORING_PRINCIPAL,lambda:now);self.assertNotIn(token,repr(c))
        with self.assertRaises(RuntimeError):c.use(lambda value:{'leak':value},30)
        with self.assertRaises(ValueError):c.use(lambda _:True,30)
        for principal,end,value in [('foreign',expiry,token),(mod.MONITORING_PRINCIPAL,now.isoformat(),token),(mod.MONITORING_PRINCIPAL,(now+timedelta(hours=1)).isoformat(),token),(mod.MONITORING_PRINCIPAL,expiry,token+'\r')]:
            with self.assertRaises(ValueError):mod.DeployerCredential(value,end,principal,lambda:now)
    def test_keyless_mint_exact_pinned_identity_only(self):
        from datetime import datetime,timezone,timedelta
        from unittest.mock import Mock
        mod=runtime_artifact;now=datetime(2026,11,26,tzinfo=timezone.utc)
        identity={'email':mod.MONITORING_PRINCIPAL,'projectId':mod.PROJECT,'uniqueId':mod.RETAINED_SERVICE_IDS['cinenest-deployer']}
        api=Mock(side_effect=[identity,{'accessToken':'SYNTHETIC_TEST_ONLY_TOKEN','expireTime':(now+timedelta(minutes=15)).isoformat()}]);c=mod.mint_monitoring_credential(api,lambda:now);self.assertEqual(c.principal,mod.MONITORING_PRINCIPAL);self.assertEqual(api.call_args.args[2]['lifetime'],'900s');c.close()
        for field in ['email','projectId','uniqueId']:
            api=Mock(return_value=dict(identity,**{field:'foreign'}))
            with self.assertRaises(ValueError):mod.mint_monitoring_credential(api,lambda:now)
            self.assertEqual(api.call_count,1)


class MonitoringCleanupRegression(unittest.TestCase):
    def test_deleted_owned_job_binding_no_mutation(self):
        from unittest.mock import Mock
        mod=runtime_artifact;url='https://run.googleapis.com/v1/'+mod.monitoring_job_resource('cinenest-connectivity-migration');remove=Mock();events=[]
        mod.cleanup_binding_with_parent_check({'url':url},lambda _:None,remove,{'cinenest-connectivity-migration':'synthetic-job-uid'},events.append);remove.assert_not_called();self.assertEqual(events[0]['verification'],'GET_404')
    def test_typed404_preserved_and_independently_resolved(self):
        from unittest.mock import Mock
        mod=runtime_artifact;url='https://run.googleapis.com/v1/'+mod.monitoring_job_resource('cinenest-connectivity-migration');events=[];get=Mock(side_effect=[{'uid':'synthetic-job-uid'},None]);remove=Mock(side_effect=mod.ProtectedRequestFailure(404))
        mod.cleanup_binding_with_parent_check({'url':url},get,remove,{'cinenest-connectivity-migration':'synthetic-job-uid'},events.append);self.assertEqual(events[0]['httpStatus'],404);self.assertEqual(events[-1]['originalHttpStatus'],404)
    def test_cleanup_denial_and_unowned404_not_suppressed(self):
        from unittest.mock import Mock
        mod=runtime_artifact;url='https://run.googleapis.com/v1/'+mod.monitoring_job_resource('cinenest-connectivity-migration')
        for status,owned in [(403,True),(404,False)]:
            with self.assertRaises(mod.ProtectedRequestFailure):mod.cleanup_binding_with_parent_check({'url':url},lambda _: {'uid':'synthetic-job-uid'},Mock(side_effect=mod.ProtectedRequestFailure(status)),{'cinenest-connectivity-migration':'synthetic-job-uid'} if owned else {},lambda _:None)
    def deletion(self, get, delete, attached=False, maximum=600):
        f=ExecutionMonitoringRegression().fixture();events=[]
        return runtime_artifact.owned_deletion_convergence(get,'123',delete,events.append,maximum,attached,f[1].now,f[1].sleep),events,f
    def test_slow137_second_deletion_exceeds_old_poll_but_converges(self):
        from unittest.mock import Mock
        f=ExecutionMonitoringRegression().fixture();clock=f[1];delete=Mock(return_value={'name':'operation-synthetic','status':'RUNNING'});events=[]
        result=runtime_artifact.owned_deletion_convergence(lambda: {'id':'123'} if clock.seconds<137 else None,'123',delete,events.append,600,False,clock.now,clock.sleep)
        self.assertEqual(result,'ABSENT_VERIFIED');delete.assert_called_once();self.assertTrue(any(x['event']=='DELETION_EXCEEDED_ORIGINAL_POLL' for x in events));self.assertEqual(clock.seconds,138)
    def test_delete_uncertain_response_does_not_repeat_mutation(self):
        from unittest.mock import Mock
        f=ExecutionMonitoringRegression().fixture();clock=f[1];delete=Mock(side_effect=TimeoutError());events=[]
        result=runtime_artifact.owned_deletion_convergence(lambda:{'id':'123'} if clock.seconds<4 else None,'123',delete,events.append,600,False,clock.now,clock.sleep)
        self.assertEqual(result,'ABSENT_VERIFIED');delete.assert_called_once();self.assertTrue(any(x['event']=='DELETE_REQUEST_ERROR' for x in events))
    def test_delete_permission_denial_stops_and_is_retained(self):
        from unittest.mock import Mock
        delete=Mock(side_effect=runtime_artifact.ProtectedRequestFailure(403));events=[];f=ExecutionMonitoringRegression().fixture()
        with self.assertRaises(runtime_artifact.ProtectedRequestFailure):runtime_artifact.owned_deletion_convergence(lambda:{'id':'123'},'123',delete,events.append,600,False,f[1].now,f[1].sleep)
        delete.assert_called_once();self.assertEqual(events[0]['httpStatus'],403)
    def test_retry_exhaustion_and_session_deadline(self):
        from unittest.mock import Mock
        f=ExecutionMonitoringRegression().fixture();delete=Mock()
        with self.assertRaises(TimeoutError):runtime_artifact.owned_deletion_convergence(lambda:{'id':'123'},'123',delete,lambda _:None,30,False,f[1].now,f[1].sleep)
        self.assertEqual(f[1].seconds,30);delete.assert_called_once()
    def test_unrelated_replacement_id_refused(self):
        from unittest.mock import Mock
        delete=Mock()
        with self.assertRaises(ValueError):self.deletion(lambda:{'id':'foreign'},delete)
        delete.assert_not_called()
    def test_attached_disk_is_never_deleted(self):
        from unittest.mock import Mock
        f=ExecutionMonitoringRegression().fixture();delete=Mock();clock=f[1]
        self.assertEqual(runtime_artifact.owned_deletion_convergence(lambda:{'id':'123','users':['owned-VM']} if clock.seconds<4 else None,'123',delete,lambda _:None,60,True,clock.now,clock.sleep),'ABSENT_VERIFIED');delete.assert_not_called()
    def test_read_retry_retains_failure(self):
        from unittest.mock import Mock
        get=Mock(side_effect=[runtime_artifact.ProtectedRequestFailure(503),None]);delete=Mock();result,events,_=self.deletion(get,delete);self.assertEqual(result,'ABSENT_VERIFIED');self.assertEqual(events[0]['httpStatus'],503);delete.assert_not_called()
    def test_forbidden_monitoring_replay_and_admin_contract_unchanged(self):
        self.assertFalse(runtime_artifact.monitoring_http_retryable(runtime_artifact.ProtectedRequestFailure(401)))
        self.assertEqual(runtime_artifact.SQL00_ACTOR_SHA256,'4bdfcf360c8c93b7569b83319c623f26425c7c41ce6ba7268f33efe9dd2c624c')
        f=Sql00ActorPregrantRegression().fixture();f[0]['actorFlags']['createdb']=True
        with self.assertRaises(ValueError):runtime_artifact.require_sql00_actor_pregrant(*f)
    def test_closed_capsule_refuses_modified_inputs(self):
        with self.assertRaises(ValueError):runtime_artifact.monitoring_cleanup_artifacts('foreign','foreign','foreign')


class MonitoringIdentityAndWiringRegression(unittest.TestCase):
    def test_replaced_job_denied_before_execution(self):
        f=ExecutionMonitoringRegression().fixture();f[2].return_value['jobUid']='replacement'
        with self.assertRaises(ValueError):f[0].execute()
        f[4].assert_not_called()
    def test_parent_binding_replacement_never_modified(self):
        from unittest.mock import Mock
        m=runtime_artifact;remove=Mock();url='https://run.googleapis.com/v1/'+m.monitoring_job_resource('cinenest-connectivity-migration')
        with self.assertRaises(ValueError):m.cleanup_binding_with_parent_check({'url':url},lambda _:{'uid':'replacement'},remove,{'cinenest-connectivity-migration':'owned'},lambda _:None)
        remove.assert_not_called()
    def test_conditional_job_delete_uid_and_etag(self):
        from unittest.mock import Mock
        m=runtime_artifact;f=ExecutionMonitoringRegression().fixture();events=[];api=Mock(side_effect=[{'uid':'owned','etag':'A+/='},{'name':'operation-synthetic'},None]);m.delete_owned_job('cinenest-connectivity-migration','owned',api,events.append,100,f[1].now,f[1].sleep)
        self.assertEqual(api.call_args_list[1].args[0],'DELETE');self.assertIn('etag=A%2B%2F%3D',api.call_args_list[1].args[1]);self.assertEqual(events[-1]['event'],'OWNED_JOB_ABSENCE_VERIFIED')
    def test_conditional_job_delete_refuses_replacement_or_missing_version(self):
        from unittest.mock import Mock
        m=runtime_artifact
        for value in [{'uid':'foreign','etag':'etag'},{'uid':'owned'},{'uid':'owned','etag':''}]:
            api=Mock(return_value=value);f=ExecutionMonitoringRegression().fixture()
            with self.assertRaises(ValueError):m.delete_owned_job('cinenest-connectivity-migration','owned',api,lambda _:None,100,f[1].now,f[1].sleep)
            self.assertTrue(all(call.args[0]=='GET' for call in api.call_args_list))
    def test_conditional_job_delete_403_not_suppressed(self):
        from unittest.mock import Mock
        m=runtime_artifact;api=Mock(side_effect=[{'uid':'owned','etag':'etag'},m.ProtectedRequestFailure(403)]);f=ExecutionMonitoringRegression().fixture();events=[]
        with self.assertRaises(m.ProtectedRequestFailure):m.delete_owned_job('cinenest-connectivity-migration','owned',api,events.append,100,f[1].now,f[1].sleep)
        self.assertEqual(events[-1]['httpStatus'],403)
    def test_conditional_job_unknown_mutation_not_repeated(self):
        from unittest.mock import Mock
        m=runtime_artifact;api=Mock(side_effect=[{'uid':'owned','etag':'etag'},TimeoutError(),{'uid':'owned','etag':'etag'},None]);f=ExecutionMonitoringRegression().fixture();events=[]
        m.delete_owned_job('cinenest-connectivity-migration','owned',api,events.append,100,f[1].now,f[1].sleep);self.assertEqual(len([c for c in api.call_args_list if c.args[0]=='DELETE']),1);self.assertTrue(events[0]['timeout'])
    def test_missing_ownership_never_calls_provider(self):
        from unittest.mock import Mock
        m=runtime_artifact;api=Mock()
        with self.assertRaises(ValueError):m.delete_owned_job('cinenest-connectivity-migration',None,api,lambda _:None,100)
        api.assert_not_called()
    def test_late_success_not_promoted_past_monitor_budget(self):
        f=ExecutionMonitoringRegression().fixture()
        def late(_):f[1].seconds=241;return f[8]
        f[5].side_effect=late
        with self.assertRaises(runtime_artifact.ExecutionMonitoringError):f[0].execute()
        f[4].assert_called_once()
    def test_finite_deadline_and_required_lifetime(self):
        m=runtime_artifact;f=ExecutionMonitoringRegression().fixture()
        for value in [float('nan'),float('inf'),True]:
            with self.assertRaises(ValueError):m.JobExecutionMonitor('cinenest-connectivity-migration',m.MONITORING_PRINCIPAL,f[2],f[3],f[4],f[5],value,lambda:True,lambda _:None,expected_job_uid='owned')
        from datetime import datetime,timezone,timedelta
        now=datetime(2026,11,26,tzinfo=timezone.utc);c=m.DeployerCredential('SYNTHETIC_TEST_ONLY_TOKEN',(now+timedelta(minutes=15)).isoformat(),m.MONITORING_PRINCIPAL,lambda:now)
        with self.assertRaises(ValueError):c.use(lambda _: {},float('nan'))
        c.close()
    def test_generated_job_uses_async_and_actual_state_with_mocks(self):
        self.run_generated(False)
    def test_generated_job_cannot_launch_without_monitoring_permission(self):
        self.run_generated(True)
    def run_generated(self,deny):
        import ast,json,tempfile,types,time,runpy
        m=runtime_artifact;f=ExecutionMonitoringRegression().fixture();clock=f[1];calls=[];events=[]
        node=ast.parse(m.MONITORING_JOB_CONTROLLER).body[0]
        with tempfile.TemporaryDirectory() as temp:
            e=Path(temp);(e/'cost-reconciliation.json').write_text(json.dumps({'estimatedPhaseUsd':0.35}));(e/'fresh-session-authorization.requested.json').write_text(json.dumps({'budget':{'freshMaximumUsd':0.35}}))
            state={'createdJobs':[],'deployer':m.MONITORING_PRINCIPAL}
            def gc(name,args,*unused):
                calls.append(args)
                if 'replace' in args:return 0,json.dumps({'metadata':{'uid':'owned'}}),''
                self.assertIn('--async',args);self.assertNotIn('--wait',args)
                return 0,json.dumps({'metadata':{'namespace':'980464067041','name':'cinenest-connectivity-migration-abc12','labels':{'run.googleapis.com/job':'cinenest-connectivity-migration'}}}),''
            def proof(resource,perms,principal):return {'principal':principal,'resource':resource,'jobUid':'owned','transport':'KEYLESS_EXACT_REQUEST','permissions':[] if deny else perms}
            def monitor(*args,**kw):return m.JobExecutionMonitor(*args,**kw,clock=clock.now,sleep=clock.sleep)
            scope={'M':dict(vars(m),JobExecutionMonitor=monitor),'R':Path(__file__).resolve().parents[1],'E':e,'state':state,'runpy':runpy,'digests':{'diagnostics':'us-east1-docker.pkg.dev/'+m.PROJECT+'/cinenest-runtime/diagnostics@sha256:'+'a'*64},'json':json,'gc':gc,'save':lambda:None,'P':m.PROJECT,'NUM':'980464067041','binding':lambda *a:None,'deadline':1800,'time':types.SimpleNamespace(monotonic=clock.now),'monitor_record':events.append,'monitoring_permissions':lambda r,p:proof(r,p,m.MONITORING_PRINCIPAL),'owner_cleanup_permissions':lambda r,p:proof(r,p,m.PRINCIPAL),'deployer_read_api':lambda *a:dict(f[8],name=m.monitoring_job_resource('cinenest-connectivity-migration')+'/executions/cinenest-connectivity-migration-abc12')}
            exec(compile(ast.Module(body=[node],type_ignores=[]),'SYNTHETIC_TEST_ONLY_CONTROLLER','exec'),scope)
            if deny:
                with self.assertRaises(TimeoutError):scope['job']('MIGRATE')
                self.assertEqual(len(calls),1);self.assertNotIn('migration',state)
            else:
                scope['job']('MIGRATE');self.assertEqual(state['migration'],'PASS_44_V45');self.assertEqual(len(calls),2);self.assertEqual(state['executionResults'][0]['state'],'SUCCEEDED')



class MonitoringProjectAliasRegression(unittest.TestCase):
    def test_only_verified_project_number_alias_is_equivalent(self):
        m=runtime_artifact;job=m.monitoring_job_resource('cinenest-connectivity-migration');self.assertEqual(m.monitoring_job_resource(job.replace(m.PROJECT,m.MONITORING_PROJECT_NUMBER)),job)
        with self.assertRaises(ValueError):m.monitoring_job_resource(job.replace(m.PROJECT,'999999999999'))
    def test_execution_response_canonical_project_number_supported(self):
        f=ExecutionMonitoringRegression().fixture();m=runtime_artifact;f[5].return_value=dict(f[8],name=f[8]['name'].replace(m.PROJECT,m.MONITORING_PROJECT_NUMBER),job=f[0].job.replace(m.PROJECT,m.MONITORING_PROJECT_NUMBER));self.assertEqual(f[0].execute()['state'],'SUCCEEDED')
    def test_wrong_execution_number_alias_is_not_another_project(self):
        f=ExecutionMonitoringRegression().fixture();m=runtime_artifact;f[5].return_value=dict(f[8],name=f[8]['name'].replace(m.PROJECT,'999999999999'))
        with self.assertRaises(ValueError):f[0].execute()



class DeployerSingleUseRegression(unittest.TestCase):
    def test_invalid_lifetime_also_consumes_protected_credential(self):
        from datetime import datetime,timezone,timedelta
        from unittest.mock import Mock
        m=runtime_artifact;now=datetime(2026,11,26,tzinfo=timezone.utc);credential=m.DeployerCredential('SYNTHETIC_TEST_ONLY_TOKEN',(now+timedelta(minutes=15)).isoformat(),m.MONITORING_PRINCIPAL,lambda:now);send=Mock(return_value={})
        with self.assertRaises(ValueError):credential.use(send,float('nan'))
        with self.assertRaises(ValueError):credential.use(send,30)
        send.assert_not_called()

class DeployerTokenEncodingRegression(unittest.TestCase):
    def test_escaped_or_oversized_bearer_material_is_rejected(self):
        from datetime import datetime,timezone,timedelta
        m=runtime_artifact;now=datetime(2026,11,26,tzinfo=timezone.utc)
        for token in ['short','SYNTHETIC_TEST_ONLY_"TOKEN','SYNTHETIC_TEST_ONLY_\\TOKEN','a'*16385]:
            with self.subTest(length=len(token)),self.assertRaises(ValueError):
                m.DeployerCredential(token,(now+timedelta(minutes=15)).isoformat(),m.MONITORING_PRINCIPAL,lambda:now)



class ProbeDiagnosticsCleanup(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import runpy,tempfile,subprocess,shutil
        cls.mod=runpy.run_path(str(Path(__file__).with_name('verify-cloud-connectivity.py')))
        cls.temp=tempfile.TemporaryDirectory(prefix='cinenest-probe-diagnostic-unit-');cls.directory=Path(cls.temp.name)
        java=cls.mod['JAVA_SOURCE'];begin=java.index(' static String probeStage=');end=java.index(' public static void main',begin)
        helper=java[begin:end]
        cls.java=shutil.which('java');javac=shutil.which('javac')
        if not cls.java or not javac:raise RuntimeError('JDK required;diagnostic tests cannot be skipped')
        driver=r"""
 public static void main(String[] args){
  stage(args[0],args[1],args[2]);
  try{
   if(args[3].equals("timeout"))throw new java.net.http.HttpTimeoutException("secret-canary-cookie-token");
   if(args[3].equals("sql"))throw new java.sql.SQLException("secret-canary-cookie-token","42501");
   if(args[3].equals("tls"))throw new javax.net.ssl.SSLException("secret-canary-cookie-token");
   if(args[3].equals("invalid"))throw new IllegalArgumentException("secret-canary-cookie-token");
   int status=Integer.parseInt(args[3]);
   observed(new java.net.http.HttpResponse<String>(){
    public int statusCode(){return status;}
    public java.net.http.HttpRequest request(){return null;}
    public java.util.Optional<java.net.http.HttpResponse<String>> previousResponse(){return java.util.Optional.empty();}
    public java.net.http.HttpHeaders headers(){return java.net.http.HttpHeaders.of(java.util.Map.of("Content-Type",java.util.List.of(args.length>4?args[4]:"application/json"),"Set-Cookie",java.util.List.of("secret-canary-cookie-token")),(a,b)->true);}
    public String body(){return "secret-canary-cookie-token";}
    public java.util.Optional<javax.net.ssl.SSLSession> sslSession(){return java.util.Optional.empty();}
    public java.net.URI uri(){return java.net.URI.create("https://private.invalid/?secret-canary-cookie-token");}
    public java.net.http.HttpClient.Version version(){return java.net.http.HttpClient.Version.HTTP_1_1;}
   });
   System.out.println("CONTRACT_PASS");
  }catch(Throwable error){failure(error);System.exit(1);}
 }
"""
        (cls.directory/'ProbeDiagnosticUnit.java').write_text('import java.sql.*;\npublic class ProbeDiagnosticUnit {\n'+helper+driver+'\n}')
        q=subprocess.run([javac,str(cls.directory/'ProbeDiagnosticUnit.java')],capture_output=True,text=True)
        if q.returncode:raise AssertionError(q.stderr)
    @classmethod
    def tearDownClass(cls):cls.temp.cleanup()
    def probe(self,stage='HTTP_HEALTH',method='GET',expected='200',actual='200',mime='application/json'):
        import subprocess
        q=subprocess.run([self.java,'-cp',str(self.directory),'ProbeDiagnosticUnit',stage,method,expected,actual,mime],capture_output=True,text=True,timeout=10)
        self.assertNotIn('secret-canary-cookie-token',q.stdout+q.stderr);return q
    def test_successful_authenticated_response_contract_sequence(self):
        for stage,expected,status in [('METADATA_ID_TOKEN','200','200'),('HTTP_HEALTH','200','200'),('HTTP_HOME','200','200'),('HTTP_ACCOUNT_DENIAL','401_OR_403','401'),('HTTP_STATIC_ASSET','200_NONEMPTY','200'),('HTTP_CSRF_DENIAL','403','403')]:
            q=self.probe(stage,'POST' if stage=='HTTP_CSRF_DENIAL' else 'GET',expected,status);self.assertEqual(q.returncode,0,q.stderr);self.assertIn('actual='+status,q.stderr)
    def test_invalid_login_is_observed_and_rejected(self):self.assertEqual(self.probe(actual='401').returncode,1)
    def test_expired_token_denied(self):self.assertIn('actual=401',self.probe(actual='401').stderr)
    def test_missing_authorization_denied(self):self.assertEqual(self.probe(actual='403').returncode,1)
    def test_wrong_service_identity_denied(self):self.assertIn('actual=403',self.probe(actual='403').stderr)
    def test_expected_csrf_rejection_passes(self):self.assertEqual(self.probe('HTTP_CSRF_DENIAL','POST','403','403').returncode,0)
    def test_incorrect_route_is_visible(self):self.assertIn('actual=404',self.probe(actual='404').stderr)
    def test_backend_500_is_not_success(self):self.assertEqual(self.probe(actual='500').returncode,1)
    def test_unexpected_redirect_or_auth_or_missing_status(self):
        for status in ['302','401','403','404']:self.assertEqual(self.probe(actual=status).returncode,1)
    def test_database_denial_reports_safe_sqlstate(self):self.assertIn('class=SQL_42501',self.probe('DATABASE_IDENTITY_TLS','SQL_READ','IDENTITY_TLS','sql').stderr)
    def test_timeout_mutation_is_uncertain_and_never_retried(self):
        q=self.probe('HTTP_CSRF_DENIAL','POST','403','timeout');self.assertIn('outcome=UNCERTAIN',q.stderr);self.assertIn('retry=NONE',q.stderr)
    def test_readonly_timeout_reports_failure_without_mutation(self):self.assertIn('mutating=false',self.probe(actual='timeout').stderr)
    def test_missing_diagnostics_rejected(self):self.assertNotEqual(self.probe('UNKNOWN').returncode,0)
    def test_sensitive_data_and_arbitrary_metadata_redacted(self):
        q=self.probe(mime='application/json-secret-canary-cookie-token');self.assertIn('type=OTHER',q.stderr);self.assertNotIn('Set-Cookie',q.stderr)
    def receipt(self):return {'url':self.mod['SERVICE_PARENT_URL'],'uid':'owned-original','deletionAcknowledged':True}
    def clean(self,parent,remove,receipt=None,url=None):
        events=[];self.mod['cleanup_service_binding']({'url':url or self.mod['SERVICE_PARENT_URL']},parent,remove,self.receipt() if receipt is None else receipt,events.append);return events
    def test_parent_service_deleted_before_cleanup(self):
        remove=unittest.mock.Mock();events=self.clean(lambda _:None,remove);remove.assert_not_called();self.assertEqual(events[0]['event'],'SERVICE_BINDING_PARENT_ALREADY_ABSENT')
    def test_unrelated_resource_404_not_masked(self):
        remove=unittest.mock.Mock();
        with self.assertRaises(ValueError):self.clean(lambda _:None,remove,url=self.mod['SERVICE_PARENT_URL']+'-unrelated')
        remove.assert_not_called()
    def test_incomplete_cleanup_is_error_and_original_404_retained(self):
        events=[];error=self.mod['ProtectedRequestFailure'](404)
        with self.assertRaises(self.mod['ProtectedRequestFailure']):self.mod['cleanup_service_binding']({'url':self.mod['SERVICE_PARENT_URL']},lambda _:{'uid':'owned-original'},unittest.mock.Mock(side_effect=error),self.receipt(),events.append)
        self.assertEqual(events[0]['httpStatus'],404)
    def test_resource_replacement_and_missing_ownership_refused(self):
        for receipt in [{},dict(self.receipt(),deletionAcknowledged=False)]:
            with self.assertRaises(ValueError):self.clean(lambda _:None,unittest.mock.Mock(),receipt=receipt)
        with self.assertRaises(ValueError):self.clean(lambda _:{'uid':'replacement'},unittest.mock.Mock())
    def test_service_binding_race_verified_absent_preserves_original(self):
        events=[];self.mod['cleanup_service_binding']({'url':self.mod['SERVICE_PARENT_URL']},unittest.mock.Mock(side_effect=[{'uid':'owned-original'},None]),unittest.mock.Mock(side_effect=self.mod['ProtectedRequestFailure'](404)),self.receipt(),events.append)
        self.assertEqual([e['event'] for e in events],['SERVICE_BINDING_REMOVAL_ERROR','SERVICE_BINDING_PARENT_REMOVAL_VERIFIED'])
    def test_service_403_is_never_absence(self):
        with self.assertRaises(self.mod['ProtectedRequestFailure']):self.clean(lambda _:{'uid':'owned-original'},unittest.mock.Mock(side_effect=self.mod['ProtectedRequestFailure'](403)))
    def test_no_unsafe_request_retry_or_credential_logging(self):
        java=self.mod['JAVA_SOURCE'];self.assertNotIn('printStackTrace',java);self.assertNotIn('getMessage()',java);self.assertIn('Redirect.NEVER',java);self.assertIn('X-CineNest-Probe-ID',java);self.assertNotIn('while(',java)


class OwnedServiceDeletion(unittest.TestCase):
    def setUp(self):
        import runpy
        self.m=runpy.run_path(str(Path(__file__).with_name('verify-cloud-connectivity.py')));self.receipt={'url':self.m['SERVICE_PARENT_URL'],'uid':'original','deletionAcknowledged':False};self.events=[]
    def delete(self,api,clock=lambda:100):return self.m['delete_owned_service'](self.receipt,api,self.events.append,200,clock=clock,sleep=lambda _:None)
    def test_exact_uid_etag_deleted_once_and_verified_absent(self):
        api=unittest.mock.Mock(side_effect=[{'uid':'original','etag':'a+/='},{'name':'approved-operation'},None]);self.assertEqual(self.delete(api),'ABSENT_VERIFIED');self.assertEqual(api.call_count,3);self.assertIn('?etag=a%2B%2F%3D',api.call_args_list[1].args[1]);self.assertTrue(self.receipt['deletionAcknowledged'])
    def test_replacement_refuses_delete(self):
        api=unittest.mock.Mock(return_value={'uid':'replacement','etag':'x'})
        with self.assertRaises(ValueError):self.delete(api)
        self.assertEqual(api.call_count,1)
    def test_uncertain_delete_not_replayed_and_original_preserved(self):
        api=unittest.mock.Mock(side_effect=[{'uid':'original','etag':'x'},TimeoutError(),None]);self.assertEqual(self.delete(api),'ABSENT_VERIFIED');self.assertEqual(sum(c.args[0]=='DELETE' for c in api.call_args_list),1);self.assertEqual(self.events[0]['event'],'SERVICE_DELETE_REQUEST_ERROR')
    def test_delete_403_is_not_absence(self):
        with self.assertRaises(self.m['ProtectedRequestFailure']):self.delete(unittest.mock.Mock(side_effect=[{'uid':'original','etag':'x'},self.m['ProtectedRequestFailure'](403)]))
    def test_missing_etag_fails_closed(self):
        api=unittest.mock.Mock(return_value={'uid':'original'})
        with self.assertRaises(ValueError):self.delete(api)
        self.assertEqual(api.call_count,1)
    def test_expired_deadline_prevents_any_request(self):
        api=unittest.mock.Mock()
        with self.assertRaises(TimeoutError):self.delete(api,clock=lambda:201)
        api.assert_not_called()
    def test_existing_absence_requires_original_receipt(self):
        api=unittest.mock.Mock(return_value=None);self.assertEqual(self.delete(api),'ABSENT_VERIFIED');self.assertFalse(any(c.args[0]=='DELETE' for c in api.call_args_list))
    def test_incomplete_deletion_is_not_success(self):
        times=iter([100,100,100,201]);api=unittest.mock.Mock(side_effect=[{'uid':'original','etag':'x'},{'name':'op'}])
        with self.assertRaises(TimeoutError):self.delete(api,clock=lambda:next(times))



class RetainedFlywayContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import runpy
        cls.m=runpy.run_path(str(Path(__file__).with_name('verify-cloud-connectivity.py')))
    def test_resource_proof_accepts_only_enforced_bounds(self):
        self.assertTrue(self.m['retained_resource_limits']('100000 100000','1073741824','0','128'))
        for cpu,mem,swap,pids in [('max 100000','1073741824','0','128'),('100001 100000','1073741824','0','128'),('100000 100000','1073741825','0','128'),('100000 100000','1073741824','1','128'),('100000 100000','1073741824','0','129'),('invalid','max','max','max')]:
            self.assertFalse(self.m['retained_resource_limits'](cpu,mem,swap,pids))
    def test_local_cli_is_inert_without_execute(self):
        launch=unittest.mock.Mock()
        with patch.dict(self.m['main'].__globals__,{'retained_local_launch':launch}):
            self.assertEqual(self.m['main'](['--qualify-retained-history','--evidence','/tmp/not-an-approved-session']),0)
        launch.assert_not_called()
    def test_missing_or_forged_local_authority_rejected(self):
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            e=Path(t);(e/'source-admission.requested.json').write_text('{}')
            with self.assertRaises(ValueError):self.m['retained_qualification_receipt'](e)
        with self.assertRaises(ValueError):self.m['retained_qualification_receipt']('relative-evidence')
    def test_local_worker_demands_actual_task_cgroup(self):
        import inspect
        source=inspect.getsource(self.m['retained_local_worker']);self.assertIn('pids.max',source);self.assertIn('memory.swap.max',source);self.assertIn("endswith('cinenest-retained-qualification-'+nonce+'.service')",source)
    def test_explicit_retained_mode_is_pinned_in_job(self):
        d=self.m['job_document']('MIGRATE','us-east1-docker.pkg.dev/'+self.m['PROJECT']+'/cinenest-runtime/diagnostics@sha256:'+'a'*64,dict.fromkeys(['runtimeUsername','runtimePassword','migrationPassword','databaseCa'],'1'))
        env=d['spec']['template']['spec']['template']['spec']['containers'][0]['env'];self.assertEqual([x['value'] for x in env if x['name']=='CINENEST_MIGRATION_EXPECTED_STATE'],['RETAINED_CANDIDATE'])
    def test_probe_mode_does_not_gain_migration_state_override(self):
        d=self.m['job_document']('PROBE','us-east1-docker.pkg.dev/'+self.m['PROJECT']+'/cinenest-runtime/diagnostics@sha256:'+'a'*64,dict.fromkeys(['runtimeUsername','runtimePassword','migrationPassword','databaseCa'],'1'),'https://cinenest-connectivity-qualification-approved.run.app')
        self.assertNotIn('CINENEST_MIGRATION_EXPECTED_STATE',str(d))
    def test_exact_fresh_gate_and_no_repair_baseline_or_clean(self):
        java=self.m['JAVA_SOURCE'];section=java[java.index(' static MigrationReport qualifyMigration('):]
        self.assertEqual(section.count('f.migrate()'),1);self.assertLess(section.index('if(!hasHistory){\n   stage("MIGRATION_FRESH_EXECUTE"'),section.index('f.migrate()'))
        for call in ['.repair(','.baseline(','.clean(']:self.assertNotIn(call,java)
        self.assertIn('c.setReadOnly(true)',section);self.assertIn('TRANSACTION_REPEATABLE_READ',section);self.assertIn('c.rollback()',section)
    def test_artifacts_are_checked_before_migration_and_post_sql_is_pinned(self):
        java=self.m['JAVA_SOURCE'];s=java[java.index(' static MigrationReport qualifyMigration('):];self.assertLess(s.index('verifyMigrationArtifacts(root)'),s.index('f.migrate()'));self.assertLess(s.index('postBytes'),s.index('f.migrate()'));self.assertIn(self.m['SQL00_ACTOR_FILES']['02-post-migration-runtime-grants.sql.proposed'],s)
    def test_expected_history_is_closed_and_versioned(self):
        java=self.m['JAVA_SOURCE'];self.assertIn('rank!=44',java);self.assertIn('getState()!=org.flywaydb.core.api.MigrationState.SUCCESS',java);self.assertIn('getAppliedChecksum().equals(migration.getResolvedChecksum())',java);self.assertIn('expectedVersions.get(rank-1)',java);self.assertIn('f.validate()',java)
    def test_schema_signature_covers_required_objects_and_ownership(self):
        java=self.m['JAVA_SOURCE']
        for token in ['pg_get_constraintdef','pg_get_indexdef','pg_get_triggerdef','pg_get_functiondef','pg_default_acl','pg_policy','relrowsecurity','nspowner','seqcycle']:self.assertIn(token,java)
        self.assertIn('SCHEMA_DRIFT',java);self.assertIn('SCHEMA_EXPECTATION',java)
    def test_retained_and_fresh_reports_cannot_conflate_counts(self):
        java=self.m['JAVA_SOURCE'];self.assertIn('int executed=0',java);self.assertIn('RETAINED_HISTORY_VERIFIED',java);self.assertIn('FRESH_HISTORY_VERIFIED',java);self.assertIn('MIGRATION_QUALIFICATION:',java)
    def test_diagnostic_fixture_is_not_a_production_entrypoint(self):
        import inspect
        source=inspect.getsource(self.m['retained_build_image']);self.assertIn("classes.glob('CinenestConnectivityProbe*.class')",source);self.assertIn("'LocalQualificationDriver' in name",source);self.assertIn("'root.crt' in name",source)
    def test_empty_schema_expectation_cannot_prepare_an_image_context(self):
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            target=Path(t)/'must-not-be-created'
            with patch.dict(self.m['prepare_context'].__globals__,{'RETAINED_SCHEMA_SHA256':'PENDING_TRUSTED_LOCAL_BASELINE'}):
                with self.assertRaises(ValueError):self.m['prepare_context'](target,Path(t),Path(t))
            self.assertFalse(target.exists())
    def test_original_diagnostics_and_transport_security_preserved(self):
        java=self.m['JAVA_SOURCE']
        for token in ['sslmode=verify-full','Redirect.NEVER','X-CineNest-Probe-ID','HTTP_CSRF_DENIAL','expected=','actual=','retry=NONE']:self.assertIn(token,java)
        for bad in ['printStackTrace','getMessage()','sslmode=require']:self.assertNotIn(bad,java)
    def test_builder_is_offline_pinned_nonroot_and_capped(self):
        import inspect
        source=inspect.getsource(self.m['retained_build_image']);self.assertIn("'User':'10001:10001'",source);self.assertIn('retained_resource_limits',source);self.assertIn('base[\'Id\']',source);self.assertNotIn("'push'",source);self.assertNotIn("'pull'",source)
    def test_session_window_never_resets_or_adds_cloud_authority(self):
        import inspect
        source=inspect.getsource(self.m['retained_local_launch']);self.assertIn("marker.open('x')",source);self.assertIn("'cloudSession':False",source);self.assertIn("RuntimeMaxSec=1700",source);self.assertIn('retained_parent_cleanup(E)',source)


class RetainedRecoveryRegressions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import runpy
        cls.m=runpy.run_path(str(Path(__file__).with_name('verify-cloud-connectivity.py')))
    def test_flyway_connections_finish_before_snapshot_connection(self):
        java=self.m['JAVA_SOURCE'];s=java[java.index(' static MigrationReport qualifyMigration('):]
        self.assertLess(s.index('var resolved=resolvedHistory(f)'),s.index('try(var c=f.getConfiguration().getDataSource().getConnection())'))
        history=java[java.index(' static void verifyExactHistory'):java.index(' static org.flywaydb.core.api.MigrationInfo[] resolvedHistory')]
        self.assertNotIn('f.info()',history);self.assertNotIn('f.validate()',history);self.assertIn('pinned.getResolvedChecksum()',history);self.assertIn('pinned.getDescription()',history)
    def test_actual_elapsed_time_is_checked_against_approved_window(self):
        check=self.m['retained_elapsed_within_budget']
        for value in [0,95.46,900]:self.assertTrue(check(value,900))
        for value in [-1,900.01,1800,float('nan'),float('inf')]:self.assertFalse(check(value,900))
        self.assertTrue(check(1800,1800));self.assertFalse(check(1800.01,1800));self.assertFalse(check(1,3600))
    def test_oci_index_cannot_be_confused_with_image_config(self):
        import io,tarfile,json,hashlib
        root='sha256:b7528962e65d43064d8a8b67ba175367896bc948363ea2d3fcd7f10d34e1f048'
        base={'Id':root,'Architecture':'amd64','Os':'linux','RootFS':{'Layers':['sha256:'+'a'*64]}}
        config=json.dumps({'rootfs':{'diff_ids':base['RootFS']['Layers']}}).encode();configsha='sha256:'+hashlib.sha256(config).hexdigest()
        platform=json.dumps({'config':{'digest':configsha}}).encode();platformsha='sha256:'+hashlib.sha256(platform).hexdigest()
        index=json.dumps({'manifests':[{'digest':platformsha,'platform':{'architecture':'amd64','os':'linux'}}]}).encode()
        contents={root:index,platformsha:platform,configsha:config}
        class Archive:
            def extractfile(self,path):return io.BytesIO(contents['sha256:'+path.rsplit('/',1)[1]])
        # A fabricated index cannot pass even when config/platform are internally valid.
        with self.assertRaisesRegex(ValueError,'OCI blob mismatch'):self.m['retained_verify_oci_base'](Archive(),base,{'Config':'blobs/sha256/'+configsha[7:]})
    def test_local_continuation_preserves_original_deadline(self):
        import inspect
        source=inspect.getsource(self.m['retained_local_launch']);self.assertIn("state['startedEpoch']+retained_local_seconds(E)",source);self.assertIn('remaining-90',source);self.assertIn("snapshot.open('xb')",source)
    def test_client_cid_file_is_unique_across_failed_continuations(self):
        import inspect
        source=inspect.getsource(self.m['retained_local_worker']);self.assertIn('client_nonce=uuid.uuid4().hex[:12]',source);self.assertIn("cidfile=task/('java-'+client_nonce+'.cid')",source)


class RetainedReplayObjectStores(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import runpy
        cls.v=runpy.run_path(str(Path(__file__).parents[1]/'knowledge/execution/validate_execution.py'))
    def test_deep_real_shared_clone_chain_keeps_direct_root_objects(self):
        import tempfile,subprocess,os
        with tempfile.TemporaryDirectory(prefix='cinenest-replay-object-unit-') as tmp:
            root=Path(tmp)/'root';env=dict(os.environ);env.pop('GIT_ALTERNATE_OBJECT_DIRECTORIES',None)
            def git(args,environment=env):
                q=subprocess.run(['git',*args],env=environment,capture_output=True,text=True)
                self.assertEqual(q.returncode,0,q.stderr)
                if 'nesting too deep' in q.stderr:print('OBSERVED Git alternate-depth warning;direct-root object verification must still pass')
                return q.stdout.strip()
            git(['init','--quiet',str(root)]);git(['-C',str(root),'-c','user.name=SyntheticTest','-c','user.email=synthetic@example.invalid','-c','commit.gpgSign=false','-c','core.hooksPath=/dev/null','commit','--quiet','--allow-empty','-m','SYNTHETIC_TEST_ONLY'])
            head=git(['-C',str(root),'rev-parse','HEAD']);direct=self.v['retained_replay_environment'](root/'.git',env);previous=root
            for i in range(9):
                target=Path(tmp)/('replay-'+str(i));git(['clone','--quiet','--shared','--no-checkout','--',str(previous),str(target)],direct);git(['-C',str(target),'checkout','--quiet','--detach',head],direct)
                direct=self.v['retained_replay_environment'](target/'.git',direct);self.assertEqual(direct['GIT_ALTERNATE_OBJECT_DIRECTORIES'].split(os.pathsep)[0],str((root/'.git/objects').resolve()));previous=target
            self.assertEqual(git(['-C',str(previous),'rev-parse','HEAD'],direct),head);git(['-C',str(previous),'cat-file','-e',head+'^{commit}'],direct)
            # Reproduce the original fatal condition with no direct-root environment.
            failed=False;previous=root
            for i in range(12):
                target=Path(tmp)/('unfixed-'+str(i));q=subprocess.run(['git','clone','--quiet','--shared','--no-checkout','--',str(previous),str(target)],env=env,capture_output=True,text=True)
                if q.returncode:
                    self.assertIn('nesting too deep',q.stderr);failed=True;break
                previous=target
            self.assertTrue(failed,'Expected original deep-alternate failure was not reproduced')
    def test_missing_or_relative_object_stores_are_refused_without_global_changes(self):
        import tempfile,os
        snapshot=dict(os.environ)
        with tempfile.TemporaryDirectory() as tmp:
            common=Path(tmp)/'.git';(common/'objects').mkdir(parents=True)
            for value in ['relative/store',str(Path(tmp)/'missing')]:
                with self.assertRaises(ValueError):self.v['retained_replay_environment'](common,{'GIT_ALTERNATE_OBJECT_DIRECTORIES':value})
            with self.assertRaises(ValueError):self.v['retained_replay_environment'](Path(tmp)/'missing',{})
        self.assertEqual(dict(os.environ),snapshot)


class DockerOriginalExclusion(unittest.TestCase):
    def assets(self):
        return ['/app/public/cinema/'+a+'-'+str(w)+'.webp'
                for a in ('hero','violet','blue','amber','recliners') for w in (480,960,1672)]
    def test_all_responsive_assets_are_accepted(self):
        self.assertTrue(m.validate_frontend_runtime_files(self.assets()+['/app/server.js']))
    def test_each_original_is_refused(self):
        for asset in ('hero','violet','blue','amber','recliners'):
            with self.subTest(asset=asset),self.assertRaises(ValueError):
                m.validate_frontend_runtime_files(self.assets()+['/app/public/cinema/sources/'+asset+'.png'])
    def test_nested_original_directory_is_refused(self):
        with self.assertRaises(ValueError):m.validate_frontend_runtime_files(self.assets()+['/app/nested/public/cinema/sources/original.png'])
    def test_every_missing_variant_is_refused(self):
        for path in self.assets():
            with self.subTest(path=path),self.assertRaises(ValueError):
                m.validate_frontend_runtime_files([p for p in self.assets() if p!=path])
    def test_relative_and_traversal_inventory_is_refused(self):
        for path in ['public/cinema/hero.png','/app/public/../sources/hero.png']:
            with self.subTest(path=path),self.assertRaises(ValueError):m.validate_frontend_runtime_files(self.assets()+[path])
    def test_context_exclusion_preserves_default_deny_and_security_rules(self):
        rules=(m.ROOT/'.dockerignore').read_text().splitlines()
        self.assertEqual(rules[-1],'frontend/public/cinema/sources/')
        self.assertEqual(next(x for x in rules if x and not x.startswith('#')),'**')
        for rule in ['**/.env*','**/.git','**/.cache','**/node_modules','**/.next','**/target','**/*.pem','**/*.key','**/tests','**/src/test']:
            self.assertIn(rule,rules)
        self.assertFalse(any(x.startswith('!frontend/public/cinema/sources') for x in rules))


class DockerCleanupReplayHandoff(unittest.TestCase):
    def run_entry(self, prepare_error=None, control_error=None):
        import ast, types
        from unittest.mock import Mock
        source=m.ROOT/'knowledge/execution/validate_execution.py'
        node=next(n for n in ast.parse(source.read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='CLEANUP_main')
        events=[]
        def prepare():
            events.append('prepare')
            if prepare_error:raise prepare_error
            return 'PREPARED_VERIFIED'
        def controls():
            events.append('controls')
            if control_error:raise control_error
        def git(*args,**kwargs):
            events.append('git')
            raise RuntimeError('stop-before-clone')
        ns={'CLEANUP_errors':lambda **kwargs:[], 'CLEANUP_negative_controls':lambda:None,
            'subprocess':types.SimpleNamespace(run=Mock(return_value=types.SimpleNamespace(returncode=0))),
            'R':m.ROOT,'v41_git':git,'TRUSTED_BANK_prepare_jdbc':prepare,'TRUSTED_BANK_jdbc_controls':controls}
        exec(compile(ast.Module(body=[node],type_ignores=[]),str(source),'exec'),ns)
        with patch.object(sys,'argv',['validator']):
            try:ns['CLEANUP_main']()
            except (ValueError,RuntimeError) as error:return events,str(error)
        self.fail('Replay entry unexpectedly returned')
    def test_verified_handoff_and_negative_controls_precede_clone(self):
        self.assertEqual(self.run_entry(),(['prepare','controls','git'],'stop-before-clone'))
    def test_missing_or_corrupt_artifact_stops_before_clone(self):
        for reason in ['missing pinned artifact','corrupt pinned artifact']:
            with self.subTest(reason=reason):
                self.assertEqual(self.run_entry(prepare_error=ValueError(reason)),(['prepare'],reason))
    def test_dependency_negative_control_failure_stops_before_clone(self):
        self.assertEqual(self.run_entry(control_error=ValueError('dependency refusal regression')),(['prepare','controls'],'dependency refusal regression'))


class CurrentSourceProductionRuntime(unittest.TestCase):
    def state(self):
        import copy,json
        state=copy.deepcopy(json.loads((m.ROOT/'knowledge/execution/status.json').read_text())['productionDeploymentSuccessor'])
        state['qualification']['offline']='PASS'
        state['runtime']['sessionsConsumed']=0  # Explicit unused-session model; actual registry is not modified.
        # Mock-only unused historical authority: bind the current fixture bytes so unrelated old one-use checks remain testable.
        import hashlib
        state['sqlAdmission']['fixtureSha256']=hashlib.sha256((m.ROOT/'backend/src/test/java/com/cinenest/CloudRunRuntimeIT.java').read_bytes()).hexdigest()
        state.pop('localCompletionAuthorization',None)
        state['qualification'].pop('firstLocalAttempt',None)
        return state
    def check(self,state=None,marker=False,guard=None,cpu='50000 100000',memory=str(1024**3),free=8*1024**3,version='2',ancestry=''):
        import json,types,runpy,shutil,os
        state=self.state() if state is None else state;original=Path.read_text;exists=Path.exists
        def read(path,*args,**kwargs):
            if path==m.ROOT/'knowledge/execution/status.json':return json.dumps({'productionDeploymentSuccessor':state})
            if str(path)=='/proc/self/cgroup':return '0::/owned'
            if str(path).endswith('/owned/cpu.max'):return cpu
            if str(path).endswith('/owned/memory.max'):return memory
            if str(path).endswith('/owned/pids.max'):return '256'
            return original(path,*args,**kwargs)
        def present(path):
            if path.parent==m.ROOT/'.cache' and path.name.startswith('cloud-run-session-'):return marker
            return exists(path)
        with patch.object(Path,'read_text',read),patch.object(Path,'exists',present),patch.dict(os.environ,{'DOCKER_HOST':'unix:///var/run/docker.sock'}),patch.object(runpy,'run_path',return_value={'DEPLOY_errors':lambda:guard or []}),patch.object(shutil,'disk_usage',return_value=types.SimpleNamespace(free=free)),patch.object(m,'docker',return_value=json.dumps(version)),patch.object(m,'call',return_value=ancestry):
            return m.current_source_preflight()
    def test_current_scoped_admission_preserves_one_session(self):
        self.assertEqual(self.check()['runtime']['sessionsAuthorized'],1)
    def test_missing_stale_consumed_or_expanded_authority_refused(self):
        import copy
        for group,key,value in [('authority','requestSha256','0'*64),('qualification','offline','NOT_RUN'),('runtime','sessionsConsumed',1),('runtime','sessionsAuthorized',2),('runtime','maximumSecondsIncludingCleanup',1801),('sqlAdmission','status','UNAPPROVED'),('sqlAdmission','fixtureSha256','0'*64)]:
            state=self.state();state[group][key]=value
            with self.subTest(group=group,key=key),self.assertRaises(RuntimeError):self.check(state)
        for key,value in [('status','BLOCKED'),('cloudSessions',1),('cloudMutations',True),('additionalSpending',1),('productionAuthorization','GO')]:
            state=self.state();state[key]=value
            with self.subTest(key=key),self.assertRaises(RuntimeError):self.check(state)
    def test_existing_marker_and_source_guard_failure_refused(self):
        with self.assertRaises(RuntimeError):self.check(marker=True)
        with self.assertRaises(RuntimeError):self.check(guard=['source mismatch'])
    def test_resource_security_and_ancestry_failures_are_not_bypassed(self):
        for kwargs in [dict(cpu='max 100000'),dict(cpu='100000 100000'),dict(memory='max'),dict(memory=str(2*1024**3)),dict(free=0),dict(version='1'),dict(ancestry='unexpected')]:
            with self.subTest(kwargs=kwargs),self.assertRaises(RuntimeError):self.check(**kwargs)
    def test_old_entrypoint_cannot_consume_new_session(self):
        with patch.object(sys,'argv',['runner','--execute']),patch.object(m,'_current_source_prior_entrypoint',return_value=7) as old,patch.object(m,'execute') as execute:
            self.assertEqual(m.runtime_artifact_entrypoint(),7);old.assert_called_once();execute.assert_not_called()
    def test_matrix_rejects_missing_skipped_duplicate_failed_and_not_run(self):
        results=[{'id':x,'status':'PASS'} for x in m.CURRENT_EXPECTED]
        self.assertTrue(m.complete_current(results));self.assertEqual(len(results),16)
        self.assertFalse(m.complete_current(results[:-1]));self.assertFalse(m.complete_current(results+[results[0]]))
        for status in ['SKIPPED','ERROR','FAIL','NOT_RUN']:
            changed=[dict(x) for x in results];changed[0]['status']=status;self.assertFalse(m.complete_current(changed))
    def test_production_template_is_explicit_unrendered_and_realm_separated(self):
        template=(m.ROOT/'deployment/cloud-run/production.template.yaml').read_text()
        for expected in ['__APPROVED_CUSTOMER_SERVICE__','__APPROVED_STAFF_SERVICE__','INSTANCE_CPU','NO_BACKGROUND_WORKERS','SPRING_PROFILES_ACTIVE','value: "production"','sslmode=verify-full','__PINNED_NUMERIC_VERSION__','__QUALIFIED_FRONTEND_IMAGE_AT_SHA256__','internal-and-cloud-load-balancing']:
            self.assertIn(expected,template)
        self.assertNotIn('allUsers',template);self.assertNotIn('versions/latest',template)
    def test_source_export_preserves_v48_and_frozen_sql_without_execution(self):
        import importlib.util
        spec=importlib.util.spec_from_file_location('current_connectivity',m.ROOT/'scripts/verify-cloud-connectivity.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        # The real current V49 tree must remain refused by this frozen V48 exporter.
        with self.assertRaisesRegex(ValueError,'Exact V48'):module.current_v48_artifact_inputs()
        glob=Path.glob;folder=m.ROOT/'backend/src/main/resources/db/migration'
        with patch.object(Path,'glob',lambda path,*a,**kw:iter(p for p in glob(path,*a,**kw) if p.name!='V49__durable_serverless_wakeups.sql') if path==folder else glob(path,*a,**kw)):
            result=module.current_v48_artifact_inputs()
        self.assertEqual(result['migrationCount'],47);self.assertEqual(result['schemaVersion'],'48');self.assertEqual(result['production'],'NONE');self.assertEqual(len(result['frozenHistoricalSqlSha256']),7)
        self.assertEqual(result['status'],'SOURCE_INPUTS_ONLY_NO_EXECUTION_AUTHORITY')
        with self.assertRaises(ValueError):module.current_v48_artifact_inputs(Path('relative'))


class BoundedTransportAndCompletion(unittest.TestCase):
    def event(self,command,code='ETIMEDOUT'):
        return {'command':['docker',*command],'exitCode':146,'stderr':'npm error code '+code+'\nnpm error network read failed'}
    def test_transport_classifier_rejects_integrity_auth_storage_memory_and_wrong_commands(self):
        command=['buildx','build','--builder','owned']
        for code in ['ETIMEDOUT','ECONNRESET','EAI_AGAIN']:
            self.assertEqual(m.transient_current_build_failure(command,self.event(command,code)),code)
        for code in ['EINTEGRITY','E403','ENOSPC','ENOMEM','EACCES']:
            self.assertIsNone(m.transient_current_build_failure(command,self.event(command,code)))
        event=self.event(command);event['stderr']+=' EINTEGRITY';self.assertIsNone(m.transient_current_build_failure(command,event))
        event=self.event(command);event['command']=['docker','buildx','build','other'];self.assertIsNone(m.transient_current_build_failure(command,event))
        event=self.event(command);event['timedOut']=True;self.assertIsNone(m.transient_current_build_failure(command,event))
    def test_one_transport_retry_preserves_identical_command_budget_and_deadline(self):
        import tempfile,json
        command=['buildx','build','--builder','owned'];calls=[];budget={'remaining':1}
        def invoke(*args,**kwargs):
            calls.append((args,kwargs))
            if len(calls)==1:m.TRACE.append(self.event(command));raise RuntimeError('transport failure')
            return 'BUILT'
        with tempfile.TemporaryDirectory() as root,patch.object(m,'TRACE',[]),patch.object(m.time,'monotonic',return_value=100),patch.object(m.time,'sleep'):
            self.assertEqual(m.current_build_with_retry(invoke,command,660,1000,budget,Path(root),'frontend'),'BUILT')
            self.assertEqual(calls[0],calls[1]);self.assertEqual(budget['remaining'],0)
            proof=json.loads((Path(root)/'frontend-transport-retry.json').read_text());self.assertFalse(proof['deadlineExtended']);self.assertFalse(proof['securityOrIntegrityOverrides'])
    def test_second_failure_and_cleanup_reserve_stop_without_rearming(self):
        import tempfile
        from unittest.mock import Mock
        command=['buildx','build','owned'];budget={'remaining':1}
        def fail(*args,**kwargs):m.TRACE.append(self.event(command));raise RuntimeError('still unavailable')
        with tempfile.TemporaryDirectory() as root,patch.object(m,'TRACE',[]),patch.object(m.time,'monotonic',return_value=100),patch.object(m.time,'sleep'):
            call=Mock(side_effect=fail)
            with self.assertRaises(RuntimeError):m.current_build_with_retry(call,command,660,1000,budget,root,'frontend')
            self.assertEqual(call.call_count,2);self.assertEqual(budget['remaining'],0)
            call.reset_mock()
            with self.assertRaises(RuntimeError):m.current_build_with_retry(call,command,660,1000,budget,root,'frontend')
            self.assertEqual(call.call_count,1)
        with tempfile.TemporaryDirectory() as root,patch.object(m,'TRACE',[]),patch.object(m.time,'monotonic',return_value=759):
            with self.assertRaises(RuntimeError):m.current_build_with_retry(fail,command,660,1000,{'remaining':1},root,'frontend')
            self.assertFalse((Path(root)/'frontend-transport-retry.json').exists())
    def test_build_log_capture_keeps_stderr_in_the_image_receipt(self):
        import subprocess
        done=subprocess.CompletedProcess(['docker','buildx','build'],0,'BUILD_STDOUT','BUILD_STDERR')
        with patch.object(m.subprocess,'run',return_value=done),patch.object(m,'TRACE',[]):
            self.assertEqual(m.call(['docker','buildx','build']),'BUILD_STDOUTBUILD_STDERR')
    def test_only_fully_qualified_explicit_outputs_can_be_retained(self):
        results=[{'id':x,'status':'PASS'} for x in m.CURRENT_EXPECTED];state={'localCompletionAuthorization':{'status':'APPROVED','retainFullyQualifiedImages':True}}
        self.assertTrue(m.retain_current_qualified_images(True,results,state));self.assertFalse(m.retain_current_qualified_images(False,results,state))
        self.assertFalse(m.retain_current_qualified_images(True,results[:-1],state));self.assertFalse(m.retain_current_qualified_images(True,results,{}))
        state['localCompletionAuthorization']['status']='REQUESTED_NOT_APPROVED';self.assertFalse(m.retain_current_qualified_images(True,results,state))
    def completion(self):
        state=CurrentSourceProductionRuntime().state();state['runtime']['sessionsConsumed']=1
        state['qualification']['firstLocalAttempt']={'cleanup':'PASS','runtimeReceiptSha256':'b'*64}
        state['localCompletionAuthorization']={'status':'APPROVED','source':'SYNTHETIC_UNIT_APPROVAL_ONLY','parentSourceRequestSha256':m.CURRENT_SOURCE_APPROVAL,'sessionsAuthorized':1,'sessionsConsumed':0,'maximumSecondsIncludingCleanup':900,'cloudSessions':0,'additionalSpending':0,'productionAuthorization':'NONE','previousRuntimeReceiptSha256':'b'*64,'requestSha256':'a'*64}
        return state
    def test_original_consumption_needs_explicit_distinct_completion_authority(self):
        state=self.completion();state.pop('localCompletionAuthorization')
        with self.assertRaises(RuntimeError):m.current_source_session(state)
        state=self.completion();self.assertEqual(m.current_source_session(state),{'requestSha256':'a'*64,'maximumSecondsIncludingCleanup':900})
        for key,value in [('status','REQUESTED_NOT_APPROVED'),('sessionsAuthorized',2),('sessionsConsumed',1),('maximumSecondsIncludingCleanup',901),('cloudSessions',1),('additionalSpending',1),('productionAuthorization','GO'),('previousRuntimeReceiptSha256','c'*64),('requestSha256',m.CURRENT_SOURCE_APPROVAL)]:
            state=self.completion();state['localCompletionAuthorization'][key]=value
            with self.subTest(key=key),self.assertRaises(RuntimeError):m.current_source_session(state)
    def test_previous_cleanup_and_consumed_history_cannot_be_erased(self):
        state=self.completion();state['qualification']['firstLocalAttempt']['cleanup']='ERROR'
        with self.assertRaises(RuntimeError):m.current_source_session(state)
        state=self.completion();state['runtime']['sessionsConsumed']=0
        with self.assertRaises(RuntimeError):m.current_source_session(state)
    def test_approved_completion_still_checks_its_own_one_use_marker(self):
        helper=CurrentSourceProductionRuntime();self.assertEqual(helper.check(self.completion())['runtime']['sessionsConsumed'],1)
        with self.assertRaises(RuntimeError):helper.check(self.completion(),marker=True)



class NativeFrontendBoundaries(unittest.TestCase):
    def guard(self, overrides=None):
        import os,shutil,subprocess
        node=shutil.which('node')
        self.assertIsNotNone(node,'Node required for actual image startup-guard checks')
        env={k:v for k,v in os.environ.items() if not k.startswith(('CINENEST_','K_'))}
        env.update(PORT='8080',HOSTNAME='0.0.0.0',K_SERVICE='cinenest-customer-frontend-qualification',K_REVISION='revision1',
                   CINENEST_FRONTEND_REALM='customer',CINENEST_ORIGIN_AUTH_MODE='CLOUD_RUN',
                   CINENEST_AUTH_ORIGIN='https://cinenest-customer-serverless-qualification-980464067041.us-east1.run.app',
                   CINENEST_ORIGIN_AUDIENCE='https://cinenest-customer-serverless-qualification-980464067041.us-east1.run.app',
                   CINENEST_ORIGIN_INVOKER='cn-run-customer-frontend@project-f903a5f6-f535-4016-aae.iam.gserviceaccount.com')
        for k,v in (overrides or {}).items():
            if v is None:env.pop(k,None)
            else:env[k]=v
        return subprocess.run([node,'--input-type=module','-e',m.frontend_startup_guard()],env=env,capture_output=True,text=True,timeout=5)

    def test_actual_customer_image_guard_allows_only_explicit_native_configuration(self):
        self.assertEqual(self.guard().returncode,0)
    def test_actual_staff_image_guard_uses_distinct_identity_and_target(self):
        realm='staff';origin='https://cinenest-staff-serverless-qualification-980464067041.us-east1.run.app'
        result=self.guard({'K_SERVICE':'cinenest-staff-frontend-qualification','CINENEST_FRONTEND_REALM':realm,
                          'CINENEST_AUTH_ORIGIN':origin,'CINENEST_ORIGIN_AUDIENCE':origin,
                          'CINENEST_ORIGIN_INVOKER':'cn-run-staff-frontend@project-f903a5f6-f535-4016-aae.iam.gserviceaccount.com'})
        self.assertEqual(result.returncode,0)
    def test_actual_image_guard_denies_drift_and_secret_safe_errors(self):
        cases=[{'CINENEST_ORIGIN_AUTH_MODE':None},{'CINENEST_AUTH_ORIGIN':'https://attacker.run.app'},
               {'CINENEST_AUTH_ORIGIN':'http://127.0.0.1:8081'},{'CINENEST_ORIGIN_AUDIENCE':'https://wrong.run.app'},
               {'CINENEST_FRONTEND_REALM':'staff'},{'K_SERVICE':'other'},{'K_REVISION':''},
               {'CINENEST_ORIGIN_INVOKER':'unapproved@test.invalid'},{'PORT':'80'},
               {'CINENEST_AUTH_ORIGIN':'https://secret@cinenest-customer-serverless-qualification-x.run.app'},
               {'CINENEST_AUTH_ORIGIN':'https://cinenest-customer-serverless-qualification-x.run.app?secret=private'}]
        for row in cases:
            with self.subTest(row=row):
                result=self.guard(row);self.assertNotEqual(result.returncode,0)
                self.assertEqual(result.stderr.strip(),'Cloud Run frontend configuration unavailable or denied')
                self.assertEqual(result.stdout,'')
    def test_retained_local_image_guard_still_allows_loopback_only(self):
        env={'K_SERVICE':None,'K_REVISION':None,'CINENEST_ORIGIN_AUTH_MODE':None,'CINENEST_AUTH_ORIGIN':'http://127.0.0.1:8081'}
        self.assertEqual(self.guard(env).returncode,0)
        env['CINENEST_AUTH_ORIGIN']='http://untrusted:8081'
        self.assertNotEqual(self.guard(env).returncode,0)
    def test_templates_preserve_native_event_driven_security_bounds(self):
        front=(m.ROOT/'deployment/cloud-run/frontend.template.yaml').read_text()
        back=(m.ROOT/'deployment/serverless/backend.template.yaml').read_text()
        self.assertEqual(front.count("minScale: '0'"),2)
        self.assertEqual(front.count("maxScale: '2'"),2)
        self.assertEqual(front.count("invoker-iam-disabled: 'false'"),2)
        self.assertIn('value: EVENT_DRIVEN',back)
        self.assertIn("minScale: '0'",back)
        self.assertNotIn('SIGNING_JWK',front)
        self.assertNotIn('neon_superuser',front+back)
    def test_native_staff_oidc_future_activation_requires_existing_configuration_contract(self):
        origin='https://cinenest-staff-serverless-qualification-980464067041.us-east1.run.app'
        env={'K_SERVICE':'cinenest-staff-frontend-qualification','CINENEST_FRONTEND_REALM':'staff',
             'CINENEST_AUTH_ORIGIN':origin,'CINENEST_ORIGIN_AUDIENCE':origin,
             'CINENEST_ORIGIN_INVOKER':'cn-run-staff-frontend@project-f903a5f6-f535-4016-aae.iam.gserviceaccount.com',
             'CINENEST_STAFF_OIDC_ENABLED':'true','CINENEST_STAFF_OIDC_MODE':'CONFIGURED',
             'CINENEST_STAFF_OIDC_APPROVAL_REF':'test-only-not-live-approval',
             'CINENEST_STAFF_AUTHORIZATION_URI':'https://accounts.google.com/o/oauth2/v2/auth'}
        self.assertEqual(self.guard(env).returncode,0)
        for patch in [{'CINENEST_STAFF_OIDC_APPROVAL_REF':None},{'CINENEST_STAFF_OIDC_MODE':'CONTRACT_TEST'},
                      {'CINENEST_STAFF_AUTHORIZATION_URI':'http://untrusted.test/auth'},
                      {'CINENEST_STAFF_AUTHORIZATION_URI':'https://secret@untrusted.test/auth'},
                      {'CINENEST_OTHER_ENABLED':'true'}]:
            with self.subTest(patch=patch):self.assertNotEqual(self.guard({**env,**patch}).returncode,0)
        self.assertNotEqual(self.guard({'CINENEST_STAFF_OIDC_ENABLED':'true',
                                      'CINENEST_STAFF_OIDC_MODE':'CONFIGURED',
                                      'CINENEST_STAFF_OIDC_APPROVAL_REF':'test-only-not-live-approval',
                                      'CINENEST_STAFF_AUTHORIZATION_URI':'https://accounts.google.com/o/oauth2/v2/auth'}).returncode,0)

    def test_native_cost_model_includes_email_backup_and_retained_infrastructure(self):
        import runpy
        cost=runpy.run_path(str(m.ROOT/'scripts/serverless-cost-model.py'))
        small=cost['estimate_native'](0);busy=cost['estimate_native'](300)
        self.assertGreater(busy['grossBeforeTaxUSD'],small['grossBeforeTaxUSD'])
        self.assertEqual(small['linesUSD']['cloudflare'],0)
        self.assertEqual(small['linesUSD']['email_input'],5)
        self.assertEqual(small['linesUSD']['retained_cloud_sql_psc_dns'],58.51)
        self.assertEqual(cost['estimate_native'](300,False)['grossBeforeTaxUSD'],10.20)
        self.assertEqual(small['status'],'UNMEASURED_PLANNING_ONLY')

class PortableFrontendGuard(unittest.TestCase):
    def test_startup_guard_bytes_are_unchanged(self):
        import hashlib
        raw=(m.frontend_startup_guard()+"await import('./server.js');\n").encode()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),'a65d4af292254c736b997a7860ce56ceb57d335d8f76d022fddc8553c6a575d9')
    def test_posix_shell_materializes_exact_guard_without_substitutions(self):
        import subprocess,tempfile,hashlib
        recipe=(m.ROOT/'frontend/Dockerfile').read_text();command='printf '+recipe.split('RUN printf ',1)[1].split('\nUSER ',1)[0]
        with tempfile.TemporaryDirectory() as folder:
            target=Path(folder)/'start.mjs'
            script=command.replace('/app/start.mjs',str(target)).rsplit(' && chown ',1)[0]
            result=subprocess.run(['/bin/sh','-c',script],capture_output=True,text=True,timeout=3)
            self.assertEqual(result.returncode,0);self.assertEqual(result.stdout,'');self.assertEqual(result.stderr,'')
            self.assertEqual(hashlib.sha256(target.read_bytes()).hexdigest(),'a65d4af292254c736b997a7860ce56ceb57d335d8f76d022fddc8553c6a575d9')
    def test_no_inline_heredoc_or_runtime_identity_change(self):
        recipe=(m.ROOT/'frontend/Dockerfile').read_text()
        self.assertNotIn("<<'JS'",recipe);self.assertIn('> /app/start.mjs && chown 10001:10001 /app/start.mjs',recipe)
        self.assertTrue(recipe.endswith('USER 10001:10001\nCMD ["node","start.mjs"]\n'));self.assertNotIn('# syntax=',recipe)
    def test_guard_extractor_rejects_drift_without_shell_execution(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);(root/'frontend').mkdir();(root/'frontend/Dockerfile').write_text("RUN printf '%s\\n' 'PRIVATE' > /app/start.mjs && chown 0:0 /app/start.mjs\nUSER 10001:10001\n")
            with patch.object(m,'ROOT',root):
                with self.assertRaisesRegex(ValueError,'recipe changed'):m.frontend_startup_guard()

if __name__=='__main__':unittest.main()
