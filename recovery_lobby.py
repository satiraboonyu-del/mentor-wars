"""Authenticated campaign-1 recovery barrier; caller holds the room lock."""
TTL=15000
DELAY=5000
ACTIONS={'restartcampaign','recoveryopen','recoveryready','recoverystart','recoverycancel'}

def humans(s):
    return [j for j,t in enumerate(s['teams']) if not t.get('ai')]

def fresh(s,now):
    r=s['recovery']; return [j for j in humans(s) if now-r['seen'].get(str(j),-10**18)<=TTL]

def ready(s,now):
    return [j for j in fresh(s,now) if s['recovery']['ready'].get(str(j)) is True]

def paused(s):
    return s['stage']=='campaign' and s.get('recovery',{}).get('phase') in ('waiting','countdown')

def action(s,i,b,now,require):
    a=b.get('action');epoch=s.get('campaignEpoch',0)
    require(s['stage']=='campaign' and s['campaign']==1,'กู้คืนได้เฉพาะ Campaign 1')
    require(b.get('epoch',0)==epoch,'สถานะเปลี่ยนแล้ว กรุณาตรวจสอบใหม่')
    require(len(s['teams'])==3 and all(t['trainingDone'] for t in s['teams']),'ทีมยังฝึกไม่ครบ')
    r=s.get('recovery',{});phase=r.get('phase')
    if a in ('restartcampaign','recoveryopen'):
        require(i==0,'เฉพาะเจ้าของห้อง')
        require(phase!='countdown','กำลังเริ่มพร้อมกัน')
        if phase!='waiting':s['recovery']={'phase':'waiting','epoch':epoch,'seen':{},'ready':{}};s.pop('botPending',None)
        return
    require(phase=='waiting','ยังไม่ได้เปิดห้องพักรอ หรือเริ่มไปแล้ว')
    if a=='recoveryready':
        require(i in humans(s) and type(b.get('value')) is bool,'ข้อมูลพร้อมไม่ถูกต้อง')
        r['seen'][str(i)]=now;r['ready'][str(i)]=b['value'];return
    require(i==0,'เฉพาะเจ้าของห้อง')
    if a=='recoverycancel':s.pop('recovery',None);return
    require(a=='recoverystart' and set(ready(s,now))==set(humans(s)),'ต้องรอผู้เล่นจริงทุกคนกดพร้อม')
    s['campaignEpoch']=epoch+1;s['campaignReady']=list(range(len(s['teams'])))
    s['round']=1;s['shots']=[[],[],[]];s.pop('botPending',None)
    for t in s['teams']:t.get('botMemory',{}).pop('1',None)
    s['recovery']={'phase':'countdown','epoch':epoch+1,'startAt':now+DELAY,'seen':{},'ready':{}}

def drive(s,now):
    """Return (handled, changed); suppress game/AI while recovery is paused."""
    if not paused(s):return False,False
    r=s['recovery']
    if r['phase']=='countdown' and now>=r['startAt']:
        r['phase']='started';return True,True
    return True,False

def redact(v,s,now):
    r=s.get('recovery')
    if not r:return
    if s['stage']!='campaign' or s['campaign']!=1:v.pop('recovery',None);return
    v['recovery']={k:r[k] for k in ('phase','epoch','startAt') if k in r}
    if r['phase']=='waiting':
        v['recovery']['arrived']=fresh(s,now);v['recovery']['ready']=ready(s,now)
    else:
        v['recovery']['arrived']=humans(s);v['recovery']['ready']=humans(s)
