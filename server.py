"""MENTOR WARS room server, Python 3.10+; standard library only."""
import json, sqlite3, threading, time, random, secrets, string, os, math, copy
import runway as rw
import tvc
import zero,battle,heart78
from door61 import patch61
import functools,base64,gzip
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
COSTS = [22,30,38,44,50]
FOCUS=[[],[4,2,5],[3,1],[2,0,5],[4,0],[3,1,2],[2,5]]

def grow(member, gain):
    index = TIERS.index(member['rank'])
    member['growth'] = member.get('growth',0) + gain
    if index < len(COSTS) and member['growth'] >= COSTS[index] and sum(member['s'])>=6*[0,0,62,67,74][index]:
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
            h=[x for x in sh if x['talent']==p['n']];ok=sum(x['success'] for x in h);adv=sum(x['success'] and x['pose'] in ['ท่าพิเศษ','เมจิกโมเมนต์'] for x in h);p['s'][4]=min(100,p['s'][4]+min(2,len(h)));p['s'][2]=min(100,p['s'][2]+min(1,adv//2));p['other'][2]=max(0,min(100,p['other'][2]+2*ok-len(h)))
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
    if s['campaign']>=2 and not (s.get('runwayV6') and s['campaign']==2 or s['campaign']==4):s['stage']='done';return
    for i,t in enumerate(s['teams']):
        for p in t['members']:
            p.update(fire=0,rally=0,grace=0,stress=0 if i==s['results'][0]['teamIndex'] else p.get('stress',0))
            apply41(p)
    s['stage']='blackroom';s['black']=dict(winner=s['results'][0]['teamIndex'],losers=[r['teamIndex'] for r in s['results'][1:]],nominees=[],phase='prep',deadline=now()+60000,ready=[])
def eligible(s,i):
    safe=s.get('runway',{}).get('safeIds',[]) if s['campaign']==2 else []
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
def score60(s,i,p):
    return sum(x.get('score',0) for r in s['results'] if r['teamIndex']==i for x in r.get('shots',[]) if x.get('talent')==p['n'] or x.get('id')==p['id'])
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
                    p=min(eligible(s,i),key=lambda p:(score60(s,i,p),random.random()));b['nominees'].append(dict(ti=i,id=p['id'],brief=0))
            phase(b,'throne',5);return True
        if k=='throne' and n>=b['deadline']:phase(b,'pleas',60);return True
        if k=='pleas' and n>=b['deadline']:phase(b,'judge',60);return True
        if k=='judge' and n>=b['deadline']:
            x=min(b['nominees'],key=lambda x:(score60(s,x['ti'],next(p for p in s['teams'][x['ti']]['members'] if p['id']==x['id'])),random.random()));eliminate(s,x['id']);return True
        if k=='spell' and (n>=b['deadline'] or s['teams'][b['winner']].get('ai') and n>=b['deadline']-17000):spell41(s,'grace');return True
        if k=='door' and n>=b['deadline']:phase(b,'survivor',20);return True
        if k=='survivor' and n>=b['deadline']:
            s['blackArchive'].append(b);s['black']=None
            if s['campaign']==4:s['campaign']=5;training(s)
            else:s['campaign']+=1;training(s)
            return True
    return False
def release63(s):
    if s.get('shootAt63') or 'confirmed63' not in s:return
    if all(t.get('ai') or j in s['confirmed63'] or len(s['shots'][j])>=s['round'] for j,t in enumerate(s['teams'])):
        s['shootAt63']=now()+3000

def action(s,i,b):
    a=b.get('action');t=s['teams'][i];st=s['stage'];arg=b.get('value');
    if st=='done' and a=='continue3':
        require(s['campaign']==2 and s.get('runwayV6') and i==0)
        s['campaign']=3;training(s);return
    if st=='heart':heart78.action(s,i,b,now(),require);return
    if st=='battle':battle.action(s,i,b,now(),require);return
    if st=='zero':zero.action(s,i,b,now());return
    if st=='tvc':tvc.action(s,i,b,now());return
    if st=='runway':rw.action(s,i,b,now());return
    if a in recovery.ACTIONS:
        recovery.action(s,i,b,now(),require)
        if a=='recoverystart':s.update(confirmed63=[],shootAt63=0,campaignStart63=0,sync63=True)
        return
    require(not recovery.paused(s),'ห้องกำลังกู้คืน กรุณาเปิด /recover')
    if a=='campaignready':
        require(st=='campaign' and 'campaignReady' in s and b.get('epoch',0)==s.get('campaignEpoch',0),'แคมเปญเปลี่ยนแล้ว')
        if i not in s['campaignReady']:
            s['campaignReady'].append(i)
            if len(s['campaignReady'])==3:s['campaignStart63']=now()+3000
    elif a=='photoready63':
        require(st=='campaign' and s['campaign']==1 and b.get('epoch')==s.get('campaignEpoch',0) and b.get('round')==s['round'],'รอบถ่ายเปลี่ยนแล้ว')
        require(len(s.get('campaignReady',[0,1,2]))==3 and now()>=s.get('campaignStart63',0) and len(s['shots'][i])<s['round'],'รอเริ่มถ่าย')
        confirmed=s.setdefault('confirmed63',[])
        if i not in confirmed:confirmed.append(i)
        release63(s)
    elif a=='start':
        require(st=='lobby' and i==0 and len(s['teams'])==human_limit(s),'จำนวนเมเทอร์จริงยังไม่ครบ');
        if human_limit(s)==2:add_bot(s)
        if s.get('lab78'):
            for j,t in enumerate(s['teams']):t['members']=copy.deepcopy(s['pool'][j*4:j*4+(1 if j==2 else 2)])
            s.update(campaign=6,battle=dict(winner=0))
            training(s)
        elif s.get('lab60'):
            for j,t in enumerate(s['teams']):
                t['members']=copy.deepcopy(s['pool'][j*4:j*4+4])
                t['members'][0]['ego']=65
            battle.start(s,now())
        elif s.get('lab55'):
            s['campaign']=4
            for j,t in enumerate(s['teams']):t['members']=copy.deepcopy(s['pool'][j*4:j*4+4])
            zero.start(s,now())
        elif s.get('lab42'):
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
        require(st=='academy' and not t['classDone']);c=DATA['classes'][integer(arg,0,len(DATA['classes'])-1)];require(t['fund']>=c[1] and all(p.get('classes44',0)<2 for p in t['members']),'เงินหรือสิทธิ์ไม่พอ');t['fund']-=c[1]
        for p in t['members']:
            before=sum(p['s'])
            for k,v in [(c[2],c[3]),(c[4],c[5])]:p['s'][k]=min(100,p['s'][k]+(1 if p['s'][k]>=80 else max(1,v-1) if p['s'][k]>=65 else v))
            grow(p,sum(p['s'])-before)
            p['classes44']=p.get('classes44',0)+1
        t['log'].append(c[0]+' • ทั้งทีม')
    elif a=='classdone':require(st=='academy' and not t['classDone']);t['classDone']=True;t['trainEnd23']=now()+40000;t['private8']={str(p['id']):p['s'][:] for p in t['members']}
    elif a=='private':
        require(st=='academy' and t['classDone'] and not t['trainingDone'] and t['tp']>=2);k=integer(b.get('skill'),0,5);p=next((p for p in t['members'] if p['id']==arg),None);require(p and p['s'][k]<100);before=p['s'][k];fee=4 if before>=80 else 2;require(t['tp']>=fee)
        bonus=before<65 and p.get('coached78')!=s['campaign'] and k in FOCUS[s['campaign']] and t['profile'].get(['sing','dance','a','runway','p','g'][k],65)>=75
        if bonus:p['coached78']=s['campaign']
        p['s'][k]+=1+int(bonus);grow(p,p['s'][k]-before);p['privateTP']=p.get('privateTP',0)+fee;mood(t);t['tp']-=fee;t['log'].append(p['n']+' • Private '+str(k+1))
    elif a=='traindone':
        require(st=='academy' and t['classDone'] and not t['trainingDone']);t['trainingDone']=True;t.pop('trainEnd23',None)
        if all(t['trainingDone'] for t in s['teams']):
            if s['campaign']==6:heart78.start(s,now())
            elif s['campaign']==5:battle.start(s,now())
            elif s['campaign']==4:zero.start(s,now())
            elif s['campaign']==3:tvc.start(s,now())
            elif s['campaign']==2:s['runwayV6']=True;rw.start(s,now())
            else:
                s['stage']='campaign'
                if s.get('campaignSync') and s['campaign']==1:
                    s.update(confirmed63=[],shootAt63=0,campaignStart63=0,sync63=True)
                    s['campaignReady']=[j for j,t in enumerate(s['teams']) if t.get('ai')]
    elif a=='shot':
        require(b.get('epoch',0)==s.get('campaignEpoch',0),'แคมเปญถูกเริ่มใหม่ กรุณารีเฟรช')
        require('campaignReady' not in s or len(s['campaignReady'])==3,'รอทุกทีมพร้อม')
        if s.get('sync63') and s['campaign']==1:
            require(s.get('shootAt63') and now()>=s['shootAt63'],'รอทุกทีมเริ่มถ่าย')
        require(st=='campaign' and b.get('campaign')==s['campaign'] and b.get('round')==s['round'] and len(s['shots'][i])==s['round']-1,'ส่งรอบนี้แล้วหรือไม่ตรงรอบ');r=arg;require(isinstance(r,dict) and any(p['n']==r.get('talent') for p in t['members']));require(type(r.get('success')) is bool);score=r.get('score');require(type(score) in (int,float) and math.isfinite(score) and 0<=score<= (600 if s['round']==5 else 300),'คะแนนผิดช่วง');pose=str(r.get('pose',''))[:40];s['shots'][i].append(dict(talent=r['talent'],pose=pose,success=r['success'],score=round(score,1),round=s['round']))
        if all(len(sh)==s['round'] for sh in s['shots']):
            if s['round']==5:results(s)
            else:
                s['round']+=1
                if s['campaign']==1:s.update(confirmed63=[],shootAt63=0)
        elif s['campaign']==1:release63(s)
    elif a=='nominate':
        z=s['black'];require(st=='blackroom' and z['phase']=='prep' and i in z['losers'] and not any(x['ti']==i for x in z['nominees']));require(any(p['id']==arg for p in eligible(s,i)),'สมาชิก Safe Zone ห้ามส่งเข้าห้องดำ');z['nominees'].append(dict(ti=i,id=arg,brief=integer(b.get('brief'),0,11 if s['campaign']==4 else 9)))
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
                cmd=dict(action='learn',value=(9 if s['campaign']==4 and count==1 else 0 if count==0 else 6)+tier)
            else:cmd=dict(action='classdone')
        elif t['tp']>=2 and any(p['s'][j]<100 and (p['s'][j]<80 or t['tp']>=4) for p in t['members'] for j in FOCUS[s['campaign']]):
            p,j=min(((p,j) for p in t['members'] for j in FOCUS[s['campaign']] if p['s'][j]<100 and (p['s'][j]<80 or t['tp']>=4)),key=lambda x:x[0]['s'][x[1]]);cmd=dict(action='private',value=p['id'],skill=j);delay=350
        else:cmd=dict(action='traindone')
    elif st=='campaign' and (not s.get('sync63') or s['campaign']!=1 or (s.get('shootAt63') and now()>=s['shootAt63'])) and ('campaignReady' not in s or len(s['campaignReady'])==3) and len(s['shots'][i])<s['round']:k=('shot',s['campaign'],s['round']);cmd=dict(action='botshot');delay=10000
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
    if s['stage']=='heart':return heart78.drive(s,now(),require)
    if s['stage']=='battle':
        q=s['battle']
        if q['k']=='end':
            if now()<q['start']+10000:return False
            s['campaign']=6;training(s)
            for t in s['teams']:
                if not t['members']:t.update(classDone=True,trainingDone=True)
            return True
        return battle.drive(s,now(),apply41)
    if s['stage']=='campaign' and s['campaign']==2 and not any(s['shots']) and all(3<=len(t['members'])<=5 for t in s['teams']):
        s['runwayV6']=True;rw.start(s,now());return True
    if s['stage']=='zero':
        z=s['zero']
        if z['phase']=='total' and (now()>=z['end'] or all(i in z['ready'] or t.get('ai') for i,t in enumerate(s['teams']))):
            s['results']=zero.results(s)
            for j,row in enumerate(s['results']):
                row['reward']=[36000,30000,24000][j];s['teams'][row['teamIndex']]['fund']+=row['reward']
            s['history'].append(dict(no=4,results=copy.deepcopy(s['results'])))
            black(s);return True
        return zero.drive(s,now())
    if s['stage']=='tvc':
        f=s['film']
        if f['phase']=='final' and now()>=f['end']:
            for i,t in enumerate(s['teams']):
                rec=f['records'][i][f['picks'][i]]
                roster=f.get('roster37',[x['members'] for x in s['teams']])[i]
                shots=[dict(talent=p['n'],score=rec['points'][j],round=f['picks'][i]+1,pose='MY LIPS',success=True) for j,p in enumerate(roster) if j<len(rec['points']) and rec['points'][j]]
                for h in s['history']:
                    if h['no']==3:
                        next(x for x in h['results'] if x['teamIndex']==i)['shots']=shots
                for p in t['members']:
                    p.update(fire=p.get('rally38',0),grace=15 if p.get('morale38')==15 else 0,rally=10 if p.get('morale38')==10 else 0,stress=15 if p.get('morale38')==-15 else 0)
                    apply41(p)
            s['campaign']=4;training(s);return True
        return tvc.drive(s,now())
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

# Presence is transient. Polls must never change the room revision or the saved scores.
presence62={}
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
        stamp=now()
        seen=presence62.setdefault(s['code'],{})
        seen[i]=stamp
        v['online8']=[bool(t.get('ai') or stamp-seen.get(j,-60000)<25000) for j,t in enumerate(s['teams'])]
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
    if s['stage']=='heart':heart78.redact(v,i)
    if s['stage']=='battle':battle.redact(v,i)
    zero.redact(v,s,i)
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
            mode=b.get('mode','3human');require(mode in ('2ai','3human'),'โหมดไม่ถูกต้อง');s=dict(runwayV6=True,lab42=b.get('lab42') is True,lab78=b.get('lab78') is True,lab60=b.get('lab60') is True,lab55=b.get('lab55') is True,mode=mode,lab33=b.get('lab33') is True,campaignSync=b.get('campaignSync') is True,code=code,rev=0,stage='lobby',teams=[],pool=pool(),index=0,live=None,lotResult=None,archive=[],ready=[],campaign=1,history=[],results=[],black=None,blackArchive=[]);t=team(b,s);s['teams'].append(t);bump(s);return {'room':code,'token':t['token'],'state':view(s,0)}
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

MOBILE129='''<style>
body button.online129{background:linear-gradient(115deg,#10458c,#5634a5)!important;border:1px solid #94deff!important;color:#fff!important;box-shadow:0 4px 18px #466cff38}
body button.online129:hover{filter:brightness(1.2)}
button,[role=button]{touch-action:manipulation}
#liveRail{transition:width .2s linear}
@media(max-width:760px){
 body{margin:0;padding-bottom:env(safe-area-inset-bottom);-webkit-text-size-adjust:100%}
 header{position:relative;flex-wrap:wrap;gap:5px;padding:8px;font-size:13px}
 #app{padding:8px;max-width:100%;box-sizing:border-box}
 #app #hub40 .grid40,#app .auctionLayout{display:grid;grid-template-columns:minmax(0,1fr);gap:8px}
 #hub40 .card40,#hub40 .grid40>*{min-width:0;box-sizing:border-box}
 #hub40 .hero40,.auctionDock .row{flex-wrap:wrap}
 input,select,textarea{font-size:16px!important;max-width:100%;box-sizing:border-box}
 #hub40 button:not([data-mp-avatar]),.auctionDock button,header button{min-height:44px}
 #bar8:not([hidden]),#liveStates{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4px}
 #bar8>*,#liveStates>*{min-width:0;overflow-wrap:anywhere;font-size:12px;padding:4px}
 .auctionDock{padding-bottom:max(8px,env(safe-area-inset-bottom))}
}
</style>'''

@functools.lru_cache(maxsize=2)
def full129(developer=False):
    doc=gzip.decompress((ROOT/'star128.gz').read_bytes()).decode()
    trial='<button onclick="openDev()">ทดลองแต่ละด่าน</button>'
    button='<button class="online129" onclick="location.assign(\'/v2?online=1\')">✦ Multiplayer · Mission 1–8</button>'
    doc=doc.replace('V128 TEST MODE','V3.6 • MULTIPLAYER').replace(trial,button,1)
    doc=doc.replace('<button onclick="openDev()" style="border-color:#e9bc70">ทดลองแต่ละด่าน</button>', '')
    start=doc.index('function opening7(){')
    end=doc.index('</section>`}',start)+len('</section>')
    doc=doc[:end]+'<footer style="text-align:center;padding:16px 0 max(24px,env(safe-area-inset-bottom))"><button style="font-size:13px;color:#c0b8ce;background:transparent;border:0" onclick="location.assign(&quot;/v2?developer=1&quot;)">ผู้พัฒนา</button></footer>'+doc[end:]
    doc=doc.replace('return {academy,start,stop,hit,poster:', 'return {pic,academy,start,stop,hit,poster:').replace('fire,tap,judges,preview,guide}', 'fire,tap,judges,preview,guide,art,prop,runway116,art8}')
    doc=doc.replace('avatars20();if(G.stage', 'avatars20();if(new URLSearchParams(location.search).has("online")){}else if(G.stage')
    doc=doc.replace("const KEY='mw-trial67'", "const KEY=new URLSearchParams(location.search).has('trial128')?'sd128-preview':'mw-trial67'")
    doc=doc.replace("localStorage.setItem(KEY,JSON.stringify(G))","localStorage.setItem(window.roomKey128||KEY,JSON.stringify(G))")
    doc=doc.replace("if(new URLSearchParams(location.search).has(\"online\")){}", "if(new URLSearchParams(location.search).has(\"online\")||new URLSearchParams(location.search).has(\"trial128\")){}")
    from sync128 import wire
    from upgrade34 import upgrade
    doc=upgrade(wire(doc))
    from upgrade35 import upgrade as upgrade35
    doc=upgrade35(doc)
    doc=doc.replace("new URLSearchParams(location.search).has('trial128')?", "['trial128','developer'].some(k=>new URLSearchParams(location.search).has(k))?")
    if not developer:
        doc=doc[:doc.index('function openDev(){')]+'function openDev(){location.assign("/v2?developer=1")}\n'+doc[doc.index('function photoLab12(id)'):]
    doc=doc.replace('<header>','<style>'+(ROOT/'ui34.css').read_text()+'\n'+(ROOT/'ui35.css').read_text()+'</style><header>',1)
    script='window.developer30='+str(developer).lower()+';\n'+(ROOT/'bridge.js').read_text()+'\n'+(ROOT/'native.js').read_text()+'\n'+(ROOT/'league.js').read_text()+'\n;'+(ROOT/'ui34.js').read_text()
    doc=doc.replace('<header>',MOBILE129+'<style>'+(ROOT/'league.css').read_text()+'</style><header>',1)
    return gzip.compress(doc.replace('</script></html>','</script><script>'+script+'</script></html>').encode(),2)

@functools.lru_cache(maxsize=1)
def entry129():
    doc=gzip.decompress((ROOT/'star128.gz').read_bytes()).decode()
    trial='<button onclick="openDev()">ทดลองแต่ละด่าน</button>'
    rooms='''<button class="online129" onclick="location.assign('/v2?online=1')">V3.6 · Multiplayer 1–8</button><button onclick="location.assign('/rooms#multiplayer')">Multiplayer เดิม · 1–6</button>'''
    return gzip.compress(doc.replace(trial,rooms+trial,1).replace('<header>',MOBILE129+'<header>',1).encode(),2)

@functools.lru_cache(maxsize=1)
def rooms129():
    doc=live_index().replace('MENTOR WARS / LIVE 78','STAR DYNASTY · MULTIPLAYER').replace('/multiplayer.js?v=78','/multiplayer.js?v=129')
    doc=doc.replace('<header>',MOBILE129+'<header>',1)
    doc=doc.replace("$('liveStates').innerHTML=G.teams.map","const states129=G.teams.map").replace("$('liveFeed').innerHTML=history46(l.feed);","stable129('liveStates',states129);stable129('liveFeed',history46(l.feed));")
    return gzip.compress(doc.encode(),2)

@functools.lru_cache(maxsize=1)
def live_index():
    import re
    assets={str(j):m.group() for j,m in enumerate(re.finditer('[a-zA-Z0-9+/=]{256,}',legacy63()))}
    def resolve(m):
        k=m.group(1)
        return assets[k] if k.isdigit() else base64.b64encode((ROOT/(k+'.webp')).read_bytes()).decode()
    return re.sub(r'@release78:(\d+|ASSET[a-f0-9]{40})@',resolve,gzip.decompress((ROOT/'game78.gz').read_bytes()).decode())

def legacy63():
    original=(ROOT/'index.html').read_text(encoding='utf-8')
    parts=sorted(ROOT.glob('live60-*.txt'))
    if not parts:raise RuntimeError('V60 assets missing')
    instructions=json.loads(gzip.decompress(base64.b64decode(''.join(p.read_text() for p in parts))))
    html=''.join(original[x[0]:x[0]+x[1]] if isinstance(x,list) else x for x in instructions)
    return patch61(html).replace("TRIAL 61","LIVE 63").replace("else if(s.stage==='campaign')msg=s.shotCounts[i]>=s.round?'ส่งแล้ว':'กำลังถ่าย';","else if(s.stage==='campaign')msg=(i===s.me?'คุณ · ':'')+(s.campaignReady?.length<3?(s.campaignReady.includes(i)?'✓ พร้อม':'รอพร้อม'):s.shotCounts[i]>=s.round?'✓ ส่งภาพแล้ว':s.shootAt63&&s.serverTime>=s.shootAt63?'กำลังถ่าย':s.teams[i].ai||s.confirmed63?.includes(i)?'✓ พร้อมถ่าย':'กำลังเลือก');").replace("if(off)msg='หลุด • รอเชื่อมต่อ'","if(off)msg='รอเชื่อมต่อ'").replace('</script></html>','</script><script src="/multiplayer.js?v=63"></script></html>',1)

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
    return patch49(patch48(patch47(patch46(patch45(patch44(html.replace('LIVE 41','TRIAL 49')))))))

def patch49(html):
    before,mark,film=html.partition('const TVC=(()=>{')
    if 'function nominations49(' in film:return html
    before=before.replace('</style>', '''
    #nom49{--accent49:#ffe0a1;display:grid;gap:16px;text-align:left}
    #nom49 .script49{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px}
    #nom49 .script49 button{display:block;text-align:left;white-space:normal;width:100%;margin:4px 0;padding:11px 12px;min-height:48px;font-size:14px;border-color:#735976}
    #nom49 .script49 button[aria-pressed=true]{background:#504126;color:#fff4d4;border:2px solid #ffdd94;box-shadow:0 0 0 2px #ffdd9422}
    #nom49 .nomgrid49{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,330px),1fr));gap:12px}
    #nom49 .card49{min-width:0;margin:0;padding:13px;background:#1a1423;border:1px solid #5d4d6b;border-top:3px solid var(--team45);border-radius:15px}
    #nom49 .card49[data-safe=true]{border-color:#61cba0}
    #nom49 .card49[data-selected=true]{outline:2px solid #ffdb91;outline-offset:2px}
    #nom49 .status49{display:inline-block;padding:4px 9px;border-radius:8px;background:#362a40;font-size:12px}
    #nom49 .status49.safe49{background:#163e30;color:#a0ffd2}
    #nom49 .card49 .profile45 img{width:76px;height:92px}
    #nom49 .card49 h4{margin:8px 0}
    #nom49 .confirm49{position:sticky;bottom:0;z-index:5;padding:12px;background:#21192bee;backdrop-filter:blur(8px);border:1px solid #b59b67;border-radius:14px;box-shadow:0 -3px 16px #0005}
    #nom49 .confirm49 button{width:100%;margin:8px 0 0}
    #nom49 .quote49{color:#ffe1a4;display:block;margin:4px 0;font-size:14px}
    #nom49 details>summary{cursor:pointer;padding:12px 0}
    </style>''',1)
    a=film.index('async function nominate35(id){')
    b=film.index('function boost38',a)
    film=film[:a]+'''let line49=0,nom49=null,busy49=false
const lines38=[
 'ให้หนูพิสูจน์ตัวเองอีกครั้งนะคะ',
 'หนูยังมีอีกหลายอย่างที่ไม่ได้แสดงให้เห็นค่ะ',
 'หนูอยากกลับไปสู้เพื่อทีม หนูจะไม่ทำให้ผิดหวังค่ะ',
 'หนูรู้ว่าทำได้ดีกว่านี้ ขออีกโอกาสนะคะ',
 'หนูยอมรับข้อผิดพลาด และพร้อมเรียนรู้ค่ะ',
 'ขอให้ตัดสินหนูจากสิ่งที่หนูพัฒนามาตลอดนะคะ',
 'หนูไม่อยากให้ความพลาดครั้งนี้เป็นครั้งสุดท้ายค่ะ',
 'หนูขอพิสูจน์ว่าคะแนนวันนี้ไม่ได้กำหนดอนาคตของหนูค่ะ',
 'หนูไม่ได้มาถึงตรงนี้เพื่อยอมแพ้ค่ะ',
 'หนูพร้อมรับทุกคำวิจารณ์ แต่ขอโอกาสกลับไปสู้ค่ะ',
 'ถ้าหนูได้อยู่ต่อ ทุกคนจะเห็นหนูที่แข็งแกร่งกว่าเดิมค่ะ',
 'หนูเชื่อว่าตัวเองคู่ควรกับโอกาสครั้งนี้ค่ะ'
]
const groups49=[['ขอโอกาส',[0,1,3,6]],['จริงใจและรับผิดชอบ',[2,4,5,9]],['มั่นใจและพร้อมสู้',[7,8,10,11]]]
function eligible49(id){return f.phase==='nominate'&&f.rank[0]!==me&&f.nom[me]==null&&cast().some(p=>p.id===id&&!p.guest35&&!f.safe.includes(p.id))}
function pickLine49(i){if(f.phase!=='nominate'||busy49||!Number.isInteger(i)||i<0||i>=lines38.length||f.nom[me]!=null)return;line49=i;draw()}
function pickNom49(id){if(!busy49&&eligible49(id)){nom49=id;draw()}}
async function nominate35(id=nom49){
 if(busy49||!eligible49(id))return
 let line=line49
 if(net){busy49=true;let k=key;draw();try{await send('nom35',[id,line])}finally{busy49=false;if(key===k)draw()}}
 else{f.lines38=f.lines38||[0,0,0];f.lines38[me]=line;f.nom[me]=id;phase('walk')}
}
'''+film[b:]
    a=film.index('function nominations(){')
    b=film.index('function candidate45(',a)
    film=film[:a]+'''function roster49(i,selectable){
 let t=s.teams[i],rec=chosen(i),played=pair(i,f.picks[i])
 return '<div class="nomgrid49">'+t.members.map((p,j)=>{
   let safe=f.safe.includes(p.id),guest=!!p.guest35,chosenNom=selectable&&nom49===p.id,can=selectable&&eligible49(p.id)
   let status=guest?'นักแสดงรับเชิญ · ส่งเข้าห้องดำไม่ได้':safe?'🛡 SAFE ZONE · ส่งเข้าห้องดำไม่ได้':i===f.rank[0]?'ทีมชนะ · รอดจากห้องดำ':f.nom?.[i]===p.id?'ส่งเข้าห้องดำแล้ว':'ไม่มี Safe Zone'
   return `<article class="card49" data-safe="${safe}" data-selected="${chosenNom}" style="--team45:${COLORS[t.colorIndex??i]}"><div class="profile45"><img src="${portrait(p)}" alt="${esc(p.n)}"><div><strong>${esc(p.n)} · ${esc(p.rank)}</strong><small>${name(i)}</small><br><span class="status49 ${safe?'safe49':''}">${status}</span></div></div>${file45(p,i,s.history||s.history54)}<div class="file45"><div class="past45"><span>03 · MY LIPS<br><small>เทคที่ส่ง ${f.picks[i]+1} · ทีมอันดับ ${f.rank.indexOf(i)+1}</small></span><b>${played.includes(j)?rec.points[j]+' คะแนน':'ไม่ได้ลงเทคที่ส่ง'}</b></div></div>${can?btn(chosenNom?'✓ เลือก '+esc(p.n)+' แล้ว':'เลือก '+esc(p.n),'pickNom49('+p.id+')',chosenNom?'gold':''):' '}</article>`
 }).join('')+'</div>'
}
function nominations49(){
 let losing=f.rank[0]!==me,active=losing&&f.nom[me]==null
 let p=cast().find(x=>x.id===nom49),ok=eligible49(nom49)
 let h='<div id="nom49"><h2>'+(active?'เลือกตัวแทนเข้าห้องดำ 1 คน':losing?'ส่งตัวแทนแล้ว · รอทีมอื่น':'ทีมชนะ · รอทีมอื่นส่งตัวแทน')+'</h2>'
 if(active){
   h+='<p>ดูทักษะและผลงาน เลือกตัวแทนและบทพูดให้เด็กก่อนส่งเข้าห้องดำ · หมดเวลาระบบเลือกผู้ทำคะแนนต่ำสุดนอก Safe Zone</p><h3>บทพูดของเด็กต่อเมนเทอร์ผู้ชนะ</h3><div class="script49">'+groups49.map(([group,ids])=>'<section><h4>'+group+'</h4>'+ids.map(i=>'<button type="button" class="line49" aria-pressed="'+(line49===i)+'" onclick="TVC.pickLine49('+i+')" '+(busy49?'disabled':'')+'>'+esc(lines38[i])+'</button>').join('')+'</section>').join('')+'</div>'
 }
 h+='<h3>สมาชิกทีม '+name(me)+'</h3>'+roster49(me,active)
 h+=s.teams.map((t,i)=>i===me?'':'<details><summary>ดูทักษะสมาชิกทีม '+name(i)+'</summary>'+roster49(i,false)+'</details>').join('')
 if(active)h+='<div class="confirm49"><b>'+(ok?'ตัวแทน: '+esc(p.n):'ยังไม่ได้เลือกตัวแทน')+'</b><q class="quote49">'+esc(lines38[line49])+'</q><button class="gold" onclick="TVC.nominate35()" '+(!ok||busy49?'disabled':'')+'>'+(busy49?'กำลังส่ง…':ok?'ยืนยันส่ง '+esc(p.n)+' เข้าห้องดำ':'เลือกตัวแทนก่อนยืนยัน')+'</button></div>'
 return h+'</div>'
}
function nominations(){return nominations49()}
'''+film[b:]
    film=film.replace("key=k;preview35=0;","key=k;line49=0;nom49=null;busy49=false;preview35=0;")
    film=film.replace('return {review45,','return {pickLine49,pickNom49,review45,')
    return before+mark+film

def patch48(html):
    before,mark,film=html.partition('const TVC=(()=>{')
    if 'function puzzle48(' in film:return html
    before=before.replace('</style>', '''
    #film32 .tagline48{width:100%;padding:10px 4px;text-align:center;font-size:clamp(19px,4vw,27px);line-height:1.7;font-weight:700;letter-spacing:.02em}
    #film32 .tagline48 .filled48{color:#78ffb0}
    #film32 .tagline48 .current48{color:#ffe1a4;border-bottom:2px solid #ffe1a4;padding-bottom:2px}
    #film32 .tagline48 small{display:block;font-size:13px;letter-spacing:0;color:#e5d5e7}
    </style>''',1)
    a=film.index('function question47(){')
    b=film.index('function deadline46(',a)
    film=film[:a]+'''const words48=['LIPS','RULES','REVEAL']
function puzzle48(){
 let x=job
 if(x.word>=words48.length){bonus();return}
 let phrase=words48.map((w,i)=>'My '+(i<x.word?'<span class="filled48">'+w+'</span>':'<span class="'+(i===x.word?'current48':'')+'">__</span>')+'.').join(' ')
 $('bubbles32').innerHTML='<div class="tagline48">'+phrase+'<small>เติมคำที่ '+(x.word+1)+' / 3</small></div>'+shuffle8([words48[x.word],'LOOK','RUSH']).map(w=>btn(w,"word('"+w+"')",'bubble32')).join('')
}
function question47(){
 let x=job,j=x.j
 if(j===7){puzzle48();return}
 let options=cues[j].slice(1,4)
 $('bubbles32').innerHTML=x.order.map(i=>btn(options[i-1],'answer('+i+')',actor(j).s[2]>=60&&i===3?'mist32':'bubble32')).join('')
}
function word(w){
 let x=job
 if(!x||x.j!==7||now()<x.start||x.word>=3||deadline46(x))return
 if(w!==words48[x.word]){x.bad+=3;flash35(-3);sound(100);$('note32').style.color='#ff8793';$('note32').textContent='ผิดคำ −3 · ลองใหม่';return}
 let loss=cost41(x);x.bad+=loss;x.word++;flash35(4-loss);sound(610)
 if(x.word<3){puzzle48();$('note32').style.color='#78ffb0';$('note32').textContent='✓ ถูกต้อง +'+(4-loss)+' · เติมคำต่อไป'}else bonus()
 remember33()
}
'''+film[b:]
    film=film.replace('/(x.j===7?2:1)','/(x.j===7?3:1)')
    film=film.replace('เลือก Tagline ให้ถูก','เติม Tagline ทั้ง 3 คำให้ครบ')
    film=film.replace('คำตอบเต็มชุด 1 ข้อต่อคิว','คำตอบเต็มชุด 1 ข้อต่อคิว 01–07 · คิว 08 เติมคำ 3 ช่อง')
    return before+mark+film

def patch47(html):
    before,mark,film=html.partition('const TVC=(()=>{')
    if 'function question47(' in film:return html
    def section(src,start,end,new):
        a=src.index(start);return src[:a]+new+src[src.index(end,a):]
    film=section(film,'const acts=[','let previous33=',"""const line36=j=>cues[j][1]
const times=[6,4,4,4,5,4,4,9],dur="""+film.split('],dur=',1)[1].split('let previous33=',1)[0])
    film=section(film,'function bubbles36(){','function deadline46(', """function question47(){
 let x=job,j=x.j,options=j===7?['My Lips. My Rules. My Reveal.','My Lips. My Look. My Reveal.','My Lips. My Rules. My Rush.']:cues[j].slice(1,4)
 $('bubbles32').innerHTML=x.order.map(i=>btn(options[i-1],j===7?'word('+i+')':'answer('+i+')',j!==7&&actor(j).s[2]>=60&&i===3?'mist32':'bubble32')).join('')
}
function word(i){
 let x=job;if(!x||x.j!==7||now()<x.start||x.word||deadline46(x))return
 if(i!==1){x.bad+=3;flash35(-3);sound(100);$('note32').textContent='ผิดประโยค −3 · ลองใหม่';return}
 let gain=Math.max(0,12-cost41(x)-x.bad);x.word=3;x.bad=12-gain;flash35(gain);sound(610);bonus()
}
""")
    film=section(film,' if(i)x.loss+=cost41(x);',' let pt=i?', ' if(i)x.loss=cost41(x);\n')
    film=section(film,'if(job.j<7)bubbles36();',' return true','if(job.word===3)bonus();else question47();if(job.auto)$(\'tools32\').textContent=\'♫ Magic Moment…\'}\n')
    film=section(film,'<div id="bubbles32">','<p id="note32">','<div id="bubbles32"></div>')
    for a,b in [
        ('if(j===7)puzzle();else bubbles36();','question47();'),
        ('/(x.j===7?3:acts[x.j].length)','/(x.j===7?2:1)'),
        ('v>=75||[0,1,2,5,6].includes(j)','(j!==7&&v>=75)||[0,1,2,5,6].includes(j)'),
        ('54000','40000'),('54 s','40 s'),('?9:54','?9:40'),('take:57','take:43'),
        ('x.at>5000','x.at>4000'),('Math.max(0,5-(now()-x.at)','Math.max(0,4-(now()-x.at)'),
        ('เดินเข้าเซตภายใน 5 s','เดินเข้าเซตภายใน 4 s'),
        ('จำลำดับแล้วแตะฟองคำตอบ','เลือกคำตอบเต็มชุด 1 ข้อต่อคิว'),
        ('เลือกแต่ละแอ็กชันตอนเขียว','ตอบตอนแถบเขียวได้คะแนนเต็ม'),
        ('ต่อคำให้ครบ','เลือก Tagline ให้ถูก'),('เรียงคำ +','Tagline +'),('ผิดคำ −','หัก −'),
        ('คิวแอ็กชัน','คิวท่าทาง'),('จำคิวแล้วเลือกให้ไว','เลือกคำตอบที่ตรงกับบททั้งชุด'),
        ("+(n>0&&job.j===7?4:0)",""),
        ("+btn('ตัดเร็ว ›','skip()')",""),
        ("'ค้างช็อตอีก '","'คิวถัดไปใน '"),
        ("if(x.j===7&&x.word<3","if(x.j===7&&!x.word"),
        ("x.part=0;","")
    ]:film=film.replace(a,b)
    return before+mark+film

def patch46(html):
    before,mark,film=html.partition('const TVC=(()=>{')
    if 'function deadline46(' in film:return html
    before=before.replace('</style>',"""
    #film32 .fly41,#film32 #gain41,#film32 .gain46,#film32 .pop35.gain46{color:#78ffb0!important;text-shadow:0 2px 5px #06351d}
    #film32 .gain46{animation:gain46 .36s ease-out}
    @keyframes gain46{from{transform:scale(1.16)}to{transform:scale(1)}}
    #film32 .late46{display:inline-block;color:#fff;background:#9d1e34;border:1px solid #ff8793;border-radius:10px;padding:6px 12px;font-weight:700}
    #film32 #auto46:empty{display:none}
    #film32 #auto46{margin:6px auto;font-variant-numeric:tabular-nums}
    </style>""",1)
    for old,new in [
        ('times=[6,5,5,5,6,5,4,9]','times=[9,7,7,7,6,5,4,9]'),
        ('practice:120,take:54','practice:120,take:57'),
        ('45 s','54 s'),('45000','54000'),('51000','54000'),('?9:51','?9:54'),
        ('กด CUT ที่ 42–48 s นอกช่วงเสีย 5 แต้มต่อวินาทีที่เกิน','ระบบตัดเทคเองที่ 54 s • ป้ายแดงเตือนเมื่อช้า'),
        ("if(job.expired)$('bubbles32').innerHTML=btn('CUT ■','stop()','gold');else if(job.word===3)", "if(job.word===3)"),
        ("+btn('CUT ■','stop()','gold')",""),
        ("(x.single?'กด CUT เพื่อจบซ้อม':'กด CUT ช่วง 42–48 s')","'ระบบตัดเทคอัตโนมัติ'"),
        ('<div id="bubbles32">','<div id="auto46" role="status"></div><div id="bubbles32">'),
        ("let counter=$('score35');if(counter){","let counter=$('score35');if(counter){counter.style.color=n>0?'#78ffb0':n<0?'#ff727e':'';"),
        ("$('gain41').textContent='+'+x.taps","$('gain41').textContent='+'+x.taps;$('score35').style.color='#78ffb0'"),
        ("'<h3>'+x.note+'</h3>'","'<h3 class=\"'+(pt>0?'gain46':'')+'\">'+x.note+'</h3>'"),
        ("'<h2>'+x.note+'</h2>'","'<h2 class=\"'+(pt>0?'gain46':'')+'\">'+x.note+'</h2>'"),
        ("$('note32').textContent='✓ ถูกต้อง","$('note32').style.color='#78ffb0';$('note32').textContent='✓ ถูกต้อง"),
        ("$('note32').textContent='ผิดคิว","$('note32').style.color='#ff8793';$('note32').textContent='ผิดคิว"),
        ("$('value41').textContent=(ratio", """$('value41').classList.toggle('late46',ratio>=1)
 if(ratio>=1){$('value41').textContent='⚠ ช้ากว่าคิว · −2 แต้ม';return}
 $('value41').textContent=(ratio"""),
        ("let total=Math.max(0,x.points.reduce((a,b)=>a+b,0)-Math.ceil(Math.max(0,Math.abs(ms-54000)-3000)/1000)*5)","let total=x.points.reduce((a,b)=>a+b,0)"),
        ("หักเวลา ${r.points.reduce((a,b)=>a+b,0)-r.total}","ตัดเทคอัตโนมัติ"),
        ("if(!x?.origin||now()-x.start>=(x.single?9000:54000))return","if(!x?.origin||deadline46(x))return"),
        ("if(!x||x.j!==7||now()<x.start||x.word>=3)return","if(!x||x.j!==7||now()<x.start||x.word>=3||deadline46(x))return"),
        ("if(!x||x.hold||now()<x.start||x.j>=7)return","if(!x||x.hold||now()<x.start||x.j>=7||deadline46(x))return"),
        ('function burstScore44(x){',"""function deadline46(x){return now()-x.start>=(x.single&&x.j===7?9000:54000)}
function burstScore44(x){""")
    ]:film=film.replace(old,new)
    start=film.index(' if(x.origin&&!x.single)')
    end=film.index("$('pos32').style.left",start)
    film=film[:start]+""" let remaining=(x.single&&x.j===7?9:54)-d,notice=$('auto46')
 if(notice && (x.origin||remaining<=3)){
   let late=!x.origin&&remaining<=3
   notice.classList.toggle('late46',late)
   notice.textContent=(late?'⚠ ยังไม่ครบคิว • ':'')+'ตัดเทคอัตโนมัติใน '+Math.max(0,remaining).toFixed(1)+' s'
 }
 """+film[end:]
    start=film.index(' if(x.j===7&&x.word<3&&d>=48')
    film=film[:start]+film[film.index(chr(10),start):]
    return before+mark+film

def patch45(html):
    if 'function file45(' in html:return html
    html=html.replace('<div class="approach18" aria-hidden="true">\n<svg viewBox="0 0 240 520" xmlns="http://www.w3.org/2000/svg" fill="#060306">\n<ellipse cx="120" cy="505" rx="114" ry="12" opacity=".76"/>\n<g class="foot18"><path d="M96 358L121 359 111 484Q109 492 116 497Q119 505 97 504L95 489Z"/></g>\n<g class="foot18 other18"><path d="M119 358L144 358 145 490 144 504Q121 506 125 498L130 488Z"/></g>\n<g class="body18">\n<path d="M91 95Q96 76 92 47Q90 9 120 9Q150 10 148 47Q143 75 150 95L135 99 105 99Z"/>\n<path d="M109 61C110 92 92 82 73 98L79 144Q101 190 85 217C64 249 74 277 76 313L82 384H159L164 313C166 275 175 241 155 217Q141 191 161 144L167 98C147 82 129 93 131 61Z"/>\n<path class="arm18" d="M83 95Q64 90 62 120L53 196 47 267Q43 291 53 305L56 281 60 288 59 267 74 199 88 128Z"/>\n<path class="arm18 other18" d="M157 95Q176 90 178 120L187 196 193 267Q197 291 187 305L184 281 180 288 181 267 166 199 152 128Z"/>\n<path class="hem18" d="M77 235Q120 214 163 235C172 297 151 335 181 402C195 438 200 474 231 491Q197 499 172 489L153 492Q135 464 119 458Q104 459 87 493Q45 500 8 490C36 484 42 432 58 402C84 342 66 286 77 235Z"/>\n</g></svg></div>','<div class="lights45"></div>',1)
    html=html.replace('  if(k===\'walk\')h=win===me?`<div class="walk38" style="background-image:url(${hall14})"><div><svg fill="#060206"  viewBox="0 0 220 420" preserveAspectRatio="none" aria-hidden="true"><path fill="#080406" d="M0 440 Q44 332 57 225 C45 198 62 145 59 111 Q59 87 85 79 Q99 76 93 66 C74 34 92 14 109 14 C134 14 143 42 127 66 Q122 76 137 80 Q164 88 162 114 C159 166 183 206 164 229 Q179 322 220 440 Z"/></svg></div></div><h2>ก้าวสู่บัลลังก์</h2>`:\'<h2>รอหน้าห้องดำ</h2><p>ตัวแทนทั้งสองกำลังเข้าพบผู้ตัดสิน</p>\'','  if(k===\'walk\')h=`<div class="hall45" style="background-image:url(${hall14})"><div class="lights45"></div></div><h2>บัลลังก์ผู้ชนะ</h2>`',1)
    html=html.replace(' if(outside39()){$(\'body32\').innerHTML=\'<section class="blackHero54"><small>BLACK ROOM\u3000/\u300003</small><h2>รออยู่หน้าห้องดำ</h2><div class="door54 door57" style="--wood15:url(\'+wood15+\')"><div class="doorLeft54"></div><div class="doorRight54"></div></div><p>พบเมนเทอร์ผู้ชนะเมื่อประตูเปิด</p></section>\';return}',' if(outside39()){$(\'body32\').innerHTML=\'<section class="blackHero54"><small>BLACK ROOM\u3000/\u300003</small><h2>รออยู่หน้าห้องดำ</h2>\'+doorWait45()+\'<p>พบเมนเทอร์ผู้ชนะเมื่อประตูเปิด</p></section>\';return}',1)
    html=html.replace(' if(k===\'judge\'){let w=f.rank[0];h+=(w===me?\'\':\'<h2>BLACK ROOM\u3000/\u300003</h2>\')+`<h3>${name(w)} เป็นผู้ตัดสิน</h3>`+(w!==me?\'รอผลหลังประตูเปิด…\':`<p>เลือก 1–2 คนออก • ผู้มี 🛡 ได้รับการคุ้มกัน<br>ทั้งสองทีมส่งตัวแทนทีมละ 1 คน • หมดเวลาตัดทั้งคู่</p>${f.rank.slice(1).map(i=>`<article>${name(i)} · หากตัดออก ทีมจะได้แรงฮึด +${boost38(s.teams[i],1)}%<br>${s.teams[i].members.map((p,j)=>!f.eligible.includes(p.id)?\'\':plea35(p,i,j)+btn(\'<img class="pick33" src="\'+portrait(p)+\'" alt=""> \'+esc(p.n)+\' · \'+chosen(i).points[j],`toggle(${p.id},this)`)).join(\' \')}</article>`).join(\'\')}${\'<p id="cut33">ยังไม่ได้เลือกผู้เข้าแข่งขัน</p>\'+btn(\'ยืนยันคำตัดสิน\',\'verdict()\',\'gold\')}`)}'," if(k==='judge'&&me===f.rank[0])h+='<h3>เลือกคัดออก 1–2 คน</h3><p>หมดเวลาระบบจะคัดออกทั้งคู่</p>'+choices45()",1)
    html=html.replace('function film14(w,b){','function doorWait45(){\n return `<div id="door57" aria-label="ประตูห้องดำ" style="--wood15:url(${wood15})" class="door54 door57"><div class="smoke15"></div><div class="doorLeft54"></div><div class="doorRight54"></div></div>`\n}\nfunction file45(p,i,history){\n const values=p.s.slice(0,6),pt=(k,r)=>[100+Math.sin(k*Math.PI/3)*r,100-Math.cos(k*Math.PI/3)*r].map(v=>v.toFixed(1)).join(\',\')\n const poly=r=>values.map((_,k)=>pt(k,r)).join(\' \')\n let past=(history||[]).filter(h=>h.no<3).slice(-2)\n return `<div class="file45"><div class="chart45"><svg viewBox="0 0 200 200" role="img" aria-label="กราฟทักษะ 6 ด้าน"><g fill="none" stroke="#ffffff36">${[20,40,60,80].map(r=>\'<polygon points="\'+poly(r)+\'"/>\').join(\'\')}${values.map((_,k)=>\'<path d="M100 100 L\'+pt(k,80)+\'"/>\').join(\'\')}</g><polygon fill="currentColor" fill-opacity=".25" stroke="currentColor" stroke-width="2.5" style="color:var(--team45,var(--team54,#ffd28b))" points="${values.map((v,k)=>pt(k,.8*v)).join(\' \')}"/>${values.map((v,k)=>\'<text x="\'+pt(k,92).split(\',\')[0]+\'" y="\'+pt(k,92).split(\',\')[1]+\'" text-anchor="middle" dominant-baseline="central" font-size="15" fill="#ffe4b3">\'+(k+1)+\'</text>\').join(\'\')}</svg>\n <div>${values.map((v,k)=>`<div class="stat45">${k+1} · ${skill44[k]}<b>${v}</b><em>${grade8(v)}</em></div>`).join(\'\')}</div></div>\n <h4>ผลงานล่าสุด</h4>${past.map(h=>{let r=h.results.find(x=>x.teamIndex===i),shots=(r?.shots||[]).filter(x=>x.talent===p.n||(!x.talent&&x.id===p.id)),sum=Math.round(shots.reduce((n,x)=>n+x.score,0)*10)/10;return `<div class="past45"><span>0${h.no} · ${h.no===1?\'ถ่ายแบบ\':\'เดินแบบ\'}<br><small>${r?\'ทีมอันดับ \'+r.rank:\'ไม่มีข้อมูล\'}${shots.length?\' · \'+shots.length+\' รอบ\':\'\'}</small></span><b>${shots.length?sum+\' คะแนน\':r?\'ไม่ได้ลงแข่ง\':\'—\'}</b></div>`}).join(\'\')||\'ยังไม่มีประวัติการแข่งขัน\'}</div>`\n}\nfunction film14(w,b){',1)
    html=html.replace('<div class="skillTiles">${p.s.map((v,k)=>`<div class="skillTile"><span>${icon45[k]} ${skill44[k]}</span><b>${v}</b></div>`).join(\'\')}</div>${teamDetails46(p)}${historyCard54(p,ti)}','${G.black54?.phase===\'judge\'?file45(p,ti,G.history54):`<div class="skillTiles">${p.s.map((v,k)=>`<div class="skillTile"><span>${icon45[k]} ${skill44[k]}</span><b>${v}</b></div>`).join(\'\')}</div>${teamDetails46(p)}${historyCard54(p,ti)}`}',1)
    html=html.replace('app.innerHTML=`<div class="blackRoom54">${content}','if(b.winner!==0&&[\'throne\',\'pleas\',\'judge\',\'spell\'].includes(b.phase))content=`<section class="blackHero54">${heading}<h2>รอคำตัดสิน</h2>${doorWait45()}${clock}</section>`\napp.innerHTML=`<div class="blackRoom54">${content}',1)
    html=html.replace("if(b.phase==='pleas')showPlea57()","if(b.phase==='pleas'&&b.winner===0)showPlea57()",1)
    html=html.replace('function outside39(){','function candidate45(id){\n let i=s.teams.findIndex(t=>t.members.some(p=>p.id===id)),t=s.teams[i],j=t.members.findIndex(p=>p.id===id),p=t.members[j]\n let buff=boost38(t,p.guest35?0:1)\n return {p,i,j,t,quote:\'<q>\'+esc(lines38[f.lines38?.[i]||0])+\'</q>\',buff:\'<div class="buff45">🔥 หากคัดออก ทีม \'+name(i)+\' ได้แรงฮึด +\'+buff+\'%</div>\'}\n}\nfunction choices45(){\n return \'<div class="pair45">\'+f.eligible.map(id=>{\n let {p,i,j,t,quote,buff}=candidate45(id)\n return `<article style="--team45:${COLORS[t.colorIndex??i]}"><div class="profile45"><img src="${portrait(p)}" alt=""><div>${name(i)}<strong>${esc(p.n)} · ${p.rank}</strong>${pair(i,f.picks[i]).includes(j)?\'เทคที่ส่ง \'+chosen(i).points[j]+\' คะแนน\':\'ไม่ได้ลงเทคที่ส่ง\'} · ทีม ${chosen(i).total}</div></div>${file45(p,i,s.history||s.history54)}${quote}${buff}${btn(\'เลือกคัด \'+esc(p.n)+\' ออก\',\'toggle(\'+id+\',this)\')}</article>`\n }).join(\'\')+\'</div><div id="review45"><p id="cut33">เลือกผู้เข้าแข่งขัน 1–2 คน</p>\'+btn(\'ตรวจคำตัดสิน\',\'review45()\',\'gold\')+\'</div>\'\n}\nfunction review45(){\n if(f.phase!==\'judge\'||me!==f.rank[0])return\n if(!cut.length){$(\'cut33\').textContent=\'กรุณาเลือกอย่างน้อย 1 คน\';return}\n $(\'review45\').innerHTML=\'<h2>คำสุดท้ายก่อนคัดออก</h2>\'+cut.map(id=>{\n let {p,i,quote,buff}=candidate45(id)\n return `<div class="last45"><div class="profile45"><img src="${portrait(p)}" alt=""><div><strong>${esc(p.n)}</strong>${name(i)}${quote}</div></div>${buff}</div>`\n }).join(\'\')+btn(\'กลับไปเลือกใหม่\',\'reset45()\')+btn(\'ยืนยันคัดออก \'+cut.length+\' คน\',\'verdict()\',\'gold\')\n $(\'review45\').scrollIntoView?.({block:\'center\'})\n}\nfunction outside39(){',1)
    html=html.replace('return {say38:','return {review45,reset45:()=>{cut=[];draw()},say38:',1)
    html=html.replace('toggle:(id,b)=>{sound(125);',"toggle:(id,b)=>{if(!$('cut33'))return;sound(125);",1)
    html=html.replace("$('review45').innerHTML=","document.querySelectorAll('.pair45 button').forEach(b=>b.disabled=true);$('review45').innerHTML=",1)
    html=html.replace('.blackRoom54 #door57{','.blackRoom54 #door57,#film32 #door57{',1)
    html=html.replace('.speed41{height:',".lights45{position:absolute;inset:0;z-index:8;pointer-events:none;background:radial-gradient(ellipse at 50% 25%,#fff4d429,transparent 55%),linear-gradient(90deg,#21000488,transparent,#21000488)}\n.lights45:after{content:'';position:absolute;inset:0;background:#050205;animation:lights45 var(--length45,13s) ease-in-out var(--lag,0s) both}\n@keyframes lights45{0%,8%{opacity:.98}21%{opacity:.26}33%{opacity:.95}47%{opacity:.08}58%{opacity:1}66%,100%{opacity:0}}\n.hall45{position:relative;overflow:hidden;height:min(56vh,490px);background:center/cover;border-radius:18px;--length45:4s}\n.hall45:before{content:'';position:absolute;inset:0;background:radial-gradient(ellipse at top,#ffe4aa70,transparent 65%)}\n#film32 .pair45,.pair45{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;text-align:left;margin:16px auto;max-width:1040px}\n.pair45>article,.file45{border:1px solid #ffffff24;border-radius:16px;padding:clamp(10px,2vw,20px);background:#16111f;min-width:0}\n.pair45>article{border-top:3px solid var(--team45);text-align:center}\n#film32 .profile45,.profile45{display:flex;align-items:center;gap:14px;text-align:left}\n#film32 .profile45 img,.profile45 img{width:80px;height:100px;object-fit:cover;border-radius:12px}\n.profile45 strong{font-size:23px;color:var(--team45);display:block}\n.file45{margin:10px 0;text-align:left;font-size:14px;color:#fff6e9;line-height:1.5;padding:12px}\n.chart45{display:grid;grid-template-columns:minmax(102px,43%) 1fr;gap:10px;align-items:center}\n.chart45 svg{width:100%;max-width:224px;margin:auto}\n.stat45,.past45{display:flex;align-items:center;gap:6px;padding:5px 0;border-bottom:1px solid #ffffff15;font-variant-numeric:tabular-nums}\n.stat45 b,.past45 b{margin-left:auto;white-space:nowrap}\n.stat45 em{font:700 14px system-ui;text-align:center;width:28px;color:#ffd78a}\n.past45{flex-wrap:wrap}.past45 small{color:#cfc1da}\n.pair45 q,.last45 q{display:block;font-size:18px;margin:12px 0;color:#fff5df}\n#film32 .pair45 button{width:100%;margin:8px 0}\n.last45{padding:14px;border-radius:14px;background:#2a1420;border:1px solid #d89d66;max-width:600px;margin:12px auto}\n.buff45{color:#ffcf82;font-weight:700}\n@media(max-width:780px){#film32 .pair45,.pair45{grid-template-columns:1fr}}\n@media(prefers-reduced-motion:reduce){.lights45:after{animation:none;opacity:.2}}\n.speed41{height:",1)
    return html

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

import gate29
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def reply(self,code,obj):
        d=json.dumps(obj,ensure_ascii=False).encode();self.send_response(code);gate29.allow_photos(self,obj);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(d)));self.end_headers();self.wfile.write(d)
    def api(self,method,body=None):
        try:self.reply(200,dispatch(self.path,method,body,self.headers.get('Authorization','').removeprefix('Bearer ')))
        except (ValueError,KeyError,TypeError,IndexError) as e:self.reply(400,{'error':str(e) or 'คำสั่งไม่ถูกต้อง'})
    def do_GET(self):
        u=urlparse(self.path)
        query=parse_qs(u.query,keep_blank_values=True)
        testing='trial128' in query or 'developer' in query
        developer=gate29.valid(self)
        if testing and not developer:return gate29.gate(self,u.path)
        if __import__('re').fullmatch(r'/art34/(?:d[0-7]-[0-3]|stage[02458]|show[012])\.webp',u.path):
            return gate29.send(self,200,(ROOT/u.path[1:]).read_bytes(),'image/webp')
        if __import__('re').fullmatch(r'/(?:art36/d[0-7]-(?:[89]|1[0-9])\.webp|art35/(?:[rf][0-2]-[0-5]\.webp|hand-right\.png))',u.path):
            f=ROOT/u.path[1:]
            if not f.is_file():return self.send_error(404)
            body=f.read_bytes();self.send_response(200);self.send_header('Content-Type','image/png' if f.suffix=='.png' else 'image/webp');self.send_header('Cache-Control','public, max-age=31536000, immutable');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body);return
        if u.path.startswith('/portrait/'):return gate29.photo(self,u.path,DB_PATH)
        if u.path=='/':self.send_response(302);self.send_header('Location','/v2');self.end_headers();return
        if u.path in ('/v2','/v2/','/v129','/v129/','/v128','/v128/','/rooms','/rooms/'):
            d=rooms129() if u.path.startswith('/rooms') else full129(developer)
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Encoding','gzip')
            self.send_header('Cache-Control','private, no-store')
            self.send_header('Content-Length',str(len(d)))
            self.end_headers()
            self.wfile.write(d)
            return
        if u.path in ('/api/state','/api/availability'):self.api('GET');return
        if u.path=='/api/version':self.reply(200,dict(version=78,campaigns=6));return
        if u.path=='/runway':
            p=ROOT/'prototypes/campaign2-runway.html';d=p.read_text().replace('</body>','<script src="/runway-network.js"></script></body>').encode('utf-8');self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(d)));self.end_headers();self.wfile.write(d);return
        files={'/':'index.html','/index.html':'index.html','/v22':'index.html','/v22/':'index.html','/multiplayer.js':'multiplayer.js','/runway-network.js':'runway-network.js','/recover':'recovery.html','/Mentor-Wars-V22.html':'index.html'}
        if u.path not in files:self.send_error(404);return
        p=ROOT/files[u.path];d=live_index().encode('utf-8') if p.name=='index.html' else p.read_bytes();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8' if p.suffix=='.html' else 'text/javascript; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(d)));self.end_headers();self.wfile.write(d)
    def do_POST(self):
        if self.path=="/unlock":return gate29.gate(self,self.path)
        try:
            size=int(self.headers.get('Content-Length',0));require(0<size<(1500000 if self.path=="/api/v129" else 100000));b=json.loads(self.rfile.read(size))
            if self.path=='/api/v129':
                import league
                require(isinstance(b,dict))
                if b.get('op')=='start' and b.get('practice') is True and not gate29.valid(self):return self.reply(403,dict(error='เฉพาะผู้พัฒนา'))
                self.reply(200,league.dispatch(DB_PATH,b,self.headers.get('Authorization','').removeprefix('Bearer ')))
            else:self.api('POST',b)
        except (BrokenPipeError,ConnectionResetError):pass
        except sqlite3.OperationalError:self.reply(503,{'error':'เซิร์ฟเวอร์กำลังเชื่อมต่อใหม่ กรุณารอสักครู่'})
        except (ValueError,TypeError,KeyError,IndexError,OverflowError) as e:self.reply(400,{'error':str(e) or 'คำสั่งไม่ถูกต้อง'})
if __name__=='__main__':
    port=int(os.environ.get('PORT','8000'));print(f'MENTOR WARS Multiplayer: http://localhost:{port}',flush=True);ThreadingHTTPServer(('0.0.0.0',port),Handler).serve_forever()
