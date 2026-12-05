#!/usr/bin/env python3
"""Local a-Shell worker. No server, cloud account, API token or hosted downloader."""
import base64,fcntl,importlib,importlib.metadata,json,os,pathlib,re,shlex,shutil,subprocess,sys,time,uuid
from urllib.parse import urlsplit,parse_qs,urlencode,quote
NAME='Y Download On Device'
VERSION='1.3.0'
PACKAGES=['yt-dlp','yt-dlp-ejs','yt-dlp-apple-webkit-jsi']
class Worker:
 def __init__(self,group):
  self.group=pathlib.Path(group).resolve();self.root=self.group/'YDownloadOnDevice';self.root.mkdir(parents=True,exist_ok=True);self.statefile=self.root/'state.json';self.tools=self.root/'tools';self.stage='request'
 def read(self):
  return json.loads(self.statefile.read_text()) if self.statefile.exists() else {'status':'idle'}
 def write(self,state):
  state['updated']=int(time.time());tmp=self.statefile.with_suffix('.tmp');tmp.write_text(json.dumps(state));tmp.replace(self.statefile);return state
 def folder(self,state):
  jid=state.get('id','')
  if not re.fullmatch('[0-9a-f]{32}',jid):raise ValueError('Invalid local job ID')
  p=self.root/'jobs'/jid
  if p.is_symlink() or self.root.is_symlink() or (self.root/'jobs').is_symlink():raise ValueError('Unexpected symlink in local job storage')
  return p
 def relative(self,path):return str(path.relative_to(self.group))
 def command(self,args,output=None):
  cmd=shlex.join([str(x) for x in args])
  destination=output or self.root/'command.log'
  cmd+=' > '+shlex.quote(str(destination))+' 2>&1'
  r=subprocess.run(cmd,shell=True)
  if r.returncode:
   detail=pathlib.Path(destination).read_text(errors='replace')[-1500:] if pathlib.Path(destination).exists() else 'No command output was captured'
   raise RuntimeError(str(args[0])+' failed with exit '+str(r.returncode)+'. '+detail)
 def activate_tools(self):
  # Use one explicit package directory for pip and this very Python process.
  location=str(self.tools)
  if location not in sys.path:sys.path.insert(0,location)
  inherited=os.environ.get('PYTHONPATH','').split(os.pathsep)
  if location not in inherited:os.environ['PYTHONPATH']=os.pathsep.join([location,*filter(None,inherited)])
  importlib.invalidate_caches()
 def load_tools(self):
  self.activate_tools()
  versions={p:importlib.metadata.version(p) for p in PACKAGES}
  downloader=importlib.import_module('yt_dlp')
  if not hasattr(downloader,'YoutubeDL'):raise ImportError('yt_dlp is incomplete: YoutubeDL is missing')
  return downloader,versions
 def ensure_tools(self,force=False):
  self.stage='tools setup'
  if not force:
   try:return self.load_tools()[0]
   except (ImportError,importlib.metadata.PackageNotFoundError):pass
  if sys.version_info<(3,10):raise RuntimeError('Update the full a-Shell app: Python 3.10 or newer is required')
  print('Installing local download tools. Keep a-Shell open...',flush=True)
  self.tools.mkdir(parents=True,exist_ok=True);log=self.root/'setup.log'
  try:
   self.command(['python','-m','pip','install','--upgrade','--target',self.tools,*PACKAGES],log)
   downloader,versions=self.load_tools()
  except Exception as exc:
   detail=log.read_text(errors='replace')[-1800:] if log.exists() else str(exc)
   raise RuntimeError('Download tools setup failed. Keep a-Shell foregrounded, check internet and choose Setup / Update Tools. '+str(exc)+' '+detail) from exc
  (self.root/'tools.json').write_text(json.dumps({'versions':versions,'python':sys.version,'location':str(self.tools)}))
  return downloader
 def source_url(self,url):
  u=urlsplit(url.strip())
  if u.scheme!='https' or u.username or u.password or u.port not in (None,443):raise ValueError('Use a single HTTPS YouTube video link')
  if u.hostname=='youtu.be':vid=u.path.strip('/')
  elif u.hostname in ('youtube.com','www.youtube.com','m.youtube.com'):
   if u.path=='/watch':vid=parse_qs(u.query).get('v',[''])[0]
   elif u.path.startswith('/shorts/'):vid=u.path.split('/')[2]
   else:raise ValueError('Use a YouTube watch, Shorts or youtu.be video link')
  else:raise ValueError('This on-device version accepts YouTube links only')
  if not re.fullmatch('[A-Za-z0-9_-]{11}',vid):raise ValueError('Invalid YouTube video ID')
  return 'https://www.youtube.com/watch?v='+vid
 def probe(self,path):
  self.stage='MP4 validation'
  report=self.folder(self.read())/'probe.json'
  self.command(['ffprobe','-v','error','-show_streams','-show_format','-of','json',path],report)
  data=json.loads(report.read_text());report.unlink();return data
 def encoder(self,folder):
  report=folder/'encoders.txt';self.command(['ffmpeg','-hide_banner','-encoders'],report);s=report.read_text(errors='replace');report.unlink()
  for name in ['libx264','h264_videotoolbox']:
   if re.search(r'\b'+name+r'\b',s):return name
  raise RuntimeError('This a-Shell FFmpeg build has no supported H.264 encoder')
 def fetch(self,state,folder):
  yt_dlp=self.ensure_tools();self.stage='media download'
  q=state['quality'];cap='' if q=='best' else '[height<='+q+']'
  fmt='bestaudio/best' if state['mode']=='audio' else 'bestvideo'+cap+'+bestaudio/best'+cap
  def hook(d):
   total=d.get('total_bytes') or d.get('total_bytes_estimate');count=d.get('downloaded_bytes',0)
   state.update(status='downloading',bytes_downloaded=count,total_bytes=total,progress=round(100*count/total,1) if total else None)
   # Avoid filesystem writes on every fragment callback.
   if time.monotonic()-getattr(self,'last_progress',0)>2:self.write(state);self.last_progress=time.monotonic()
  opts={'format':fmt,'outtmpl':str(folder/'media.%(ext)s'),'noplaylist':True,'continuedl':True,'retries':3,'fragment_retries':3,'socket_timeout':30,'merge_output_format':'mkv','progress_hooks':[hook],'restrictfilenames':True,'match_filter':lambda info,**kw:'Live streams unsupported' if info.get('is_live') else None}
  with yt_dlp.YoutubeDL(opts) as ydl:info=ydl.extract_info(state['url'],download=True)
  if not info:raise RuntimeError('No downloadable media was returned')
  files=[p for p in folder.glob('media.*') if p.suffix in ('.mp4','.mkv','.webm','.m4a','.opus','.mp3','.ogg','.aac','.mov') and p.name.count('.')==1]
  if len(files)!=1:raise RuntimeError('Expected one complete media source; open a-Shell to inspect this job')
  state.update(source=files[0].name,title=info.get('title','Y Download'));self.write(state);return files[0]
 def process(self,state):
  folder=self.folder(state);folder.mkdir(parents=True,exist_ok=True)
  source=folder/state.get('source','__missing__')
  if source.parent!=folder or source.is_symlink():raise ValueError('Invalid cached source')
  if not source.exists():source=self.fetch(state,folder)
  self.stage='video conversion';self.write(dict(state,status='processing'));encoder=self.encoder(folder)
  args=['ffmpeg','-nostdin','-y']
  if state['mode']=='audio':args+=['-f','lavfi','-i','color=c=0x111827:s=854x480:r=1','-i',source,'-map','0:v:0','-map','1:a:0','-shortest']
  else:
   args+=['-i',source,'-map','0:v:0','-map','0:a:0?']
   if state['quality']!='best':args+=['-vf','scale=-2:min(ih\\,'+state['quality']+')']
  output=folder/'output.mp4';args+=['-c:v',encoder,'-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',output]
  self.command(args);data=self.probe(output);streams=data.get('streams',[])
  if not any(s.get('codec_type')=='video' and s.get('codec_name')=='h264' for s in streams):raise RuntimeError('Output is not H.264 video')
  if state['mode']=='audio' and not any(s.get('codec_name')=='aac' for s in streams):raise RuntimeError('Audio output has no AAC track')
  source.unlink(missing_ok=True);return self.write(dict(state,status='ready',file=self.relative(output),size=output.stat().st_size,progress=100,error=''))
 def handle(self,request):
  action=request.get('action');state=self.read()
  if action=='status':return state
  if action=='setup':
   self.ensure_tools(force=True)
   # Setup reports its own result; an older failed job remains resumable, but its error must not make setup appear to fail.
   return {'status':'tools_ready','error':'','notice':'Tools installed and verified. Choose Resume / Save Existing to continue your pending download.' if state.get('status')!='idle' else 'Tools installed and verified. Start Y Download On Device to download.'}
  if action=='cleanup':
   self.stage='local cleanup'
   # Only called by the native workflow after Save to Photo Album returns.
   if state.get('status')=='idle':return state
   if state.get('status') not in ('ready','cleanup'):raise ValueError('Only a Photos-saved ready job can be cleaned up')
   if request.get('id')!=state.get('id'):raise ValueError('Cleanup ID does not match pending job')
   state['status']='cleanup';self.write(state)
   folder=self.folder(state)
   if folder.exists():shutil.rmtree(folder)
   (self.root/'photos-saved').unlink(missing_ok=True)
   return self.write({'status':'idle','notice':'Y Download completed. Saved to Photos.'})
  if action=='new':
   if state.get('status')!='idle':raise ValueError('A pending job exists. Choose Resume / Save Existing first.')
   if request.get('authorized') is not True:raise ValueError('Confirm that you own this media or have permission to download it')
   mode=request.get('mode');quality=request.get('quality')
   if mode not in ('video','audio') or quality not in ('best','1080','720','480'):raise ValueError('Invalid download options')
   state={'id':uuid.uuid4().hex,'status':'downloading','url':self.source_url(request.get('url','')),'mode':mode,'quality':quality};self.write(state)
  elif action=='resume':
   if state.get('status')=='ready':
    if (self.root/'photos-saved').exists():return self.handle({'action':'cleanup','id':state['id']})
    return state
   if state.get('status')=='cleanup':return self.handle({'action':'cleanup','id':state['id']})
   if state.get('status')=='idle':return dict(state,notice='No pending download. Choose Download Video or Download Audio.')
   if state.get('status') not in ('downloading','processing','failed'):raise ValueError('Unexpected local job state')
  else:raise ValueError('Unknown action')
  try:return self.process(state)
  except Exception as e:
   self.write(dict(state,status='failed',error=self.error_message(e),stage=self.stage,error_type=type(e).__name__));raise
 def error_message(self,exc):
  detail=str(exc).strip() or repr(exc) or 'Exception supplied no message'
  return ('v'+VERSION+' | '+self.stage+' | '+type(exc).__name__+': '+detail)[:2200]
 def failure(self,exc):
  state=self.read();status=state.get('status','idle')
  return dict(state,job_status=status,status=status if status in ('failed','cleanup') else 'request_failed',error=self.error_message(exc),stage=self.stage,error_type=type(exc).__name__)
 def execute(self,request):
  lock=(self.root/'active.lock').open('a')
  try:
   fcntl.flock(lock,fcntl.LOCK_EX | fcntl.LOCK_NB)
   result=self.handle(request)
  except BlockingIOError as e:result=self.failure(RuntimeError('A download is already running in a-Shell. Wait for it before resuming.'))
  except Exception as e:result=self.failure(e)
  finally:lock.close()
  result['worker_version']=VERSION
  (self.root/'response.json').write_text(json.dumps(result));return result

def callback_url():
 # Shortcuts decodes percent escapes, not HTML form-style '+' spaces.
 return 'shortcuts://run-shortcut?'+urlencode({'name':NAME,'input':'text','text':'YDLOCALRESULT'},quote_via=quote)

def main():
 request=json.loads(base64.b64decode(sys.argv[1]).decode('utf-8'))
 # The official a-Shell intent starts in its shared app-group directory.
 # Do not rely on shell variable expansion: ios_system can interpret $SHORTCUTS literally.
 group=pathlib.Path.cwd()
 worker=Worker(group);result=worker.execute(request);print(json.dumps(result,ensure_ascii=False))
 callback=callback_url()
 # Only the fixed callback marker crosses apps. No private URL or file contents in callback.
 subprocess.run('open '+shlex.quote(callback),shell=True)
if __name__=='__main__':main()
