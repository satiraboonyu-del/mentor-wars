import tempfile,unittest,league,concurrent.futures,threading
class Room22(unittest.TestCase):
 def setUp(self):
  tmp=tempfile.TemporaryDirectory()
  self.addCleanup(tmp.cleanup)
  self.db=tmp.name+'/game.db'
  self.host=self.enter('create','a')
  self.friend=self.enter('join','b',self.host['code'])
 def enter(self,op,k,code=''):
  return league.dispatch(self.db,dict(op=op,code=code,entry=k*32,live128=True,roomFirst=True),'')
 def do(self,x,op='poll',**data):
  return league.dispatch(self.db,dict(op=op,code=x['code'],**data),x['token'])
 def test_simultaneous(self):
  gate=threading.Barrier(2)
  def pick(x):
   gate.wait()
   try:return self.do(x,'director',avatar=7,name=str(x['me']))
   except ValueError as e:return str(e)
  with concurrent.futures.ThreadPoolExecutor(2) as ex:
   res=list(ex.map(pick,[self.host,self.friend]))
  self.assertEqual(sum(isinstance(v,dict) for v in res),1)
  loser=next(i for i,v in enumerate(res) if isinstance(v,str))
  self.assertIn('เลือก Director',res[loser])
  self.assertRaises(ValueError,self.do,self.host,'start',practice=True)
  self.do([self.host,self.friend][loser],'director',avatar=2,name='Star')
  r=self.do(self.host,'start',practice=True)
  self.assertEqual(len({p['avatar'] for p in r['p']}),3)
 def test_lost_response_and_isolation(self):
  self.assertIsNone(self.friend['p'][1]['avatar'])
  self.do(self.friend,'director',avatar=4,name='P')
  retry=self.enter('join','b',self.host['code'])
  self.assertEqual(retry['token'],self.friend['token'])
  self.assertEqual(self.do(retry,'director',avatar=4,name='P')['p'][1]['avatar'],4)
  self.assertRaises(ValueError,self.do,self.host,'director',name='P',avatar=5)
  other=self.enter('create','c')
  self.assertRaises(ValueError,self.do,dict(other,token=retry['token']))
  self.assertEqual(self.do(other,'director',avatar=4,name='P')['p'][0]['avatar'],4)
  self.assertEqual(self.do(self.host)['p'][1]['name'],'P')
 def test_third_joins_before_start(self):
  for i,x in enumerate((self.host,self.friend)):self.do(x,'director',avatar=i,name=str(i))
  third=self.enter('join','d',self.host['code'])
  self.assertRaises(ValueError,self.do,self.host,'start')
  self.assertRaises(ValueError,self.do,third,'director',avatar=8,name='Q')
  self.do(third,'director',avatar=3,name='Q')
  self.assertEqual(self.do(self.host,'start')['k'],'scout')
