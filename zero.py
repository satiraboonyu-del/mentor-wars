"""Synchronized Campaign 04 state machine. All deadlines are room-clock milliseconds."""
import random,math
TARGET=(15,20,40)
def phase(s,k,n,sec):
 z=s['zero'];z.update(phase=k,start=n,end=n+sec*1000,ready=[])
def pick(s,n):
 z=s['zero'];z['seats']=[dict(id=t['members'][0]['id'] if t['members'] else None,done=False,locked=False, hint=0) for t in s['teams']]
 phase(s,'choose',n,30)
def start(s,n):
 s['stage']='zero';s['zero']=dict(r=0,rows=[],help=[2+(len(t['members'])==1) for t in s['teams']],used=[None]*3)
 phase(s,'intro',n,18)
def talent(s,i):
 return next((p for p in s['teams'][i]['members'] if p['id']==s['zero']['seats'][i]['id']),None)
def skills(p,n):
 if p is None:return n*.2,0
 e=p.get('edge',0);a=[round((p['effort']+p['other'][2])/2),p['s'][4],p['s'][0]]
 g=lambda v:0 if v>=75 else 1 if v>=60 else 2 if v>=45 else 3
 a=[g(max(0,min(100,round(v*(1+e/100))))) for v in a]
 return n*.2+[1,.8,.5,0][a[0]]+[1,.8,.5,0][a[1]],[60,40,30,0][a[2]]
def shot(s,i,t,mode):
 z=s['zero'];n=TARGET[z['r']];p=talent(s,i);d=abs(t-n) if t is not None else float('inf')
 lims=[.1]+{15:[.3,.5,1,2,3],20:[.4,.7,1.3,2.6,4],40:[.8,1.4,2.6,5.2,8]}[n][:]
 lims[1]*=1+{1:0,2:0.1,3:0.05}.get(len(s['teams'][i]['members']),0)
 vals=[100,95,90,80,65,40,0];lims.append(max(n,10))
 b=100 if d<=.1 else next((round(vals[j-1]+(vals[j]-vals[j-1])*(d-lims[j-1])/(lims[j]-lims[j-1]),2) for j in range(1,7) if d<=lims[j]),0)
 m=1.2 if mode=='auto' else next(v for l,v in zip([.1,.3,.5,1,2,float('inf')],[2,1.8,1.6,1.4,1.2,.8]) if d<=l) if mode=='gold' else 1
 label=next((v for l,v in zip(lims,['GOD SHOT','PERFECT','EXCELLENT','GREAT','GOOD','MISS','MISS']) if d<=l),'MISS')
 return dict(id=p['id'] if p else None,talent=p['n'] if p else '—',time=t,base=b,label=label,multi=m,mode=mode,score=round(b*m,2),round=z['r']+1,pose=f'Zero Gravity · {n} s',success=b>=80)
def lock(s,i,n,t):
 q=s['zero']['seats'][i];q.update(locked=True,time=t,lockEnd=n+5000)
def finish(s,i,gold,n):
 z=s['zero'];q=z['seats'][i];mode=None
 if not z['used'][i] and q['time'] is not None:
  if gold and n<q['lockEnd']:mode='gold'
  elif z['r']==2:mode='auto'
 if mode:z['used'][i]=mode
 q.update(done=True,result=shot(s,i,q['time'],mode))
