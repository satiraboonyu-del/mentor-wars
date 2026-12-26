import sys,pathlib,tempfile,unittest
from unittest.mock import patch
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import league
class Recruitment(unittest.TestCase):
 def test_all(self):self.run_mode(False)
 def test_native(self):self.run_mode(True)
 def run_mode(self,native):
  with tempfile.TemporaryDirectory() as d,patch.object(league.time,'time',return_value=1800000000) as clock:
   path=d+'/db'
   h=league.dispatch(path,dict(op='create',name='host',useNative=native),'')
   code=h['code'];tokens=[h['token']]+[league.dispatch(path,dict(op='join',name=n,code=code),'')['token'] for n in ['B','C']]
   seq=[0]*3
   def call(seat,op='poll',**fields):return league.dispatch(path,dict(op=op,code=code,**fields),tokens[seat])
   state=call(0,'start')
   def play(n,cmd,v=0):
    nonlocal state
    seq[n]+=1
    state=call(n,'play',cmd=cmd,v=v,seq=seq[n],**{'i':state['i']})
    return state
   deck=state['deck'];self.assertEqual(len(set(deck)),20)
   for v in deck[:4]:play(0,'scout',v)
   self.assertTrue(play(0,'scout',deck[4])['error'])
   self.assertIn('rank',state['pool'][str(deck[0])]);self.assertNotIn('rank',call(1)['pool'][str(deck[0])])
   play(0,'fav',deck[2])
   for i in range(3):play(i,'ready')
   self.assertEqual(state['k'],'auction');self.assertEqual(state['end']-state['start'],15000)
   self.assertEqual(call(0)['p'][0]['fav'],[deck[2]])
   play(0,'bid',100);clock.return_value+=13;play(1,'bid',1100)
   self.assertEqual(state['end']-state['now'],4000)
   play(2,'pass');self.assertEqual(len(state['feed']),3)
   clock.return_value+=5;state=call(1)
   self.assertEqual(state['k'],'sold');self.assertEqual(state['p'][1]['cash'],8900)
   for i in range(3):play(i,'ready')
   while state['k']=='auction':
    for i in range(3):play(i,'pass')
    self.assertEqual(state['k'],'sold')
    for i in range(3):play(i,'ready')
   self.assertEqual(state['k'],'fill');self.assertEqual(state['turn'],0)
   while state['k']=='fill':
    v=next(x for x in deck if all(x not in p['stars'] for p in state['p']))
    play(state['turn'],'pick',v)
   self.assertEqual(state['k'],'confirm')
   self.assertEqual(len({x for p in state['p'] for x in p['stars']}),12)
   for i in range(3):play(i,'ready')
   if native:
    self.assertEqual(state['k'],'native128')
    for m in range(1,9):
     for seat in range(3):
      a=call(seat,'score128',scores={str(m):m+seat},mission=m)
    self.assertEqual([x['scores']['8'] for x in a['players']],[8,9,10])
    self.assertEqual(call(2)['k'],'native128')
   else:self.assertEqual(state['k'],'academy')
   import sqlite3
   def snapshot():
    with sqlite3.connect(path) as conn:return conn.execute('select state,updated from dynasty129 where code=?',(code,)).fetchone()
   before=snapshot()
   with self.assertRaises(ValueError):call(1,'replay')
   clone=call(0,'replay')
   self.assertEqual(clone,call(0,'replay'))
   self.assertNotEqual(clone['code'],code)
   for i in range(3):
    x=call(i,'replay')
    self.assertEqual(x['code'],clone['code'])
    self.assertNotEqual(x['token'],tokens[i])
    y=league.dispatch(path,dict(op='poll',code=x['code']),x['token'])
    self.assertEqual(y['me'],i)
    self.assertEqual(y['p'][i]['stars'],state['p'][i]['stars'])
    self.assertEqual(y['p'][i]['scores'],[])
   z=league.dispatch(path,dict(op='start',code=clone['code']),clone['token'])
   self.assertEqual((z['m'],z['k']),(1,'academy'))
   self.assertEqual(snapshot(),before)
if __name__=='__main__':unittest.main()
