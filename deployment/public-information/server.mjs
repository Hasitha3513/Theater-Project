import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
export const securityHeaders=Object.freeze({
 'Content-Security-Policy':"default-src 'none'; img-src 'self'; style-src 'self'; font-src 'self'; script-src 'none'; connect-src 'none'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
 'Strict-Transport-Security':'max-age=31536000', 'X-Content-Type-Options':'nosniff',
 'Referrer-Policy':'no-referrer','Permissions-Policy':'camera=(), microphone=(), geolocation=(), payment=()',
 'X-Frame-Options':'DENY','Cache-Control':'no-store',
});
export function configuration(e,now=Date.now()) {
 const start=Date.parse(e.CINENEST_INFORMATION_START),expiry=Date.parse(e.CINENEST_INFORMATION_EXPIRY),port=Number(e.PORT);
 if(e.K_SERVICE!=='cinenest-public-information'||!e.K_REVISION||e.GOOGLE_CLOUD_PROJECT!=='project-f903a5f6-f535-4016-aae'
   || !Number.isFinite(start)||!Number.isFinite(expiry)||start>now||expiry<=now||expiry<=start||expiry-start>86400000
   || !/^[0-9]{4,5}$/.test(e.PORT??'')||!Number.isInteger(port)||port<1024||port>65535)throw Error('INFORMATION_CONFIGURATION_DENIED');
 for(const [key,value] of Object.entries(e))if(value&&(/PASSWORD|SECRET|TOKEN|CREDENTIAL|PRIVATE_KEY|DATABASE_URL|DB_URL|AUTH_ORIGIN|OIDC/i.test(key)))throw Error('INFORMATION_CONFIGURATION_DENIED');
 return Object.freeze({port,start,expiry});
}
export function route(method,target,known,expired=false) {
 if(!['GET','HEAD'].includes(method))return {status:405};
 if(typeof target!=='string'||target.length>2048||!target.startsWith('/')||target.startsWith('//')||/[\\%?;#\x00-\x20]/.test(target)||target.split('/').includes('..'))return {status:404};
 if(target==='/healthz')return {status:200,health:true};
 if(expired)return {status:410};
 return known.has(target)?{status:200,key:target}:{status:404};
}
export function loadSite(root) {
 const resolved=fs.realpathSync(root),manifest=JSON.parse(fs.readFileSync(path.join(resolved,'asset-manifest.json'),'utf8'));
 const files=new Map();let total=0;
 for(const [url,entry] of Object.entries(manifest)) {
  if(!/^\/(?:index\.html|robots\.txt|cinema\/hero-960\.webp|_next\/static\/[a-zA-Z0-9_./-]+\.css)$/.test(url)||url.includes('..')||!entry||entry.file!==url.slice(1))throw Error('INFORMATION_ASSET_DENIED');
  const file=path.join(resolved,entry.file),st=fs.lstatSync(file);
  if(st.isSymbolicLink()||!st.isFile()||st.size>524288||!fs.realpathSync(file).startsWith(resolved+path.sep))throw Error('INFORMATION_ASSET_DENIED');
  const bytes=fs.readFileSync(file);total+=bytes.length;
  if(total>2097152||createHash('sha256').update(bytes).digest('hex')!==entry.sha256)throw Error('INFORMATION_ASSET_DENIED');
  const type=url.endsWith('.html')?'text/html; charset=utf-8':url.endsWith('.css')?'text/css; charset=utf-8':url.endsWith('.txt')?'text/plain; charset=utf-8':'image/webp';
  files.set(url,{bytes,type});
 }
 if(!files.has('/index.html')||!files.has('/robots.txt')||!files.has('/cinema/hero-960.webp'))throw Error('INFORMATION_ASSET_DENIED');
 files.set('/',files.get('/index.html'));files.delete('/index.html');return files;
}
export function start(e=process.env) {
 const c=configuration(e),files=loadSite(new URL('./site',import.meta.url));
 const server=http.createServer({maxHeaderSize:8192},(req,res)=>{
  const result=route(req.method,req.url,files,Date.now()>=c.expiry);
  const resource=result.health?{bytes:Buffer.from('{"status":"ok","mode":"information-only"}'),type:'application/json'}:files.get(result.key);
  const bytes=resource?.bytes??Buffer.from(result.status===410?'This information release has ended.':'Page unavailable.');
  res.writeHead(result.status,{...securityHeaders,'Content-Type':resource?.type??'text/plain; charset=utf-8','Content-Length':bytes.length,...(result.status===405?{Allow:'GET, HEAD'}:{})});
  res.end(req.method==='HEAD'?undefined:bytes);
 });
 server.requestTimeout=10000;server.headersTimeout=5000;server.keepAliveTimeout=1000;server.maxRequestsPerSocket=100;
 const stop=()=>{server.close();setTimeout(()=>{server.closeAllConnections();},3000).unref();};
 process.on('SIGTERM',stop);process.on('SIGINT',stop);server.listen(c.port,'0.0.0.0');return server;
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){try{start();}catch{console.error('Information release unavailable or denied');process.exitCode=1;}}
