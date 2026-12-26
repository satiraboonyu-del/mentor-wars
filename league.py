"""STAR DYNASTY • simultaneous tournament protocol."""
import sqlite3, secrets, time, random, json, math, threading, re
from contextlib import closing
lock=threading.Lock()
def check(ok,msg='คำสั่งนี้ใช้ไม่ได้ในช่วงนี้'):
    if not ok: raise ValueError(msg)
axes=('sing','dance','a','runway','p','g')
def skills(raw):
    if raw is None:return dict.fromkeys(axes,65)
    check(isinstance(raw,dict) and set(raw)==set(axes) and
          all(type(v)==int and 40<=v<=90 for v in raw.values()) and sum(raw.values())==390,
          'ทักษะต้องอยู่ระหว่าง 40–90 รวม 390 แต้ม')
    return raw
def delta(p,k):
    return p.get('profile',{}).get(k,65)-65
def player(name,avatar):
    return dict(name=name,profile=skills(None),avatar=avatar,stars=[],cash=10000,scores=[],power=0,star=-1,gear=[],points=0,seq=0,key=secrets.token_hex(24))
def plan():
    yield 0,'scout',12
    for i in range(12):yield 0,'auction',9
    for m in range(1,9):
        if m<=7:yield m,'academy',18
        yield m,'intro',6
        if m==7:
            yield m,'dress',12
            yield m,'shoe',12
        for kind,count,dur in {
            1:[('photo',5,4)],2:[('walk',10,3),('pose',1,13)],
            3:[('cue',4,15)],4:[('gravity',3,18)],
            5:[('battle',5,4),('flash',2,5)],
            6:[('flower',5,2),('hug',10,2),('kiss',15,2),('duel',1,30)],
            7:[('runway',15,3),('pose',1,13)],
            8:[('interview',2,15),('throne',10,2),('dance',2,5),('spot',2,5),('stars',2,6),('bow',1,4)]
        }[m]:
            for j in range(count):
                t=dur
                if kind=='cue':t=[10,12,14,15][j]+3
                if kind=='interview':t+=4+j*2
                if kind in ('flower','hug','kiss','throne'):t=2.35-1.15*min(1,j/max(1,count*.65))
                yield m,kind,t
        if m==8:
            for label in ('third','pair','winner','stairs','walkup','crown','fade'):yield m,label,5
        yield m,'result',9
    yield 8,'end',0
P=list(plan())
bars={'photo','walk','runway','battle','spot'}
symbols={'flower','hug','kiss','throne'}
taps={'dance','flash','stars','duel'}
timed=bars|symbols|taps|{'pose','gravity','cue','interview'}
GRACE=350
def total(p):
    a=p['scores']
    return round(sum(a[:7])*0.4/7+(a[7]*.6 if len(a)>7 else 0),3)
def board(s):
    return sorted(range(3),key=lambda i:(-total(s['p'][i]),-s['p'][i]['scores'][-1],-s['p'][i]['scores'][6],i))
def enter(s,now):
    i=s['i']=s['i']+1
    m,k,t=P[i]
    j=sum(q[1]==k and q[0]==m for q in P[:i])
    s.update(m=m,k=k,j=j,start=now,end=now+round(t*1000),price=0,leader=-1,pattern=[],mask=0,n=0,target=-1)
    if k in symbols:
        n={'flower':2,'hug':4,'kiss':min(8,2+j*2),'throne':2 if j<2 else 4 if j<5 else 8}[k]
        s.update(n=n,target=-1 if j in s['traps'].get(k,[]) else random.randrange(n))
    if k in ('cue','interview'):
        s.update(pattern=random.choices(range(4),k=4+2*j if k=='cue' else 4+4*j),mask=3000 if k=='cue' else 4000+2000*j)
    if k=='auction':
        s['lot']=s['deck'][j]
        s['aiBid']=random.randint(4,18)*100
    if k=='duel':s['danger']=random.sample([3,8,13,18,23,27],4)
    for p in s['p']:
        p.update(hits=0,last=-1000,feedback='',done=False,blocked=0,mark=0)
        if k=='academy':
            p.update(points=0,power=0,star=p['stars'][0],tries=0)
        if k=='duel':p.update(hp=4,shield=-1)
        if (k=='result' and m!=8) or k=='third':
            if p.get('bot'):p['points']=random.uniform(52,87)
            p['scores'].append(round(max(0,min(100,p['points'])),2))
    if k=='third':
        s['rank']=board(s)
        s['pair']=random.sample(s['rank'][:2],2)
def bid(s,i,v,now):
    p=s['p'][i]
    check(len(p['stars'])<4 and s['leader']!=i and s['price']<v<=p['cash'] and v%100==0,'มีผู้เสนอราคาสูงกว่า หรือวงเงินไม่พอ')
    s.update(leader=i,price=v)
    if s['end']-now<3000:s['end']=now+4000
