"""MENTOR WARS room server, Python 3.10+; standard library only."""
import json, sqlite3, threading, time, random, secrets, string, os, math, copy
import runway as rw
import tvc
import recovery_lobby as recovery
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
TIERS = ['F','B','A','S','SS','SSS']
COSTS = [14,19,22,26,30]

def grow(member, gain):
    index = TIERS.index(member['rank'])
    member['growth'] = member.get('growth',0) + gain
    if index < len(COSTS) and member['growth'] >= COSTS[index]:
        member['growth'] -= COSTS[index]
        member['rank'] = TIERS[index+1]

def mood(team):
    top = max((p.get('privateTP',0) for p in team['members']),default=0)
    for p in team['members']:
        gap = top-p.get('privateTP',0)
        penalty = sum(gap >= threshold for threshold in (8,12,16))
        p['edge'] = p.get('edge',0)+p.get('jealousy',0)-penalty
        p['jealousy'] = penalty
        labels = [v for v in p.get('sigil','').split(' · ') if v and 'อิจฉา' not in v]
        if penalty:
            labels.append(f'💔 อิจฉา −{penalty}%')
        p['sigil'] = ' · '.join(labels)

def pool():
    ranks = ['SS']*2+['S']*2+['A']*3+['B']*5+['F']*4
    random.shuffle(ranks)
    ids = random.sample(range(len(DATA['names'])),len(ranks))
    pictures = random.sample(range(len(DATA['names'])),len(ranks))
    players = []
    for i,pic,r in zip(ids,pictures,ranks):
        lo,hi={'SS':(65,79),'S':(58,72),'A':(51,65),'B':(44,58),'F':(37,51)}[r]
        skills=[random.randint(lo,hi) for _ in range(6)]
        best=random.randrange(6)
        skills[best]+=8
        skills[(best+3)%6]-=5
        players.append(dict(id=i+1,pic=pic,n=DATA['names'][i],rank=r,initialRank=r,s=skills,
            other=[random.randint(25,60),random.randint(lo,hi),random.randint(lo,hi)],
            ego=random.randint(20,65),ambition=random.randint(35,80),effort=random.randint(35,80)))
    return players

def shuffle_lots(s):
    seen_ids = [{s['pool'][k]['id'] for k in team['seen']} for team in s['teams']]
    random.shuffle(s['pool'])
    for team,ids in zip(s['teams'],seen_ids):
        team['seen']=[k for k,p in enumerate(s['pool']) if p['id'] in ids]
    lot(s)

def read(code):
    row=DB.execute('select state from rooms where code=?',(code,)).fetchone();require(row,'ไม่พบห้อง');return json.loads(row[0])
def write(s):
    DB.execute('insert or replace into rooms values (?,?)',(s['code'],json.dumps(s,ensure_ascii=False)));DB.commit()
def bump(s):s['rev']+=1;write(s)
def team(body,s):
    name=str(body.get('name','')).strip()[:24];require(name,'กรุณาตั้งชื่อ');require(all(t['name']!=name for t in s['teams']),'ชื่อซ้ำ')
    c=integer(body.get('color'),0,2);a=integer(body.get('avatar'),0,7);require(all(t['colorIndex']!=c for t in s['teams']),'สีนี้มีคนเลือกแล้ว');require(all(t['avatarIndex']!=a for t in s['teams']),'รูปนี้มีคนเลือกแล้ว')
    p={k:integer(body.get('profile',{}).get(k),40,90) for k in ['sing','dance','a','runway','p','g']};require(sum(p.values())<=390,'แต้มเกิน 390');p['name']=name
    return dict(name=name,profile=p,colorIndex=c,avatarIndex=a,money=10000,fund=100000,members=[],scouts=4,seen=[],favorites=[],tp=20,classDone=False,trainingDone=False,log=[],token=secrets.token_urlsafe(32))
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
    if s['index']>=len(s['pool']) or sum(len(t['members'])<4 for t in s['teams'])<=1:
        s['stage']='fill';s['fillOrder']=sorted(range(3),key=lambda i:(-s['teams'][i]['money'],i));s['live']=None;return
    s['stage']='auction';s['live']=dict(price=0,leader=-1,passed=[len(t['members'])>=4 or t['money']<100 for t in s['teams']],deadline=now()+15000,feed=[]);s['lotResult']=None
