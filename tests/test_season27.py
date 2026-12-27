import sqlite3, unittest
from sync128 import meet

class FinalBatches(unittest.TestCase):
 def test_batched_final_and_intermission(self):
  for bot in (True,False):
   db=sqlite3.connect(':memory:')
   room=dict(code='TEST27',live128=True,k='native128',p=[{}, {}, {'bot':bot}])
   def send(seat,key,move,late=True):
    data={str(seat):move}
    if bot and not seat and key=='academy5':data['2']=[dict(id=5),dict(id=6)]
    return meet(db,room,seat,dict(phase=key,move=data,late25=late),1000+seat)
   msg='“ไปต่อ” <3 💙'
   for i in range(3):
    send(i,'academy5',[dict(id=i*2+1),dict(id=i*2+2)],False)
    send(i,'bcut',[1,2] if i==1 else None,False)
   for key in ('break5','break6','shownew17','shownew112'):
    self.assertEqual(send(0,key,[])['arrived'],[])
    res=send(1,key,[[10,28,40.25]]*3)
    if not bot:
     self.assertIsNone(res['values'])
     res=send(2,key,[[7,18,33.25]]*3)
    self.assertEqual(res['values'][1]['1'][0][2],40.25)
    self.assertEqual(send(1,key,[])['values'],res['values'])
   for key in ('nom4','filmnom','bnom'):
    for i in range(2 if bot else 3):
     res=send(i,key,[[1,0,list(map(ord,msg))],[2,1,[]]],False)
    self.assertEqual(''.join(map(chr,res['values'][0]['0'][0][2])),msg)
   db.close()