def action(s,i,b,n):
 z=s['zero'];k=z['phase'];r=z['r'];a=b['action'];v=b.get('value')
 def check(ok):
  if not ok:raise ValueError('รอบเปลี่ยนแล้ว หรือใช้สิทธิ์ไปแล้ว')
 check(b.get('cue')==k+str(r))
 if a=='z_ready' and k in ('intro','choose','first','sealed','last52','third','duel1','duel2','duel3','bonus','winner','total'):
  if i not in z['ready']:z['ready'].append(i)
 elif a=='z_select' and k=='choose':
  check(i not in z['ready'] and any(p['id']==v for p in s['teams'][i]['members']));z['seats'][i]['id']=v
 elif k=='live':
  q=z['seats'][i];check(n>=z['start'] and not q['done'])
  if a=='z_snap':
   check(not q['locked']);dt=(n-z['start'])/1000
   # Capture timestamp derived from synchronized room clock, bounded by server receipt.
   check(type(v) in (int,float) and math.isfinite(v) and max(0,dt-2)<=v<=dt+.3 and v<TARGET[r]+10)
   lock(s,i,n,round(v,3))
  elif a=='z_help':
   fade,_=skills(talent(s,i),TARGET[r]);t=(n-z['start'])/1000
   check(not q['locked'] and z['help'][i]>0 and t>=fade+.45 and int(t)>=q['hint'])
   z['help'][i]-=1;q['hint']=int(t)+(3 if s['teams'][i]['profile']['sing']>=75 else 2)
  elif a=='z_finish':
   check(q['locked'] and (not v or (not z['used'][i] and q['time'] is not None)));finish(s,i,bool(v),n)
  else:check(False)
 else:check(False)
def drive(s,n):
 z=s['zero'];k=z['phase'];r=z['r'];teams=s['teams'];ready=all(i in z['ready'] or t.get('ai') or not t['members'] for i,t in enumerate(teams))
 if k=='live':
  changed=False
  for i,t in enumerate(teams):
   q=z['seats'][i]
   if q['done']:continue
   if not q['locked']:
    if t.get('ai') and n>=q['botAt']:
     lock(s,i,n,q['botTime']);finish(s,i,not z['used'][i] and abs(q['botTime']-TARGET[r])<=.5,n);changed=True
    elif n>=z['end'] or not t['members']:
     lock(s,i,n,None);finish(s,i,False,n);changed=True
   elif n>=q['lockEnd']:finish(s,i,False,n);changed=True
  if all(q['done'] for q in z['seats']):
   z['rows'].append([q['result'] for q in z['seats']]);phase(s,['first','sealed','last52'][r],n,15);return True
  return changed
 if not ready and n<z['end']:return False
 if k=='intro':pick(s,n)
 elif k=='choose':
  phase(s,'live',n+2500,TARGET[r]+10)
  for i,t in enumerate(teams):
   if not t.get('ai') or not t['members']:continue
   p=talent(s,i);fade,beat=skills(p,TARGET[r]);dt=max(0,min(TARGET[r]+9.9,round(TARGET[r]+(random.random()+random.random()-1)*(1+TARGET[r]*.11)*(1.6-beat/100-(fade-TARGET[r]*.2)*.16),3)))
   z['seats'][i].update(botAt=z['start']+int(dt*1000),botTime=dt)
 elif k in ('first','sealed'):z['r']+=1;pick(s,n)
 elif k=='total':return False
 else:phase(s,dict(last52='third',third='duel1',duel1='duel2',duel2='duel3',duel3='bonus',bonus='winner',winner='total')[k],n,12)
 return True
def results(s):
 z=s['zero'];rs=[]
 for i,t in enumerate(s['teams']):
  shots=[row[i] for row in z['rows']];rs.append(dict(teamIndex=i,name=t['name'],total=round(sum(q['score'] for q in shots),2),shots=shots,reward=0))
 rs.sort(key=lambda x:(-x['total'],sum(abs(q['time']-TARGET[q['round']-1]) if q['time']!=None else 100 for q in x['shots']),x['teamIndex']))
 for j,row in enumerate(rs):row['rank']=j+1
 return rs
def redact(v,s,i):
 if s['stage']!='zero':return
 z=v['zero'];k=z['phase']
 for j,q in enumerate(z.get('seats',[])):
  if j!=i:
   for field in ('time','lockEnd','hint','result','botAt','botTime'):q.pop(field,None)
 if k in ('choose','live','sealed','last52'):
  for r,row in enumerate(z['rows']):
   if r>0:
    for j,q in enumerate(row):
     if j!=i:row[j]=dict(mode=q['mode'],score=0,time=None,round=r+1)
