import random
D={'intro':0,'guests':5,'hello':5,'double':5,'shield':5,'script':0,'throne':5,'door':5,'practice':90,'take':44,'board':10,'choose':22,'third':6,'winner':8,'save':20,'judge':45,'final':0}
def start(s,n):
    s['stage']='tvc'
    s['film']=dict(round=1,records=[[],[],[]],used=[0]*3,picks=[None]*3,judges=random.sample([i for i in range(8) if all(t['avatarIndex']!=i for t in s['teams'])],2))
    phase(s,'intro',n)
def phase(s,k,n):
    f=s['film'];f.update(phase=k,start=n,end=n+D[k]*1000,ready=[i for i,t in enumerate(s['teams']) if t.get('ai')])
def check(x):
    if not x:raise ValueError('คิวไม่ตรงกับกองถ่าย')
def score(t,f,i,r):
    check(isinstance(r,dict))
    a=r.get('points');ms=r.get('ms');u=r.get('help');m=len(t['members'])
    check(type(ms)==int and 0<=ms<=36000 and type(u)==int and 0<=u<=1+int(t['profile']['a']>=80)-f['used'][i])
    check(isinstance(a,list) and len(a)==m and all(type(x)==int and 0<=x<=12*sum(j%m==k for j in [0,0,2,3,1,1,2])+20 for k,x in enumerate(a)) and sum(a)<=104)
    f['used'][i]+=u
    return dict(points=a,ms=ms,total=max(0,sum(a)-5*((max(0,abs(ms-30000)-3000)+999)//1000)))
def finish(s,ids,n):
    f=s['film'];pool=f['eligible']
    check(isinstance(ids,list) and 1<=len(ids)<=2 and all(type(x)==int and x in pool for x in ids) and len(set(ids))==len(ids))
    f['out']=[]
    for t in s['teams']:
        for p in t['members'][:]:
            if p['id'] in ids:t['members'].remove(p);f['out'].append(p['n'])
    phase(s,'door',n)
def action(s,i,b,n):
    f=s['film'];k=f['phase'];r=f['round'];a=b['action'];v=b.get('value')
    check(b.get('cue')==k+str(r) and (k in ('intro','script') or n<f['end']))
    if k=='take' and a=='film':
        check(isinstance(v,dict) and type(v.get('ms'))==int and len(f['records'][i])<r and n>=f['start']+3000+min(36000,v.get('ms',0))-1000)
        f['records'][i].append(score(s['teams'][i],f,i,v))
    elif k=='choose' and a=='sendFilm':
        check(type(v)==int and v in range(3) and f['picks'][i] is None);f['picks'][i]=v
    elif k in ('practice','save','intro','script','board') and a=='filmReady':
        if i not in f['ready']:f['ready'].append(i)
    elif k=='judge' and a=='cutFilm' and i==f['rank'][0]:finish(s,v,n)
    else:check(False)
def drive(s,n):
    f=s['film'];k=f['phase'];a=f['records'];r=f['round'];p=f['picks'];teams=s['teams']
    if k=='final' or (k in ('intro','script') and len(f['ready'])<3):return False
    if k=='judge' and teams[f['rank'][0]].get('ai') and n>=f['start']+6000:finish(s,f['eligible'][:2],n);return True
    if n<f['end'] and not (k in ('intro','script','practice','board','save') and len(f['ready'])==3 or k=='take' and all(t.get('ai') or len(a[i])==r for i,t in enumerate(teams)) or k=='choose' and all(t.get('ai') or p[i]!=None for i,t in enumerate(teams))):return False
    if k=='take':
        for i,t in enumerate(teams):
            if len(a[i])<r:
                pts=[0]*len(t['members'])
                if t.get('ai'):
                    for j in range(7):pts[j%len(pts)]+=random.randint(5,11)
                    pts[0]+=random.randint(5,14)
                a[i].append(dict(points=pts,total=sum(pts),ms=30000 if t.get('ai') else 36000))
        dest='board'
    elif k=='board':
        dest='choose' if r==3 else 'take'
        if r<3:f['round']+=1
    elif k=='choose':
        for i in range(3):
            if p[i]==None:p[i]=max(range(3),key=lambda j:a[i][j]['total'])
        chosen=[a[i][p[i]] for i in range(3)]
        rank=f['rank']=sorted(range(3),key=lambda i:(-chosen[i]['total'],abs(chosen[i]['ms']-30000),i))
        f['safe']=[t['members'][x['points'].index(max(x['points']))]['id'] for t,x in zip(teams,chosen)]
        f['eligible']=[m['id'] for i in rank[:0:-1] for m in teams[i]['members'] if m['id'] not in f['safe']]
        s['results']=[dict(teamIndex=i,rank=j+1,name=teams[i]['name'],total=chosen[i]['total'],reward=0,shots=[]) for j,i in enumerate(rank)]
        s['history'].append(dict(no=3,results=s['results']));dest='third'
    elif k=='judge':finish(s,f['eligible'][:2],n);return True
    else:dest=dict(intro='guests',guests='hello',hello='double',double='shield',shield='script',script='practice',door='final',throne='judge',practice='take',third='winner',winner='save',save='throne')[k]
    phase(s,dest,n);return True
