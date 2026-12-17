import os,unittest
os.environ['MW_DB']=':memory:'
import server as m
class Network(unittest.TestCase):
 def test_timeout_and_rejoin(self):
  for limit in (2,3):
   players=[]
   for i in range(limit):
    body=dict(room=players[0]['room'] if i else '',name=str(i),avatar=i,color=i,mode='2ai' if limit==2 else '3human',profile=dict.fromkeys(['a','p','sing','dance','runway','g'],65))
    p=m.dispatch('/api/join' if i else '/api/create','POST',body)
    players.append(p)
    a=m.dispatch('/api/availability?room='+p['room'],'GET')
    self.assertEqual(a,dict(open=i+1<limit,faces=list(range(i+1)),colors=list(range(i+1))))
   def post(i,k):
    return m.dispatch('/api/action','POST',dict(room=p['room'],action=k,op40=k),players[i]['token'])
   post(0,'start')
   for i in range(limit):
    state=post(i,'ready')
    retry=post(i,'ready')
    self.assertEqual(state['rev'],retry['rev'])
    self.assertNotIn('ops40',retry)
   for i,x in enumerate(players):
    resumed=m.dispatch('/api/state?room='+x['room'],'GET',token=x['token'])
    self.assertEqual(resumed['me'],i)
    self.assertEqual(resumed['code'],x['room'])
