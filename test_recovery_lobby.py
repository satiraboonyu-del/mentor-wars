"""Isolated recovery tests; no production database or server."""
import copy, os, tempfile, unittest
from pathlib import Path
TMP=tempfile.TemporaryDirectory();os.environ['MW_DB']=str(Path(TMP.name)/'rooms.sqlite3')
import server as m
class Recovery(unittest.TestCase):
    def setUp(self):self.clock=100000;self.real_now=m.now;m.now=lambda:self.clock
    def tearDown(self):m.now=self.real_now
    def create(self,mode):
        p=dict.fromkeys(['sing','dance','a','runway','p','g'],65);a=m.dispatch('/api/create','POST',dict(name='Host',color=0,avatar=0,profile=p,mode=mode,campaignSync=True));self.code=a['room'];self.tokens=[a['token']]
        for i in range(1,2 if mode=='2ai' else 3):
            a=m.dispatch('/api/join','POST',dict(room=self.code,name='Team '+str(i),color=i,avatar=i,profile=p));self.tokens.append(a['token'])
        self.act(0,'start');s=m.read(self.code)
        for i,t in enumerate(s['teams']):t['members']=copy.deepcopy(s['pool'][4*i:4*i+4]);t['trainingDone']=True;t['fund']=76543+i;t['classDone']=True
        s['stage']='campaign';s['campaign']=1;s['round']=2;s['campaignEpoch']=4;s['campaignReady']=[0,1,2];s['shots']=[[dict(talent=t['members'][0]['n'],round=1,score=80,success=True,pose='P')] for t in s['teams']];s.pop('botPending',None);m.bump(s);return copy.deepcopy(s)
    def get(self,i=0):return m.dispatch('/api/state?room='+self.code,'GET',token=self.tokens[i])
    def act(self,i,a,value=None,epoch=0,**kw):return m.dispatch('/api/action','POST',dict(room=self.code,action=a,value=value,epoch=epoch,**kw),self.tokens[i])
    def fail(self,i,a,value=None,epoch=4,**kw):
        with self.assertRaises(ValueError):self.act(i,a,value,epoch,**kw)
    def full(self,mode):
        original=self.create(mode);self.fail(1,'recoveryopen');self.act(0,'recoveryopen',epoch=4);self.assertEqual(m.read(self.code)['shots'],original['shots']);self.fail(0,'recoverystart');self.fail(0,'shot',dict(talent=original['teams'][0]['members'][0]['n'],score=100,success=True),campaign=1,round=2)
        for i in range(len(self.tokens)):self.act(i,'recoveryready',True,4)
        self.assertEqual(self.get()['recovery']['ready'],list(range(len(self.tokens))));self.fail(1,'recoverystart')
        self.clock+=16000;self.assertEqual(self.get()['recovery']['ready'],[]);self.fail(0,'recoverystart')
        for i in range(len(self.tokens)):self.act(i,'recoveryready',True,4)
        self.act(1,'recoveryready',False,4);self.fail(0,'recoverystart');self.act(1,'recoveryready',True,4)
        s=self.act(0,'recoverystart',epoch=4);self.assertEqual(s['recovery']['phase'],'countdown');self.assertEqual(s['recovery']['startAt'],self.clock+5000);self.assertEqual(s['campaignEpoch'],5);self.assertEqual(s['round'],1);self.assertEqual(s['shotCounts'],[0,0,0]);self.fail(0,'recoverystart');self.fail(0,'shot',{},epoch=5,campaign=1,round=1)
        self.clock+=4999;self.assertEqual(self.get()['recovery']['phase'],'countdown');self.clock+=1
        for i in range(len(self.tokens)):
            s=self.get(i);self.assertEqual(s['recovery']['phase'],'started');self.assertEqual(s['campaignReady'],[0,1,2]);self.assertNotIn('token',s['teams'][i])
        actual=m.read(self.code);self.assertEqual(actual['teams'],original['teams']);self.fail(0,'shot',{},epoch=4,campaign=1,round=1);self.act(0,'shot',dict(talent=actual['teams'][0]['members'][0]['n'],score=100,success=True,pose='P'),5,campaign=1,round=1);self.assertEqual(self.get()['shotCounts'][0],1)
    def test_three(self):self.full('3human')
    def test_two_ai(self):self.full('2ai')
    def test_cancel(self):
        original=self.create('3human');self.act(0,'restartcampaign',epoch=4);self.act(0,'recoveryready',True,4);self.act(0,'recoverycancel',epoch=4);s=m.read(self.code);self.assertNotIn('recovery',s);self.assertEqual(s['shots'],original['shots']);self.assertEqual(s['teams'],original['teams']);self.assertEqual(s['campaignEpoch'],4)
if __name__=='__main__':unittest.main(verbosity=2)
