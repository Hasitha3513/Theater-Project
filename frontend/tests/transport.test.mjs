import { test } from "node:test";
import assert from "node:assert/strict";
import { createServer } from "node:http";
import { spawn } from "node:child_process";
import { once } from "node:events";

test("packaged session adapter forwards only existing routes/cookie and preserves CSRF/logout denial", { timeout: 30000 }, async () => {
 const id="00000000-0000-4000-8000-000000000001";const calls=[];
 const backend=createServer((req,res)=>{
  calls.push({url:req.url,cookie:req.headers.cookie,authorization:req.headers.authorization,csrf:req.headers["x-csrf-token"]});
  if(req.url==="/api/bookings"){res.writeHead(401);res.end();return;}
  if(req.url==="/api/session/logout"){res.writeHead(req.headers["x-csrf-token"]==="synthetic-csrf"?204:req.headers["x-csrf-token"]==="synthetic-expired"?401:403);res.end();return;}
  res.setHeader("Content-Type","application/json");
  if(req.url==="/api/session/csrf")res.end(JSON.stringify({token:"synthetic-csrf",headerName:"X-CSRF-TOKEN"}));
  else res.end(JSON.stringify({accountId:id,eligibility:"ELIGIBLE",privateField:"must-not-forward"}));
 });backend.listen(0,"127.0.0.1");await once(backend,"listening");
 const reserve=createServer();reserve.listen(0,"127.0.0.1");await once(reserve,"listening");const port=reserve.address().port;await new Promise(r=>reserve.close(r));
 const base=`http://127.0.0.1:${port}`;
 const child=spawn(process.execPath,["node_modules/next/dist/bin/next","start","--hostname","127.0.0.1","--port",String(port)],{stdio:"pipe",env:{...process.env,CINENEST_AUTH_ORIGIN:`http://127.0.0.1:${backend.address().port}`}});
 let output="";child.stdout.on("data",b=>output+=b);child.stderr.on("data",b=>output+=b);
 try{
  let ready=false;for(let i=0;i<100;i++){if(child.exitCode!==null)throw Error(output);try{await fetch(base);ready=true;break;}catch{await new Promise(r=>setTimeout(r,100));}}assert.ok(ready);
  const processHealth=await fetch(`${base}/health`);
  assert.equal(processHealth.status,200);assert.deepEqual(await processHealth.json(),{status:'UP'});
  assert.equal(processHealth.headers.get('cache-control'),'no-store');assert.equal(processHealth.headers.get('set-cookie'),null);
  const response=await fetch(`${base}/api/accounts/me?owner=other`,{headers:{Cookie:"other=private; CINENEST_SESSION=synthetic-session",Authorization:"Bearer ignored"}});
  assert.equal(response.status,200);assert.match(response.headers.get("cache-control"),/no-store/);assert.deepEqual(await response.json(),{accountId:id,eligibility:"ELIGIBLE"});
  assert.deepEqual(calls[0],{url:"/api/accounts/me",cookie:"CINENEST_SESSION=synthetic-session",authorization:undefined,csrf:undefined});
  const count=calls.length;
  const crossOriginDenial=await fetch(`${base}/api/session/logout`,{method:"POST",headers:{Origin:"https://other.invalid","X-CSRF-TOKEN":"synthetic-csrf"}});
  assert.equal(crossOriginDenial.status,403);assert.equal(crossOriginDenial.headers.get("cache-control"),"no-store");assert.equal(crossOriginDenial.headers.get("set-cookie"),null);assert.equal(await crossOriginDenial.text(),"");assert.equal(calls.length,count);
  const missingTokenDenial=await fetch(`${base}/api/session/logout`,{method:"POST",headers:{Origin:base}});
  assert.equal(missingTokenDenial.status,403);assert.equal(missingTokenDenial.headers.get("cache-control"),"no-store");assert.equal(missingTokenDenial.headers.get("set-cookie"),null);assert.equal(await missingTokenDenial.text(),"");assert.equal(calls.length,count);
  const csrf=await(await fetch(`${base}/api/session/csrf`)).json();
  assert.equal((await fetch(`${base}/api/session/logout`,{method:"POST",headers:{Origin:base,[csrf.headerName]:csrf.token}})).status,204);
  assert.equal(calls.at(-1).csrf,"synthetic-csrf");
  for(const [token,status] of [["synthetic-wrong",403],["synthetic-expired",401]]){
   const denial=await fetch(`${base}/api/session/logout`,{method:"POST",headers:{Origin:base,"X-CSRF-TOKEN":token}});
   assert.equal(denial.status,status);assert.equal(denial.headers.get("cache-control"),"no-store");assert.equal(denial.headers.get("set-cookie"),null);assert.equal(await denial.text(),"");assert.equal(calls.at(-1).csrf,token);
  }
  assert.equal((await fetch(`${base}/api/bookings`)).status,401);
 }finally{const stopped=once(child,"exit");child.kill("SIGTERM");await stopped;await new Promise(r=>backend.close(r));}
});

test("native staff OIDC transport contracts", { timeout: 30000 }, async () => {
	const child = spawn(
		process.execPath,
		[
			"--import",
			"./tests/tsx-loader.mjs",
			"--test",
			"tests/staff-oidc.test.mjs",
		],
		{ stdio: "pipe", env: process.env },
	);
	let output = "";
	child.stdout.on("data", (b) => (output += b));
	child.stderr.on("data", (b) => (output += b));
	const [code] = await once(child, "exit");
	assert.equal(code, 0, output);
});

