import http from 'node:http';
import {fork} from 'node:child_process';
import {pathToFileURL} from 'node:url';
import fs from 'node:fs';
import {createHash} from 'node:crypto';

const project='project-f903a5f6-f535-4016-aae';
function origin(value,prefix) {
  const u=new URL(value);
  if(u.protocol!=='https:'||u.port||u.username||u.password||u.pathname!=='/'||u.search||u.hash
    ||!u.hostname.startsWith(prefix)||!/^cinenest-[a-z0-9.-]+\.run\.app$/.test(u.hostname)||value!==u.origin) throw Error('STAGING_DENIED');
  return u;
}
export function configuration(e,now=Date.now()) {
  const front=origin(e.CINENEST_STAGING_PUBLIC_ORIGIN,'cinenest-customer-frontend-qualification-');
  const back=origin(e.CINENEST_AUTH_ORIGIN,'cinenest-customer-serverless-qualification-');
  const expiry=Date.parse(e.CINENEST_STAGING_EXPIRY);
  if(!Number.isFinite(expiry)||now>=expiry||e.GOOGLE_CLOUD_PROJECT!==project
    ||e.K_SERVICE!=='cinenest-customer-frontend-qualification'||!e.K_REVISION
    ||e.CINENEST_FRONTEND_REALM!=='customer'||e.CINENEST_ORIGIN_AUTH_MODE!=='CLOUD_RUN'
    ||e.CINENEST_ORIGIN_AUDIENCE!==back.origin
    ||e.CINENEST_ORIGIN_INVOKER!==`cn-run-customer-frontend@${project}.iam.gserviceaccount.com`
    ||!/^[A-Za-z0-9._:/-]{1,160}$/.test(e.CINENEST_STAGING_APPROVAL_REF??'')
    ||!/^\d{4,5}$/.test(e.PORT??'')||Number(e.PORT)<1024||Number(e.PORT)>65535||e.PORT==='8082') throw Error('STAGING_DENIED');
  for(const [key,value] of Object.entries(e))
    if(/^CINENEST_.*_(?:ENABLED|EXECUTION)$/.test(key)&&String(value).toLowerCase()==='true') throw Error('STAGING_DENIED');
  return Object.freeze({front:front.origin,back:back.origin,host:front.host,expiry,port:Number(e.PORT)});
}
export function routeAllowed(method,target) {
  if(!target.startsWith('/')||target.startsWith('//')||/[\\\r\n]/.test(target))return false;
  const raw=target.split('?',1)[0];
  if(raw.includes('%')||raw.includes(';')||raw.split('/').includes('..')) return false;
  if(/^\/(?:admin|api\/admin|oauth2|login\/oauth2|register)(?:\/|$)/.test(raw))return false;
  if(/^\/api\/auth\//.test(raw))return (method==='GET'&&raw==='/api/auth/csrf')||
    (method==='POST'&&raw==='/api/auth/login');
  if(raw==='/api/session/csrf')return method==='GET';
  if(raw==='/api/session/logout')return method==='POST';
  if(!raw.startsWith('/api/'))return method==='GET'||method==='HEAD';
  if(method==='GET')return /^\/api\/(?:accounts\/me|catalog\/(?:venues|banners|rooms(?:\/[0-9a-f-]{36})?)|venues\/[0-9a-f-]{36}\/packages(?:\/[0-9a-f-]{36})?|bank\/requests(?:\/(?:[0-9a-f-]{36}|readiness))?|rooms(?:\/[0-9a-f-]{36}(?:\/availability(?:\/calendar)?)?)?|packages(?:\/[0-9a-f-]{36})?|holds\/[0-9a-f-]{36}|quotes\/[0-9a-f-]{36})$/i.test(raw);
  return method==='POST'&&/^\/api\/(?:holds|holds\/[0-9a-f-]{36}\/release|quotes|quotes\/[0-9a-f-]{36}\/(?:revise|accept))$/i.test(raw);
}
export function start(e=process.env) {
  const file='/secrets/staging-binding.properties';
  const stat=fs.lstatSync(file);
  if(!stat.isFile()||stat.isSymbolicLink()||stat.size>16384||(stat.mode&0o222)!==0)throw Error('STAGING_DENIED');
  const bytes=fs.readFileSync(file);
  if(createHash('sha256').update(bytes).digest('hex')!==e.CINENEST_STAGING_BINDING_SHA256)throw Error('STAGING_DENIED');
  const binding=new Map();
  for(const row of bytes.toString('utf8').split(/\r?\n/)) {
    if(!row||row.startsWith('#'))continue;
    const offset=row.indexOf('=');if(offset<1||binding.has(row.slice(0,offset)))throw Error('STAGING_DENIED');
    binding.set(row.slice(0,offset),row.slice(offset+1));
  }
  for(const key of ['GOOGLE_CLOUD_PROJECT','CINENEST_STAGING_APPROVAL_REF','CINENEST_STAGING_EXPIRY',
    'CINENEST_STAGING_PUBLIC_ORIGIN','CINENEST_AUTH_ORIGIN','CINENEST_ORIGIN_AUDIENCE','CINENEST_ORIGIN_INVOKER'])
    if(binding.get(key)!==e[key])throw Error('STAGING_DENIED');
  const c=configuration(e);
  const child=fork(new URL('./server.js',import.meta.url),[],{env:{...e,PORT:'8082',HOSTNAME:'127.0.0.1'},stdio:['ignore','inherit','inherit','ipc']});
  const server=http.createServer((req,res)=>{
    const deny=(status)=>{res.writeHead(status,{'Cache-Control':'private, no-store','X-CineNest-Environment':'isolated-staging'});res.end();};
    if(Date.now()>=c.expiry||(req.url!=='/health'&&req.headers.host!==c.host)||!routeAllowed(req.method,req.url))return deny(403);
    const headers={...req.headers,host:c.host,'x-forwarded-host':c.host,'x-forwarded-proto':'https','x-forwarded-port':'443'};
    delete headers.forwarded;
    const upstream=http.request({hostname:'127.0.0.1',port:8082,path:req.url,method:req.method,headers,timeout:20000},response=>{
      res.writeHead(response.statusCode,{...response.headers,'Cache-Control':'private, no-store','X-CineNest-Environment':'isolated-staging'});response.pipe(res);
    });
    upstream.on('timeout',()=>upstream.destroy());
    upstream.on('error',()=>{if(!res.headersSent)deny(503);else res.destroy();});
    req.on('aborted',()=>upstream.destroy());req.pipe(upstream);
  });
  server.requestTimeout=25000;server.headersTimeout=10000;
  let stopping=false;
  const stop=(code)=>{if(stopping)return;stopping=true;server.close();child.kill('SIGTERM');setTimeout(()=>{child.kill('SIGKILL');server.closeAllConnections();process.exit(code);},5000).unref();};
  server.on('error',()=>stop(1));child.on('error',()=>stop(1));child.on('exit',()=>stop(1));
  process.on('SIGTERM',()=>stop(0));process.on('SIGINT',()=>stop(0));
  server.listen(c.port,'0.0.0.0');
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href) {
  try {start();} catch {console.error('Isolated staging configuration unavailable or denied');process.exitCode=1;}
}
