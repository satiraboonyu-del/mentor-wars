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
    return round(sum(a[:7])*0.3/7+(a[7]*.7 if len(a)>7 else 0),3)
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
    if s['end']-now<=3000:s['end']=now+4000
def tick(s,now):
    k=s['k']
    if k in ('end','lobby','native128'):return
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
        stats=s['pool'][str(v)]['s']
        axis=[4,3,2,5,1,2,3][s['m']-1]
        value=stats[axis]+delta(p,axes[axis])*.25
        p.update(star=v,power=1+sum(value>=n for n in (50,60,70)),done=True);return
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
def recruit(s,t):
    ids=random.sample(range(40),20)
    ranks=list('XXSSSAAAABBBBBBFFFFF'); random.shuffle(ranks)
    pool={}
    for i,r,pic in zip(ids,ranks,random.sample(range(40),20)):
        lo={'X':65,'S':58,'A':51,'B':44,'F':37}[r]
        a=[random.randint(lo,lo+14) for _ in range(6)]
        j=random.randrange(6);a[j]+=8;a[(j+3)%6]-=5
        pool[str(i)]=dict(pic=pic,rank='SS' if r=='X' else r,s=a,other=[random.randint(25,60),random.randint(lo,lo+14),random.randint(lo,lo+14)],ego=random.randint(20,65),ambition=random.randint(35,80),effort=random.randint(35,80))
    s.update(i=-1000,deck=ids,greetings=ids.copy(),pool=pool,archive=[],quotes=random.sample(range(40),20),order=[],j=-1)
    for p in s['p']:p.update(seen=[],fav=[],done=False)
    phase(s,'scout',t,90)

def pictures29(db,images):
    import base64
    if not images:return []
    check(isinstance(images,list) and len(images)==5)
    db.execute("CREATE TABLE IF NOT EXISTS portraits29(id TEXT PRIMARY KEY,data BLOB)")
    paths=[]
    for data in images:
        if not data:paths.append(None);continue
        check(isinstance(data,str) and len(data)<=270000 and data.startswith('data:image/jpeg;base64,'),'รูปใหญ่เกินไป')
        raw=base64.b64decode(data.split(',',1)[1],validate=True)
        check(raw.startswith(bytes.fromhex('ffd8ff')) and raw.endswith(bytes.fromhex('ffd9')))
        key=secrets.token_hex(20)
        db.execute('INSERT INTO portraits29 VALUES(?,?)',(key,raw))
        paths.append('/portrait/'+key)
    return paths

