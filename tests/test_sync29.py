import unittest,sqlite3,league
from sync128 import meet
class Season29(unittest.TestCase):
 def test_rounds(self):
  for count in (2,3):
   with sqlite3.connect(':memory:') as db:
    s=dict(code='TEST29',live128=True,k='native128',p=[dict(bot=i>=count) for i in range(3)])
    for start,end,total in [('walkstart','walkscore',5),('filmstart','take',3),('zerostart','zero',3)]:
     for r in range(total):
      for key in [start,end]:
       def submit(j,v):
        return meet(db,s,j,dict(phase=key+str(r),move={str(j):v}),100+j)
       for j in range(count-1):self.assertIsNone(submit(j,r)['values'])
       done=submit(count-1,r)
       self.assertEqual(submit(0,999),done|{'now':100})
       self.assertEqual(done['values'][0]['0'],r)
 def test_wait(self):
  s=dict(p=[league.player('D',i) for i in range(3)],plan29='wait')
  s['p'][2]['bot']=True
  league.recruit(s,0)
  for _ in range(4):
   league.phase(s,'auction',0,15)
   self.assertEqual(s['aiBid'],0)
   league.recruit_tick(s,4000)
   self.assertTrue(s['p'][2]['done'])
