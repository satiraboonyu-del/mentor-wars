"""Versioned multiplayer runway state machine. SQLite persistence is owned by server.py."""
import math, random, copy
OUTFITS=[('First Impression',42,.95,1),('Elegant Muse',38,.98,1),('City Icon',32,1.05,1.15),('Golden Hour',28,1.09,1.22),('Midnight Couture',23,1.16,1.38),('Diamond Empress',20,1.22,1.48),('Phoenix Rising',24,1.10,1.30),("The People's Queen",26,1.07,1.25)]
POWERS=('support','cheer','focus','poseLock')
POSE=((8,-5),(15,-9),(25,-15))
REWARDS=(36000,30000,24000)

def require(ok,msg='คำสั่งรันเวย์ไม่ถูกต้อง'):
    if not ok:raise ValueError(msg)

def empty():return [{'m':None,'o':None} for _ in range(5)]
def valid_partial(plan,n):
    if not isinstance(plan,list) or len(plan)!=5:return False
    if not all(isinstance(p,dict) and set(p)=={'m','o'} and (p['m'] is None or type(p['m']) is int and 0<=p['m']<n) and (p['o'] is None or type(p['o']) is int and 0<=p['o']<8) and (p['m'] is not None or p['o'] is None) for p in plan):return False
    ms=[p['m'] for p in plan[:n] if p['m'] is not None];os=[p['o'] for p in plan if p['o'] is not None];allm=[p['m'] for p in plan if p['m'] is not None]
    if len(ms)!=len(set(ms)) or len(os)!=len(set(os)) or any(allm.count(i)>2 for i in allm):return False
    if n<5 and plan[4]['m'] is not None and plan[4]['m'] not in [p['m'] for p in plan[:2]]:return False
    return True

def complete(plan,n):return valid_partial(plan,n) and all(p['m'] is not None and p['o'] is not None for p in plan) and len({p['m'] for p in plan})==n

def fill(plan,n):
    # Exhaustive 3–5 member roster search preserves as many manually chosen entries as possible.
    from itertools import permutations,product
    original=copy.deepcopy(plan) if valid_partial(plan,n) else empty()
    best=None;quality=-1
    for first in permutations(range(n)):
        for tail in product(range(n),repeat=5-n):
            ms=first+tail
            if n<5 and ms[4] not in ms[:2] or any(ms.count(m)>2 for m in ms):continue
            q=sum(p['m']==m for p,m in zip(original,ms))
            if q>quality:best=ms;quality=q
    require(best is not None,'จำนวนสมาชิกไม่รองรับ')
    out=[{'m':m,'o':p['o']} for m,p in zip(best,original)]
    used={p['o'] for p in out if p['o'] is not None}
    for p in out:
        if p['o'] is None:p['o']=next(i for i in range(8) if i not in used);used.add(p['o'])
    return out

def phase(r,p,now,seconds):r.update(phase=p,deadline=now+seconds*1000,ready=[])
def start(s,now):
    require(all(3<=len(t['members'])<=5 for t in s['teams']))
    s['stage']='runway';s['round']=1;s['runway']={'phase':'intro','deadline':now+120000,'ready':[],'drafts':[empty() for _ in range(3)],'plans':[None]*3,'locks':[None]*3,'used':[{'powers':[],'attack':[]} for _ in range(3)],'records':[[] for _ in range(3)],'safeIds':[]}

def ai(s,i):return bool(s['teams'][i].get('ai'))
def setup_strategy(s,now):
    r=s['runway'];r['locks']=[None]*3;phase(r,'strategy',now,45)

def effects(s,i):
    r=s['runway'];lock=r['locks'][i] or {'powers':[],'attack':[]};p=lock['powers'];attacked=any(i in (l or {}).get('attack',[]) for j,l in enumerate(r['locks']) if j!=i)
    mentor=s['teams'][i]['profile']['runway']
    return {'support':5 if 'support' in p else 0,'cheer':5 if 'cheer' in p else 0,'attack':3 if attacked and 'focus' not in p else 0,'focus':'focus' in p,'poseBoost':(.5 if mentor>=86 else .3) if 'poseLock' in p else 0}

