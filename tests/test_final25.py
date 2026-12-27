import sqlite3,unittest
from sync128 import meet,wardrobe,after_five

class Final25(unittest.TestCase):
 def test_eliminated(self):
  for inactive in range(3):
   db=sqlite3.connect(':memory:')
   s=dict(code='E7DC05',live128=True,k='native128',p=[{}, {}, {}])
   playing=[i for i in range(3) if i!=inactive]
   def send(i,key,x,late=True):
    return meet(db,s,i,dict(phase=key,move={str(i):x},filmReset24=True,late25=late),100+i)
   for i in range(3):
    send(i,'academy5',[dict(id=i*2+1),dict(id=i*2+2)],False)
    send(i,'bcut',[inactive*2+1,inactive*2+2] if i==playing[0] else None,False)
    send(i,'cast0',99,False)
   self.assertEqual(after_five(db,s)[inactive],[])
   for key in ('coaching6','academy6','restartheart','cast0','cast1','hearttake0','hearttake1','hearttake2','heart','finalist2','boost2','coach','readylook','order','stride1151','pose2','introfinal','show99'):
    self.assertEqual(send(inactive,key,10)['arrived'],[])
    self.assertIsNone(send(playing[0],key,12)['values'])
    res=send(playing[1],key,13)
    self.assertEqual(res['count'],2)
    self.assertEqual(send(inactive,key,42)['values'],res['values'])
    self.assertEqual(send(playing[0],key,16)['values'][playing[0]][str(playing[0])],12)
   for r in (0,1):
    opts=dict(round=r,owners=playing+[playing[0]],late25=True)
    wardrobe(db,s,playing[0],opts,0)
    for j,seat in enumerate(opts['owners']):
     q=wardrobe(db,s,seat,dict(opts,model=j,item=3-j),4000)
    self.assertEqual(q['gear'][:3],[3,2,1])
   db.close()
