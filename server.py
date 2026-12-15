"""MENTOR WARS room server, Python 3.10+; standard library only."""
import json, sqlite3, threading, time, random, secrets, string, os, math, copy
import runway as rw
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
ROOT=Path(__file__).resolve().parent
DATA=json.loads((ROOT/'rules.json').read_text())
LOCK=threading.RLock()
DB_PATH=Path(os.environ.get('MW_DB',str(ROOT/'rooms.sqlite3')))
DB_PATH.parent.mkdir(parents=True,exist_ok=True)
DB=sqlite3.connect(str(DB_PATH),check_same_thread=False,timeout=15)
DB.execute('PRAGMA journal_mode=WAL');DB.execute('PRAGMA synchronous=FULL')
DB.execute('create table if not exists rooms(code text primary key, state text not null)'); DB.commit()
def now(): return int(time.time()*1000)
def require(ok,msg='คำสั่งไม่ถูกต้องหรือไม่ถึงคิว'): 
    if not ok: raise ValueError(msg)
def integer(x,lo,hi):
    require(type(x) is int and lo<=x<=hi);return x
def pool():
    ranks=list('')+['SS']*4+['S']*10+['A']*16+['B']*10;random.shuffle(ranks);p=[]
    for i,(n,r) in enumerate(zip(DATA['names'],ranks)):
        lo,hi={'SS':(55,77),'S':(48,70),'A':(38,63),'B':(25,55)}[r]
        p.append(dict(id=i+1,n=n,rank=r,s=[random.randint(lo,hi) for _ in range(6)],other=[random.randint(25,60),random.randint(lo,hi),random.randint(lo,hi)],ego=random.randint(20,65),ambition=random.randint(35,80),effort=random.randint(35,80)))
    out=sum([random.sample([x for x in p if x['rank']==r],n) for r,n in zip(['SS','S','A','B'],[3,5,8,4])],[]);random.shuffle(out);return out
def read(code):
    row=DB.execute('select state from rooms where code=?',(code,)).fetchone();require(row,'ไม่พบห้อง');return json.loads(row[0])
def write(s):
    DB.execute('insert or replace into rooms values (?,?)',(s['code'],json.dumps(s,ensure_ascii=False)));DB.commit()
def bump(s):s['rev']+=1;write(s)
def team(body,s):
    name=str(body.get('name','')).strip()[:24];require(name,'กรุณาตั้งชื่อ');require(all(t['name']!=name for t in s['teams']),'ชื่อซ้ำ')
    c=integer(body.get('color'),0,2);a=integer(body.get('avatar'),0,5);require(all(t['colorIndex']!=c for t in s['teams']),'สีนี้มีคนเลือกแล้ว');require(all(t['avatarIndex']!=a for t in s['teams']),'รูปนี้มีคนเลือกแล้ว')
    p={k:integer(body.get('profile',{}).get(k),40,90) for k in ['sing','dance','a','runway','p','g']};require(sum(p.values())<=390,'แต้มเกิน 390');p['name']=name
    return dict(name=name,profile=p,colorIndex=c,avatarIndex=a,money=10000,fund=100000,members=[],scouts=10,seen=[],favorites=[],tp=20,classDone=False,trainingDone=False,log=[],token=secrets.token_urlsafe(32))
def get_player(s,token):
    for i,t in enumerate(s['teams']):
        if secrets.compare_digest(t['token'],str(token)):return i
    raise ValueError('เซสชันไม่ถูกต้อง')
def remaining(s):
    owned={p['id'] for t in s['teams'] for p in t['members']};return [p for p in s['pool'] if p['id'] not in owned]
def fill_turn(s):return next((i for i in s.get('fillOrder',[]) if len(s['teams'][i]['members'])<4),None)
def lot(s):
    if all(len(t['members'])>=4 for t in s['teams']):
        s['live']=None;s['lotResult']=None;training(s);return
    if s['index']>=len(s['pool']):
        s['stage']='fill';s['fillOrder']=sorted(range(3),key=lambda i:(-s['teams'][i]['money'],i));s['live']=None;return
    s['stage']='auction';s['live']=dict(price=0,leader=-1,passed=[len(t['members'])>=4 or t['money']<100 for t in s['teams']],deadline=now()+45000,feed=[]);s['lotResult']=None