def lock(s,i,value):
    r=s['runway'];u=r['used'][i];require(r['locks'][i] is None);require(isinstance(value,dict));p=value.get('powers',[]);a=value.get('attack',[])
    require(isinstance(p,list) and len(p)<=4 and all(type(x) is str and x in POWERS and x not in u['powers'] for x in p) and len(set(p))==len(p))
    require('poseLock' not in p or s['teams'][i]['profile']['runway']>80)
    require(isinstance(a,list) and len(a)<=2 and all(type(x) is int and 0<=x<3 and x!=i and x not in u['attack'] for x in a) and len(set(a))==len(a))
    r['locks'][i]={'powers':p[:],'attack':a[:]};u['powers']+=p;u['attack']+=a

def jsround(x):return math.floor(x+.5)
def score(s,i,steps,pose,held):
    r=s['runway'];k=s['round']-1;pick=r['plans'][i][k];p=s['teams'][i]['members'][pick['m']];o=OUTFITS[pick['o']]
    require(isinstance(steps,list) and len(steps)==10 and all(type(x) is int and x in (5,9,10) for x in steps));require(type(pose) is int and -1<=pose<=2 and type(held) is int and 0<=held<=8000);require(pose!=-1 or held==0)
    ok=pose>=0 and held>=6400;bonus=0 if pose==-1 else POSE[pose][0]+(4 if pick['o']==3 else 0) if ok else POSE[pose][1]
    perfect=all(x==10 for x in steps);wow=min(12,jsround(k*max(0,o[2]-.95)*10))+(4 if pick['o']==5 and k==4 else 0)
    raw=sum(steps);total=max(0,jsround(raw*o[2]+wow+(10+(8 if pick['o']==6 else 0) if perfect else 0)+bonus))
    return dict(m=pick['m'],id=p['id'],name=p['n'],talent=p['n'],outfit=pick['o'],round=k+1,steps=steps[:],raw=raw,perfect=perfect,wow=wow,score=total,pose=bonus,poseType=pose,poseSuccess=ok,success=perfect)

def submit(s,i,value):
    r=s['runway'];require(len(r['records'][i])==s['round']-1,'รอบนี้ส่งคะแนนแล้ว');require(isinstance(value,dict));r['records'][i].append(score(s,i,value.get('steps'),value.get('pose'),value.get('held')))

def bot_walk(s,i):
    r=s['runway'];k=s['round']-1;pick=r['plans'][i][k];p=s['teams'][i]['members'][pick['m']];o=OUTFITS[pick['o']];fx=effects(s,i)
    probability=max(.25,min(.94,.65+(p['s'][3]-60)*.008+(o[1]-30)*.008-(o[3]-1)*.12))
    steps=[]
    for j in range(10):
        chance=max(.15,min(.97,probability+p.get('edge',0)/100+(.02 if p['rank']=='SSS' else 0)+(.10 if j<fx['support'] else 0)+(.12 if j<fx['cheer'] else 0)-(.14 if j<fx['attack'] else 0)))
        steps.append(10 if random.random()<chance else (9 if random.random()<.25 else 5))
    pose=1 if p['s'][2]>=60 else 0;success=random.random()<min(.9,.45+p['s'][2]*.004+fx['poseBoost']*.25)
    submit(s,i,dict(steps=steps,pose=pose,held=7000 if success else 4900))

def finalize(s,now):
    r=s['runway'];records=r['records'];rank=sorted(range(3),key=lambda i:(-sum(x['score'] for x in records[i]),-max(x['score'] for x in records[i]),i));rs=[];r['safeIds']=[None]*3
    for j,i in enumerate(rank):
        t=s['teams'][i];t['fund']+=REWARDS[j];a=records[i];r['safeIds'][i]=min(a,key=lambda x:(-x['score'],-int(x['perfect']),x['id']))['id']
        for p in t['members']:
            walks=[x for x in a if x['id']==p['id']];p['s'][3]=min(100,p['s'][3]+min(2,len(walks)));p['s'][2]=min(100,p['s'][2]+min(1,sum(x['poseSuccess'] for x in walks)))
        rs.append(dict(teamIndex=i,name=t['name'],rank=j+1,total=sum(x['score'] for x in a),reward=REWARDS[j],shots=copy.deepcopy(a)))
    s['results']=rs;s['shots']=copy.deepcopy(records);s['history'].append(dict(no=s['campaign'],kind='runway',results=copy.deepcopy(rs)));phase(r,'final',now,120)