def tick(s,now):
    k=s['k']
    if k in ('end','lobby'):return
    if k=='auction' and s['p'][-1].get('bot') and now>=s['start']+3500 and s['leader']!=2:
        p=s['p'][2]
        if len(p['stars'])<4 and s['price']<min(s['aiBid'],p['cash']) and now<s['end']:bid(s,2,s['price']+100,now)
    if now<s['end']+(GRACE if k in timed else 0):return
    if k=='auction':
        a=s['leader']
        if a<0:a=min(range(3),key=lambda x:len(s['p'][x]['stars']))
        p=s['p'][a];p['cash']-=s['price'];p['stars'].append(s['lot'])
    for p in s['p']:
        if k in ('shoe','dress') and not p['done']:
            g=int(k=='shoe')
            p['gear'].append(next(v for v in range(4) if all(x['gear'][g:g+1]!=[v] for x in s['p'])))
        if k=='shoe':p['tries']=int(p['gear'][0]==3)+int(p['gear'][1]==1)
        if k in symbols and s['target']==-1 and not p['done']:p['points']+=2
    enter(s,now)
def wave(s,p):
    j=s['j'];k=s['k']
    speed=1250-j*42
    width=.17+p['power']*.012
    if k=='runway':
        a,b=p['gear'];speed*=[1.25,.8,.9,1][b];width*=[1.22,.77,1,1][a]
    if k=='photo':width+=(.15*delta(p,'p')+.07*delta(p,'a'))/200
    else:
        width+=.15*delta(p,'runway')/200
        speed/=1-.005*delta(p,'dance')-.002*delta(p,'sing')
    return speed,width
