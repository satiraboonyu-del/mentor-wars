import random,copy
def phase(q,k,n,seconds):
 q.update(k=k,end=n+seconds*1000,start=n,ready=[])
def start(s,n):
 s.update(stage='battle',campaign=5,battle=dict(wins=[0]*3,rounds=[],fighters=[None]*3,sub=[None]*3,nom=[],poses=[0]*3))
 phase(s['battle'],'intro',n,46)
def active(s):return [i for i,t in enumerate(s['teams']) if t['members']]
def available(s,i):
 ids=[p['id'] for p in s['teams'][i]['members']]
 past=[x['id'] for row in s['battle']['rounds'] for x in row if x['i']==i]
 return [v for v in ids if past.count(v)==min(map(past.count,ids))]
def low(lst):return sorted(lst,key=lambda x:(x['score'],random.random()))
def action(s,i,b,n,check):
 q=s['battle'];k=q['k'];v=b.get('value');a=b['action']
 check(b.get('cue')==q['start'] and i in active(s) and i not in q['ready'])
 if a=='bstep':
  check(k=='walk' and type(v) in (float,int) and 0<=v<=70)
  q.setdefault('live',[0]*3)[i]=v
  return
 if a=='bpose':
  check(k=='walk' and type(v)==int and 0<=v<3)
  q['poses'][i]|=1<<v;return
 if a=='bselect':
  check(k=='pick' and v in available(s,i));q['fighters'][i]=v;return
 check(a=='bready')
 if k=='pick':
  check(v in available(s,i));q['fighters'][i]=v
 elif k=='walk':
  check(n-q['start']>=30000 and isinstance(v,dict))
  check(all(type(v.get(key)) in (float,int) and 0<=v[key]<=high for key,high in [('walk',70),('post',30),('err',12000)]))
  q['sub'][i]={key:v[key] for key in ('walk','post','err')}
 elif k=='nom':
  check(i!=q['winner'] and isinstance(v,dict))
  ids=v.get('ids',[]);pool=[x for x in q['pool'] if x['i']==i]
  check(type(ids)==list and len(ids)==q['quota'][i] and all(type(j)==int and j in [x['id'] for x in pool] for j in ids) and len(ids)==len(set(ids)))
  check(q['pool'][0]['i']!=i or q['pool'][0]['id'] in ids)
  check(type(v.get('brief'))==int and 0<=v['brief']<12)
  q['nom'] += [dict(x,brief=v['brief']) for x in pool if x['id'] in ids]
 elif k=='judge':
  check(i==q['winner'] and type(v)==list and len(v)==len(q['nom'])-1 and all(type(j)==int and j in [x['id'] for x in q['nom']] for j in v) and len(set(v))==len(v))
  q['cut']=v
 elif k=='spell':
  check(i==q['winner'] and v in ['stress','grace']);q['spell']=v
 else:check(k in ['intro','result','award'])
 q['ready'].append(i)
def finish(s,n):
 q=s['battle'];row=[]
 for i in active(s):
  sub=q['sub'][i] or (dict(walk=random.randint(34,61),post=random.randint(14,26),err=2000) if s['teams'][i].get('ai') else dict(walk=0,post=0,err=11000))
  row.append(dict(sub,i=i,id=q['fighters'][i],score=round(sub['walk']+sub['post'],2)))
 row.sort(key=lambda x:(-x['score'],x['err'],random.random()))
 q['rounds'].append(row);q['wins'][row[0]['i']]+=1
 q['fighters']=[None]*3;q['sub']=[None]*3;q['poses']=[0]*3
 phase(q,'result',n,10)
