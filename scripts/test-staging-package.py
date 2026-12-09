#!/usr/bin/env python3
"""Focused offline negative controls. No sockets, provider requests, database or application startup."""
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import os
from xml.etree import ElementTree
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('staging_package',ROOT/'scripts/verify-staging-package.py')
policy=importlib.util.module_from_spec(spec);spec.loader.exec_module(policy)
class StagingPackageTests(unittest.TestCase):
    def test_package(self):self.assertEqual([],policy.package_errors(ROOT))
    def test_polling_and_side_effects(self):
        original=(ROOT/'deployment/staging/customer.properties').read_text()
        for flag in policy.POLLING+policy.FORBIDDEN:
            with self.subTest(flag=flag):self.assertTrue(policy.configuration_errors(original.replace(flag+'=false',flag+'=true')))
    def test_pool_flyway_and_duplicate_refusal(self):
        text=(ROOT/'deployment/staging/customer.properties').read_text()
        for key,value in [('spring.datasource.hikari.maximum-pool-size','3'),('spring.flyway.enabled','true'),('spring.sql.init.mode','always')]:
            with self.subTest(key=key):
                lines=[key+'='+value if row.startswith(key+'=') else row for row in text.splitlines()]
                self.assertTrue(policy.configuration_errors('\n'.join(lines)))
        self.assertTrue(policy.configuration_errors(text+'\ncinenest.deferred.enabled=true\n'))
        self.assertTrue(policy.configuration_errors(text+'\ncinenest.unknown.execution=true\n'))
    def test_source_and_template_negative_controls(self):
        # Only admitted source bytes copied; the genuine repository is never modified by negative controls.
        with tempfile.TemporaryDirectory(prefix='cinenest-staging-controls-') as tmp:
            root=Path(tmp)
            for name in policy.NEW_PATHS+['backend/Dockerfile','frontend/Dockerfile']:
                target=root/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/name,target)
            for name,old,new in [('deployment/staging/customer.template.yaml',"minScale: '0'","minScale: '1'"),
                ('deployment/staging/bootstrap.sql','COMMIT;','GRANT ALL ON ALL TABLES IN SCHEMA public TO PUBLIC;\nCOMMIT;'),
                ('backend/Dockerfile','COPY backend/src/main src/main','COPY deployment/staging/backend-overlay/ src/main/java/')]:
                p=root/name;before=p.read_text();p.write_text(before.replace(old,new));self.assertTrue(policy.package_errors(root));p.write_text(before)
            p=root/policy.NEW_PATHS[3];p.unlink();self.assertTrue(policy.package_errors(root))
    def test_frontend_route_and_configuration_guards(self):
        node=shutil.which('node')
        self.assertIsNotNone(node,'Existing approved Node runtime required; never download a substitute')
        module=(ROOT/'deployment/staging/frontend-start.mjs').as_uri()
        script='''import assert from 'node:assert/strict';
import {configuration,routeAllowed} from MODULE;
const e={GOOGLE_CLOUD_PROJECT:'project-f903a5f6-f535-4016-aae',K_SERVICE:'cinenest-customer-frontend-qualification',K_REVISION:'offline-test',CINENEST_FRONTEND_REALM:'customer',CINENEST_ORIGIN_AUTH_MODE:'CLOUD_RUN',CINENEST_ORIGIN_AUDIENCE:'https://cinenest-customer-serverless-qualification-test.run.app',CINENEST_AUTH_ORIGIN:'https://cinenest-customer-serverless-qualification-test.run.app',CINENEST_STAGING_PUBLIC_ORIGIN:'https://cinenest-customer-frontend-qualification-test.run.app',CINENEST_ORIGIN_INVOKER:'cn-run-customer-frontend@project-f903a5f6-f535-4016-aae.iam.gserviceaccount.com',CINENEST_STAGING_EXPIRY:'2030-01-01T00:00:00Z',CINENEST_STAGING_APPROVAL_REF:'SYNTHETIC_OFFLINE_TEST_NOT_AUTHORITY',PORT:'8080'};
assert.equal(configuration(e,0).port,8080);
for(const [key,value] of Object.entries({GOOGLE_CLOUD_PROJECT:'foreign',K_SERVICE:'staff',CINENEST_FRONTEND_REALM:'staff',CINENEST_ORIGIN_AUDIENCE:'https://foreign.run.app',CINENEST_STAGING_EXPIRY:'invalid',CINENEST_ORIGIN_AUTH_MODE:'NONE',CINENEST_STAFF_OIDC_ENABLED:'true',PORT:'8082'}))assert.throws(()=>configuration({...e,[key]:value},0));
assert.throws(()=>configuration(e,Date.parse(e.CINENEST_STAGING_EXPIRY)));
const id='20000000-0000-4000-8000-000000000002';
for(const path of ['/api/auth/login','/api/session/logout','/api/holds',`/api/holds/${id}/release`,'/api/quotes',`/api/quotes/${id}/accept`])assert.equal(routeAllowed('POST',path),true,path);
for(const path of ['/api/auth/csrf','/api/session/csrf','/api/accounts/me','/api/catalog/venues','/api/catalog/rooms',`/api/catalog/rooms/${id}`,`/api/venues/${id}/packages`,`/api/rooms/${id}/availability/calendar`,'/api/bank/requests',`/api/bank/requests/${id}`])assert.equal(routeAllowed('GET',path),true,path);
for(const path of ['/admin','/api/admin/venues/x','/%61dmin','/../admin','//evil','/api/auth/registrations','/api/auth/email-verifications','/api/auth/recoveries','/api/auth/google/status','/api/bank/requests','/api/bank/credits','/api/verification/requests','/api/iot/commands'])assert.equal(routeAllowed('POST',path),false,path);
for(const path of ['/admin','/admin/login','/%61dmin','/api/admin/venues/x','/api/auth/google/status'])assert.equal(routeAllowed('GET',path),false,path);
console.log('PASS synthetic frontend configuration and route negative controls; no listener/provider started');
'''.replace('MODULE',json.dumps(module))
        result=subprocess.run([node,'--input-type=module','-e',script],capture_output=True,text=True,timeout=30)
        self.assertEqual(0,result.returncode,result.stderr)
    def test_e2e_not_an_implicit_execution_launcher(self):
        node=shutil.which('node');self.assertIsNotNone(node)
        result=subprocess.run([node,str(ROOT/'frontend/tests/staging-customer-e2e.mjs')],capture_output=True,text=True,timeout=10)
        self.assertNotEqual(0,result.returncode);self.assertIn('Separate staging execution authority required',result.stderr)
    def test_actual_java_overlay_compilation_and_security(self):
        supplied=os.environ.get('CINENEST_STAGING_TEST_CLASSPATH_FILE')
        if supplied:
            classpath=Path(supplied).read_text().strip()
        else:
            reports=sorted((ROOT/'backend/target/surefire-reports').glob('TEST-*.xml'))
            self.assertTrue(reports,'Existing required Foundation reports/classpath needed; no dependency download is permitted')
            values=[x.get('value') for x in ElementTree.parse(reports[0]).findall('.//property') if x.get('name')=='java.class.path']
            self.assertEqual(1,len(values));classpath=values[0]
        jars=[p for p in classpath.split(os.pathsep) if p.endswith('.jar')]
        self.assertTrue(jars);self.assertTrue(all(Path(p).is_file() for p in jars))
        # Compile the genuine unchanged main sources plus the two admitted overlays, no src/test fixtures.
        with tempfile.TemporaryDirectory(prefix='cinenest-staging-java-') as tmp:
            root=Path(tmp);classes=root/'classes';sources=sorted((ROOT/'backend/src/main/java').rglob('*.java'))
            sources+=sorted((ROOT/'deployment/staging/backend-overlay').rglob('*.java'))
            sources+=sorted((ROOT/'deployment/staging/identity-overlay').rglob('*.java'))
            args=root/'sources.args';args.write_text('\n'.join(json.dumps(str(p)) for p in sources))
            cp=os.pathsep.join(jars)
            compiled=subprocess.run(['javac','--release','25','-proc:none','-encoding','UTF-8','-cp',cp,'-d',str(classes),'@'+str(args)],capture_output=True,text=True,timeout=120)
            self.assertEqual(0,compiled.returncode,compiled.stderr)
            probe=root/'StagingProbe.java';probe.write_text('''import com.cinenest.staging.StagingBoundary;import java.util.*;
public class StagingProbe {
 static int checked;
 static void require(boolean result){checked++;if(!result)throw new AssertionError("Staging negative control failed");}
 public static void main(String[] args){
  String id="20000000-0000-4000-8000-000000000002";
  for(String path:List.of("/api/auth/login","/api/session/logout","/api/holds","/api/holds/"+id+"/release","/api/quotes"))require(StagingBoundary.allowed("POST",path));
  for(String path:List.of("/api/catalog/venues","/api/catalog/rooms","/api/venues/"+id+"/packages","/api/rooms/"+id+"/availability/calendar","/api/bank/requests/"+id))require(StagingBoundary.allowed("GET",path));
  for(String path:List.of("/api/admin/venues/x","/api/auth/registrations","/api/auth/recoveries","/api/bank/requests","/api/bank/credits","/api/verification/requests","/api/iot/commands","/%61dmin"))require(!StagingBoundary.allowed("POST",path));
  String url="jdbc:postgresql://stage.example.invalid:5432/cinenest_staging_test?sslmode=verify-full&sslrootcert=/secrets/staging-db-ca";
  StagingBoundary.databaseAddress(url,"cn_staging_runtime","stage.example.invalid","cinenest_staging_test");checked++;
  for(String invalid:List.of(url.replace("verify-full","require"),url.replace("stage.example.invalid","foreign.example.invalid"),url+"&password=FORBIDDEN_SYNTHETIC",url.replace("cinenest_staging_test","neondb"))){boolean denied=false;try{StagingBoundary.databaseAddress(invalid,"cn_staging_runtime","stage.example.invalid","cinenest_staging_test");}catch(IllegalStateException e){denied=true;}require(denied);}
  for(String user:List.of("neondb_owner","postgres","cn_staging_migrator")){boolean denied=false;try{StagingBoundary.databaseAddress(url,user,"stage.example.invalid","cinenest_staging_test");}catch(IllegalStateException e){denied=true;}require(denied);}
  String good=StagingBoundary.permissionDigest(List.of("COLUMN|cinenest_identity|http_session|session_id|SELECT"));
  for(String privilege:List.of("DELETE","TRUNCATE","TRIGGER","MAINTAIN"))require(!good.equals(StagingBoundary.permissionDigest(List.of("COLUMN|cinenest_identity|http_session|session_id|SELECT","TABLE|cinenest_identity|http_session|"+privilege))));
  require(StagingBoundary.permissionDigest(List.of("a","b")).equals(StagingBoundary.permissionDigest(List.of("b","a"))));
  System.out.println("PASS "+checked+" actual Java staging boundary assertions; no Spring/DB/provider startup");
 }
}''')
            full=os.pathsep.join([str(classes),cp])
            compiled=subprocess.run(['javac','--release','25','-cp',full,'-d',str(classes),str(probe)],capture_output=True,text=True,timeout=30)
            self.assertEqual(0,compiled.returncode,compiled.stderr)
            result=subprocess.run(['java','-cp',full,'StagingProbe'],capture_output=True,text=True,timeout=30)
            self.assertEqual(0,result.returncode,result.stderr);self.assertIn('PASS 31 actual Java',result.stdout)
if __name__=='__main__':unittest.main()
