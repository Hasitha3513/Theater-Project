#!/usr/bin/env python3
"""Offline staging package checks. Never builds, provisions, starts services or retrieves secrets."""
import hashlib
import json
import re
import sys
from pathlib import Path

NEW_PATHS = [
    'deployment/staging/backend.Dockerfile', 'deployment/staging/frontend.Dockerfile',
    'deployment/staging/backend-overlay/com/cinenest/staging/StagingBoundary.java',
    'deployment/staging/identity-overlay/com/cinenest/identity/internal/StagingAccountProvisioner.java',
    'deployment/staging/frontend-start.mjs', 'deployment/staging/customer.properties',
    'deployment/staging/bootstrap.sql', 'deployment/staging/customer.template.yaml',
    'scripts/verify-staging-package.py', 'scripts/test-staging-package.py',
    'frontend/tests/staging-customer-e2e.mjs']
POLLING = ['cinenest.pricing.publication-worker.enabled','cinenest.booking.worker.enabled',
    'cinenest.booking.extension-reservations.worker-enabled','cinenest.verification.worker-enabled',
    'cinenest.identity.customer.delivery-worker.enabled','cinenest.notifications.worker-enabled',
    'cinenest.bank.worker-enabled','cinenest.bank.ledger.worker-enabled',
    'cinenest.access.worker-enabled','cinenest.iot.worker-enabled']
FORBIDDEN = ['cinenest.deferred.enabled','cinenest.bank.ledger.enabled','cinenest.bank.trusted.enabled',
    'cinenest.verification.enabled','cinenest.notifications.enabled','cinenest.access.enabled',
    'cinenest.iot.enabled','cinenest.identity.customer.enabled','cinenest.identity.operational-enabled',
    'cinenest.identity.staff-oidc.enabled']
def properties(text):
    out={}
    for line in text.splitlines():
        if not line or line.startswith('#'): continue
        key,value=line.split('=',1)
        if key in out: raise ValueError('Duplicate staging property')
        out[key]=value
    return out
def configuration_errors(text):
    try:
        values=properties(text)
        errors=[f'Inactive flag drift: {k}' for k in POLLING+FORBIDDEN if values.get(k)!='false']
        required={'spring.flyway.enabled':'false','spring.flyway.clean-disabled':'true',
            'spring.sql.init.mode':'never','spring.datasource.hikari.maximum-pool-size':'2',
            'spring.datasource.hikari.minimum-idle':'0','spring.session.jdbc.cleanup-cron':'-',
            'cinenest.identity.enabled':'true','cinenest.identity.manual.enabled':'true',
            'cinenest.booking.holds.enabled':'true','cinenest.pricing.synthetic-quotes.enabled':'true'}
        errors += [f'Staging configuration drift: {k}' for k,v in required.items() if values.get(k)!=v]
        allowed={k for k,v in required.items() if v=='true'}|{'cinenest.bank.enabled'}
        errors += ['Unknown active staging feature: '+k for k,v in values.items()
            if k.startswith('cinenest.') and k.endswith(('.enabled','-enabled','.execution')) and v.lower()=='true' and k not in allowed]
        return errors
    except (ValueError,TypeError): return ['Malformed staging properties']
def package_errors(root):
    errors=[]
    for name in NEW_PATHS:
        p=root/name
        if p.is_symlink() or not p.is_file(): errors.append('Missing or linked admitted source: '+name)
    if errors:return errors
    read=lambda n:(root/n).read_text()
    errors+=configuration_errors(read('deployment/staging/customer.properties'))
    for name in ['backend/Dockerfile','frontend/Dockerfile']:
        if 'deployment/staging' in read(name):errors.append('Production image contaminated')
    backend=read(NEW_PATHS[0]);front=read(NEW_PATHS[1]);guard=read(NEW_PATHS[2]);enrollment=read(NEW_PATHS[3])
    if 'backend/src/test' in backend or re.search(r'(?m)^COPY\s+backend/?\s',backend):errors.append('Broad backend fixture copy')
    for token in ['backend-overlay/','identity-overlay/','PropertiesLauncher','com.cinenest.staging.StagingBoundary']:
        if token not in backend:errors.append('Staging backend entrypoint missing '+token)
    if 'staging-start.mjs' not in front:errors.append('Staging frontend guard missing')
    for token in ['sslmode=verify-full','cn_staging_runtime','rolconnlimit','pg_auth_members',
        'has_function_privilege','has_table_privilege',"'DELETE'","'TRUNCATE'","is_grantable='YES'",'permissionDigest(entries)','CINENEST_STAGING_GRANTS_SHA256','schema.validate()',
        'applied().length!=48','pending().length!=0','isBefore(expiry)','private, no-store']:
        if token not in guard:errors.append('Staging guard missing '+token)
    if '@RestController' in enrollment or 'readPassword' not in enrollment or 'identity.register(' not in enrollment or 'identity.verify(' not in enrollment:
        errors.append('Private Identity enrollment boundary missing')
    sql=read('deployment/staging/bootstrap.sql')
    if re.search(r'(?im)^\s*(?:DROP|TRUNCATE|GRANT|ALTER|CREATE)\s',sql):errors.append('Bootstrap DDL or privilege expansion')
    for forbidden in ['INSERT INTO cinenest_payments.incoming_credit','INSERT INTO cinenest_booking.booking','INSERT INTO cinenest_identity.access_grant']:
        if forbidden in sql:errors.append('Forbidden synthetic authority seed')
    template=read('deployment/staging/customer.template.yaml')
    for token,count in [("minScale: '0'",2),("maxScale: '2'",2),("cpu-throttling: 'true'",2),('containerConcurrency: 4',2)]:
        if template.count(token)!=count:errors.append('Staging resource limit drift '+token)
    if 'NOT DEPLOYABLE' not in template or 'REQUIRES_' not in template:errors.append('Unqualified template presented deployable')
    documents=template.split('---\n')
    if len(documents)!=2:errors.append('Exact two-service template missing')
    for document in documents:
        if document.count('volumeMounts:')!=1 or document.count('\n      volumes:')!=1 or 'path: staging-binding.properties' not in document or 'readOnly: true' not in document:
            errors.append('Per-service protected binding mount missing or duplicated')
    if 'setCleanupCron("-")' not in guard:errors.append('JDBC session polling not explicitly disabled')
    if "IS DISTINCT FROM 'SYNTHETIC_STAGING_ONLY'" not in sql or "b->>'expiresAt' IS NULL" not in sql:
        errors.append('Bootstrap missing-evidence guard is not fail-closed')
    return errors
def main():
    if sys.argv[1:]:print('FAIL offline package checker accepts no provider/deployment arguments');return 2
    root=Path(__file__).resolve().parents[1]
    errors=package_errors(root)
    if errors:print('\n'.join('FAIL '+e for e in errors));return 1
    print('PASS offline staging package boundaries; deployment, SQL and browser qualification NOT_RUN')
    print(json.dumps({n:hashlib.sha256((root/n).read_bytes()).hexdigest() for n in NEW_PATHS},sort_keys=True))
    return 0
if __name__=='__main__':raise SystemExit(main())
