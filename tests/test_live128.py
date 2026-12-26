import unittest,tempfile,pathlib,sys,sqlite3,json,gzip
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import league,sync128
class Live128(unittest.TestCase):
 def test_wiring(self):
  with gzip.open(pathlib.Path(league.__file__).with_name('star128.gz'),'rt') as f:
   self.assertIn('sdRoom.results',sync128.wire(f.read()))
 def test_two(self):self.exercise(2)
 def test_three(self):self.exercise(3)
 def exercise(self,n):
  with tempfile.TemporaryDirectory() as tmp:
   path=tmp+'/v2.db'
   h=league.dispatch(path,dict(op='create',name='host',live128=True),'')
   code=h['code']
   tokens=[h['token']]+[league.dispatch(path,dict(op='join',name=str(i),code=code),'')['token'] for i in range(1,n)]
   def call(i,op='poll',**args):
    return league.dispatch(path,dict(op=op,code=code,**args),tokens[i])
   call(0,'start')
   with sqlite3.connect(path) as db:
    s=json.loads(db.execute('SELECT state FROM dynasty129 WHERE code=?',(code,)).fetchone()[0])
    for i,p in enumerate(s['p']):p['stars']=s['deck'][i*4:i*4+4]
    league.phase(s,'confirm',0,1)
    db.execute('update dynasty129 set state=? where code=?',(json.dumps(s),code))
   self.assertEqual(call(0)['k'],'native128')
   for phase in ['academy1','results1','nom1','elim1','spell1','results2','take1','filmpick','filmnom','cutfilm','message38','zero0','fighters1','battle1','bnom','bcut','cast0','heart','finalist0','boost0','coach','readylook','gear0','order','stride0152','pose0','introfinal','show26']:
    for i in reversed(range(n)):
     r=call(i,'meet',phase=phase,move={str(i):[i,42]})
     if i:self.assertIsNone(r['values'])
    for i in range(n):
     replay=call(i,'meet',phase=phase,move={str(i):[i,99]})
     self.assertEqual(replay['values'],r['values'])
     self.assertEqual(replay['values'][i][str(i)][1],42)
   with self.assertRaises(ValueError):call(1,'meet',phase='results2',move={'0':123})
   copy=call(0,'replay')
   r=league.dispatch(path,dict(op='start',code=copy['code']),copy['token'])
   self.assertTrue(r['live128'])
   self.assertEqual(r['k'],'native128')
   self.assertIsNone(league.dispatch(path,dict(op='meet',phase='results1',code=copy['code'],move={'0':0}),copy['token'])['values'])
