"""Assemble the pinned official Node base plus the verified static site in /tmp.
No container, downloaded program, cloud credential or Docker daemon is executed.
"""
from pathlib import Path
import argparse,hashlib,json,urllib.request,urllib.error,urllib.parse,time,tarfile,io,gzip,os
BASE='sha256:429bdfbc204b4eabc6438e6d34e4e9d8dd2ca1df8289bcd78cdd3c5db387b7a5'
REGISTRY='https://registry-1.docker.io/v2/library/node/'
ACCEPT=', '.join(['application/vnd.oci.image.index.v1+json','application/vnd.docker.distribution.manifest.list.v2+json','application/vnd.oci.image.manifest.v1+json','application/vnd.docker.distribution.manifest.v2+json'])
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args):return None

def main():
 p=argparse.ArgumentParser();p.add_argument('--context',required=True);p.add_argument('--output',required=True);p.add_argument('--cache-blobs');a=p.parse_args();context=Path(a.context).resolve();out=Path(a.output).resolve()
 if not str(out).startswith('/tmp/cinenest-public-information-') or out.exists():raise ValueError('Fresh task-owned output required')
 if not (context/'server.mjs').is_file() or not (context/'site/asset-manifest.json').is_file():raise ValueError('Verified context required')
 cache=Path(a.cache_blobs).resolve() if a.cache_blobs else None
 out.mkdir();blobs=out/'blobs/sha256';blobs.mkdir(parents=True);deadline=time.monotonic()+180;count=0;total=0;opener=urllib.request.build_opener(NoRedirect())
 def fetch(url,headers=None,maximum=80*1024*1024):
  nonlocal count,total
  if time.monotonic()>deadline or count>=20:raise ValueError('Bounded base retrieval exhausted')
  for redirect in range(4):
   parsed=urllib.parse.urlsplit(url)
   if parsed.scheme!='https' or parsed.username or parsed.password:raise ValueError('HTTPS required')
   count+=1
   if count>20:raise ValueError('Request ceiling')
   try:response=opener.open(urllib.request.Request(url,headers=headers or {}),timeout=20)
   except urllib.error.HTTPError as e:
    if e.code in (301,302,303,307,308):
     location=e.headers.get('Location');e.close()
     if not location:raise ValueError('Redirect missing')
     target=urllib.parse.urljoin(url,location)
     if urllib.parse.urlsplit(target).netloc!=parsed.netloc:headers={k:v for k,v in (headers or {}).items() if k.lower()!='authorization'}
     url=target;continue
    raise
   with response:
    if response.status!=200:raise ValueError('Unexpected base response')
    length=response.headers.get('Content-Length')
    if length and int(length)>maximum:raise ValueError('Base response size')
    data=bytearray()
    while True:
     chunk=response.read(1024*1024)
     if not chunk:break
     data.extend(chunk);total+=len(chunk)
     if len(data)>maximum or total>250*1024*1024 or time.monotonic()>deadline:raise ValueError('Base retrieval bound')
    return bytes(data)
  raise ValueError('Redirect ceiling')
 token=None
 def cached(digest):
  if cache is None:return None
  f=cache/digest.split(':')[1]
  if not f.exists():return None
  if f.is_symlink() or not f.is_file():raise ValueError('Cached blob ownership')
  data=f.read_bytes()
  if 'sha256:'+hashlib.sha256(data).hexdigest()!=digest:raise ValueError('Cached blob checksum')
  return data
 def authenticated_headers():
  nonlocal token
  if token is None:token=json.loads(fetch('https://auth.docker.io/token?service=registry.docker.io&scope=repository:library/node:pull',maximum=65536))['token']
  return {'Authorization':'Bearer '+token,'Accept':ACCEPT}
 def manifest(digest):
  data=cached(digest)
  if data is None:data=fetch(REGISTRY+'manifests/'+digest,authenticated_headers(),4*1024*1024)
  if 'sha256:'+hashlib.sha256(data).hexdigest()!=digest:raise ValueError('Base manifest checksum')
  (blobs/digest.split(':')[1]).write_bytes(data)
  return json.loads(data)
 parent=manifest(BASE)
 if 'manifests' in parent:
  candidates=[m for m in parent['manifests'] if m.get('platform',{}).get('os')=='linux' and m.get('platform',{}).get('architecture')=='amd64']
  if len(candidates)!=1:raise ValueError('Exact platform required')
  selected=candidates[0]['digest'];parent=manifest(selected)
 else:selected=BASE
 def get_blob(desc):
  digest=desc['digest'];data=cached(digest)
  if data is None:data=fetch(REGISTRY+'blobs/'+digest,authenticated_headers())
  if 'sha256:'+hashlib.sha256(data).hexdigest()!=digest:raise ValueError('Base blob checksum')
  (blobs/digest.split(':')[1]).write_bytes(data);return data
 config=json.loads(get_blob(parent['config']))
 if config.get('os')!='linux' or config.get('architecture')!='amd64':raise ValueError('Wrong platform')
 for layer in parent['layers']:get_blob(layer)
 token=None
 source_manifest=json.loads((context/'site/asset-manifest.json').read_text());files=[context/'server.mjs',context/'site/asset-manifest.json']
 for url,entry in source_manifest.items():
  f=context/'site'/entry['file']
  if not url.startswith('/') or entry['file']!=url[1:] or '..' in Path(entry['file']).parts or f.is_symlink() or hashlib.sha256(f.read_bytes()).hexdigest()!=entry['sha256']:raise ValueError('Site integrity')
  files.append(f)
 raw=io.BytesIO()
 with tarfile.open(fileobj=raw,mode='w',format=tarfile.PAX_FORMAT) as tar:
  for directory in ['app','app/site','app/site/cinema','app/site/_next','app/site/_next/static','app/site/_next/static/css']:
   info=tarfile.TarInfo(directory);info.type=tarfile.DIRTYPE;info.mode=0o555;info.mtime=0;tar.addfile(info)
  for f in sorted(files):
   if not f.is_file() or f.is_symlink():raise ValueError('Owned regular file required')
   data=f.read_bytes();info=tarfile.TarInfo('app/'+str(f.relative_to(context)));info.size=len(data);info.mode=0o444;info.mtime=0;tar.addfile(info,io.BytesIO(data))
 tarbytes=raw.getvalue();layer=gzip.compress(tarbytes,mtime=0)
 def store(data):
  digest='sha256:'+hashlib.sha256(data).hexdigest();(blobs/digest.split(':')[1]).write_bytes(data);return digest
 config['config'].update({'User':'10001:10001','WorkingDir':'/app','Entrypoint':None,'Cmd':['node','--max-old-space-size=128','server.mjs'],'ExposedPorts':{'8080/tcp':{}}})
 config['config']['Env']=[v for v in config['config'].get('Env',[]) if not v.startswith('NODE_ENV=')]+['NODE_ENV=production']
 config['config'].setdefault('Labels',{})['com.cinenest.information.site-sha256']=hashlib.sha256((context/'site/asset-manifest.json').read_bytes()).hexdigest()
 config['rootfs']['diff_ids'].append('sha256:'+hashlib.sha256(tarbytes).hexdigest());config.setdefault('history',[]).append({'created_by':'CineNest static information COPY; no RUN instruction'})
 encode=lambda q:json.dumps(q,sort_keys=True,separators=(',',':')).encode()
 cfg=encode(config);cfgDigest=store(cfg);layerDigest=store(layer)
 layers=[{'mediaType':l['mediaType'],'digest':l['digest'],'size':l['size']} for l in parent['layers']]+[{'mediaType':'application/vnd.oci.image.layer.v1.tar+gzip','digest':layerDigest,'size':len(layer)}]
 image={'schemaVersion':2,'mediaType':'application/vnd.oci.image.manifest.v1+json','config':{'mediaType':'application/vnd.oci.image.config.v1+json','digest':cfgDigest,'size':len(cfg)},'layers':layers};imagebytes=encode(image);digest=store(imagebytes)
 (out/'oci-layout').write_text('{"imageLayoutVersion":"1.0.0"}\n');(out/'index.json').write_bytes(encode({'schemaVersion':2,'manifests':[{'mediaType':image['mediaType'],'digest':digest,'size':len(imagebytes),'platform':{'os':'linux','architecture':'amd64'}}]}))
 result={'status':'OCI_ASSEMBLED_NOT_EXECUTED_NOT_UPLOADED','baseIndexDigest':BASE,'basePlatformDigest':selected,'imageDigest':digest,'manifestSize':len(imagebytes),'publicRequests':count,'downloadedBytes':total,'runtimeUser':'10001:10001','applicationFiles':len(files),'cloudRequests':0,'containerStartup':'NOT_RUN'}
 (out/'assembly-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':
 try:main()
 except Exception as e:print('OCI_PREPARATION_FAILED',type(e).__name__,getattr(e,'code',''));raise SystemExit(1)