def settle(s):
    l=s['live'];p=s['pool'][s['index']];w=l['leader'];
    if w>=0:s['teams'][w]['money']-=l['price'];s['teams'][w]['members'].append(copy.deepcopy(p))
    s['lotResult']=dict(id=p['id'],name=p['n'],w=w,price=l['price'],feed=l['feed'],ready=[],deadline=now()+12000);s['archive'].append({k:copy.deepcopy(v) for k,v in s['lotResult'].items() if k not in ('ready','deadline')});s['live']=None
def advance_lot(s):s['index']+=1;s['lotResult']=None;lot(s)
def training(s):
    s['stage']='academy';s['shots']=[[] for _ in range(3)];s['round']=1;s.pop('campaignReady',None)
    for t in s['teams']:
        t['tp']=20;t['classDone']=False;t['trainingDone']=False;t['log']=[];t['before']={'skills':{str(p['id']):p['s'][:] for p in t['members']},'fund':t['fund'],'tp':20}
        for p in t['members']:p['classes44']=0
def results(s):
    ranks=sorted(range(3),key=lambda i:(-sum(x['score'] for x in s['shots'][i]),-max(x['score'] for x in s['shots'][i]),i));rs=[]
    for j,i in enumerate(ranks):
        t=s['teams'][i];sh=s['shots'][i];reward=[36000,30000,24000][j];t['fund']+=reward
        for p in t['members']:
            h=[x for x in sh if x['talent']==p['n']];ok=sum(x['success'] for x in h);adv=sum(x['success'] and x['pose'] in ['ท่าพิเศษ','เมจิกโมเมนต์'] for x in h);p['s'][4]=min(100,p['s'][4]+len(h));p['s'][2]=min(100,p['s'][2]+adv//2);p['other'][2]=max(0,min(100,p['other'][2]+2*ok-len(h)))
        rs.append(dict(teamIndex=i,name=t['name'],rank=j+1,total=round(sum(x['score'] for x in sh),1),reward=reward,shots=sh))
    s['results']=rs;s['history'].append(dict(no=s['campaign'],results=copy.deepcopy(rs)));s['stage']='results';s['ready']=[]
def average(s,i,p):
    shots=[x for h in s['history'] for r in h['results'] if r['teamIndex']==i for x in r['shots'] if x['talent']==p['n']];return sum(x['score'] for x in shots)/len(shots) if shots else sum(p['s'])/6*.7
def black(s):
    if s['campaign']>=2 and not (s.get('runwayV6') and s['campaign']==2):s['stage']='done';return
    s['stage']='blackroom';s['black']=dict(winner=s['results'][0]['teamIndex'],losers=[r['teamIndex'] for r in s['results'][1:]],nominees=[],phase='prep',deadline=now()+60000,ready=[])
def eligible(s,i):
    safe=s.get('runway',{}).get('safeIds',[])
    return [p for p in s['teams'][i]['members'] if not safe or p['id']!=safe[i]]
def phase(b,k,sec):b['phase']=k;b['deadline']=now()+sec*1000
def eliminate(s,id):
    b=s['black'];n=next(x for x in b['nominees'] if x['id']==id);t=s['teams'][n['ti']];p=next(x for x in t['members'] if x['id']==id);b['eliminated']={**n,'member':p,'memberIndex':t['members'].index(p)};b['survivors']=[x for x in b['nominees'] if x['id']!=id];t['members']=[x for x in t['members'] if x['id']!=id];phase(b,'door',9)
def tick(s):
    n=now();st=s['stage']
    if st=='fill' and fill_turn(s) is None and all(len(t['members'])==4 for t in s['teams']):
        training(s);return True
    if st=='auction':
        l=s['live'];r=s.get('lotResult')
        if l and (n>=l['deadline'] or all(x or i==l['leader'] for i,x in enumerate(l['passed']))):settle(s);return True
        if r and n>=r['deadline']:advance_lot(s);return True
    if st=='blackroom':
        b=s['black'];k=b['phase']
        if k=='prep' and n>=b['deadline']:
            for i in b['losers']:
                if not any(x['ti']==i for x in b['nominees']):
                    p=min(eligible(s,i),key=lambda p:(average(s,i,p),p['id']));b['nominees'].append(dict(ti=i,id=p['id'],brief=0))
            phase(b,'throne',5);return True
        if k=='throne' and n>=b['deadline']:phase(b,'pleas',60);return True
        if k=='pleas' and n>=b['deadline']:phase(b,'judge',60);return True
        if k=='judge' and n>=b['deadline']:
            x=min(b['nominees'],key=lambda x:(average(s,x['ti'],next(p for p in s['teams'][x['ti']]['members'] if p['id']==x['id'])),x['id']));eliminate(s,x['id']);return True
        if k=='door' and n>=b['deadline']:phase(b,'survivor',15);return True
    return False
def action(s,i,b):
    a=b.get('action');t=s['teams'][i];st=s['stage'];arg=b.get('value');
    if st=='runway':rw.action(s,i,b,now());return
    if a=='restartcampaign':
        require(st=='campaign' and s['campaign']==1 and i==0,'เฉพาะเจ้าของห้องใน Campaign 1')
        require(b.get('epoch',0)==s.get('campaignEpoch',0),'สถานะเปลี่ยนแล้ว')
        require(len(s['teams'])==3 and all(t['trainingDone'] for t in s['teams']),'ทีมยังฝึกไม่ครบ')
        s['campaignEpoch']=s.get('campaignEpoch',0)+1
        s['campaignReady']=[j for j,t in enumerate(s['teams']) if t.get('ai')]
        s['round']=1;s['shots']=[[],[],[]];s.pop('botPending',None)
        for t in s['teams']:t.get('botMemory',{}).pop('1',None)
    elif a=='campaignready':
        require(st=='campaign' and 'campaignReady' in s and b.get('epoch',0)==s.get('campaignEpoch',0),'แคมเปญเปลี่ยนแล้ว')
        if i not in s['campaignReady']:s['campaignReady'].append(i)
    elif a=='start':
        require(st=='lobby' and i==0 and len(s['teams'])==human_limit(s),'จำนวนเมเทอร์จริงยังไม่ครบ');
        if human_limit(s)==2:add_bot(s)
        s['stage']='audition';s['ready']=[]
    elif a=='scout':
        require(st=='audition');k=integer(arg,0,19);require(t['scouts']>0 and k not in t['seen']);t['seen'].append(k);t['scouts']-=1
    elif a=='fav':
        require(st in ('audition','auction'));k=integer(arg,1,40);require(any(p['id']==k for p in s['pool']));t['favorites'].remove(k) if k in t['favorites'] else t['favorites'].append(k)
    elif a=='ready':
        require(st in ('audition','results'));require(i not in s['ready']);s['ready'].append(i)
        if len(s['ready'])==3:lot(s) if st=='audition' else black(s)
    elif a in ('bid','pass'):
        l=s.get('live');require(st=='auction' and l and b.get('lot')==s['index'] and now()<l['deadline'],'ล็อตหมดเวลาแล้ว');require(not l['passed'][i] and l['leader']!=i and len(t['members'])<4,'เสนอราคาไม่ได้')
        if a=='bid':
            v=integer(arg,l['price']+100,t['money']);require(v%100==0);l['price']=v;l['leader']=i
        else:l['passed'][i]=True;v=None
        l['feed'].insert(0,dict(i=i,amount=v,left=max(0,math.ceil((l['deadline']-now())/1000))))
        if all(x or j==l['leader'] for j,x in enumerate(l['passed'])):settle(s)
    elif a=='nextlot':
        r=s.get('lotResult');require(st=='auction' and r and b.get('lot')==s['index']);require(i not in r['ready']);r['ready'].append(i)
        if len(r['ready'])==3:advance_lot(s)
    elif a=='pick':
        require(st=='fill' and fill_turn(s)==i,'ยังไม่ถึงคิว');p=next((p for p in remaining(s) if p['id']==arg),None);require(p);t['members'].append(copy.deepcopy(p));
        if fill_turn(s) is None:training(s)
    elif a=='learn':
        require(st=='academy' and not t['classDone']);c=DATA['classes'][integer(arg,0,17)];require(t['fund']>=c[1] and all(p.get('classes44',0)<2 for p in t['members']),'เงินหรือสิทธิ์ไม่พอ');t['fund']-=c[1]
        for p in t['members']:
            for k,v in [(c[2],c[3]),(c[4],c[5])]:p['s'][k]=min(100,p['s'][k]+(math.ceil(v/2) if p['s'][k]>=80 else v))
            p['classes44']=p.get('classes44',0)+1
        t['log'].append(c[0]+' • ทั้งทีม')
    elif a=='classdone':require(st=='academy' and not t['classDone']);t['classDone']=True
    elif a=='private':
        require(st=='academy' and t['classDone'] and not t['trainingDone'] and t['tp']>=2);k=integer(b.get('skill'),0,5);p=next((p for p in t['members'] if p['id']==arg),None);require(p and p['s'][k]<100);p['s'][k]=min(100,p['s'][k]+(1 if p['s'][k]>=80 else 2));t['tp']-=2;t['log'].append(p['n']+' • Private '+str(k+1))
    elif a=='traindone':
        require(st=='academy' and t['classDone'] and not t['trainingDone']);t['trainingDone']=True
        if all(t['trainingDone'] for t in s['teams']):
            if s.get('runwayV6') and s['campaign']==2:rw.start(s,now())
            else:
                s['stage']='campaign'
                if s.get('campaignSync') and s['campaign']==1:s['campaignReady']=[j for j,t in enumerate(s['teams']) if t.get('ai')]
    elif a=='shot':
        require(b.get('epoch',0)==s.get('campaignEpoch',0),'แคมเปญถูกเริ่มใหม่ กรุณารีเฟรช')
        require('campaignReady' not in s or len(s['campaignReady'])==3,'รอทุกทีมพร้อม')
        require(st=='campaign' and b.get('campaign')==s['campaign'] and b.get('round')==s['round'] and len(s['shots'][i])==s['round']-1,'ส่งรอบนี้แล้วหรือไม่ตรงรอบ');r=arg;require(isinstance(r,dict) and any(p['n']==r.get('talent') for p in t['members']));require(type(r.get('success')) is bool);score=r.get('score');require(type(score) in (int,float) and math.isfinite(score) and 0<=score<= (600 if s['round']==5 else 300),'คะแนนผิดช่วง');pose=str(r.get('pose',''))[:40];s['shots'][i].append(dict(talent=r['talent'],pose=pose,success=r['success'],score=round(score,1),round=s['round']))
        if all(len(sh)==s['round'] for sh in s['shots']):
            if s['round']==5:results(s)
            else:s['round']+=1
    elif a=='nominate':
        z=s['black'];require(st=='blackroom' and z['phase']=='prep' and i in z['losers'] and not any(x['ti']==i for x in z['nominees']));require(any(p['id']==arg for p in eligible(s,i)),'สมาชิก Safe Zone ห้ามส่งเข้าห้องดำ');z['nominees'].append(dict(ti=i,id=arg,brief=integer(b.get('brief'),0,9)))
        if len(z['nominees'])==2:phase(z,'throne',5)
    elif a=='pleasdone':
        z=s['black'];require(st=='blackroom' and z['phase']=='pleas' and i==z['winner']);phase(z,'judge',60)
    elif a=='eliminate':
        z=s['black'];require(st=='blackroom' and z['phase']=='judge' and i==z['winner'] and any(x['id']==arg for x in z['nominees']));eliminate(s,arg)
    elif a=='survivornext':
        z=s['black'];require(st=='blackroom' and z['phase']=='survivor' and now()>=z['deadline'] and i not in z['ready']);z['ready'].append(i)
        if len(z['ready'])==3:
            s['blackArchive'].append(z);s['black']=None
            if s.get('runwayV6') and s['campaign']==2:s['stage']='done'
            else:s['campaign']+=1;training(s)
    else:raise ValueError('คำสั่งไม่รองรับ')
def human_limit(s):return 2 if s.get('mode')=='2ai' else 3

def add_bot(s):
    names={t['name'] for t in s['teams']};name='เมเทอร์ ออโรร่า (AI)'
    while name in names:name+=' AI'
    b=team(dict(name=name,color=next(i for i in range(3) if all(t['colorIndex']!=i for t in s['teams'])),avatar=next(i for i in range(6) if all(t['avatarIndex']!=i for t in s['teams'])),profile=dict(sing=50,dance=55,a=75,runway=60,p=80,g=70)),s)
    b['ai']=True;b['botMemory']={};s['teams'].append(b)

def strength(p):return .4*p['s'][4]+.25*p['other'][1]+.2*p['s'][2]+.15*p['other'][2]

def bot_shot(s,i,t):
    r=s['round'];mem=t.setdefault('botMemory',{});key=str(s['campaign']);m=mem.setdefault(key,dict(magic=0,last=False,used=[]));p=max(t['members'],key=lambda p:strength(p)+random.uniform(-8,8));a=t['profile'];pose=random.choice([0,1,2])
    if r in (2,5) and m['magic']<2:pose=3
    power=next((x for x in [2,0,1] if x not in m['used'] and r in (2,4,5)),None)
    if power is not None:m['used'].append(power)
    chance=[90,76,64,46][pose]+round((p['s'][4]-50)/8)+round((p['other'][1]-50)/10)+round((p['s'][2]-50)/9)+round((p['other'][2]-50)/10)-(10 if p['ego']>=75 else 5 if p['ego']>=60 else 0)+round((a['a']-65)*.16+(a['p']-65)*.12+(a['g']-65)*.12)
    points=[20,30,42,65][pose]
    if pose==3:
        if m['magic']==1:
            if m['last']:points=85;chance-=8
            else:chance+=15
        m['magic']+=1
    mood=(4+(r-3)*4) if r>=3 else 0
    chance+=mood if p['rank'] in ('SS','S') else -mood if p['rank']=='B' and power!=0 else 0
    if power==2:chance+=20
    if power==0:chance+=10
    if power==1:points+=min(20,points)
    ok=random.random()*100<max(18,min(96,chance));base=round(strength(p)*.6);hit=0;streak=0;beats=4 if a['a']>=85 else 2 if a['a']<50 else 3
    if ok:
        for j in range(beats):
            if random.random()<[.83,.73,.62,.52][min(streak,3)]:hit+=3+2*streak;streak+=1
            else:streak=0
        if streak==beats:hit+=4
    if pose==3:m['last']=ok
    raw=base+points+hit+round(random.randint(15,30)*.3*(1.1 if a['g']>=85 else .9 if a['g']<50 else 1),1) if ok else base/2
    return dict(talent=p['n'],pose=['เบสิค','ท่ายาก','ท่าพิเศษ','เมจิกโมเมนต์'][pose],success=ok,score=round(raw*(2 if r==5 else 1),1))

def bot_plan(s,i):
    t=s['teams'][i];st=s['stage'];z=s.get('black');r=s.get('lotResult');l=s.get('live');k=None;delay=1000
    if st in ('audition','results') and i not in s['ready']:k=(st,s['campaign']);cmd=dict(action='ready');delay=1800
    elif st=='auction' and l and not l['passed'][i] and l['leader']!=i:
        p=s['pool'][s['index']];slots=4-len(t['members']);cap=min(t['money'],max(100, int((t['money']/max(1,slots))//100)*100),max(100, int((strength(p)*38-400)//100)*100));v=l['price']+100
        k=('bid',s['index'],l['price'],l['leader']);cmd=dict(action='bid',value=v,lot=s['index']) if v<=cap else dict(action='pass',lot=s['index']);delay=2200
    elif st=='auction' and r and i not in r['ready']:k=('nextlot',s['index']);cmd=dict(action='nextlot',lot=s['index']);delay=1300
    elif st=='fill' and fill_turn(s)==i:k=('pick',len(t['members']));cmd=dict(action='pick',value=max(remaining(s),key=strength)['id']);delay=1000
    elif st=='academy' and not t['trainingDone']:
        count=t['members'][0].get('classes44',0);k=('train',s['campaign'],count,t['classDone'],t['tp']);delay=650
        if not t['classDone']:
            if count<2 and t['fund']>=12000:
                # Reserve money for future rounds; choose photo/acting courses.
                tier=2 if t['fund']>=108000 else 1 if t['fund']>=60000 else 0
                cmd=dict(action='learn',value=(12 if count==0 else 6)+tier)
            else:cmd=dict(action='classdone')
        elif t['tp']>=2 and any(p['s'][j]<100 for p in t['members'] for j in (2,4,5)):
            p,j=min(((p,j) for p in t['members'] for j in (2,4,5) if p['s'][j]<100),key=lambda x:x[0]['s'][x[1]]);cmd=dict(action='private',value=p['id'],skill=j);delay=350
        else:cmd=dict(action='traindone')
    elif st=='campaign' and ('campaignReady' not in s or len(s['campaignReady'])==3) and len(s['shots'][i])<s['round']:k=('shot',s['campaign'],s['round']);cmd=dict(action='botshot');delay=10000
    elif st=='blackroom':
        phase_=z['phase'];k=('black',s['campaign'],phase_);delay=3500
        if phase_=='prep' and i in z['losers'] and not any(n['ti']==i for n in z['nominees']):
            p=min(eligible(s,i),key=lambda p:(average(s,i,p),strength(p)));cmd=dict(action='nominate',value=p['id'],brief=random.randrange(10))
        elif phase_=='pleas' and i==z['winner']:cmd=dict(action='pleasdone');delay=5000
        elif phase_=='judge' and i==z['winner']:
            n=min(z['nominees'],key=lambda x:average(s,x['ti'],next(p for p in s['teams'][x['ti']]['members'] if p['id']==x['id'])));cmd=dict(action='eliminate',value=n['id']);delay=6500
        elif phase_=='survivor' and now()>=z['deadline'] and i not in z['ready']:cmd=dict(action='survivornext');delay=0
        else:k=None
    return (list(k),cmd,delay) if k else None

def drive(s):
    if s['stage']=='runway':
        changed=rw.drive(s,now())
        if s['runway']['phase']=='complete':black(s);return True
        return changed
    changed=tick(s)
    for i,t in enumerate(s['teams']):
        if not t.get('ai'):continue
        plan=bot_plan(s,i)
        if not plan:
            if s.pop('botPending',None) is not None:changed=True
            continue
        key,cmd,delay=plan;pending=s.get('botPending')
        if not pending or pending['key']!=key:
            s['botPending']={'key':key,'due':now()+delay};changed=True
        if now()>=s['botPending']['due']:
            s.pop('botPending',None)
            if cmd['action']=='botshot':cmd=dict(action='shot',value=bot_shot(s,i,t),campaign=s['campaign'],round=s['round'],epoch=s.get('campaignEpoch',0))
            action(s,i,cmd);changed=True
    return changed

def redact_briefs(b,i):
    if not b or i==b['winner']:return
    for n in b.get('nominees',[])+b.get('survivors',[]):
        if n['ti']!=i:n.pop('brief',None)
    e=b.get('eliminated')
    if e and e['ti']!=i:e.pop('brief',None)

def view(s,i):
    v=copy.deepcopy(s);v.pop('botPending',None);v['mode']=s.get('mode','3human');v['humanLimit']=human_limit(s);v['me']=i;v['serverTime']=now()
    for j,t in enumerate(v['teams']):
        del t['token'];t.pop('botMemory',None);
        if j!=i:
            for k in ['scouts','seen','favorites','tp','log','before']:t.pop(k,None)
    if s['stage'] in ('lobby','audition','auction'):
        seen=s['teams'][i]['seen'];v['pool']=[p if k in seen else {a:p[a] for a in ['id','n']} for k,p in enumerate(v['pool'])]
        for j,t in enumerate(v['teams']):
            if j!=i:t['members']=[{a:p[a] for a in ['id','n']} for p in t['members']]
    if s['stage']=='campaign':
        v['shotCounts']=[len(x) for x in v['shots']];v['shots']=[x if j==i or s['round']>2 else [] for j,x in enumerate(v['shots'])]
        # Do not expose in-progress rival shot; reveal only completed rounds after 2.
        for j in range(3):
            if j!=i:v['shots'][j]=[x for x in v['shots'][j] if x['round']<s['round']]
    z=v.get('black')
    if z and z['phase'] not in ('survivor',):
        z['sent']=[x['ti'] for x in z['nominees']]
        if z['phase']=='prep':z['nominees']=[x for x in z['nominees'] if x['ti']==i]
        elif i!=z['winner']:z['nominees']=[]
        if z['phase']=='door':
            e=z.pop('eliminated',None);z.pop('survivors',None)
            if e:
                roster=v['teams'][e['ti']]['members']
                roster.insert(e.get('memberIndex',len(roster)),e['member'])
    redact_briefs(z,i)
    for b in v.get('blackArchive',[]):redact_briefs(b,i)
    rw.redact(v,s,i)
    return v
def dispatch(path,method,body=None,token=''):
    """Shared HTTP request handler; also used in deterministic integration tests."""
    u=urlparse(path)
    with LOCK:
        if method=='GET' and u.path=='/api/state':
            code=parse_qs(u.query).get('room',[''])[0].upper();s=read(code);i=get_player(s,token)
            if drive(s):bump(s)
            return view(s,i)
        require(method=='POST' and u.path in ('/api/create','/api/join','/api/action'));b=body;require(isinstance(b,dict))
        if u.path=='/api/create':
            while True:
                code=''.join(secrets.choice(string.ascii_uppercase+string.digits) for _ in range(6))
                if not DB.execute('select 1 from rooms where code=?',(code,)).fetchone():break
            mode=b.get('mode','3human');require(mode in ('2ai','3human'),'โหมดไม่ถูกต้อง');s=dict(runwayV6=os.environ.get('MW_RUNWAY','1')!='0',mode=mode,campaignSync=b.get('campaignSync') is True,code=code,rev=0,stage='lobby',teams=[],pool=pool(),index=0,live=None,lotResult=None,archive=[],ready=[],campaign=1,history=[],results=[],black=None,blackArchive=[]);t=team(b,s);s['teams'].append(t);bump(s);return {'room':code,'token':t['token'],'state':view(s,0)}
        if u.path=='/api/join':
            s=read(str(b.get('room','')).upper());require(s['stage']=='lobby' and len(s['teams'])<human_limit(s),'ห้องเต็มหรือเริ่มเกมแล้ว');t=team(b,s);s['teams'].append(t);bump(s);return {'room':s['code'],'token':t['token'],'state':view(s,len(s['teams'])-1)}
        s=read(str(b.get('room','')).upper());i=get_player(s,token)
        if b.get('action')!='restartcampaign' and drive(s):bump(s)
        action(s,i,b);drive(s);bump(s);return view(s,i)
def live_index():
    # Main index is the V22 upload with isolated solo key. Inject adapter once for Python service.
    html=(ROOT/'index.html').read_text(encoding='utf-8')
    # The embedded photo game uses milliseconds; speed is degrees per millisecond.
    # Keep braking bounded and let the deadline fire even if animation frames pause.
    for before, after in (
        ("ms=3000*arc/speed", "ms=3000"),
        ("let done=false,begin=performance.now(),raf;", "let done=false,begin=performance.now(),raf,autoStop;"),
        ("raf=requestAnimationFrame(animate);},1100);function stop()", "autoStop=setTimeout(stop,duration*1000);raf=requestAnimationFrame(animate);},1100);function stop()"),
        ("clearTimeout(start);cancelAnimationFrame(raf);", "clearTimeout(start);clearTimeout(autoStop);cancelAnimationFrame(raf);"),
        ("if(token!==roundToken)return;fx(ok?'success':'fail');", "if(token!==roundToken)return;w.style.transform='rotate('+(current+arc)+'deg)';fx(ok?'success':'fail');"),
    ):
        html=html.replace(before,after,1)
    # Auto-advance photo result cards after seven seconds, including manual skip.
    for before, after in (
        ('function roundResults(){', "function photoAutoNext22(b,go){if(!b||b.dataset.autoNext22)return;b.dataset.autoNext22='1';let token=roundToken,round=S.round,label=b.textContent,deadline=performance.now()+7000,done=false,timer;let bar=document.createElement('progress');bar.max=7000;bar.value=7000;bar.setAttribute('aria-label','เวลาถึงรอบถัดไป');bar.style.cssText='display:block;width:100%;height:7px;margin:8px 0 2px;accent-color:#efd092';b.insertAdjacentElement('afterend',bar);function valid(){return !done&&b.isConnected&&token===roundToken&&round===S.round}function finish(){if(!valid())return;done=true;clearTimeout(timer);b.disabled=true;go()}function tick(){if(!valid())return;let left=Math.max(0,deadline-performance.now());bar.value=left;b.textContent=label+' • '+Math.ceil(left/1000)+' วิ';if(!left)finish();else timer=setTimeout(tick,Math.min(100,left))}b.onclick=finish;tick()}function roundResults(){"),
        ("$('next').onclick=()=>{modal.innerHTML='';if(S.round===5){final();return;}S.round++;S.power=-1;S.talent=-1;S.pose=0;S.teams.forEach(t=>t.ready=false);if([2,5].includes(S.round))roundDrama();else choose();};}", "photoAutoNext22($('next'),()=>{modal.innerHTML='';if(S.round===5){final();return;}S.round++;S.power=-1;S.talent=-1;S.pose=0;S.teams.forEach(t=>t.ready=false);if([2,5].includes(S.round))roundDrama();else choose();});}"),
        ("function mpUnlock(){let b=$('mpNext');if(!b||S.round>=5)return;b.disabled=false;$('mpWait').textContent='ทุกทีมส่งคะแนนแล้ว';b.onclick=()=>{modal.innerHTML='';S.round++;S.power=-1;S.talent=-1;S.pose=0;S.teams.forEach(t=>{t.ready=false;t.done=false});if([2,5].includes(S.round))roundDrama();else choose();};}", "function mpUnlock(){let b=$('mpNext');if(!b||S.round>=5||b.dataset.autoNext22)return;b.disabled=false;$('mpWait').textContent='ทุกทีมส่งคะแนนแล้ว';photoAutoNext22(b,()=>{modal.innerHTML='';S.round++;S.power=-1;S.talent=-1;S.pose=0;S.teams.forEach(t=>{t.ready=false;t.done=false});if([2,5].includes(S.round))roundDrama();else choose();});}"),
    ):
        require(html.count(before)==1,'Photo auto-next anchor mismatch')
        html=html.replace(before,after,1)
    if '<script src="/multiplayer.js"></script>' not in html:
        old='<button onclick="openDev()">ทดลองแต่ละด่าน</button>'
        require(old in html and html.endswith('</script></html>\n') or old in html and html.endswith('</script></html>'),'V22 index mismatch')
        html=html.replace(old,'<button onclick="mpOpen()">🌐 Multiplayer</button>'+old,1)
        html=html.replace('</script></html>','</script><script src="/multiplayer.js"></script></html>',1)
    return html

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def reply(self,code,obj):
        d=json.dumps(obj,ensure_ascii=False).encode();self.send_response(code);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(d)));self.end_headers();self.wfile.write(d)
    def api(self,method,body=None):
        try:self.reply(200,dispatch(self.path,method,body,self.headers.get('Authorization','').removeprefix('Bearer ')))
        except (ValueError,KeyError,TypeError,IndexError) as e:self.reply(400,{'error':str(e) or 'คำสั่งไม่ถูกต้อง'})
    def do_GET(self):
        u=urlparse(self.path)
        if u.path=='/api/state':self.api('GET');return
        if u.path=='/runway':
            p=ROOT/'prototypes/campaign2-runway.html';d=p.read_text().replace('</body>','<script src="/runway-network.js"></script></body>').encode('utf-8');self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(d)));self.end_headers();self.wfile.write(d);return
        files={'/':'index.html','/index.html':'index.html','/v22':'index.html','/v22/':'index.html','/multiplayer.js':'multiplayer.js','/runway-network.js':'runway-network.js','/recover':'recovery.html','/Mentor-Wars-V22.html':'index.html'}
        if u.path not in files:self.send_error(404);return
        p=ROOT/files[u.path];d=live_index().encode('utf-8') if p.name=='index.html' else p.read_bytes();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8' if p.suffix=='.html' else 'text/javascript; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(d)));self.end_headers();self.wfile.write(d)
    def do_POST(self):
        try:
            size=int(self.headers.get('Content-Length',0));require(0<size<100000);b=json.loads(self.rfile.read(size));self.api('POST',b)
        except (ValueError,TypeError) as e:self.reply(400,{'error':str(e)})
if __name__=='__main__':
    port=int(os.environ.get('PORT','8000'));print(f'MENTOR WARS Multiplayer: http://localhost:{port}',flush=True);ThreadingHTTPServer(('0.0.0.0',port),Handler).serve_forever()
