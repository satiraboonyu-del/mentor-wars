import random,math
def phase(q,k,n,d):
 q.update(k=k,start=n,end=n+d*1000,seq=q.get('seq',0)+1,ready=[])
def start(s,n):
 teams=s['teams']; order=[i for i,t in enumerate(teams) if t['members']]
 random.shuffle(order)
 order.sort(key=lambda i:-sum(any(r['teamIndex']==i and r['rank']==1 for r in h['results']) for h in s['history']))
 w=s['battle']['winner'];director=w if w in order else order[0]
 ids=[p['id'] for i in order for p in teams[i]['members']]
 q=dict(order=order,director=director,queue=[director]+[i for i in order if i!=director],cast=[None]*3,r=0,picks=[None]*3,takes=[],finals=[],quotes=random.sample(range(12),len(ids)),replies=random.sample(range(12),4),idx=0,used=[[False,False] for _ in teams])
 s.update(stage='heart',heart=q)
 phase(q,'intro',n,24)
def options(s,i):
 q=s['heart'];ids=[p['id'] for p in s['teams'][i]['members']]
 counts={x:sum(t['id']==x for t in q['takes']) for x in ids}
 return [x for x in ids if counts[x]==min(counts.values())]
def actor(q):
 return q['order'][q['idx']] if q['idx']<len(q['order']) else q['champ']
def candidates(s):
 q=s['heart'];return [p['id'] for i in q['order'] if q['idx']>=len(q['order']) or i==actor(q) for p in s['teams'][i]['members'] if all(x['id']!=p['id'] for x in q['finals'])]
def action(s,i,b,n,req):
 q=s['heart'];k=q['k'];v=b.get('value')
 req(b.get('action')=='heart78' and b.get('seq')==q['seq'] and i in q['order'] and i not in q['ready'])
 if k=='cast':
  req(i==q['director'] and type(v)==int and v in range(3) and v not in q['cast'])
  q['cast'][q['queue'].pop(0)]=v
  if len(q['queue'])==1 and q['cast'].count(None)==1:q['cast'][q['queue'].pop()]=next(x for x in range(3) if x not in q['cast'])
 elif k=='pick':
  req(v in options(s,i));q['picks'][i]=v
 elif k=='play':
  if b.get('skill') in [0,1] and type(b.get('skill'))==int:
   q['used'][i][b['skill']]=True;return
  req(type(v) in (float,int) and 0<=v<=100 and n-q['start']>=48000)
  q['takes'].append(dict(i=i,id=q['picks'][i],score=round(v,1),r=q['r']))
 elif k=='final':
  req(i==actor(q) and v in candidates(s));q['selected']=v
 elif k=='buff':
  req(i==actor(q) and type(v)==int and v in range(4))
  q['finals'].append(dict(id=q['selected'],team=i,b=v,extra=q['idx']>=len(q['order'])))
 elif k!='brief':req(False)
 q['ready'].append(i)
def drive(s,n,req):
 q=s['heart'];k=q['k'];teams=s['teams'];order=q['order']
 if k=='end':return False
 expired=n>=q['end'];elapsed=n-q['start']
 if k in ('cast','pick','play','final','buff','brief'):
  need=[q['director']] if k=='cast' else [actor(q)] if k in ('final','buff') else order
  for i in need:
   if i in q['ready']:continue
   ai=teams[i].get('ai')
   if k=='final' and len(candidates(s))==1:pass
   elif not expired and not(ai and elapsed>=(49000 if k=='play' else 2500)):continue
   v=None
   if k=='cast':v=random.choice([x for x in range(3) if x not in q['cast']])
   if k=='pick':v=random.choice(options(s,i))
   if k=='play':v=random.randint(53,84) if ai else 0
   if k=='final':v=max(candidates(s),key=lambda x:max([t['score'] for t in q['takes'] if t['id']==x] or [-1]))
   if k=='buff':v=random.randrange(4)
   action(s,i,dict(action='heart78',value=v,seq=q['seq']),n,req)
   return True
  if not all(i in q['ready'] for i in need):return False
 elif not expired:return False
 def go(key,d):phase(q,key,n,d)
 if k in ('intro','cast'):go('cast',20) if q['queue'] else go('brief',60)
 elif k=='brief' or k=='result' and q['r']<3:
  q['picks']=[None]*3;go('pick',30)
 elif k=='pick':go('play',135)
 elif k=='play':q['r']+=1;go('result',5)
 elif k=='result':
  rank=[dict(i=i,id=p['id'],score=max([t['score'] for t in q['takes'] if t['id']==p['id']] or [-1])) for i in order for p in teams[i]['members']]
  random.shuffle(rank);rank.sort(key=lambda x:-x['score']);q.update(rank=rank,champ=rank[0]['i']);go('studio',11)
 elif k=='studio' or k=='reply' and q['idx']<len(order):go('speech',4+4*len(teams[actor(q)]['members']))
 elif k=='speech' or k=='reveal':go('final',30)
 elif k=='final':go('buff',25)
 elif k=='buff':q['idx']+=1;go('reply',6)
 elif k=='reply' and q['idx']==len(order) and candidates(s):go('reveal',26)
 else:
  while len(q['finals'])<4 and candidates(s):
   x=next(x for x in q['rank'] if x['id'] in candidates(s))
   q['finals'].append(dict(id=x['id'],team=x['i'],extra=True,b=0))
  go('end',0)
 return True
def redact(v,i):
 q=v['heart']
 if q['k'] not in ('reveal','end') and q['idx']<len(q['order'])+1 and not(q['idx']==len(q['order']) and q['k'] in ('final','buff')):
  q.pop('rank',None);q.pop('champ',None)
  q['takes']=[t for t in q['takes'] if t['i']==i]