test("native staff routes preserve the pinned public host behind Next internal URLs (mock transport only)", {timeout:30000}, async()=>{
 const send=async(path,headers)=>{const {request}=await import("node:http");return new Promise((resolve,reject)=>{const req=request(base+path,{headers},res=>{res.resume();res.on("end",()=>resolve({status:res.statusCode,headers:new Headers(res.headers)}));});req.on("error",reject);req.end();});};
 const upstream=createServer((req,res)=>{
  if(req.url==='/oauth2/authorization/cinenest'){
   const target=new URL(`http://127.0.0.1:${upstream.address().port}/authorize`);
   for(const[k,v]of Object.entries({redirect_uri:'https://localhost:44439/login/oauth2/code/cinenest',state:'unit-state',nonce:'unit-nonce',code_challenge:'unit-pkce',code_challenge_method:'S256',client_id:'unit-client',response_type:'code'}))target.searchParams.set(k,v);
   res.writeHead(302,{Location:target.href,'Set-Cookie':'CINENEST_SESSION=unit; Path=/; Secure; HttpOnly; SameSite=Lax'});res.end();return;
  }
  if(req.url?.startsWith('/login/oauth2/code/cinenest?')){res.writeHead(204);res.end();return;}
  res.writeHead(404);res.end();
 }).listen(0,'127.0.0.1');await once(upstream,'listening');
 const reserve=createServer().listen(0,'127.0.0.1');await once(reserve,'listening');const port=reserve.address().port;await new Promise(r=>reserve.close(r));const base=`http://127.0.0.1:${port}`;
 const child=spawn(process.execPath,['node_modules/next/dist/bin/next','start','--hostname','127.0.0.1','--port',String(port)],{stdio:'ignore',env:{...process.env,CINENEST_FRONTEND_REALM:'staff',CINENEST_STAFF_OIDC_ENABLED:'true',CINENEST_STAFF_OIDC_MODE:'CONTRACT_TEST',CINENEST_STAFF_OIDC_APPROVAL_REF:'SYNTHETIC_UNIT_ONLY',CINENEST_PUBLIC_ORIGIN:'https://localhost:44439',CINENEST_AUTH_ORIGIN:`http://127.0.0.1:${upstream.address().port}`,CINENEST_STAFF_AUTHORIZATION_URI:`http://127.0.0.1:${upstream.address().port}/authorize`}});
 try{
  let ready=false;for(let i=0;i<100;i++){if(child.exitCode!==null)throw Error('Next unit server exited');try{if((await fetch(base+'/healthz')).ok){ready=true;break;}}catch{}await new Promise(r=>setTimeout(r,100));}assert.ok(ready);
  const processHealth=await fetch(base+'/health');assert.equal(processHealth.status,200);assert.deepEqual(await processHealth.json(),{status:'UP'});
  assert.equal(processHealth.headers.get('cache-control'),'no-store');assert.equal(processHealth.headers.get('set-cookie'),null);
  const headers={Host:'localhost:44439','X-Forwarded-Proto':'https'};
  const started=await send('/oauth2/authorization/cinenest',headers);assert.equal(started.status,303);assert.equal(new URL(started.headers.get('location')).searchParams.get('redirect_uri'),'https://localhost:44439/login/oauth2/code/cinenest');
  const callback=await send('/login/oauth2/code/cinenest?code=unit&state=unit',headers);assert.equal(callback.status,303);assert.equal(callback.headers.get('location'),'/admin');
  const spoofed=await send('/oauth2/authorization/cinenest',{Host:'evil.invalid','X-Forwarded-Host':'localhost:44439','X-Forwarded-Proto':'https'});assert.equal(spoofed.status,503);
 }finally{if(child.exitCode===null){const stopped=once(child,'exit');child.kill('SIGTERM');await stopped;}await new Promise(r=>upstream.close(r));}
});

// Process liveness only; Cloud Run IAM is qualified independently at the provider boundary.
test("Cloud Run external health is GET-only and dynamic for both realm placements",async()=>{
 const route=await import('../app/health/route.ts');
 assert.equal(route.dynamic,'force-dynamic');assert.deepEqual(Object.keys(route).sort(),['GET','dynamic']);
 const previous=process.env.CINENEST_FRONTEND_REALM;
 try {for(const realm of ['customer','staff']){
  process.env.CINENEST_FRONTEND_REALM=realm;
  const response=route.GET();assert.equal(response.status,200);assert.deepEqual(await response.json(),{status:'UP'});
  assert.equal(response.headers.get('cache-control'),'no-store');assert.equal(response.headers.get('set-cookie'),null);
 }}finally{if(previous===undefined)delete process.env.CINENEST_FRONTEND_REALM;else process.env.CINENEST_FRONTEND_REALM=previous;}
});
test("Cloud Run external health never contacts backend or changes sessions",async()=>{
 const route=await import('../app/health/route.ts');const previous=globalThis.fetch;
 try{globalThis.fetch=()=>{throw Error('UNEXPECTED_BACKEND_REQUEST');};const response=route.GET();assert.deepEqual(await response.json(),{status:'UP'});assert.equal(response.headers.get('set-cookie'),null);}
 finally{globalThis.fetch=previous;}
});
test("Cloud Run external health preserves the internal healthz contract",async()=>{
 const {readFile}=await import('node:fs/promises');const {createHash}=await import('node:crypto');
 const old=await readFile(new URL('../app/healthz/route.ts',import.meta.url));
 assert.equal(createHash('sha256').update(old).digest('hex'),'9d164745760dacbc27ce57e4a1b04f0d49b84351af7059a71eccfddc29c1455c');
 const first=await import('../app/health/route.ts'),second=await import('../app/healthz/route.ts');assert.deepEqual(await first.GET().json(),await second.GET().json());
});
