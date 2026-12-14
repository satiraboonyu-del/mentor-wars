import os,tempfile
os.environ['MW_DB']=os.path.join(tempfile.mkdtemp(),'test.sqlite')
import server as m
import random
clock=1000000
m.now=lambda:clock
prof=dict.fromkeys(['sing','dance','a','runway','p','g'],65)
def scenario(botwins):
 global clock
 random.seed(12+botwins)
 def join(i,room=''):
  return m.dispatch('/api/'+('join' if room else 'create'),'POST',dict(room=room,mode='2ai',name='Mentor '+str(i),color=i,avatar=i,profile=prof))
 a=join(0);room=a['room'];b=join(1,room);tokens=[a['token'],b['token']]
 def state(i=0):return m.dispatch('/api/state?room='+room,'GET',token=tokens[i])
 def act(i,action,value=None,**kw):return m.dispatch('/api/action','POST',dict(room=room,action=action,value=value,**kw),tokens[i])
 def fail(fn):
  try:fn()
  except ValueError:return
  raise AssertionError('expected rejection')
 def wait(pred,limit=150):
  global clock
  for _ in range(limit):
   s=state()
   if pred(s):return s
   clock+=1000
  raise AssertionError((s['stage'],s.get('black'),m.read(room).get('botPending')))
 fail(lambda:join(2,room));fail(lambda:act(1,'start'));act(0,'start');s=state();assert len(s['teams'])==3 and s['teams'][2]['ai'];assert len({t['colorIndex'] for t in s['teams']})==3;assert len({t['avatarIndex'] for t in s['teams']})==3
 assert 'token' not in s['teams'][2] and 'botMemory' not in s['teams'][2]
 act(0,'scout',0);assert 's' not in state(1)['pool'][0];act(0,'ready');act(1,'ready');wait(lambda s:s['stage']=='auction')
 # AI bids in actual lot and competes with both humans.
 wait(lambda s:s['live'] and s['live']['leader']==2);s=state();act(0,'bid',s['live']['price']+100,lot=0);wait(lambda s:s['live'] and s['live']['leader']==2);act(0,'pass',lot=0);act(1,'pass',lot=0);s=state();assert s['lotResult']['w']==2 and s['teams'][2]['money']<10000
 while state()['stage']=='auction':
  s=state();k=s['index']
  if s['live']:
   for i in [0,1]:
    ss=state();l=ss['live'];
    if l and not l['passed'][i] and l['leader']!=i:act(i,'pass',lot=k)
   wait(lambda x:x['lotResult'] is not None)
  for i in [0,1]:act(i,'nextlot',lot=k)
  wait(lambda x:x['stage']!='auction' or x['index']!=k)
 while state()['stage']=='fill':
  s=state();i=m.fill_turn(m.read(room))
  if i==2:wait(lambda x:x['stage']!='fill' or m.fill_turn(m.read(room))!=2);continue
  owned={p['id'] for t in s['teams'] for p in t['members']};act(i,'pick',next(p['id'] for p in s['pool'] if p['id'] not in owned))
 assert all(len(t['members'])==4 for t in state()['teams'])
 for i in [0,1]:act(i,'learn',12);act(i,'classdone');act(i,'traindone')
 s=wait(lambda s:s['stage']=='campaign');assert s['teams'][2]['fund']<100000 and m.read(room)['teams'][2]['tp']==0
 def campaign(n):
  for r in range(1,6):
   for i in [0,1]:
    s=state(i);act(i,'shot',dict(talent=s['teams'][i]['members'][0]['n'],pose='เบสิค',success=True,score=0 if botwins else (200-i*20)*(2 if r==5 else 1)),round=r,campaign=n)
   wait(lambda s:s['stage']!='campaign' or s['round']>r)
  s=state();assert s['stage']=='results';assert all(len(x['shots'])==5 for x in s['results']);assert any(x['score']>0 for x in next(x for x in s['results'] if x['teamIndex']==2)['shots'])
  for i in [0,1]:act(i,'ready')
  return wait(lambda s:s['stage']!='results')
 s=campaign(1);assert (s['black']['winner']==2)==botwins
 for i in [0,1]:
  if i in s['black']['losers']:act(i,'nominate',state(i)['teams'][i]['members'][0]['id'],brief=3)
 s=wait(lambda s:s['black']['phase']=='pleas')
 if not botwins:
  assert len(s['black']['nominees'])==2 and state(1)['black']['nominees']==[];act(0,'pleasdone');id=s['black']['nominees'][0]['id'];fail(lambda:act(1,'eliminate',id));act(0,'eliminate',id)
 else:assert s['black']['nominees']==[];wait(lambda s:s['black']['phase']=='door')
 s=state(1);assert 'eliminated' not in s['black'] and sum(len(t['members']) for t in s['teams'])==12
 s=wait(lambda s:s['black']['phase']=='survivor');assert sum(len(t['members']) for t in s['teams'])==11;fail(lambda:act(0,'survivornext'))
 clock+=15000
 for i in [0,1]:act(i,'survivornext')
 wait(lambda s:s['stage']=='academy' and s['campaign']==2)
 for i in [0,1]:act(i,'classdone');act(i,'traindone')
 wait(lambda s:s['stage']=='campaign');s=campaign(2);assert s['stage']=='done' and len(s['history'])==2
 print('PASS: 2 humans + AI, full flow, '+('AI winner' if botwins else 'AI loser')+', two campaigns',flush=True)
scenario(False);scenario(True)
