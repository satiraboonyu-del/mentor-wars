"""Run separately: python test_runway.py. Never touches production saves."""
import os,tempfile,unittest,copy
from pathlib import Path
TMP=tempfile.TemporaryDirectory();os.environ['MW_DB']=str(Path(TMP.name)/'test.sqlite3');os.environ['MW_RUNWAY']='1'
import server as m
import runway as rw

class Tests(unittest.TestCase):
    def test_extended_bid43(self):
        s=self.create()
        for t in s['teams']:t['members']=[]
        m.lot(s)
        send=lambda i,v:m.action(s,i,dict(action='bid',lot=s['index'],value=v))
        l=s['live'];end=l['deadline']
        self.t=end-3001;send(0,100);self.assertEqual(l['deadline'],end)
        self.t+=1;send(1,200);self.assertEqual(l['deadline'],self.t+4000)
        self.t+=3200;send(2,300);self.assertEqual(l['deadline'],self.t+4000)
        self.t+=2100
        with self.assertRaises(ValueError):send(1,100)
        for i in [0,1]:m.action(s,i,dict(action='pass',lot=s['index']))
        self.t+=1899;m.tick(s);self.assertIsNotNone(s['live'])
        self.t+=1;m.tick(s);self.assertEqual(s['lotResult']['w'],2)
    def setUp(self):self.t=100000;self.original=m.now;m.now=lambda:self.t
    def tearDown(self):m.now=self.original
    def create(self,mode='3human',legacy=False):
        profiles=dict.fromkeys(['sing','dance','a','runway','p','g'],60);profiles['runway']=88
        if legacy:os.environ['MW_RUNWAY']='0'
        a=m.dispatch('/api/create','POST',dict(name='A',color=0,avatar=0,profile=profiles,mode=mode));os.environ['MW_RUNWAY']='1'
        self.code=a['room'];self.tokens=[a['token']]
        for i in range(1,2 if mode=='2ai' else 3):
            x=m.dispatch('/api/join','POST',dict(room=self.code,name='T'+str(i),color=i,avatar=i,profile=profiles));self.tokens.append(x['token'])
        self.act(0,'start');s=m.read(self.code)
        for i,t in enumerate(s['teams']):t['members']=copy.deepcopy(s['pool'][i*4:i*4+4])
        # Simulate post-auction state; one elimination from campaign 1 is represented by real nomination below.
        m.training(s);m.bump(s)
        return s
    def get(self,i=0):return m.dispatch('/api/state?room='+self.code,'GET',token=self.tokens[i])
    def act(self,i,a,value=None,**kw):return m.dispatch('/api/action','POST',dict(room=self.code,action=a,value=value,**kw),self.tokens[i])
    def advance(self,ms=100000):self.t+=ms;return self.get()
    def ract(self,i,a,value=None):
        s=self.get(i);return self.act(i,a,value,phase=s['runway']['phase'],round=s['round'])
    def ready_academy(self):
        for i in range(len(self.tokens)):self.act(i,'classdone');self.act(i,'traindone')
        for _ in range(20):
            s=self.get()
            if s['stage']!='academy':return s
            self.advance(1000)
        self.fail('academy blocked')
    def legacy_campaign(self):
        self.assertEqual(self.ready_academy()['stage'],'campaign')
        for k in range(1,6):
            for i in range(len(self.tokens)):
                s=self.get(i);p=s['teams'][i]['members'][0];self.act(i,'shot',dict(talent=p['n'],pose='เบสิค',success=True,score=110-i*30),campaign=1,round=k)
            for _ in range(4):
                s=self.get()
                if s['stage']!='campaign' or s['round']>k:break
                self.advance(11000)
        self.assertEqual(self.get()['stage'],'results')
        for i in range(len(self.tokens)):self.act(i,'ready')
        for _ in range(4):
            if self.get()['stage']=='blackroom':break
            self.advance(2000)
        # Time out black room phases, preserving server-side automatic elimination.
        for _ in range(9):
            s=self.get()
            if s['black']['phase']=='survivor':break
            self.advance(65000)
        self.assertEqual(self.get()['black']['phase'],'survivor');self.advance(16000)
        for i in range(len(self.tokens)):self.act(i,'survivornext')
        for _ in range(4):
            if self.get()['stage']=='academy':break
            self.advance(1000)
        s=self.get();self.assertEqual(s['campaign'],2);self.assertEqual(sum(len(t['members']) for t in s['teams']),11)
        return self.ready_academy()
    def test_full_three_humans(self):
        self.create();s=self.legacy_campaign();self.assertEqual(s['stage'],'runway');self.assertEqual(s['runway']['phase'],'intro')
        for i in range(3):self.ract(i,'rw_ready')
        s=self.get();self.assertEqual(s['runway']['phase'],'fitting');self.assertEqual(s['runway']['deadline']-self.t,90000)
        partial=rw.empty();partial[0]={'m':1,'o':5};self.ract(0,'rw_draft',partial);self.assertEqual(self.get(0)['runway']['draft'],partial);self.assertEqual(self.get(1)['runway']['draft'],rw.empty())
        for i in range(3):
            n=len(self.get(i)['teams'][i]['members']);p=rw.fill(self.get(i)['runway']['draft'],n)
            self.assertTrue(rw.complete(p,n));self.ract(i,'rw_plan',p)
        self.assertEqual(self.get(0)['runway']['plan'][0],partial[0]);self.assertNotIn('locks',self.get(1)['runway'])
        for k in range(1,6):
            s=self.get();self.assertEqual(s['round'],k);self.assertEqual(s['runway']['phase'],'strategy')
            self.ract(0,'rw_lock',dict(powers=['poseLock'] if k==1 else [],attack=[1,2] if k==1 else []))
            if k==1:self.assertNotIn('effects',self.get(1)['runway']);self.assertEqual(self.get(1)['runway']['used']['attack'],[])
            self.ract(1,'rw_lock',dict(powers=['focus'] if k==1 else [],attack=[]));self.ract(2,'rw_lock',dict(powers=[],attack=[]))
            self.assertEqual(self.get(0)['runway']['phase'],'walk')
            if k==1:
                self.assertEqual(self.get(0)['runway']['effects']['poseBoost'],.5);self.assertEqual(self.get(1)['runway']['effects']['attack'],0);self.assertEqual(self.get(2)['runway']['effects']['attack'],3)
            for i in range(3):
                self.ract(i,'rw_walk',dict(steps=[10 if i==0 else 5]*10,pose=2,held=6400 if i==0 else 6399))
                if i==0:
                    self.assertEqual(self.get(0)['runway']['records'][0][-1]['poseSuccess'],True)
                    with self.assertRaises(ValueError):self.ract(i,'rw_walk',dict(steps=[10]*10,pose=-1,held=0))
                    if k<=2:self.assertEqual(self.get(1)['runway']['records'][0],[])
            if k==2:
                s=self.get();self.assertEqual(s['runway']['phase'],'midpoint');self.assertTrue(all(len(x)==2 for x in s['runway']['records']))
                for i in range(3):self.ract(i,'rw_ready')
        s=self.get();self.assertEqual(s['runway']['phase'],'final');self.assertEqual(sum(r['reward'] for r in s['results']),90000);fund=[t['fund'] for t in s['teams']];self.assertEqual([t['fund'] for t in self.get()['teams']],fund)
        safe=s['runway']['safeIds'];self.assertEqual(len(safe),3);self.assertEqual(s['results'][0]['teamIndex'],0)
        for i in range(3):self.ract(i,'rw_ready')
        self.assertEqual(self.get()['stage'],'blackroom')
        for i in [1,2]:
            with self.assertRaises(ValueError):self.act(i,'nominate',safe[i],brief=0)
            p=next(p for p in self.get(i)['teams'][i]['members'] if p['id']!=safe[i]);self.act(i,'nominate',p['id'],brief=0)
        for _ in range(3):self.advance(65000)
        self.assertEqual(self.get()['black']['phase'],'spell')
        self.act(0,'spell','stress')
        self.advance(10000)
        s=self.get();self.assertTrue(any(x.get('fire') for t in s['teams'] for x in t['members']));self.assertTrue(any(x.get('stress') for t in s['teams'] for x in t['members']));self.assertEqual(s['black']['phase'],'survivor');self.assertNotIn(s['black']['eliminated']['id'],safe);self.advance(16000)
        for i in range(3):self.act(i,'survivornext')
        self.assertEqual(self.get()['stage'],'academy');self.assertEqual(sum(len(t['members']) for t in self.get()['teams']),10)
    def test_two_ai_timeouts_and_rejoin(self):
        self.create('2ai');s=self.legacy_campaign();self.assertEqual(s['stage'],'runway');self.advance(121000);self.assertEqual(self.get()['runway']['phase'],'intro');self.ract(0,'rw_continue');self.assertEqual(self.get()['runway']['phase'],'fitting')
        partial=rw.empty();partial[0]={'m':2,'o':7};self.ract(0,'rw_draft',partial)
        self.advance(91000);self.ract(0,'rw_continue');s=self.get();self.assertEqual(s['runway']['phase'],'strategy');self.assertEqual(s['runway']['plan'][0],partial[0]);self.assertEqual(s['runway']['plan'],m.read(self.code)['runway']['plans'][0]);self.assertEqual(s['runway']['used']['attack'],[])
        for k in range(1,6):
            self.advance(46000);self.ract(0,'rw_continue');self.assertEqual(self.get()['runway']['phase'],'walk');self.advance(91000);self.assertEqual(self.get()['runway']['phase'],'walk');self.ract(0,'rw_continue')
            if k==2:self.assertEqual(self.get()['runway']['phase'],'midpoint');self.advance(61000)
        s=self.get();self.assertEqual(s['runway']['phase'],'final');self.assertTrue(all(len(x)==5 for x in s['runway']['records']));self.assertTrue(all(x['steps']==[5]*10 for x in s['runway']['records'][0]));self.advance(121000);self.assertEqual(self.get()['stage'],'blackroom')
    def test_legacy_room_runway(self):
        self.create(legacy=True);s=self.legacy_campaign();self.assertEqual(s['stage'],'runway');self.assertIn('runway',s)
    def test_invalid_and_balanced(self):
        for n in [3,4,5]:self.assertTrue(rw.complete(rw.fill(rw.empty(),n),n))
        p=rw.fill(rw.empty(),3);p[1]['o']=p[0]['o'];self.assertFalse(rw.complete(p,3))
        self.assertEqual([x[2] for x in rw.OUTFITS],[.95,.98,1.05,1.09,1.16,1.22,1.10,1.07])

if __name__=='__main__':
    try:unittest.main(verbosity=2)
    finally:m.DB.close();TMP.cleanup()
