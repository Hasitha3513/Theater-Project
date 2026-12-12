from pathlib import Path
import json,hashlib,base64,shutil,os
import argparse,subprocess
p=argparse.ArgumentParser();p.add_argument('--source-root',required=True);p.add_argument('--stage',required=True);p.add_argument('--node',required=True);p.add_argument('--cache-content',required=True);a=p.parse_args()
R=Path(a.source_root).resolve();T=Path(a.stage).resolve();N=Path(a.node).resolve()
if not str(T).startswith('/tmp/cinenest-public-information-') or T.exists() or not (R/'AGENTS.md').is_file():raise SystemExit('Exact fresh task-local staging required')
if subprocess.check_output([str(N),'--version'],text=True).strip()!='v24.22.0':raise SystemExit('Pinned Node24.22.0 required')
T.mkdir();(T/'.cinenest-public-information-build-owned').write_text(str(T)+'\n');B=T/'build';F=B/'frontend';F.mkdir(parents=True)
for n in ['package.json','package-lock.json','postcss.config.mjs','tsconfig.json']:shutil.copyfile(R/'frontend'/n,F/n)
for n in ['page.tsx','layout.tsx']:
 (F/'app').mkdir(exist_ok=True);shutil.copyfile(R/'deployment/public-information/app'/n,F/'app'/n)
shutil.copyfile(R/'deployment/public-information/next.config.mjs',F/'next.config.mjs')
for n in ['frontend/app/globals.css','frontend/styles/breakpoints.css','frontend/components/primitives.tsx','frontend/lib/state-presentation.ts','frontend/public/cinema/hero-960.webp','knowledge/styles/cinenest-theme.css','knowledge/tokens/cinenest-design-tokens.json']:
 p=B/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(R/n,p)
lock=json.load(open(F/'package-lock.json'));cache=T/'npm-cache';original=Path(a.cache_content).resolve();copied=0;missing=[]
for name,entry in lock['packages'].items():
 if not name or 'integrity' not in entry:continue
 alg,b64=entry['integrity'].split('-',1)
 if alg not in ('sha512','sha1'):raise SystemExit('Unsupported lock integrity')
 h=base64.b64decode(b64).hex();rel=Path(alg)/h[:2]/h[2:4]/h[4:];p=original/rel
 if not p.is_file():missing.append({'package':name,'optional':entry.get('optional',False)});continue
 data=p.read_bytes()
 if hashlib.new(alg,data).hexdigest()!=h:raise SystemExit('Cached artifact integrity failed')
 dest=cache/'_cacache/content-v2'/rel;dest.parent.mkdir(parents=True,exist_ok=True)
 if not dest.exists():dest.write_bytes(data);copied+=1
(T/'cache-preflight.json').write_text(json.dumps({'copiedVerifiedTarballs':copied,'missing':missing},indent=2)+'\n');print('Verified cached tarballs',copied,'missing',len(missing),'required',sum(not e['optional'] for e in missing))

# No package or tool downloads; npm verifies the pinned tarball integrity again.
env={**os.environ,'NEXT_TELEMETRY_DISABLED':'1','NODE_OPTIONS':'--max-old-space-size=1024','RAYON_NUM_THREADS':'2','TOKIO_WORKER_THREADS':'2'}
npm=N.parent.parent/'lib/node_modules/npm/bin/npm-cli.js'
if subprocess.check_output([str(N),str(npm),'--version'],text=True).strip()!='11.19.1':raise SystemExit('Pinned npm11.19.1 required')
for label,command in [('npm-ci',[str(N),str(npm),'ci','--offline','--ignore-scripts','--no-audit','--no-fund','--cache',str(cache)]),('build',[str(N),'node_modules/next/dist/bin/next','build','--webpack'])]:
 with (T/(label+'.log')).open('w') as log:subprocess.run(command,cwd=F,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=600,check=True)

from pathlib import Path
from html.parser import HTMLParser
import json,hashlib,shutil,re
S=T/'context/site';S.mkdir(parents=True)
class StaticHTML(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=False);self.out=[];self.skip=0
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  if tag=='script':self.skip+=1;return
  if self.skip:return
  if tag=='link' and (d.get('as')=='script' or d.get('rel')=='modulepreload'):return
  if tag=='style' or any(k.lower().startswith('on') or k.lower()=='style' for k,v in attrs):raise ValueError('Inline behavior/style is not admitted')
  if tag in ['form','input','button','iframe']:raise ValueError('Operational/interactive element is not admitted')
  self.out.append(self.get_starttag_text())
 def handle_endtag(self,tag):
  if tag=='script':self.skip-=1;return
  if not self.skip:self.out.append('</'+tag+'>')
 def handle_data(self,data):
  if not self.skip:self.out.append(data)
 def handle_entityref(self,n):
  if not self.skip:self.out.append('&'+n+';')
 def handle_charref(self,n):
  if not self.skip:self.out.append('&#'+n+';')
 def handle_decl(self,d):
  if not self.skip:self.out.append('<!'+d+'>')
p=StaticHTML();p.feed((F/'out/index.html').read_text());p.close();assert p.skip==0
html=''.join(p.out)
for pattern in [r'localhost',r'127\.0\.0\.1',r'example\.test',r'/api/',r'/admin',r'/rooms',r'NEXT_PUBLIC_',r'<script',r'<form',r'<button',r'\b(?:LKR|USD)\s*\d']:
 assert not re.search(pattern,html,re.I),pattern
assert 'Reservations and payments are not available.' in html
(S/'index.html').write_text(html);(S/'robots.txt').write_text('User-agent: *\nAllow: /\n')
for p in (F/'out/_next/static').rglob('*.css'):
 dest=S/p.relative_to(F/'out');dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
p=S/'cinema/hero-960.webp';p.parent.mkdir(exist_ok=True);shutil.copyfile(F/'public/cinema/hero-960.webp',p)
manifest={'/'+str(p.relative_to(S)):{'file':str(p.relative_to(S)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(S.rglob('*')) if p.is_file() and p.name!='asset-manifest.json'}
(S/'asset-manifest.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
result={'productionBuild':'PASS','publicArtifact':'STATIC_INFORMATION_ONLY_NO_BROWSER_JAVASCRIPT','files':len(manifest),'bytes':sum((S/x['file']).stat().st_size for x in manifest.values()),'manifestSha256':hashlib.sha256((S/'asset-manifest.json').read_bytes()).hexdigest(),'routes':['/','/robots.txt','exact CSS files','/cinema/hero-960.webp'],'blocked':['all /api and /admin routes','bookings/payments/authentication','all mutation methods','unlisted files','source/config files'],'browserOrContainerStartup':'NOT_RUN','publicDeployment':'NOT_RUN'}
(T/'artifact-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

for name in ['server.mjs','Dockerfile']:shutil.copyfile(R/'deployment/public-information'/name,T/'context'/name)