def strategy29(s,t):
    bot=s['p'][2]
    if not bot.get('bot'):return
    if 'plan29' not in s:s['plan29']=random.choice(['wait','late','select','spread'])
    plan=s['plan29'];j=s['j'];remaining=len(s['deck'])-j
    need=4-len(bot['stars'])
    if need<=0:return
    strength=sum(s['pool'][str(s['lot'])]['s'])/6
    skip=(plan=='wait' and j<4) or (remaining>need+1 and random.random()<dict(wait=.12,late=.64 if j<8 else .06,select=.66 if strength<55 else .06,spread=.18)[plan])
    cap=bot['cash']-(need-1)*100
    value=bot['cash']/need*(1+(strength-55)/85+random.uniform(-.25,.18))
    s.update(aiBid=0 if skip else max(100,int(min(cap,value)//100)*100),aiNext=t+random.randint(1200,3500) if skip else t+random.randint(8500 if plan=='late' else 1800,11500))

def phase(s,k,t,duration):
    s.update(i=s['i']+1,k=k,start=t,end=t+duration*1000)
    for p in s['p']:p.update(done=bool(p.get('bot')),mark=0,blocked=0)
    if k=='auction':
        s['j']+=1
        s.update(lot=s['deck'][s['j']],leader=-1,price=0,feed=[],extensions=0,aiBid=random.randint(9,32)*100,aiNext=t+5000)
        strategy29(s,t)
        for p in s['p']:p['done']=len(p['stars'])>=4 or p['cash']<100
    if k=='fill':
        s['turn']=next(i for i in s['order'] if len(s['p'][i]['stars'])<4)
        s['end']=t+(1500 if s['p'][s['turn']].get('bot') else 30000)

def recruit_action(s,i,b,t):
    k=s['k'];p=s['p'][i];v=int(b.get('v',-1));cmd=b.get('cmd')
    if cmd=='fav':
        check(v in s['deck'])
        if v in p['fav']:p['fav'].remove(v)
        else:p['fav'].append(v)
        return
    check(not p['done'])
    if cmd=='ready' and k in ('scout','sold','confirm'):
        p['done']=True
    elif k=='scout':
        check(v in s['deck'] and len(p['seen'])<4 and v not in p['seen'])
        p['seen'].append(v)
    elif k=='auction':
        check(i!=s['leader'])
        if cmd=='pass':p['done']=True;v=None
        else:
            if s['end']-t<=3000:s['extensions']+=1
            bid(s,i,v,t)
        s['feed'].insert(0,dict(i=i,amount=v,left=math.ceil((s['end']-t)/1000),duration=15))
    elif k=='fill':
        check(s['turn']==i and v in s['deck'] and all(v not in x['stars'] for x in s['p']))
        p['stars'].append(v);s['picked']=True;s['end']=t
    else:check(False)

def recruit_tick(s,t):
    k=s['k'];ps=s['p'];due=t>=s['end']
    if k=='auction':
        if not due and ps[2].get('bot') and not ps[2]['done'] and s['leader']!=2 and t>=s['aiNext']:
            v=s['price']+100
            recruit_action(s,2,dict(v=v,cmd='pass' if v>min(ps[2]['cash'],s['aiBid']) else 'bid'),t)
            s['aiNext']=t+random.randint(1,3)*1000
        if not due and (s['extensions'] or any(not p['done'] and i!=s['leader'] for i,p in enumerate(ps))):return
        w=s['leader']
        if w>=0:
            ps[w]['cash']-=s['price'];ps[w]['stars'].append(s['lot'])
        s['archive'].append(dict(id=s['lot'],w=w,price=s['price'],feed=s['feed']))
        return phase(s,'sold',t,8 if w>=0 else 4)
    if k=='fill':
        if not due:return
        p=ps[s['turn']]
        if not s.get('picked'):
            p['stars'].append(random.choice([v for v in s['deck'] if all(v not in x['stars'] for x in ps)]))
        s.pop('picked',None)
    elif not due and not all(p['done'] for p in ps):return
    if k=='confirm':
        if not s.get('useNative') and not s.get('live128'):
            s['i']=12
            return enter(s,t)
        s.update(k='native128',i=10000,end=0,start=t,m=1)
        return
    if k=='scout':random.shuffle(s['deck'])
    waiting=[i for i,x in enumerate(ps) if len(x['stars'])<4]
    if k!='fill' and len(waiting)>1 and s['j']+1<len(s['deck']):return phase(s,'auction',t,15)
    if waiting:
        if not s['order']:s['order']=sorted(waiting,key=lambda i:-ps[i]['cash'])
        return phase(s,'fill',t,30)
    phase(s,'confirm',t,12)

def restart_film24(db,s):
    if s['code']!='E7DC05' or not s.get('live128') or s['k']!='native128':return None
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='stage128'").fetchone():return None
    rows=db.execute("SELECT phase,move FROM stage128 WHERE room=? AND phase IN ('academy3','results1','results2')",(s['code'],)).fetchall()
    data={}
    for phase,move in rows:data.setdefault(phase,{}).update(json.loads(move))
    seats={str(i) for i in range(len(s['p']))}
    if all(set(data.get(k,{}))==seats for k in ('academy3','results1','results2')):return data

def dispatch(path,b,token):
    code=str(b.get('code','')).upper()
    op=b.get('op')
    with lock,closing(sqlite3.connect(str(path),timeout=8)) as db,db:
        db.execute('CREATE TABLE IF NOT EXISTS dynasty129 (code TEXT PRIMARY KEY, state TEXT, updated INTEGER)')
        t=int(time.time()*1000)
        check(op in ('create','join','start','poll','director','play','score128','replay','meet','wardrobe'))
        db.execute('CREATE TABLE IF NOT EXISTS dynasty129_entry (entry TEXT PRIMARY KEY, op TEXT, code TEXT, token TEXT, created INTEGER)')
        if op in ('create','join','director','start'):db.execute('BEGIN IMMEDIATE')
        entry=b.get('entry','')
        check(not entry or isinstance(entry,str) and re.fullmatch(r'[A-Za-z0-9_-]{24,100}',entry),'รหัสคำขอไม่ถูกต้อง')
        cached=db.execute('SELECT op,code,token FROM dynasty129_entry WHERE entry=?',(entry,)).fetchone() if entry and op in ('create','join') else None
        if cached:
            check(cached[0]==op and (op!='join' or cached[1]==code))
            code,token=cached[1:]
            row=db.execute('SELECT state FROM dynasty129 WHERE code=?',(code,)).fetchone()
            check(row,'ไม่พบห้อง');s=json.loads(row[0])
        elif op=='create':


            code=secrets.token_hex(3).upper()
            while db.execute('SELECT 1 FROM dynasty129 WHERE code=?',(code,)).fetchone():code=secrets.token_hex(3).upper()
            s=dict(photo23=b.get('photo23') is True,roomFirst=b.get("roomFirst") is True,classGate128=True,live128=b.get('live128') is True,useNative=b.get("useNative") is True,code=code,p=[],i=-1,k='lobby',m=0,end=0,start=0,deck=random.sample(range(20),12),traps={a:random.sample(range(n),c) for a,n,c in [('flower',5,1),('hug',10,2),('kiss',15,2)]})
        else:
            row=db.execute('SELECT state FROM dynasty129 WHERE code=?',(code,)).fetchone()
            check(row,'ไม่พบห้อง');s=json.loads(row[0])
        if op in ('join','create') and not cached:
            check(s['i']==-1 and len(s['p'])<3,'ห้องเต็มหรือเริ่มเกมแล้ว')
            if s.get('photo23'):check(b.get('photo23') is True,'กรุณารีเฟรชเพื่อเข้าห้อง V2.3')
            if s.get('roomFirst'):
                check(b.get('roomFirst') is True,'โปรดรีเฟรชเพื่อเข้าห้อง V2.2')
                new=player('ผู้เล่น '+str(len(s['p'])+1),None)
            else:
                name=str(b.get('name','')).strip()[:22]
                check(name and all(p['name']!=name for p in s['p']),'กรุณาใช้ชื่อที่ไม่ซ้ำ')
                new=player(name,int(b.get('avatar',0))%8);new['profile']=skills(b.get('profile'))
            s['p'].append(new);token=new['key']
            if entry:db.execute('INSERT INTO dynasty129_entry VALUES (?,?,?,?,?)',(entry,op,code,token,t))
        me=next((i for i,p in enumerate(s['p']) if p['key']==token),-1)
        check(me>=0,'กรุณาเข้าห้องใหม่')
        p=s['p'][me]
        if op=='director':
            check(s.get('roomFirst') and s['k']=='lobby','ห้องนี้เริ่มแล้ว')
            avatar=b.get('avatar')
            name=str(b.get('name','')).strip()[:22]
            check(type(avatar)==int and 0<=avatar<=8)
            if avatar==8:check(isinstance(b.get('pictures29'),list) and len(b['pictures29'])==5 and b['pictures29'][0],'กรุณาใส่รูปทั่วไป')
            check(p['avatar'] in (None,avatar),'ยืนยัน Director ไปแล้ว')
            check(all(avatar==8 or x is p or x['avatar']!=avatar for x in s['p']),'มีคนเลือก Director นี้แล้ว กรุณาเลือกใหม่')
            check(name and name!='AI • Nova' and all(x is p or x['name']!=name for x in s['p']),'กรุณาใช้ชื่อที่ไม่ซ้ำ')
            if p['avatar'] is None:
                pics=pictures29(db,b.get('pictures29'))
                if pics and pics[0]:
                    for peer in s['p']:
                        photo=(peer.get('pictures29') or [None])[0]
                        if photo:
                            same=db.execute('SELECT a.data=b.data FROM portraits29 a, portraits29 b WHERE a.id=? AND b.id=?',(pics[0][10:],photo[10:])).fetchone()
                            check(not same or not same[0],'รูปนี้ถูกเลือกแล้ว กรุณาเปลี่ยนรูป')
                p.update(name=name,avatar=avatar,profile=skills(b.get('profile')),pictures29=pics)
        if op=='wardrobe':
            from sync128 import wardrobe
            return wardrobe(db,s,me,b,t)
        if op=='meet':
            from sync128 import meet
            return meet(db,s,me,b,t)
        if op=='replay':
            check(s['i']>=13 and len(s['p'])==3 and all(len(x['stars'])==4 for x in s['p']),'ต้องจัดค่ายครบก่อน')
            db.execute('CREATE TABLE IF NOT EXISTS replay2 (source TEXT PRIMARY KEY, dest TEXT UNIQUE)')
            found=db.execute('SELECT dest FROM replay2 WHERE source=?',(code,)).fetchone()
            if not found:
                check(me==0,'รอเจ้าของห้องสร้างสำเนาก่อน')
                dest=secrets.token_hex(3).upper()
                while db.execute('SELECT 1 FROM dynasty129 WHERE code=?',(dest,)).fetchone():dest=secrets.token_hex(3).upper()
                new=dict(code=dest,photo23=s.get('photo23',False) or b.get('photo23') is True,classGate128=True,live128=s.get('live128',False) or b.get('live128') is True,useNative=False,replayLobby=True,k='lobby',i=-1,m=0,start=0,end=0,p=[],deck=s['deck'],pool=s['pool'],traps={a:random.sample(range(n),c) for a,n,c in [('flower',5,1),('hug',10,2),('kiss',15,2)]})
                for x in s['p']:
                    y=player(x['name'],x['avatar']);y['pictures29']=x.get('pictures29',[])
                    for key in ('profile','stars','cash','seen','fav','bot'):
                        if key in x:y[key]=x[key]
                    new['p'].append(y)
                db.execute('INSERT INTO dynasty129 VALUES (?,?,?)',(dest,json.dumps(new),t))
                db.execute('INSERT INTO replay2 VALUES (?,?)',(code,dest))
            else:
                dest=found[0]
                new=json.loads(db.execute('SELECT state FROM dynasty129 WHERE code=?',(dest,)).fetchone()[0])
            return dict(code=dest,token=new['p'][me]['key'])
        if op=='score128':
            check(s['k']=='native128')
            vals=b.get('scores',{});check(isinstance(vals,dict))
            for j,v in vals.items():
                check(j in list('12345678') and type(v) in (float,int) and 0<=v<=1000000)
            before=json.dumps(p,sort_keys=True)
            p.setdefault('nativeScores',{}).update(vals)
            p['mission']=max(p.get('mission',1),min(8,int(b.get('mission',1))))
            if before!=json.dumps(p,sort_keys=True):db.execute('UPDATE dynasty129 SET state=?,updated=? WHERE code=?',(json.dumps(s),t,code))
            return dict(players=[dict(name=x['name'],color=i,mission=x.get('mission',1),scores=x.get('nativeScores',{})) for i,x in enumerate(s['p']) if not x.get('bot')])
        old=s['i'],s.get('price'),len(s.get('feed',[]))
        if s['i'] < -1:recruit_tick(s,t)
        else:tick(s,t)
        error=''
        if op=='start' and s['i']==-1:
            check(me==0 and len(s['p'])>=2,'รอผู้เล่นอย่างน้อย 2 คน')
            used={x['avatar'] for x in s['p']}
            if s.get('roomFirst'):check(None not in used and len(used-{8})==sum(x['avatar']!=8 for x in s['p']),'รอทุกคนยืนยัน Director')
            if len(s['p'])==2:s['p'].append(dict(player('AI • Nova',next(i for i in reversed(range(8)) if i not in used)),bot=True))
            if s.pop('replayLobby',False):
                if s.get('live128'):s.update(k='native128',i=10000,end=0,start=t,m=1)
                else:
                    s['i']=12
                    enter(s,t)
            else:
                recruit(s,t)
                if s.get('live128') and b.get('practice') is True:
                    # Only new rehearsal rooms bypass scouting and bidding.
                    for i,x in enumerate(s['p']):x['stars']=s['deck'][4*i:4*i+4]
                    s.update(k='native128',i=10000,end=0,start=t,m=1,practice=True)
        def event_time(x,cap):
            # Client event age is bounded by the server clock; late network packets
            # cannot extend the visible game deadline or travel back to another stage.
            return max(t-cap,min(t,s['start']+int(x.get('age',x.get('v',t-s['start']) if s['k'] in bars else t-s['start']))))
        if op=='play' and s['i'] < -1 and b.get('i')==s['i'] and int(b.get('seq',0))>p['seq']:
            p['seq']=int(b['seq'])
            try:recruit_action(s,me,b,t)
            except ValueError as e:error=str(e)
            recruit_tick(s,t)
        elif op=='play' and s['k'] in taps and b.get('i')==s['i']:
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
        if op!='poll' or old!=(s['i'],s.get('price'),len(s.get('feed',[]))):
            db.execute('INSERT OR REPLACE INTO dynasty129 VALUES (?,?,?)',(code,json.dumps(s),t))
        elif t%60000<1000:db.execute('UPDATE dynasty129 SET updated=? WHERE code=?',(t,code))
        out={k:v for k,v in s.items() if k not in ('p','traps','aiBid','pool','aiNext','plan29','archive')}
        if 'pool' in s:
            known=set(s['deck']) if s['k']=='native128' else set(p['seen'])|{v for x in s['p'] for v in x['stars']}
            out['pool']={v:x if int(v) in known else dict(pic=x['pic']) for v,x in s['pool'].items()}
            if s['i'] < -1:out['archive']=s['archive']
        out.update(me=me,now=t,error=error,p=[])
        for a,x in enumerate(s['p']):
            info={k:x[k] for k in ('name','avatar','pictures29','profile','stars','cash','gear','scores','star','done','bot') if k in x}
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
        if op=="poll" and s.get('live128') and s['k']=='native128':
            from sync128 import after_five
            out['roster25']=after_five(db,s)
            if code=="E7DC05" and not out['roster25']:out["restartFilm24"]=restart_film24(db,s)
        return out
