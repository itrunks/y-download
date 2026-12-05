#!/usr/bin/env python3
import base64,json,pathlib,plistlib,re
p=pathlib.Path(__file__).resolve().parent
w=plistlib.loads((p/'Y Download On Device.unsigned.shortcut').read_bytes());actions=w['WFWorkflowActions'];ids={a['WFWorkflowActionParameters']['UUID'] for a in actions};stack=[]
verified={'AsheKube.app.a-Shell.ExecuteCommandIntent','AsheKube.app.a-Shell.GetFileIntent'}
expected=base64.b64encode((p/'worker.py').read_bytes()).decode()
for a in actions:
 n=a['WFWorkflowActionIdentifier'];v=a['WFWorkflowActionParameters']
 if n.startswith('AsheKube.'):assert n in verified
 if 'WFControlFlowMode' in v:
  mode=v['WFControlFlowMode'];group=v['GroupingIdentifier']
  if mode==0:stack.append(group)
  else:
   assert stack[-1]==group
   if mode==2:stack.pop()
 def scan(x):
  if isinstance(x,dict):
   if x.get('Type')=='ActionOutput':assert x['OutputUUID'] in ids
   if x.get('WFSerializationType')=='WFTextTokenString':
    s=x['Value']['string'];units=len(s.encode('utf-16-le'))//2
    for key in x['Value'].get('attachmentsByRange',{}):
     start,count=map(int,re.findall(r'\d+',key));assert count==1 and 0<=start<units
     assert s.encode('utf-16-le')[2*start:2*start+2]=='\ufffc'.encode('utf-16-le')
   for val in x.values():scan(val)
  elif isinstance(x,list):
   for val in x:scan(val)
 scan(v)
 if n.endswith('.conditional') and v['WFControlFlowMode']==0:
  assert v['WFInput']['Type']=='Variable'
  if v['WFCondition']==4:assert v['WFConditionalActionString']['WFSerializationType']=='WFTextTokenString'
 if n=='AsheKube.app.a-Shell.ExecuteCommandIntent' and v['openWindow']=='open':
  command=v['command']['Value']['string'];assert expected in command
  assert command.startswith('python -c ') and 'cd ' not in command and '$SHORTCUTS' not in command
assert not stack
names=[a['WFWorkflowActionIdentifier'] for a in actions]
assert names.count('is.workflow.actions.savetocameraroll')==1
assert 'is.workflow.actions.downloadurl' not in names
assert 'is.workflow.actions.documentpicker.save' not in names
error_reads=[i for i,a in enumerate(actions) if a['WFWorkflowActionIdentifier']=='is.workflow.actions.getvalueforkey' and a['WFWorkflowActionParameters'].get('WFDictionaryKey')=='error']
assert error_reads and names.index('is.workflow.actions.savetocameraroll')<min(error_reads)
photos=names.index('is.workflow.actions.savetocameraroll');assert actions[photos+1]['WFWorkflowActionParameters']['command']=='touch YDownloadOnDevice/photos-saved'
cleanup_dictionary=next(a for a in actions[photos+2:] if a['WFWorkflowActionIdentifier']=='is.workflow.actions.dictionary')
assert cleanup_dictionary['WFWorkflowActionParameters']['WFItems']['Value']['WFDictionaryFieldValueItems'][0]['WFValue']['Value']['string']=='cleanup'
raw=plistlib.dumps(w)
for private in [b'192.168.',b'8765',b'Y_DOWNLOAD_TOKEN',b'x-api-key']:assert private not in raw
assert w['WFWorkflowName']=='Y Download On Device' and w['WFWorkflowTypes']==['ActionExtension']
print(json.dumps({'actions':len(actions),'control_flow':'PASS','output_references':'PASS','UTF16_token_ranges':'PASS','embedded_worker_matches_source':'PASS','native_Photos_and_postsave_cleanup':'PASS','cloud_backend_dependency':False,'physical_iPhone_tested':False},indent=2))
