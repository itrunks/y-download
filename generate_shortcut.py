#!/usr/bin/env python3
import base64,copy,pathlib,plistlib,uuid
OUT=pathlib.Path(__file__).resolve().parent
NAME='Y Download On Device';A=[]
def add(n,**p):
 u=str(uuid.uuid4()).upper();p['UUID']=u;A.append({'WFWorkflowActionIdentifier':n if n.startswith('AsheKube.') else 'is.workflow.actions.'+n,'WFWorkflowActionParameters':p});return {'Value':{'Type':'ActionOutput','OutputUUID':u,'OutputName':'Result'},'WFSerializationType':'WFTextTokenAttachment'}
def var(n):return {'Value':{'Type':'Variable','VariableName':n},'WFSerializationType':'WFTextTokenAttachment'}
def tok(*parts):
 s='';ats={}
 for p in parts:
  if isinstance(p,str):s+=p
  else:ats['{%d, 1}'%(len(s.encode('utf-16-le'))//2)] = p['Value'];s+='\ufffc'
 return {'Value':{'string':s,'attachmentsByRange':ats},'WFSerializationType':'WFTextTokenString'}
def setv(n,v):add('setvariable',WFVariableName=n,WFInput=v);return var(n)
def text(n,s):return setv(n,add('gettext',WFTextActionText=s))
def key(d,k):return add('getvalueforkey',WFInput=d,WFDictionaryKey=k,WFGetDictionaryValueType='Value')
def condition(v,value=None):
 v=copy.deepcopy(v);v['Value']['Aggrandizements']=[{'Type':'WFCoercionVariableAggrandizement','CoercionItemClass':'WFStringContentItem'}]
 g=str(uuid.uuid4()).upper();p={'GroupingIdentifier':g,'WFControlFlowMode':0,'WFInput':{'Type':'Variable','Variable':v},'WFCondition':100 if value is None else 4}
 if value is not None:p['WFConditionalActionString']=tok(value)
 add('conditional',**p);return g
def otherwise(g):add('conditional',GroupingIdentifier=g,WFControlFlowMode=1)
def end(g):add('conditional',GroupingIdentifier=g,WFControlFlowMode=2)
def menu(titles,prompt):
 g=str(uuid.uuid4()).upper();add('choosefrommenu',GroupingIdentifier=g,WFControlFlowMode=0,WFMenuItems=titles,WFMenuPrompt=prompt);return g
def branch(g,title):add('choosefrommenu',GroupingIdentifier=g,WFControlFlowMode=1,WFMenuItemTitle=title)
def endmenu(g):add('choosefrommenu',GroupingIdentifier=g,WFControlFlowMode=2)
def stop():add('exit')
def alert(message):add('alert',WFAlertActionTitle=NAME,WFAlertActionMessage=message,WFAlertActionCancelButtonShown=False)
def notice(message):add('notification',WFNotificationActionTitle=NAME,WFNotificationActionBody=message,WFNotificationActionSound=False)
def ask(prompt):return add('ask',WFAskActionPrompt=prompt,WFInputType='URL',WFAllowsMultilineText=False)
def dictionary(items):
 fields=[]
 for k,v in items.items():
  val={'Value':v,'WFSerializationType':'WFNumberSubstitutableState'} if isinstance(v,bool) else tok(v)
  fields.append({'WFItemType':4 if isinstance(v,bool) else 0,'WFKey':tok(k),'WFValue':val})
 return add('dictionary',WFItems={'Value':{'WFDictionaryFieldValueItems':fields},'WFSerializationType':'WFDictionaryFieldValue'})
script=base64.b64encode((OUT/'worker.py').read_bytes()).decode()
bootstrap='import base64;exec(compile(base64.b64decode("'+script+'"),"YDownloadWorker","exec"))'
def launch(items):
 d=dictionary(items);serialized=add('gettext',WFTextActionText=tok(d));payload=add('base64encode',WFInput=serialized,WFEncodeMode='Encode',WFBase64LineBreakMode='None')
 command=tok('python -c ',"'"+bootstrap+"'",' "',payload,'"')
 add('AsheKube.app.a-Shell.ExecuteCommandIntent',command=command,openWindow='open',keepGoing=False,ShowWhenRun=False);stop()
add('comment',WFCommentActionText='Y Download On Device v1.3 • Missing tools install automatically before downloading/resuming. Local a-Shell runtime; no cloud/backend/token. Keep a-Shell foregrounded. Use only media you own or have permission to download. Setup / Update Tools installs three Python packages from PyPI. Temporary retry files are retained locally until Photos save succeeds. Do not rename: the return callback uses this shortcut name.')
shared=setv('Shared',add('detect.text',WFInput={'Value':{'Type':'ExtensionInput'},'WFSerializationType':'WFTextTokenAttachment'}))
g=condition(shared,'YDLOCALRESULT')
response=add('AsheKube.app.a-Shell.GetFileIntent',fileName='YDownloadOnDevice/response.json',errorIfNotFound=True,copyFile=True,ShowWhenRun=False)
d=setv('Response',add('detect.dictionary',WFInput=response));status=setv('Status',key(d,'status'))
# Route explicit success states before reading error. Empty dictionary strings can
# still be represented as content items in Shortcuts; they must never block Photos.
f=condition(status,'ready')
file=add('AsheKube.app.a-Shell.GetFileIntent',fileName=tok(key(d,'file')),errorIfNotFound=True,copyFile=False,ShowWhenRun=False)
renamed=add('setitemname',WFInput=file,WFName='Y Download.mp4',WFDontIncludeFileExtension=False)
add('savetocameraroll',WFInput=renamed,WFCameraRollSelectedGroup='Recents')
add('AsheKube.app.a-Shell.ExecuteCommandIntent',command='touch YDownloadOnDevice/photos-saved',openWindow='close',keepGoing=False,ShowWhenRun=False)
launch({'action':'cleanup','id':key(d,'id')});end(f)
for success in ['idle','tools_ready']:
 f=condition(status,success);note=key(d,'notice');notice(tok(note));stop();end(f)
err=setv('Error',key(d,'error'));stage=setv('Stage',key(d,'stage'))
f=condition(status,'cleanup');notice('Saved to Photos. Local cleanup pending.');alert(tok('Saved to Photos. Choose Resume / Save Existing to retry cleanup. ',err));stop();end(f)
alert(tok('Y Download v1.3 could not finish.\nStatus: ',status,'\nStage: ',stage,'\nDetails: ',err));stop();end(g)
m=menu(['Download Video','Download Audio','Resume / Save Existing','Setup / Update Tools','Help','Cancel'],'Y Download\nOn-device • No cloud hosting')
for label,mode in [('Download Video','video'),('Download Audio','audio')]:
 branch(m,label);text('Mode',mode);text('Quality','best')
 if mode=='video':
  q=menu(['Best Available','1080p','720p','480p'],'Choose video quality')
  for label,value in [('Best Available','best'),('1080p','1080'),('720p','720'),('480p','480')]:branch(q,label);text('Quality',value)
  endmenu(q)
 setv('Source',shared);f=condition(var('Source'));otherwise(f);setv('Source',ask('Paste a YouTube watch, Shorts or youtu.be URL'));end(f)
 urls=add('detect.link',WFInput=tok(var('Source')));setv('URL',add('getitemfromlist',WFInput=urls,WFItemSpecifier='First Item'))
 f=condition(var('URL'));otherwise(f);alert('No valid URL found.');stop();end(f)
 c=menu(['Continue','Cancel'],'Confirm that you own this media or have permission to download it.')
 branch(c,'Continue');branch(c,'Cancel');stop();endmenu(c)
 launch({'action':'new','url':var('URL'),'mode':var('Mode'),'quality':var('Quality'),'authorized':True})
branch(m,'Resume / Save Existing');launch({'action':'resume'})
branch(m,'Setup / Update Tools');add('alert',WFAlertActionTitle='Local tools setup',WFAlertActionMessage='This installs or updates yt-dlp, yt-dlp-ejs and yt-dlp-apple-webkit-jsi from PyPI inside a-Shell. No paid/cloud service is used. Keep a-Shell open until it returns here.',WFAlertActionCancelButtonShown=True);launch({'action':'setup'})
branch(m,'Help');alert('First install the free full a-Shell app, open it once, then choose Setup / Update Tools. Downloads run on your iPhone: keep a-Shell foregrounded. Resume / Save Existing retries the current local job. Photos denial keeps media for retry. Network data charges from your internet provider still apply.');stop()
branch(m,'Cancel');stop();endmenu(m)
w={'WFWorkflowName':NAME,'WFWorkflowClientVersion':'2606.0','WFWorkflowMinimumClientVersion':900,'WFWorkflowMinimumClientVersionString':'900','WFWorkflowIcon':{'WFWorkflowIconStartColor':4282601983,'WFWorkflowIconGlyphNumber':59511},'WFWorkflowTypes':['ActionExtension'],'WFWorkflowInputContentItemClasses':['WFURLContentItem','WFStringContentItem'],'WFWorkflowOutputContentItemClasses':[],'WFWorkflowHasShortcutInputVariables':True,'WFWorkflowImportQuestions':[],'WFWorkflowActions':A}
if __name__=='__main__':
 p=OUT/(NAME+'.unsigned.shortcut');p.write_bytes(plistlib.dumps(w,fmt=plistlib.FMT_BINARY));print(str(p)+': '+str(len(A))+' actions')
