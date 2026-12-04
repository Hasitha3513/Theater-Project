const { test } = require('node:test');
const assert = require('node:assert/strict');
const { spawn } = require('node:child_process');
const { once } = require('node:events');
const { createServer, request } = require('node:http');
const { readdirSync } = require('node:fs');
const path = require('node:path');
function pages(dir) { return readdirSync(dir, { withFileTypes: true }).flatMap(x => x.isDirectory() ? pages(path.join(dir, x.name)) : x.name === 'page.tsx' ? [path.join(dir, x.name)] : []); }
test('packaged anonymous Staff routes redirect before rendering; login remains accessible', { timeout: 45000 }, async () => {
 const reserve = createServer().listen(0,'127.0.0.1'); await once(reserve,'listening'); const port = reserve.address().port; await new Promise(r=>reserve.close(r));
 const child = spawn(process.execPath, ['node_modules/next/dist/bin/next','start','--hostname','127.0.0.1','--port',String(port)], { stdio:'ignore',env:{...process.env,CINENEST_PUBLIC_ORIGIN:'https://staff.example.invalid',CINENEST_FRONTEND_REALM:'staff',CINENEST_STAFF_OIDC_ENABLED:'true',CINENEST_STAFF_OIDC_MODE:'CONFIGURED',CINENEST_STAFF_OIDC_APPROVAL_REF:'SYNTHETIC_UNIT',CINENEST_AUTH_ORIGIN:'https://staff-backend.example.invalid',CINENEST_STAFF_AUTHORIZATION_URI:'https://issuer.example.invalid/authorize'}});
 const send = url => new Promise((resolve,reject)=>{const req=request({hostname:'127.0.0.1',port,path:url,headers:{Host:'staff.example.invalid'}},res=>{let body='';res.on('data',b=>body+=b);res.on('end',()=>resolve({status:res.statusCode,headers:res.headers,body}));});req.on('error',reject);req.end();});
 try {
  let ready=false;for(let i=0;i<100;i++){if(child.exitCode!==null)throw Error('Candidate server exited');try{await send('/health');ready=true;break;}catch{await new Promise(r=>setTimeout(r,100));}}assert.ok(ready);
  const root=path.resolve(__dirname,'../app');const protectedPages=pages(root+'/admin').filter(p=>!p.endsWith('/admin/login/page.tsx'));assert.equal(protectedPages.length,24);
  for(const file of protectedPages){const route=path.relative(root,file).replace(/\/page\.tsx$/,'').replace(/\[[^\]]+\]/g,'00000000-0000-4000-8000-000000000001');const response=await send(`/${route}`);assert.equal(response.status,307,route);assert.equal(response.headers.location,'/admin/login',route);assert.match(response.headers['cache-control'],/no-store/);assert.ok(!response.body.includes('Your cinema workspace'),route);}
  const login=await send('/admin/login');assert.equal(login.status,200);assert.ok(login.body.includes('Staff sign-in'));assert.match(login.headers['cache-control'],/no-store/);
 } finally { if(child.exitCode===null){const exited=once(child,'exit');child.kill('SIGTERM');await exited;} }
});