def act(s,i,v,t):
    p=s['p'][i];k=s['k'];j=s['j'];age=t-s['start']
    check(not p.get('done',False) and t>=p.get('blocked',0) and age>=0 and t<=s['end'])
    if k=='auction':return bid(s,i,v,t)
    if k=='academy':
        check(v in p['stars'])
        p.update(star=v,power=1+((v*7+s['m']*3)%4),done=True);return
    if k in ('dress','shoe'):
        g=int(k=='shoe')
        check(v in range(4) and all(x['gear'][g:g+1]!=[v] for x in s['p']),'มีคนเลือกแล้ว')
        p['gear'].append(v);p['done']=True;return
    earn=0
    if k in bars:
        speed,width=wave(s,p)
        # Effective event time is already bounded by dispatch.
        when=age
        d=abs(abs((when/speed)%2-1)-.5)
        val=max(0,1-.48*d/width) if d<=width else 0
        if not val and p.get('tries',0):p['tries']-=1;val=.65
        earn=val*dict(photo=20,walk=7,battle=14,runway=5,spot=4)[k]
        p['done']=k!='spot' or p['hits']>=2
        p['blocked']=t+320
    elif k in ('gravity','pose'):
        goal=15000 if k=='gravity' else 10000
        earn=(100/3 if k=='gravity' else 25 if s['m']==7 else 30)*max(0,1-abs(age-goal-60)/(2500+10*(delta(p,'p')+delta(p,'sing'))))
        p['done']=True
    elif k in ('cue','interview'):
        check(age>=s['mask'])
        if v==s['pattern'][p['hits']]:
            p['hits']+=1
            p['done']=p['hits']==len(s['pattern'])
            earn=(25 if k=='cue' else 10)*(.8/len(s['pattern'])+(.2*(s['end']-t)/(s['end']-s['start']-s['mask']) if p['done'] else 0))
        else:p['blocked']=t+500-4*delta(p,'g')
    elif k in symbols:
        check(v in range(s['n']))
        earn=(2 if age<800+p['power']*50+4*delta(p,'a') else 1.5) if v==s['target'] else -1
        p['done']=True
    elif k in taps:
        check(t-p['last']>=75)
        earn=dict(flash=.75,dance=.5,stars=2,duel=1)[k]
        if k=='stars' and v!=(s['i']+age//800)%6:earn=-1
        if k=='duel':
            danger=next((a for a in s['danger'] if a*1000<=age<a*1000+1700),None)
            if danger is not None:
                if p['shield']==danger:return
                p['shield']=danger;p['hp']-=1;earn=-4
                if not p['hp']:p['points']=0;p['done']=True;earn=0
        if earn>0:p['done']=p['hits']+1>=dict(flash=20,dance=20,stars=4,duel=40)[k]
    else:return
    if k not in ('cue','interview') and earn>0:p['hits']+=1
    p.update(last=t,points=max(0,p['points']+earn),feedback='✓' if earn>0 else '✕',mark=t)
def dispatch(path,b,token):
    code=str(b.get('code','')).upper()
    op=b.get('op')
    with lock,closing(sqlite3.connect(str(path),timeout=8)) as db,db:
        db.execute('CREATE TABLE IF NOT EXISTS dynasty129 (code TEXT PRIMARY KEY, state TEXT, updated INTEGER)')
        t=int(time.time()*1000)
        check(op in ('create','join','start','poll','play'))
        db.execute('CREATE TABLE IF NOT EXISTS dynasty129_entry (entry TEXT PRIMARY KEY, op TEXT, code TEXT, token TEXT, created INTEGER)')
        entry=b.get('entry','')
        check(not entry or isinstance(entry,str) and re.fullmatch(r'[A-Za-z0-9_-]{24,100}',entry),'รหัสคำขอไม่ถูกต้อง')
        cached=db.execute('SELECT op,code,token FROM dynasty129_entry WHERE entry=?',(entry,)).fetchone() if entry and op in ('create','join') else None
        if cached:
            check(cached[0]==op and (op!='join' or cached[1]==code))
            code,token=cached[1:]
            row=db.execute('SELECT state FROM dynasty129 WHERE code=?',(code,)).fetchone()
            check(row,'ไม่พบห้อง');s=json.loads(row[0])
        elif op=='create':
            db.execute('DELETE FROM dynasty129_entry WHERE created<?',(t-604800000,))
            db.execute('DELETE FROM dynasty129 WHERE updated<?',(t-604800000,))
            code=secrets.token_hex(3).upper()
            while db.execute('SELECT 1 FROM dynasty129 WHERE code=?',(code,)).fetchone():code=secrets.token_hex(3).upper()
            s=dict(code=code,p=[],i=-1,k='lobby',m=0,end=0,start=0,deck=random.sample(range(20),12),traps={a:random.sample(range(n),c) for a,n,c in [('flower',5,1),('hug',10,2),('kiss',15,2)]})
        else:
            row=db.execute('SELECT state FROM dynasty129 WHERE code=?',(code,)).fetchone()
            check(row,'ไม่พบห้อง');s=json.loads(row[0])
        if op in ('join','create') and not cached:
            check(s['i']==-1 and len(s['p'])<3,'ห้องเต็มหรือเริ่มเกมแล้ว')
            name=str(b.get('name','')).strip()[:22]
            check(name and all(p['name']!=name for p in s['p']),'กรุณาใช้ชื่อที่ไม่ซ้ำ')
            new=player(name,int(b.get('avatar',0))%8);new['profile']=skills(b.get('profile'));s['p'].append(new);token=new['key']
            if entry:db.execute('INSERT INTO dynasty129_entry VALUES (?,?,?,?,?)',(entry,op,code,token,t))
        me=next((i for i,p in enumerate(s['p']) if p['key']==token),-1)
        check(me>=0,'กรุณาเข้าห้องใหม่')
        p=s['p'][me]
        old=s['i'],s.get('price')
        tick(s,t)
        error=''
        if op=='start' and s['i']==-1:
            check(me==0 and len(s['p'])>=2,'รอผู้เล่นอย่างน้อย 2 คน')
            if len(s['p'])==2:s['p'].append(dict(player('AI • Nova',7),bot=True))
            enter(s,t)
        def event_time(x,cap):
            # Client event age is bounded by the server clock; late network packets
            # cannot extend the visible game deadline or travel back to another stage.
            return max(t-cap,min(t,s['start']+int(x.get('age',x.get('v',t-s['start']) if s['k'] in bars else t-s['start']))))
        if op=='play' and s['k'] in taps and b.get('i')==s['i']:
            batch=b.get('batch',[b])
            check(isinstance(batch,list) and len(batch)<=12)
            for x in batch:
                check(isinstance(x,dict))
                if int(x.get('seq',0))<=p['seq'] or p['done']:continue
                p['seq']=int(x['seq'])
                when=event_time(x,950)
                try:act(s,me,int(x.get('v',0)),when)
                except ValueError:pass
        elif op=='play' and s['i']>=0 and b.get('i')==s['i'] and int(b.get('seq',0))>p['seq']:
            p['seq']=int(b['seq'])
            try:act(s,me,int(b.get('v',0)),event_time(b,GRACE) if s['k'] in timed else t)
            except ValueError as e:error=str(e)
        if op!='poll' or old!=(s['i'],s.get('price')):
            db.execute('INSERT OR REPLACE INTO dynasty129 VALUES (?,?,?)',(code,json.dumps(s),t))
        elif t%60000<1000:db.execute('UPDATE dynasty129 SET updated=? WHERE code=?',(t,code))
        out={k:v for k,v in s.items() if k not in ('p','traps','aiBid')}
        out.update(me=me,now=t,error=error,p=[])
        for a,x in enumerate(s['p']):
            info={k:x[k] for k in ('name','avatar','profile','stars','cash','gear','scores','star','done') if k in x}
            if a==me:info.update({k:v for k,v in x.items() if k!='key'})
            out['p'].append(info)
        if s['m']==8 and s['k'] in ('third','pair'):
            out['third']=s['rank'][2]
            out.pop('rank')
            for q in out['p']:q['scores']=q['scores'][:7]
        if op in ('join','create'):out['token']=token
        if s['k'] in bars:out['wave']=wave(s,p)
        if s['k'] in ('cue','interview') and t-s['start']>=s['mask']:out['pattern']=[-1]*len(s['pattern'])
        if s['k']=='result' and s['m']==8 or s['k']=='end':out['totals']=[total(x) for x in s['p']]
        return out
