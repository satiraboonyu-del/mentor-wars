"""Regression checks against isolated temporary data; never touch a live save."""
import copy, os, tempfile, unittest
from pathlib import Path

TMP=tempfile.TemporaryDirectory()
os.environ['MW_DB']=str(Path(TMP.name)/'test.sqlite3')
import server as m

class Regression(unittest.TestCase):
    def setUp(self):
        self.profile=dict.fromkeys(['sing','dance','a','runway','p','g'],65)
        a=m.dispatch('/api/create','POST',dict(name='A',color=0,avatar=0,profile=self.profile))
        self.room=a['room'];self.tokens=[a['token']]
        for i in (1,2):
            b=m.dispatch('/api/join','POST',dict(room=self.room,name=str(i),color=i,avatar=i,profile=self.profile));self.tokens.append(b['token'])
    def state(self,i=0):
        return m.dispatch('/api/state?room='+self.room,'GET',token=self.tokens[i])
    def act(self,i,a,value=None,**kw):
        return m.dispatch('/api/action','POST',dict(room=self.room,action=a,value=value,**kw),self.tokens[i])
    def roster(self,s):
        return [[p['id'] for p in t['members']] for t in s['teams']]
    def populated(self):
        s=m.read(self.room)
        for i,t in enumerate(s['teams']):t['members']=copy.deepcopy(s['pool'][i*4:i*4+4])
        return s
    def test_all_teams_full_at_auction(self):
        self.act(0,'start')
        for i in range(3):self.act(i,'ready')
        for k in range(12):
            i=k//4;self.act(i,'bid',100,lot=k)
            for j in range(3):
                state=self.state()
                if state['lotResult']:break
                if j!=i and not state['live']['passed'][j]:self.act(j,'pass',lot=k)
            for j in range(3):self.act(j,'nextlot',lot=k)
        s=self.state();self.assertEqual(s['stage'],'academy');self.assertEqual([len(t['members']) for t in s['teams']],[4,4,4]);self.assertEqual([t['money'] for t in s['teams']],[9600]*3)
    def test_resume_existing_full_fill_save(self):
        s=self.populated();s.update(stage='fill',fillOrder=[0,1,2]);m.write(s)
        self.assertEqual(self.state()['stage'],'academy')
        self.assertEqual(self.roster(self.state()),self.roster(s))
    def test_blackroom_privacy_and_door_roster(self):
        s=self.populated();s['stage']='blackroom';ids=[s['teams'][i]['members'][1]['id'] for i in (1,2)]
        s['black']=dict(winner=0,losers=[1,2],nominees=[dict(ti=1,id=ids[0],brief=3),dict(ti=2,id=ids[1],brief=8)],phase='judge',deadline=m.now()+60000,ready=[])
        before=self.roster(s);m.write(s);self.act(0,'eliminate',ids[0]);door=self.state(2);self.assertNotIn('eliminated',door['black']);self.assertEqual(self.roster(door),before)
        raw=m.read(self.room);raw['black']['deadline']=0;m.write(raw);survivor=self.state(2)
        self.assertEqual(survivor['black']['phase'],'survivor');self.assertNotIn('brief',survivor['black']['eliminated']);self.assertEqual(survivor['black']['survivors'][0]['brief'],8)
        self.assertEqual(self.state(0)['black']['eliminated']['brief'],3)
        raw=m.read(self.room);raw['black']['deadline']=0;m.write(raw)
        for i in range(3):self.act(i,'survivornext')
        after=self.state(1);self.assertEqual(after['stage'],'academy');arc=after['blackArchive'][0];self.assertEqual(arc['eliminated']['brief'],3);self.assertNotIn('brief',arc['survivors'][0]);self.assertEqual(m.read(self.room)['blackArchive'][0]['survivors'][0]['brief'],8)
        self.assertEqual(sum(map(len,self.roster(after))),11)

if __name__=='__main__':
    try:unittest.main()
    finally:m.DB.close();TMP.cleanup()
