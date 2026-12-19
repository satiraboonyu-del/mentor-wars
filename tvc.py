import random
D={'reveal39':5,'walk':4,'appeal1':4,'appeal2':4,'message':12,'reply':4,'casting':75,'nominate':35,'intro':0,'guests':5,'hello':5,'double':5,'shield':5,'script':0,'throne':5,'door':5,'practice':120,'take':48,'board':10,'choose':22,'third':6,'winner':8,'save':20,'judge':45,'final':20}
def start(s,n):
    s['stage']='tvc'
    s['film']=dict(round=1,records=[[],[],[]],used=[0]*3,picks=[None]*3,judges=random.sample([i for i in range(8) if all(t['avatarIndex']!=i for t in s['teams'])],2))
    reserved={p['id'] for t in s['teams'] for p in t['members']}
    for b in s.get('blackArchive',[]):
        e=b.get('eliminated') or {}
        reserved.add(e.get('id'))
    for t in s['teams']:
        if len(t['members'])==2:
            p=next(x for x in s['pool'] if x['id'] not in reserved)
            reserved.add(p['id']);t['members'].append(dict(p,guest35=True))
    s['film']['plans']=[default(t) for t in s['teams']]
    phase(s,'intro',n)
def default(t):
    return [[0,1],[1,2],[2,3 if len(t['members'])>3 else 0]]
def valid(t,v):
    return isinstance(v,list) and len(v)==3 and all(isinstance(a,list) and len(a)==2 and all(type(x)==int and 0<=x<len(t['members']) for x in a) and a[0]!=a[1] for a in v) and all(sum(x in a for a in v)<=2 for x in range(len(t['members'])))
def nominate(s,i,v):
    f=s['film'];check(i in f['rank'][1:] and f['nom'][i] is None and v!=f['safe'][i] and any(p['id']==v and not p.get('guest35') for p in s['teams'][i]['members']))
    f['nom'][i]=v

def phase(s,k,n):
    f=s['film'];f.update(phase=k,start=n,end=n+D[k]*1000,ready=[i for i,t in enumerate(s['teams']) if t.get('ai')])
def check(x):
    if not x:raise ValueError('คิวไม่ตรงกับกองถ่าย')
def score(t,f,i,r):
    check(isinstance(r,dict))
    a=r.get('points');ms=r.get('ms');u=r.get('help');m=len(t['members'])
    check(type(ms)==int and 0<=ms<=40000 and type(u)==int and 0<=u<=1+int(t['profile']['a']>=80)-f['used'][i])
    taps=r.get('taps',0)
    check(type(taps)==int and taps>=0)
    pair=f['plans'][i][f['round']-1]
    check(isinstance(a,list) and len(a)==m and all(type(x)==int and x>=0 and (k in pair or x==0) for k,x in enumerate(a)))
    base=a[:]
    for pos,j in enumerate(pair):
        base[j]-=taps//2+int(pos==f['round']%2 and taps%2)
    check(all(0<=x<=50 for x in base) and sum(base)<=96)
    f['used'][i]+=u
    return dict(points=a,ms=ms,taps=taps,total=sum(a))
def finish(s,ids,n):
    f=s['film'];pool=f['eligible']
    check(isinstance(ids,list) and 1<=len(ids)<=2 and all(type(x)==int and x in pool for x in ids) and len(set(ids))==len(ids))
    f['roster37']=[[{k:p.get(k) for k in ('id','pic','n','guest35')} for p in t['members']] for t in s['teams']]
    f['before39']=[t['members'][:] for t in s['teams']]
    import copy
    f['before39']=copy.deepcopy(f['before39'])
    f['out']=[]
    for t in s['teams']:
        for p in t['members'][:]:
            if p['id'] in ids:t['members'].remove(p);f['out'].append(p['n'])
    for t in s['teams']:t['members'][:]=[x for x in t['members'] if not x.get('guest35')]
    f['return38']=next((x for x in pool if x not in ids),None)
    for t,row in zip(s['teams'],f['roster37']):
        if any(p['id'] in ids for p in row):
            boost=min(20,max(5,(4-len(t['members']))*5))
            for p in t['members']:
                p['rally38']=boost;p['edge']=p.get('edge',0)+boost
    phase(s,'message' if f['return38'] is not None else 'door',n)
def message(s,v,n):
    f=s['film'];check(v in ('pressure','support'));f['word38']=v
    for t in s['teams']:
        if not any(p['id']==f['return38'] for p in t['members']):continue
        for p in t['members']:
            d=(-15 if v=='pressure' else 15) if p['id']==f['return38'] else (10 if v=='pressure' else 0)
            p['morale38']=d;p['edge']=p.get('edge',0)+d
    phase(s,'reply',n)
