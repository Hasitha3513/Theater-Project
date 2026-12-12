import test from 'node:test';import assert from 'node:assert/strict';
import {configuration,route,securityHeaders,loadSite} from './server.mjs';
const site=process.env.CINENEST_INFORMATION_SITE??new URL('./site',import.meta.url);
const now=Date.parse('2026-12-12T12:00:00Z');
const valid={K_SERVICE:'cinenest-public-information',K_REVISION:'synthetic-test-revision',GOOGLE_CLOUD_PROJECT:'project-f903a5f6-f535-4016-aae',PORT:'8080',CINENEST_INFORMATION_START:'2026-12-12T11:00:00Z',CINENEST_INFORMATION_EXPIRY:'2026-12-13T11:00:00Z'};
test('exact configuration',()=>assert.equal(configuration(valid,now).port,8080));
for(const [key,value] of [['K_SERVICE','other'],['K_REVISION',''],['GOOGLE_CLOUD_PROJECT','other'],['PORT','80'],['PORT','8080junk'],['CINENEST_INFORMATION_EXPIRY','2026-12-12T11:30:00Z'],['CINENEST_INFORMATION_EXPIRY','2026-12-14T11:00:00Z'],['CINENEST_INFORMATION_START','2026-12-12T13:00:00Z']])test('reject '+key+'='+value,()=>assert.throws(()=>configuration({...valid,[key]:value},now)));
for(const key of ['CINENEST_DB_PASSWORD','DATABASE_URL','CINENEST_AUTH_ORIGIN','GOOGLE_APPLICATION_CREDENTIALS','ACCESS_TOKEN','OIDC_ISSUER'])test('no runtime secret/backend '+key,()=>assert.throws(()=>configuration({...valid,[key]:'synthetic-forbidden'},now)));
const known=new Map([['/',{}],['/cinema/hero-960.webp',{}],['/_next/static/css/a.css',{}],['/robots.txt',{}]]);
for(const url of known.keys())test('public GET '+url,()=>assert.equal(route('GET',url,known).status,200));
for(const url of ['/admin','/admin/venues','/api/auth/login','/api/holds','/api/quotes','/rooms','/bookings','/bank','/refunds','/account','/.env','/server.mjs','/asset-manifest.json','//admin','/%61dmin','/../index.html','/;admin','/?next=/admin','/_next/static/a.js'])test('deny route '+url,()=>assert.equal(route('GET',url,known).status,404));
for(const method of ['POST','PUT','PATCH','DELETE','OPTIONS','TRACE'])test('no mutation '+method,()=>assert.equal(route(method,'/',known).status,405));
test('HEAD route',()=>assert.equal(route('HEAD','/',known).status,200));
test('expiry fails closed',()=>assert.equal(route('GET','/',known,true).status,410));
test('CSP denies scripts, connections and forms',()=>{for(const rule of ["script-src 'none'","connect-src 'none'","form-action 'none'","frame-ancestors 'none'"])assert.ok(securityHeaders['Content-Security-Policy'].includes(rule));});
test('asset manifest verified',()=>assert.ok(loadSite(site).has('/')));

test('expired service stays healthy to avoid restart churn',()=>assert.equal(route('GET','/healthz',known,true).status,200));
import fs from 'node:fs';import os from 'node:os';import path from 'node:path';
function damaged(change){const dir=fs.mkdtempSync(path.join(os.tmpdir(),'cinenest-information-negative-'));try{fs.cpSync(site,dir,{recursive:true});change(dir);assert.throws(()=>loadSite(dir));}finally{fs.rmSync(dir,{recursive:true,force:true});}}
test('altered HTML rejected',()=>damaged(d=>fs.appendFileSync(path.join(d,'index.html'),'tampered')));
test('unknown asset path rejected',()=>damaged(d=>{const p=path.join(d,'asset-manifest.json');const m=JSON.parse(fs.readFileSync(p));m['/private.json']={file:'private.json',sha256:'0'.repeat(64)};fs.writeFileSync(p,JSON.stringify(m));}));
test('path traversal rejected',()=>damaged(d=>{const p=path.join(d,'asset-manifest.json');const m=JSON.parse(fs.readFileSync(p));m['/index.html'].file='../index.html';fs.writeFileSync(p,JSON.stringify(m));}));
test('symlink asset rejected',()=>damaged(d=>{const p=path.join(d,'index.html');fs.renameSync(p,path.join(d,'original.html'));fs.symlinkSync('original.html',p);}));
test('oversized asset rejected',()=>damaged(d=>fs.writeFileSync(path.join(d,'index.html'),Buffer.alloc(524289))));
test('missing required asset rejected',()=>damaged(d=>{const p=path.join(d,'asset-manifest.json');const m=JSON.parse(fs.readFileSync(p));delete m['/robots.txt'];fs.writeFileSync(p,JSON.stringify(m));}));