def award(s,n):
 q=s['battle'];best={}
 for row in q['rounds']:
  for x in row:
   if x['id'] not in best or x['score']>best[x['id']]['score']:best[x['id']]=x
 def rank(i):
  scores=[x['score'] for x in best.values() if x['i']==i]
  return (-q['wins'][i],-sum(scores)/len(scores),-max(scores),[x['i'] for x in q['rounds'][-1]].index(i))
 order=sorted(active(s),key=rank);q['winner']=order[0]
 pool=q['pool']=low([x for x in best.values() if x['i']!=q['winner']])
 quota=q['quota']=[0]*3
 if pool:
  quota[pool[0]['i']]=1
  counts=[[x['i'] for x in pool].count(i) for i in range(3)]
  for i in order[1:]:
   if counts[i]>quota[i] and sum(quota)<3:quota[i]+=1
  while sum(quota)<min(3,len(pool)):
   quota[max((i for i in range(3) if counts[i]>quota[i]),key=lambda i:len(s['teams'][i]['members']))]+=1
 s['results']=[dict(teamIndex=i,name=s['teams'][i]['name'],rank=j+1,total=q['wins'][i],reward=0,shots=[dict(x,talent=next(p['n'] for p in s['teams'][i]['members'] if p['id']==x['id']),pose='Runway Battle',success=True) for x in best.values() if x['i']==i]) for j,i in enumerate(order)]
 s['history'].append(dict(no=5,results=copy.deepcopy(s['results'])))
 phase(q,'award',n,29)
def drive(s,n,mark):
 q=s['battle'];k=q['k'];w=q.get('winner')
 if k=='end':return False
 need=[i for i in active(s) if not s['teams'][i].get('ai')]
 if k=='nom':need=[i for i in need if q['quota'][i]]
 if k in ['judge','spell']:need=[w] if w in need else []
 if n<q['end'] and (k in ['throne','door','return'] or any(i not in q['ready'] for i in need) or not need and n<q['start']+5000):return False
 if k in ['intro','result']:
  if max(q['wins'])>=3 or len(q['rounds'])==6:award(s,n)
  else:phase(q,'pick',n,68 if len(q['rounds'])==2 else 60)
 elif k=='pick':
  for i in active(s):
   if q['fighters'][i] is None:q['fighters'][i]=random.choice(available(s,i))
  q['live']=[0]*3;phase(q,'walk',n,50)
 elif k=='walk':finish(s,n)
 elif k=='award':phase(q,'nom' if len(q['pool'])>=2 else 'end',n,40)
 elif k=='nom':
  for i,count in enumerate(q['quota']):
   if not any(x['i']==i for x in q['nom']):q['nom'] += [dict(x,brief=random.randrange(12)) for x in q['pool'] if x['i']==i][:count]
  phase(q,'throne',n,13+4*len(q['nom']))
 elif k=='throne':phase(q,'judge',n,90)
 elif k=='judge':
  if not q.get('cut'):q['cut']=[x['id'] for x in low(q['nom'])[:-1]]
  q['survivor']=next(x for x in q['nom'] if x['id'] not in q['cut'])
  phase(q,'spell',n,12)
 elif k=='spell':phase(q,'door',n,9)
 elif k=='door':
  q['out']=[]
  for i,t in enumerate(s['teams']):
   removed=[p for p in t['members'] if p['id'] in q['cut']]
   q['out'] += [dict(i=i,p=p) for p in removed]
   t['members']=[p for p in t['members'] if p not in removed];t['eliminated']=not t['members']
   for p in t['members']:
    p.update(fire=min(20,5*2**max(0,3-len(t['members']))) if removed else 0,grace=0,rally=0,jealousy=0,privateTP=0)
    if i==w:p['stress']=0
    if q['survivor']['id']==p['id']:p[q.get('spell','grace')]=15
    elif q['survivor']['i']==i and q.get('spell')=='stress':p['rally']=10
    mark(p)
  phase(q,'return',n,20)
 elif k=='return':phase(q,'end',n,0)
 return True
def redact(v,i):
 q=v['battle'];q.pop('sub',None)
 if q['k']=='walk' and v['serverTime']-q['start']>=14000:q.pop('live',None)
 if q['k']=='pick':q['fighters']=[x if j==i else None for j,x in enumerate(q['fighters'])]
 if q['k']=='nom' or i!=q.get('winner') and q['k'] not in ('return','end'):
  q['nom']=[];q.pop('cut',None);q.pop('survivor',None);q.pop('spell',None)

