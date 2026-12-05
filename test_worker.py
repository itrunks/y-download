#!/usr/bin/env python3
import copy,importlib.util,json,os,pathlib,shutil,subprocess,sys,tempfile,types,unittest
from unittest.mock import patch
HERE=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('ydlocal',HERE/'worker.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class TestWorker(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.temp=tempfile.TemporaryDirectory();cls.fixture=pathlib.Path(cls.temp.name)/'fixture.mp4'
  subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','color=c=blue:s=320x240:r=10:d=2','-f','lavfi','-i','sine=frequency=440:duration=2','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac','-shortest',str(cls.fixture)],check=True)
 @classmethod
 def tearDownClass(cls):cls.temp.cleanup()
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.w=module.Worker(self.tmp.name)
  self.saved_path=sys.path[:];self.saved_pythonpath=os.environ.get('PYTHONPATH');self.saved_module=sys.modules.pop('yt_dlp',None)
 def tearDown(self):
  sys.path[:]=self.saved_path
  if self.saved_pythonpath is None:os.environ.pop('PYTHONPATH',None)
  else:os.environ['PYTHONPATH']=self.saved_pythonpath
  sys.modules.pop('yt_dlp',None)
  if self.saved_module is not None:sys.modules['yt_dlp']=self.saved_module
  self.tmp.cleanup()
 def request(self,mode='video',quality='480'):return {'action':'new','authorized':True,'url':'https://youtu.be/abcdefghijk','mode':mode,'quality':quality}
 def fetch(self,state,folder):
  p=folder/'media.mp4';shutil.copyfile(self.fixture,p);state['source']=p.name;self.w.write(state);return p
 def test_callback_preserves_exact_shortcut_name(self):
  from urllib.parse import urlsplit,unquote
  callback=module.callback_url()
  self.assertEqual(callback,'shortcuts://run-shortcut?name=Y%20Download%20On%20Device&input=text&text=YDLOCALRESULT')
  self.assertNotIn('+',callback)
  # Match URLComponents-style percent decoding; parse_qs would hide the old bug.
  query=dict(part.split('=',1) for part in urlsplit(callback).query.split('&'))
  self.assertEqual(unquote(query['name']),module.NAME)
  self.assertEqual(unquote(query['text']),'YDLOCALRESULT')
 def test_url_forms(self):
  for u in ['https://youtu.be/abcdefghijk?si=abc','https://www.youtube.com/watch?v=abcdefghijk&list=foo','https://youtube.com/shorts/abcdefghijk','https://m.youtube.com/watch?v=abcdefghijk']:
   self.assertEqual(self.w.source_url(u),'https://www.youtube.com/watch?v=abcdefghijk')
 def test_unsafe_urls(self):
  for u in ['http://youtu.be/abcdefghijk','https://youtu.be:444/abcdefghijk','https://a:b@youtu.be/abcdefghijk','https://evil.test/watch?v=abcdefghijk','https://youtube.com/playlist?list=foo','https://youtu.be/bad','https://youtu.be/abcdefghijk;touch /tmp/pwn']:
   with self.subTest(url=u),self.assertRaises(ValueError):self.w.source_url(u)
 def test_authorization_rejection(self):
  r=self.request();r['authorized']=False
  with self.assertRaises(ValueError):self.w.handle(r)
  self.assertEqual(self.w.read()['status'],'idle');self.assertFalse((self.w.root/'jobs').exists())
 def test_invalid_options(self):
  for mode,quality in [('video','2160'),('mp3','best')]:
   with self.assertRaises(ValueError):self.w.handle(self.request(mode,quality))
 def test_modes_codecs_and_cleanup(self):
  for mode in ['video','audio']:
   with self.subTest(mode=mode),patch.object(self.w,'fetch',side_effect=self.fetch) as fetch:
    result=self.w.handle(self.request(mode));self.assertEqual(result['status'],'ready');self.assertEqual(fetch.call_count,1)
    output=self.w.group/result['file'];self.assertTrue(output.exists());self.assertFalse((output.parent/'media.mp4').exists())
    streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(output)]))['streams'];self.assertTrue({'h264','aac'}<={x['codec_name'] for x in streams})
    if mode=='audio':self.assertEqual([(s['width'],s['height']) for s in streams if s['codec_type']=='video'],[(854,480)])
    resumed=self.w.handle({'action':'resume'});self.assertEqual(resumed['id'],result['id']);self.assertEqual(fetch.call_count,1)
    with self.assertRaises(ValueError):self.w.handle(self.request())
    with self.assertRaises(ValueError):self.w.handle({'action':'cleanup','id':'wrong'})
    self.assertTrue(output.exists());self.assertEqual(self.w.handle({'action':'cleanup','id':result['id']})['status'],'idle');self.assertFalse(output.exists())
 def test_failed_conversion_keeps_source_and_resumes(self):
  with patch.object(self.w,'fetch',side_effect=self.fetch) as fetch,patch.object(self.w,'encoder',side_effect=RuntimeError('fixture conversion failure')):
   r=self.w.execute(self.request());self.assertIn('fixture conversion failure',r['error']);self.assertEqual(r['status'],'failed');self.assertEqual(fetch.call_count,1)
  source=self.w.folder(r)/r['source'];self.assertTrue(source.exists())
  with patch.object(self.w,'fetch',side_effect=AssertionError('must reuse source')):
   ready=self.w.handle({'action':'resume'});self.assertEqual(ready['status'],'ready');self.assertEqual(ready['id'],r['id'])
 def test_photos_marker_cleanup_only_resume(self):
  with patch.object(self.w,'fetch',side_effect=self.fetch):r=self.w.handle(self.request())
  output=self.w.group/r['file'];(self.w.root/'photos-saved').touch()
  with patch.object(self.w,'process',side_effect=AssertionError('must not process saved media')):
   self.assertEqual(self.w.handle({'action':'resume'})['status'],'idle')
  self.assertFalse(output.exists());self.assertFalse((self.w.root/'photos-saved').exists())
 def test_cleanup_failure_is_recoverable(self):
  with patch.object(self.w,'fetch',side_effect=self.fetch):r=self.w.handle(self.request())
  with patch.object(module.shutil,'rmtree',side_effect=OSError('fixture cleanup failure')):result=self.w.execute({'action':'cleanup','id':r['id']})
  self.assertEqual(result['status'],'cleanup');self.assertIn('fixture cleanup failure',result['error'])
  with patch.object(self.w,'process',side_effect=AssertionError('must not resave')):self.assertEqual(self.w.handle({'action':'resume'})['status'],'idle')
 def test_concurrent_download_rejected(self):
  f=(self.w.root/'active.lock').open('a');module.fcntl.flock(f,module.fcntl.LOCK_EX | module.fcntl.LOCK_NB)
  try:r=self.w.execute(self.request());self.assertIn('already running',r['error']);self.assertEqual(self.w.read()['status'],'idle')
  finally:f.close()
 def test_cleanup_path_traversal_rejected(self):
  self.w.write({'status':'ready','id':'../outside'})
  with self.assertRaises(ValueError):self.w.handle({'action':'cleanup','id':'../outside'})
 def test_idle_resume(self):self.assertEqual(self.w.handle({'action':'resume'})['status'],'idle')
 def test_explicit_tools_directory_imports_in_current_python(self):
  self.w.tools.mkdir()
  (self.w.tools/'yt_dlp.py').write_text('class YoutubeDL: pass\n')
  for name in module.PACKAGES:
   dist=self.w.tools/(name.replace('-','_')+'-0.0.0.dist-info');dist.mkdir();(dist/'METADATA').write_text('Metadata-Version: 2.1\nName: '+name+'\nVersion: 0.0.0\n')
  downloader,versions=self.w.load_tools()
  self.assertEqual(pathlib.Path(downloader.__file__).parent,self.w.tools)
  self.assertEqual(versions,{name:'0.0.0' for name in module.PACKAGES})
  self.assertEqual(sys.path[0],str(self.w.tools))
 def test_resume_repairs_missing_tools_and_preserves_job(self):
  job={'status':'failed','error':"No module named 'yt_dlp'",'id':'a'*32,'url':'https://www.youtube.com/watch?v=abcdefghijk','mode':'video','quality':'480'};self.w.write(job)
  fixture=self.fixture
  class Downloader:
   def __init__(self,opts):self.opts=opts
   def __enter__(self):return self
   def __exit__(self,*args):pass
   def extract_info(self,url,download):
    pathlib.Path(self.opts['outtmpl'].replace('%(ext)s','mp4')).write_bytes(fixture.read_bytes());return {'title':'Authorized local fixture'}
  fake=types.SimpleNamespace(YoutubeDL=Downloader);versions={name:'test' for name in module.PACKAGES};original=self.w.command;pip_calls=[]
  def command(args,output=None):
   if args[:4]==['python','-m','pip','install']:
    self.assertIn('--target',args);self.assertEqual(args[args.index('--target')+1],self.w.tools);pip_calls.append(args);output.write_text('Successfully installed test fixtures')
   else:return original(args,output)
  with patch.object(self.w,'load_tools',side_effect=[ModuleNotFoundError("No module named 'yt_dlp'"),(fake,versions)]),patch.object(self.w,'command',side_effect=command):
   result=self.w.execute({'action':'resume'})
  self.assertEqual(len(pip_calls),1);self.assertEqual(result['status'],'ready');self.assertEqual(result['id'],job['id']);self.assertEqual(result['error'],'');self.assertTrue((self.w.group/result['file']).exists())
 def test_successful_setup_does_not_return_stale_job_error(self):
  pending={'status':'failed','id':'b'*32,'error':"No module named 'yt_dlp'"};self.w.write(pending)
  with patch.object(self.w,'ensure_tools') as setup,patch.object(self.w,'process',side_effect=AssertionError('setup must not download/save media')):
   result=self.w.execute({'action':'setup'})
  setup.assert_called_once_with(force=True);self.assertEqual(result['status'],'tools_ready');self.assertEqual(result['error'],'');self.assertIn('Resume',result['notice']);self.assertEqual(self.w.read()['id'],pending['id'])
 def test_available_tools_skip_installer(self):
  fake=object()
  with patch.object(self.w,'load_tools',return_value=(fake,{})),patch.object(self.w,'command',side_effect=AssertionError('must not reinstall')):
   self.assertIs(self.w.ensure_tools(),fake)
 def test_failed_install_reports_log_and_preserves_pending(self):
  pending={'status':'failed','id':'c'*32,'error':'previous error'};self.w.write(pending)
  def command(args,output=None):output.write_text('ERROR: fixture network unavailable');raise RuntimeError('pip failed')
  with patch.object(self.w,'command',side_effect=command):result=self.w.execute({'action':'setup'})
  self.assertIn('fixture network unavailable',result['error']);self.assertEqual(self.w.read()['id'],pending['id'])
 def test_empty_exception_reports_type_and_stage(self):
  with patch.object(self.w,'process',side_effect=Exception()):result=self.w.execute(self.request())
  self.assertEqual(result['status'],'failed');self.assertIn('Exception',result['error']);self.assertIn('request',result['error']);self.assertEqual(result['error_type'],'Exception');self.assertTrue(result['error'].strip());self.assertEqual(result['worker_version'],'1.3.0')
 def test_new_request_cannot_downgrade_ready_media(self):
  ready={'status':'ready','id':'d'*32,'file':'YDownloadOnDevice/jobs/'+('d'*32)+'/output.mp4','error':''};self.w.write(ready)
  folder=self.w.folder(ready);folder.mkdir(parents=True);output=folder/'output.mp4';output.write_bytes(b'completed fixture')
  response=self.w.execute(self.request())
  self.assertEqual(response['status'],'request_failed');self.assertIn('pending job',response['error']);self.assertEqual(self.w.read()['status'],'ready');self.assertEqual(output.read_bytes(),b'completed fixture')
  with patch.object(self.w,'process',side_effect=AssertionError('ready resume must not redownload')):self.assertEqual(self.w.handle({'action':'resume'})['status'],'ready')
 def test_command_failure_includes_stderr(self):
  with self.assertRaisesRegex(RuntimeError,'fixture codec missing'):
   self.w.command([sys.executable,'-c','import sys;sys.stderr.write("fixture codec missing");sys.exit(1)'])
 def test_main_uses_intent_working_directory(self):
  import base64,io
  from contextlib import redirect_stdout
  payload=base64.b64encode(b'{"action":"status"}').decode();fake=types.SimpleNamespace(execute=lambda request:{'status':'idle'})
  with patch.object(module,'Worker',return_value=fake) as ctor,patch.object(module.pathlib.Path,'cwd',return_value=pathlib.Path(self.tmp.name)),patch.dict(module.os.environ,{'SHORTCUTS':'$SHORTCUTS'}),patch.object(module.sys,'argv',['worker',payload]),patch.object(module.subprocess,'run'),redirect_stdout(io.StringIO()):module.main()
  ctor.assert_called_once_with(pathlib.Path(self.tmp.name))
 def test_setup_failure_does_not_discard_pending(self):
  self.w.write({'status':'failed','id':'a'*32,'error':'existing failed download'})
  with patch.object(self.w,'command',side_effect=RuntimeError('fixture install failure')):r=self.w.execute({'action':'setup'})
  self.assertEqual(self.w.read()['id'],'a'*32);self.assertIn('fixture install failure',r['error'])
if __name__=='__main__':
 suite=unittest.defaultTestLoader.loadTestsFromTestCase(TestWorker)
 result=unittest.TextTestRunner(verbosity=2).run(suite)
 (HERE/'test_results.json').write_text(json.dumps({'tests_run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'physical_iphone_tested':False},indent=2))
 raise SystemExit(0 if result.wasSuccessful() else 1)