def action(s,i,b,n):
    f=s['film'];k=f['phase'];r=f['round'];a=b['action'];v=b.get('value')
    check(b.get('cue')==k+str(r) and (k in ('intro','script') or n<f['end']))
    if k=='casting' and a=='plan35':
        check(i not in f['ready'] and valid(s['teams'][i],v));f['plans'][i]=v;f['ready'].append(i)
    elif k=='nominate' and a=='nom35':
        if isinstance(v,list):
            check(len(v)==2 and type(v[1])==int and v[1] in range(12));v,line=v
        else:line=0
        nominate(s,i,v);f.setdefault('lines38',[0]*3)[i]=line;f['ready'].append(i)
    elif k=='take' and a=='film':
        check(isinstance(v,dict) and type(v.get('ms'))==int and len(f['records'][i])<r and n>=f['start']+3000+min(40000,v.get('ms',0))-1000)
        f['records'][i].append(score(s['teams'][i],f,i,v))
    elif k=='choose' and a=='sendFilm':
        check(type(v)==int and v in range(3) and f['picks'][i] is None);f['picks'][i]=v
    elif k in ('practice','save','intro','script','board') and a=='filmReady':
        if i not in f['ready']:f['ready'].append(i)
    elif k=='message' and a=='message38' and i==f['rank'][0]:message(s,v,n)
    elif k=='judge' and a=='cutFilm' and i==f['rank'][0]:finish(s,v,n)
    else:check(False)
def lowest60(s):
    f=s['film']
    scores={m['id']:f['records'][i][f['picks'][i]]['points'][j] for i,t in enumerate(s['teams']) for j,m in enumerate(t['members'])}
    return [min(f['eligible'],key=lambda mid:(scores[mid],random.random()))]
def drive(s,n):
    f=s['film'];k=f['phase'];a=f['records'];r=f['round'];p=f['picks'];teams=s['teams']
    if k=='message' and (n>=f['end'] or teams[f['rank'][0]].get('ai') and n>=f['start']+3000):message(s,'support',n);return True
    if k=='final' or (k in ('intro','script') and len(f['ready'])<3):return False
    if k=='judge' and teams[f['rank'][0]].get('ai') and n>=f['start']+6000:finish(s,lowest60(s),n);return True
    if n<f['end'] and not (k in ('intro','script','practice','board','save','casting','nominate') and len(f['ready'])==3 or k=='take' and all(t.get('ai') or len(a[i])==r for i,t in enumerate(teams)) or k=='choose' and all(t.get('ai') or p[i]!=None for i,t in enumerate(teams))):return False
    if k=='take':
        for i,t in enumerate(teams):
            if len(a[i])<r:
                pts=[0]*len(t['members'])
                if t.get('ai'):
                    for j in f['plans'][i][r-1]:pts[j]=random.randint(32,46)
                a[i].append(dict(points=pts,total=sum(pts),ms=40000))
        dest='board'
    elif k=='board':
        dest='choose' if r==3 else 'take'
        if r<3:f['round']+=1
    elif k=='choose':
        for i in range(3):
            if p[i]==None:p[i]=max(range(3),key=lambda j:a[i][j]['total'])
        chosen=[a[i][p[i]] for i in range(3)]
        rank=f['rank']=sorted(range(3),key=lambda i:(-chosen[i]['total'],abs(chosen[i]['ms']-40000),i))
        f['safe']=[t['members'][max((j for j in f['plans'][i][p[i]] if not t['members'][j].get('guest35')),key=lambda j:x['points'][j])]['id'] for i,(t,x) in enumerate(zip(teams,chosen))]
        f['eligible']=[m['id'] for i in rank[:0:-1] for m in teams[i]['members'] if m['id'] not in f['safe']]
        s['results']=[dict(teamIndex=i,rank=j+1,name=teams[i]['name'],total=chosen[i]['total'],reward=0,shots=[]) for j,i in enumerate(rank)]
        s['history'].append(dict(no=3,results=s['results']));dest='third'
    elif k=='nominate':
        for i in f['rank'][1:]:
            if f['nom'][i]==None:
                t=teams[i];pts=a[i][p[i]]['points']
                nominate(s,i,min((x for x in t['members'] if not x.get('guest35') and x['id']!=f['safe'][i]),key=lambda x:pts[t['members'].index(x)])['id'])
        f['eligible']=[f['nom'][i] for i in f['rank'][1:]];dest='walk'
    elif k=='judge':finish(s,lowest60(s),n);return True
    else:dest=dict(intro='guests',guests='hello',hello='double',double='shield',shield='script',script='casting',casting='practice',door='reveal39',reveal39='final',walk='throne',throne='appeal1',appeal1='appeal2',appeal2='judge',reply='door',practice='take',third='winner',winner='save',save='nominate')[k]
    phase(s,dest,n)
    if dest=='nominate':
        f['nom']=[None]*3
        if f['rank'][0] not in f['ready']:f['ready'].append(f['rank'][0])
    return True