def drive(s,now):
    r=s['runway'];p=r['phase'];expired=now>=r['deadline'] and (p in ('final','midpoint') or r.pop('force42',False));changed=False
    if p in ('intro','midpoint','final'):
        for i in range(3):
            if ai(s,i) and i not in r['ready']:r['ready'].append(i);changed=True
        if len(r['ready'])==3 or expired:
            if p=='intro':phase(r,'fitting',now,90)
            elif p=='midpoint':s['round']=3;setup_strategy(s,now)
            else:phase(r,'complete',now,0)
            return True
    elif p=='fitting':
        for i in range(3):
            if r['plans'][i] is None and (ai(s,i) or expired):r['plans'][i]=fill(r['drafts'][i],len(s['teams'][i]['members']));changed=True
        if all(x is not None for x in r['plans']):setup_strategy(s,now);return True
    elif p=='strategy':
        for i in range(3):
            if r['locks'][i] is None and (ai(s,i) or expired):
                choices=[];u=r['used'][i];pick=r['plans'][i][s['round']-1]
                if ai(s,i) and pick['o']>=4 and 'support' not in u['powers']:choices=['support']
                lock(s,i,dict(powers=choices,attack=[]));changed=True
        if all(x is not None for x in r['locks']):phase(r,'walk',now,90);return True
    elif p=='walk':
        for i in range(3):
            if len(r['records'][i])<s['round'] and (ai(s,i) or expired):
                if ai(s,i):bot_walk(s,i)
                else:submit(s,i,dict(steps=[5]*10,pose=-1,held=0))
                changed=True
        if all(len(x)==s['round'] for x in r['records']):
            if s['round']==5:finalize(s,now)
            elif s['round']==2:phase(r,'midpoint',now,60)
            else:s['round']+=1;setup_strategy(s,now)
            return True
    return changed

def action(s,i,b,now):
    r=s['runway'];a=b.get('action');value=b.get('value');require(b.get('round')==s['round'],'รอบเปลี่ยนแล้ว');require(b.get('phase')==r['phase'],'ช่วงแข่งขันเปลี่ยนแล้ว'); 
    if a=='rw_continue':
        require(i==0 and now>=r['deadline'] and r['phase'] in ('intro','fitting','strategy','walk'))
        r['force42']=True;return
    require(now<r['deadline'] or r['phase'] in ('intro','fitting','strategy','walk'),'หมดเวลาแล้ว')
    if a=='rw_ready':require(r['phase'] in ('intro','midpoint','final'));require(i not in r['ready']);r['ready'].append(i)
    elif a in ('rw_draft','rw_plan'):
        require(r['phase']=='fitting' and r['plans'][i] is None);n=len(s['teams'][i]['members']);require(valid_partial(value,n));r['drafts'][i]=copy.deepcopy(value)
        if a=='rw_plan':require(complete(value,n));r['plans'][i]=copy.deepcopy(value)
    elif a=='rw_lock':require(r['phase']=='strategy');lock(s,i,value)
    elif a=='rw_walk':require(r['phase']=='walk');submit(s,i,value)
    else:raise ValueError('คำสั่งรันเวย์ไม่รองรับ')

def redact(v,s,i):
    r=s.get('runway')
    if not r:return
    p=r['phase'];out=dict(phase=p,deadline=r['deadline'],ready=r['ready'][:],draft=copy.deepcopy(r['drafts'][i]),plan=copy.deepcopy(r['plans'][i]),planned=[x is not None for x in r['plans']],locked=[x is not None for x in r['locks']],used=copy.deepcopy(r['used'][i]),records=[copy.deepcopy(x if j==i or p in ('final','complete') else x[:2] if s['round']>=2 and (p=='midpoint' or s['round']>=3) else []) for j,x in enumerate(r['records'])],counts=[len(x) for x in r['records']],safeIds=r['safeIds'][:])
    if p in ('strategy','walk'):out['performers']=[r['plans'][j][s['round']-1]['m'] for j in range(3)]
    if p=='walk':out['effects']=effects(s,i)
    v['runway']=out
