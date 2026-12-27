import gzip,json,pathlib,unittest,subprocess,sqlite3
from sync128 import meet,wire
root=pathlib.Path(__file__).resolve().parents[1]
class Photo23(unittest.TestCase):
 def test_frame(self):
  doc=wire(gzip.decompress((root/'star128.gz').read_bytes()).decode())
  (lines,ids),_=json.JSONDecoder().raw_decode(doc.split('[mwLines,mwIds]=')[1])
  subprocess.run(['node','tests/photo23.js'],input='\n'.join(lines[n] for n in ids[1]),text=True,cwd=root,check=True)
 def test_resume(self):
  for n in (2,3):
   db=sqlite3.connect(':memory:')
   room=dict(live128=True,k='native128',code='QA23',p=[dict(bot=i>=n) for i in range(3)])
   for j in range(1,6):
    for step in ('photoopen','photoready','photospin','photoscore'):
     def submit(i,pts):
      return meet(db,room,i,dict(phase=step+str(j),move={str(i):dict(results=[dict(score=pts)]*j)}),1000*i)
     for i in range(n-1):self.assertIsNone(submit(i,15)['values'])
     self.assertIsNone(submit(0,99)['values'])
     release=submit(n-1,25)
     for i in range(n):
      retry=submit(i,0)
      self.assertEqual(retry['release'],release['release'])
      self.assertEqual(retry['values'][0]['0']['results'][-1]['score'],15)
      self.assertEqual(retry['values'],release['values'])
   db.close()