def settle(s):
    l=s['live'];p=s['pool'][s['index']];w=l['leader'];
    if w>=0:s['teams'][w]['money']-=l['price'];s['teams'][w]['members'].append(copy.deepcopy(p))
    s['lotResult']=dict(id=p['id'],name=p['n'],w=w,price=l['price'],feed=l['feed'],ready=[i for i,t in enumerate(s["teams"]) if len(t["members"])>=4],deadline=now()+(8000 if w>=0 else 4000));s['archive'].append({k:copy.deepcopy(v) for k,v in s['lotResult'].items() if k not in ('ready','deadline')});s['live']=None
def advance_lot(s):s['index']+=1;s['lotResult']=None;lot(s)
def training(s):
    s['stage']='academy';s['shots']=[[] for _ in range(3)];s['round']=1;s.pop('campaignReady',None)
    for t in s['teams']:
        t['trainEnd23']=now()+40000;t.pop('private8',None)
        t['tp']=20;t['classDone']=False;t['trainingDone']=False;t['log']=[];t['before']={'skills':{str(p['id']):p['s'][:] for p in t['members']},'fund':t['fund'],'tp':20}
        for p in t['members']:p['classes44']=0;p['privateTP']=0
        mood(t)
def results(s):
    ranks=sorted(range(3),key=lambda i:(-sum(x['score'] for x in s['shots'][i]),-max(x['score'] for x in s['shots'][i]),i));rs=[]
    for j,i in enumerate(ranks):
        t=s['teams'][i];sh=s['shots'][i];reward=[36000,30000,24000][j];t['fund']+=reward
        for p in t['members']:
            before=sum(p['s'])
            h=[x for x in sh if x['talent']==p['n']];ok=sum(x['success'] for x in h);adv=sum(x['success'] and x['pose'] in ['ท่าพิเศษ','เมจิกโมเมนต์'] for x in h);p['s'][4]=min(100,p['s'][4]+len(h));p['s'][2]=min(100,p['s'][2]+adv//2);p['other'][2]=max(0,min(100,p['other'][2]+2*ok-len(h)))
            grow(p,sum(p['s'])-before)
        rs.append(dict(teamIndex=i,name=t['name'],rank=j+1,total=round(sum(x['score'] for x in sh),1),reward=reward,shots=sh))
    s['results']=rs;s['history'].append(dict(no=s['campaign'],results=copy.deepcopy(rs)));s['stage']='results';s['ready']=[]
def average(s,i,p):
    shots=[x for h in s['history'] for r in h['results'] if r['teamIndex']==i for x in r['shots'] if x['talent']==p['n']];return sum(x['score'] for x in shots)/len(shots) if shots else sum(p['s'])/6*.7
def black(s):
    for team in s['teams']:
        for p in team['members']:
            p['privateTP']=0
        mood(team)
    if s['campaign']>=2 and not (s.get('runwayV6') and s['campaign']==2):s['stage']='done';return
    for i,t in enumerate(s['teams']):
        for p in t['members']:
            p.update(fire=0,rally=0,grace=0,stress=0 if i==s['results'][0]['teamIndex'] else p.get('stress',0))
            apply41(p)
    s['stage']='blackroom';s['black']=dict(winner=s['results'][0]['teamIndex'],losers=[r['teamIndex'] for r in s['results'][1:]],nominees=[],phase='prep',deadline=now()+60000,ready=[])
def eligible(s,i):
    safe=s.get('runway',{}).get('safeIds',[])
    return [p for p in s['teams'][i]['members'] if not safe or p['id']!=safe[i]]
def phase(b,k,sec):b['phase']=k;b['deadline']=now()+sec*1000
def apply41(p):
    p['edge']=sum(p.get(k,0) for k in ('fire','rally','grace'))-p.get('stress',0)-p.get('jealousy',0)
    p['sigil']=' · '.join(label+str(p[k])+'%' for k,label in [('fire','🔥 ทั้งทีม +'),('rally','⚡ ฮึดสู้ +'),('grace','♥ กำลังใจ +'),('stress','⛓ กดดัน −'),('jealousy','💔 อิจฉา −')] if p.get(k))
def spell41(s,v):
    b=s['black'];n=b['survivors'][0]
    for p in s['teams'][n['ti']]['members']:
        if p['id']==n['id']:p[v]=15
        elif v=='stress':p['rally']=10
        apply41(p)
    phase(b,'door',9)
def eliminate(s,id):
    b=s['black'];n=next(x for x in b['nominees'] if x['id']==id);t=s['teams'][n['ti']];p=next(x for x in t['members'] if x['id']==id);b['eliminated']={**n,'member':p,'memberIndex':t['members'].index(p)};b['survivors']=[x for x in b['nominees'] if x['id']!=id];t['members']=[x for x in t['members'] if x['id']!=id] 
    for x in t['members']:
        x['fire']=min(20,5*2**max(0,3-len(t['members'])));apply41(x)
    phase(b,'spell',20)
def tick(s):
    n=now();st=s['stage']
    if st=='fill' and fill_turn(s) is None and all(len(t['members'])==4 for t in s['teams']):
        training(s);return True
    if st=='auction':
        l=s['live'];r=s.get('lotResult')
        if l and (n>=l['deadline'] or not l.get('extensions') and all(x or i==l['leader'] for i,x in enumerate(l['passed']))):settle(s);return True
        if r and (n>=r['deadline'] or (len(r['ready'])==3 and n>=r['deadline']-5000)):advance_lot(s);return True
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
        if k=='spell' and (n>=b['deadline'] or s['teams'][b['winner']].get('ai') and n>=b['deadline']-17000):spell41(s,'grace');return True
        if k=='door' and n>=b['deadline']:phase(b,'survivor',15);return True
    return False
def action(s,i,b):
    a=b.get('action');t=s['teams'][i];st=s['stage'];arg=b.get('value');
    if st=='done' and a=='continue3':
        require(s['campaign']==2 and s.get('runwayV6') and i==0)
        s['campaign']=3;training(s);return
    if st=='tvc':tvc.action(s,i,b,now());return
    if st=='runway':rw.action(s,i,b,now());return
    if a in recovery.ACTIONS:
        recovery.action(s,i,b,now(),require);return
    require(not recovery.paused(s),'ห้องกำลังกู้คืน กรุณาเปิด /recover')
    if a=='campaignready':
        require(st=='campaign' and 'campaignReady' in s and b.get('epoch',0)==s.get('campaignEpoch',0),'แคมเปญเปลี่ยนแล้ว')
        if i not in s['campaignReady']:s['campaignReady'].append(i)
    elif a=='start':
        require(st=='lobby' and i==0 and len(s['teams'])==human_limit(s),'จำนวนเมเทอร์จริงยังไม่ครบ');
        if human_limit(s)==2:add_bot(s)
        if s.get('lab42'):
            s['campaign']=2
            for j,t in enumerate(s['teams']):t['members']=copy.deepcopy(s['pool'][j*4:j*4+4])
            rw.start(s,now())
        elif s.get('lab33'):
            s['campaign']=3
            for j,t in enumerate(s['teams']):
                t['members']=s['pool'][j*4:j*4+4]
            tvc.start(s,now())
        else:s['stage']='audition';s['ready']=[]
    elif a=='scout':
        require(st=='audition');k=integer(arg,0,len(s["pool"])-1);require(t['scouts']>0 and k not in t['seen']);t['seen'].append(k);t['scouts']-=1
    elif a=='fav':
        require(st in ('audition','auction','fill'));k=integer(arg,1,40);require(any(p['id']==k for p in s['pool']));t['favorites'].remove(k) if k in t['favorites'] else t['favorites'].append(k)
    elif a=='ready':
        require(st in ('audition','results'));require(i not in s['ready']);s['ready'].append(i)
        if len(s['ready'])==3:shuffle_lots(s) if st=='audition' else black(s)
    elif a in ('bid','pass'):
        at43=now();l=s.get('live');require(st=='auction' and l and b.get('lot')==s['index'] and at43<l['deadline'],'ล็อตหมดเวลาแล้ว');require(not l['passed'][i] and l['leader']!=i and len(t['members'])<4,'เสนอราคาไม่ได้')
        if a=='bid':
            v=integer(arg,l['price']+100,t['money']);require(v%100==0);l['price']=v;l['leader']=i
            if l['deadline']-at43<=3000:
                l['deadline']=at43+4000
                l['extensions']=l.get('extensions',0)+1
        else:l['passed'][i]=True;v=None
        l['feed'].insert(0,dict(i=i,amount=v,duration=15,left=max(0,math.ceil((l['deadline']-now())/1000))))
        if not l.get('extensions') and all(x or j==l['leader'] for j,x in enumerate(l['passed'])):settle(s)
    elif a=='nextlot':
        r=s.get('lotResult');require(st=='auction' and r and b.get('lot')==s['index']);require(i not in r['ready']);r['ready'].append(i)
        if len(r['ready'])==3 and r['w']<0:advance_lot(s)
    elif a=='pick':
        require(st=='fill' and fill_turn(s)==i,'ยังไม่ถึงคิว');p=next((p for p in remaining(s) if p['id']==arg),None);require(p);t['members'].append(copy.deepcopy(p));
        if fill_turn(s) is None:training(s)
    elif a=='learn':
        require(st=='academy' and not t['classDone']);c=DATA['classes'][integer(arg,0,17)];require(t['fund']>=c[1] and all(p.get('classes44',0)<2 for p in t['members']),'เงินหรือสิทธิ์ไม่พอ');t['fund']-=c[1]
        for p in t['members']:
            before=sum(p['s'])
            for k,v in [(c[2],c[3]),(c[4],c[5])]:p['s'][k]=min(100,p['s'][k]+(math.ceil(v/2) if p['s'][k]>=80 else v))
            grow(p,sum(p['s'])-before)
            p['classes44']=p.get('classes44',0)+1
        t['log'].append(c[0]+' • ทั้งทีม')
    elif a=='classdone':require(st=='academy' and not t['classDone']);t['classDone']=True;t['trainEnd23']=now()+40000;t['private8']={str(p['id']):p['s'][:] for p in t['members']}
    elif a=='private':
        require(st=='academy' and t['classDone'] and not t['trainingDone'] and t['tp']>=2);k=integer(b.get('skill'),0,5);p=next((p for p in t['members'] if p['id']==arg),None);require(p and p['s'][k]<100);before=p['s'][k];p['s'][k]=min(100,p['s'][k]+(1 if p['s'][k]>=80 else 2));grow(p,p['s'][k]-before);p['privateTP']=p.get('privateTP',0)+2;mood(t);t['tp']-=2;t['log'].append(p['n']+' • Private '+str(k+1))
    elif a=='traindone':
        require(st=='academy' and t['classDone'] and not t['trainingDone']);t['trainingDone']=True;t.pop('trainEnd23',None)
        if all(t['trainingDone'] for t in s['teams']):
            if s['campaign']==3:tvc.start(s,now())
            elif s['campaign']==2:s['runwayV6']=True;rw.start(s,now())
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
    elif a=='spell':
        require(st=='blackroom' and s['black']['phase']=='spell' and i==s['black']['winner'] and arg in ('stress','grace'));spell41(s,arg)
    elif a=='survivornext':
        z=s['black'];require(st=='blackroom' and z['phase']=='survivor' and now()>=z['deadline'] and i not in z['ready']);z['ready'].append(i)
        if len(z['ready'])==3:
            s['blackArchive'].append(z);s['black']=None
            if s.get('runwayV6') and s['campaign']==2:s['campaign']=3;training(s)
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
    chance=[90,76,64,46][pose]+round((p['s'][4]-50)/8)+round((p['other'][1]-50)/10)+round((p['s'][2]-50)/9)+round((p['other'][2]-50)/10)-(10 if p['ego']>=75 else 5 if p['ego']>=60 else 0)+round((a['a']-65)*.18+(a['p']-65)*.08+(a['g']-65)*.08)
    points=[20,30,42,65][pose]
    if pose==3:
        if m['magic']==1:
            if m['last']:points=85;chance-=8
            else:chance+=15
        m['magic']+=1
    mood=(2+(r-3)*2) if r>=3 else 0
    chance+=mood if p['rank'] in ('SSS','SS','S') else -mood if p['rank'] in ('B','F') and power!=0 else 0
    if power==2:chance+=20
    if power==0:chance+=10
    if power==1:points+=min(20,points)
    chance+=p.get('edge',0)+(2 if p['rank']=='SSS' else 0)
    ok=random.random()*100<max(18,min(96,chance));base=round(strength(p)*.6);hit=0;streak=0;beats=3
    width=max(-7,min(10,(a['p']-65)*.15+(a['a']-65)*.07+(p['s'][4]-65)*.10+(p['s'][2]-65)*.04+max(0,a['p']-65)*max(0,p['s'][4]-65)*.003))
    if ok:
        for j in range(beats):
            if random.random()<min(.96,[.83,.73,.62,.52][min(streak,3)]+width*.014):hit+=3+2*streak;streak+=1
            else:streak=0
        if streak==beats:hit+=4
    if pose==3:m['last']=ok
    raw=base+points+hit+round(random.randint(15,30)*.3*round(1+(a['g']+a['sing']-130)*.006,2),1) if ok else base/2
    return dict(talent=p['n'],pose=['เบสิค','ท่ายาก','ท่าพิเศษ','เมจิกโมเมนต์'][pose],success=ok,score=round(raw*(2 if r==5 else 1),1))

def bot_plan(s,i):
    t=s['teams'][i];st=s['stage'];z=s.get('black');r=s.get('lotResult');l=s.get('live');k=None;delay=1000
    if st in ('audition','results') and i not in s['ready']:k=(st,s['campaign']);cmd=dict(action='ready');delay=1800
    elif st=='auction' and l and not l['passed'][i] and l['leader']!=i:
        p=s['pool'][s['index']];slots=4-len(t['members']);cap=min(t['money'],max(100, int((t['money']/max(1,slots))//100)*100),max(100, int((strength(p)*38-400)//100)*100));v=l['price']+100
        k=('bid',s['index'],l['price'],l['leader']);cmd=dict(action='bid',value=v,lot=s['index']) if v<=cap else dict(action='pass',lot=s['index']);delay=2200
    elif st=='auction' and r and i not in r['ready']:k=('nextlot',s['index']);cmd=dict(action='nextlot',lot=s['index']);delay=1300
    elif st=='fill' and fill_turn(s)==i:k=('pick',len(t['members']));cmd=dict(action='pick',value=random.choice(remaining(s))['id']);delay=1000
    elif st=='academy' and not t['trainingDone']:
        count=t['members'][0].get('classes44',0);k=('train',s['campaign'],count,t['classDone'],t['tp']);delay=650
        if not t['classDone']:
            if count<2 and t['fund']>=13500:
                # Reserve money for future rounds; choose photo/acting courses.
                tier=2 if t['fund']>=121500 else 1 if t['fund']>=67500 else 0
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
    if s['stage']=='campaign' and s['campaign']==2 and not any(s['shots']) and all(3<=len(t['members'])<=5 for t in s['teams']):
        s['runwayV6']=True;rw.start(s,now());return True
    if s['stage']=='tvc':return tvc.drive(s,now())
    handled,changed=recovery.drive(s,now())
    if handled:return changed
    if s['stage']=='runway':
        before=[(p,sum(p['s'])) for t in s['teams'] for p in t['members']]
        changed=rw.drive(s,now())
        for p,total in before:
            if sum(p['s'])>total:grow(p,sum(p['s'])-total)
        if s['runway']['phase']=='complete':black(s);return True
        return changed
    if s['stage']=='academy':
        changed=False
        for i,t in enumerate(s['teams']):
            if t['trainingDone']:continue
            if not t.get('trainEnd23'):
                t['trainEnd23']=now()+40000
                changed=True
            elif now()>=t['trainEnd23']:
                action(s,i,dict(action='traindone' if t['classDone'] else 'classdone'))
                changed=True
                if s['stage']!='academy':break
        if changed:return True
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
    v=copy.deepcopy(s);v.pop('ops40',None);v.pop('botPending',None);v['mode']=s.get('mode','3human');v['humanLimit']=human_limit(s);v['me']=i;v['serverTime']=now()
    for j,t in enumerate(v['teams']):
        del t['token'];t.pop('botMemory',None);
        if j!=i:
            for k in ['scouts','seen','favorites','tp','log','before']:t.pop(k,None)
    if s['stage'] in ('lobby','audition','auction','fill'):
        seen = set(s['teams'][i]['seen'])
        sold = {p['id'] for t in s['teams'] for p in t['members']}
        v['rankCounts'] = {r:sum(p.get('initialRank',p['rank'])==r for p in s['pool']) for r in TIERS}
        v['pool'] = [p if k in seen or p['id'] in sold else
                     {key:p[key] for key in ('id','n','pic') if key in p}
                     for k,p in enumerate(v['pool'])]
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
        if z['phase']=='door' or z['phase']=='spell' and i!=z['winner']:
            e=z.pop('eliminated',None);z.pop('survivors',None)
            if e:
                roster=v['teams'][e['ti']]['members']
                roster.insert(e.get('memberIndex',len(roster)),e['member'])
                for team41 in v['teams']:
                    for x in team41['members']:
                        for key41 in ('edge','sigil','rally','fire','grace','stress'):x.pop(key41,None)
    redact_briefs(z,i)
    for b in v.get('blackArchive',[]):redact_briefs(b,i)
    if s['stage']=='tvc':
        f=v['film']
        before=f.pop('before39',None)
        if f.get('rank') and i!=f['rank'][0]:
            for field in ('lines38','word38','return38','eligible'):f.pop(field,None)
            if 'nom' in f:f['nom']=[x if j==i else None for j,x in enumerate(f['nom'])]
            if f['phase'] in ('walk','throne','appeal1','appeal2','judge','message','reply','door','reveal39'):
                if before:
                    for t,row in zip(v['teams'],before):t['members']=row
                for field in ('out','roster37','nom'):f.pop(field,None)
                if f['phase'] not in ('door','reveal39'):f.update(phase='waiting39',start=0,end=0,ready=[])
        if f['phase']=='take':
            for j,row in enumerate(f['records']):
                if i!=j and len(row)==f['round']:row[-1]={}
        if f['phase']=='choose':f['picks']=[p if i==j else None for j,p in enumerate(f['picks'])]
    rw.redact(v,s,i)
    recovery.redact(v,s,now())
    return v
def dispatch(path,method,body=None,token=''):
    """Shared HTTP request handler; also used in deterministic integration tests."""
    u=urlparse(path)
    with LOCK:
        if method=='GET' and u.path=='/api/availability':
            s=read(parse_qs(u.query).get('room',[''])[0].upper())
            return dict(open=s['stage']=='lobby' and len(s['teams'])<human_limit(s),faces=[t['avatarIndex'] for t in s['teams']],colors=[t['colorIndex'] for t in s['teams']])
        if method=='GET' and u.path=='/api/state':
            code=parse_qs(u.query).get('room',[''])[0].upper();s=read(code);i=get_player(s,token)
            if drive(s):bump(s)
            return view(s,i)
        require(method=='POST' and u.path in ('/api/create','/api/join','/api/action'));b=body;require(isinstance(b,dict))
        if u.path=='/api/create':
            while True:
                code=''.join(secrets.choice(string.ascii_uppercase+string.digits) for _ in range(6))
                if not DB.execute('select 1 from rooms where code=?',(code,)).fetchone():break
            mode=b.get('mode','3human');require(mode in ('2ai','3human'),'โหมดไม่ถูกต้อง');s=dict(runwayV6=True,lab42=b.get('lab42') is True,mode=mode,lab33=b.get('lab33') is True,campaignSync=b.get('campaignSync') is True,code=code,rev=0,stage='lobby',teams=[],pool=pool(),index=0,live=None,lotResult=None,archive=[],ready=[],campaign=1,history=[],results=[],black=None,blackArchive=[]);t=team(b,s);s['teams'].append(t);bump(s);return {'room':code,'token':t['token'],'state':view(s,0)}
        if u.path=='/api/join':
            s=read(str(b.get('room','')).upper());require(s['stage']=='lobby' and len(s['teams'])<human_limit(s),'ห้องเต็มหรือเริ่มเกมแล้ว');t=team(b,s);s['teams'].append(t);bump(s);return {'room':s['code'],'token':t['token'],'state':view(s,len(s['teams'])-1)}
        s=read(str(b.get('room','')).upper());i=get_player(s,token)
        op=b.get('op40')
        if op is not None:
            require(isinstance(op,str) and 1<=len(op)<=64,'Invalid operation')
            ops=s.setdefault('ops40',{}).setdefault(str(i),[])
            if op in ops:return view(s,i)
        if b.get('action') not in recovery.ACTIONS and drive(s):bump(s)
        action(s,i,b)
        if op is not None:
            ops.append(op);del ops[:-64]
        drive(s);bump(s);return view(s,i)
def live_index():
    # Main index is the V22 upload with isolated solo key. Inject adapter once for Python service.
    html=(ROOT/'index.html').read_text(encoding='utf-8')
    if '<script src="/multiplayer.js"></script>' not in html:
        old='<button onclick="openDev()">ทดลองแต่ละด่าน</button>'
        require(old in html and html.endswith('</script></html>\n') or old in html and html.endswith('</script></html>'),'V22 index mismatch')
        html=html.replace(old,'<button onclick="mpOpen()">🌐 Multiplayer</button>'+old,1)
        html=html.replace('</script></html>','</script><script src="/multiplayer.js"></script></html>',1)
    return patch43(html)

def patch43(html):
    # The previous opening panel remains in the DOM while the game iframe is active.
    html=html.replace('#app:has(.opening)~iframe{display:none}', '#app:not([hidden]):has(.opening)~iframe{display:none}',1)
    html=html.replace("let previous=l.leader;l.price=v;", 'let at43=Date.now();if(at43>=l.end8)return false;if(l.end8-at43<=3000){l.end8=at43+4000;l.left=4;l.extensions=(l.extensions||0)+1}let previous=l.leader;l.price=v;')
    html=html.replace("l.left<=0||l.passed.every","l.left<=0||!l.extensions&&l.passed.every")
    html=html.replace('<h2 id="liveClock"></h2>','<h2 id="liveClock"></h2><small id="overtime43" style="color:#ffdf97">บิดใน 3 s สุดท้าย → เริ่มนับใหม่ 4 s</small>')
    html=html.replace("$('liveClock').textContent=l.left+' s';","$('liveClock').textContent=l.left+' s';if($('overtime43')&&l.extensions)$('overtime43').textContent='⏱ ต่อเวลาครั้งที่ '+l.extensions+' · บิดใน 3 s สุดท้ายจะเริ่มใหม่ 4 s';")
    html=html.replace("block('04','Campaign 3','Academy　→　ห้องดำ'","block('04','Campaign 3','Academy → Private Class → MY LIPS → ห้องดำ'")
    html=html.replace("row('private',3,2,'Private Class','ฝึกเฉพาะตัว · 20 TP')","row('private',3,2,'Private Class','ฝึกก่อน MY LIPS · 40 s · 20 TP')")
    html=html.replace('.trialRow i{font:', '.blocks12 section:last-child .trialRow:nth-of-type(2){background:#392943;border-color:#e8b575;color:#ffe1ac}.trialRow i{font:',1)
    return patch44(html.replace('LIVE 41','LIVE 44'))

def patch44(html):
    if 'function burstScore44(' in html:return html
    before,mark,film=html.partition('const TVC=(()=>{')
    before=before.replace('.burst41{display:inline-grid;', '.burst41{display:inline-grid;justify-items:center;overflow:visible;touch-action:manipulation;').replace('.fly41{position:absolute;', '.fly41{pointer-events:none;position:absolute;')
    changes=[
      ('times=[4,3,3,4,4,3,3,6]', 'times=[6,5,5,5,6,5,4,9]'),
      ('practice:90,take:39','practice:120,take:54'),
      ('30 s','45 s'),('90 s','120 s'),('27–33 s','42–48 s'),
      ('เดินเข้าเซตภายใน 3 s','เดินเข้าเซตภายใน 5 s'),
      ('ต่อคำแล้วแตะรัวเพื่อรับโบนัส +8','ต่อคำให้ครบ แล้วกดวงกลมรัว ๆ ครั้งละ +1 ไม่จำกัดคะแนน'),
      ('ms:30000','ms:45000'),('ms-30000','ms-45000'),('Math.min(36000','Math.min(51000'),
      ('x.at>3000','x.at>5000'),('Math.max(0,3-(now()-x.at)','Math.max(0,5-(now()-x.at)'),
      ('?6:36','?9:51'),("6 s'","9 s'"),(' / 6 s',' / 9 s'),('d>=33','d>=48'),
      ("$('pos32').style.left=", "if(x.origin&&!x.single){$('note32').textContent=d<42?'กดรัว +1 • เข้าเวลา CUT ใน '+(42-d).toFixed(1)+' s':d<=48?'✓ CUT ได้เลย • ไม่เสียคะแนนเวลา':'เกินเวลา • กด CUT ทันที'}$('pos32').style.left="),
      ('shuffle8(v>=75?[1,2]:[1,2,3])','shuffle8(v>=75||[0,1,2,5,6].includes(j)?[1,2]:[1,2,3])'),
      ('<div class="speed41">','<div class="speed41" aria-label="เขียว เต็ม • เหลือง ลบ 1 • ส้ม ลบ 2">'),
      ('x.word*4+x.taps-x.bad','x.word*4-x.bad'),
      ('job.word*4+job.taps-job.bad','job.word*4-job.bad'),
      ('split35(x,bonus)','split35(x,bonus);split35(x,x.taps);bonus+=x.taps'),
      ('let r={ms,points:x.points,help:x.help,total}', 'let r={ms,points:x.points,help:x.help,total,taps:x.taps}'),
      (' s　·　หักเวลา',' s　·　กดรัว +${r.taps||0}　·　หักเวลา'),
      ('　·　จังหวะ ','　·　กดรัว +'),
      ('function split35(x,n){for(let j=0;j<n;j++)x.points[pair()[(j+f.round)%2]]++}', 'function split35(x,n){let ids=pair();x.points[ids[f.round%2]]+=Math.ceil(n/2);x.points[ids[1-f.round%2]]+=Math.floor(n/2)}')
    ]
    for old,new in changes:film=film.replace(old,new)
    a=film.index('function bonus(){')
    b=film.index('function guide41()',a)
    film=film[:a]+"""function burstScore44(x){
 $('score35').textContent=x.points.reduce((a,b)=>a+b,0)+Math.max(0,12-x.bad)+x.taps
 $('gain41').textContent='+'+x.taps
}
function bonus(){
 let x=job;x.origin=now()||1
 $('meter41').hidden=true
 $('bubbles32').innerHTML='<div style="width:100%">My Lips. My Rules. My Reveal.</div><button type="button" class="burst41" id="tap41" onpointerdown="if(event.isPrimary&&event.button===0)TVC.tap()" onclick="if(event.detail===0)TVC.tap()" onkeydown="if(event.repeat)event.preventDefault()">กดรัว ๆ<b id="gain41"></b></button>'+btn('CUT ■','stop()','gold')
 $('note32').textContent='แตะครั้งละ +1 ไม่จำกัดคะแนน • '+(x.single?'กด CUT เพื่อจบซ้อม':'กด CUT ช่วง 42–48 s')
 burstScore44(x)
}
function tap(){
 let x=job;if(!x?.origin||now()-x.start>=(x.single?9000:51000))return
 x.taps++;burstScore44(x)
 let el=$('tap41'),n=document.createElement('b');n.textContent='+1';n.className='fly41';n.style.left=(15+(x.taps*23)%60)+'%';el.append(n);setTimeout(()=>n.remove(),490)
 el.animate([{transform:'scale(.92)'},{transform:'scale(1)'}],{duration:105})
 sound(460+(x.taps%9)*42)
}
"""+film[b:]
    return before+mark+film

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def reply(self,code,obj):
        d=json.dumps(obj,ensure_ascii=False).encode();self.send_response(code);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(d)));self.end_headers();self.wfile.write(d)
    def api(self,method,body=None):
        try:self.reply(200,dispatch(self.path,method,body,self.headers.get('Authorization','').removeprefix('Bearer ')))
        except (ValueError,KeyError,TypeError,IndexError) as e:self.reply(400,{'error':str(e) or 'คำสั่งไม่ถูกต้อง'})
    def do_GET(self):
        u=urlparse(self.path)
        if u.path in ('/api/state','/api/availability'):self.api('GET');return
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
