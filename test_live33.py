import os,tempfile
os.environ['MW_DB']=':memory:'
import server as m,threading,time,json,urllib.request,concurrent.futures
from http.server import ThreadingHTTPServer
def smoke():
 srv=ThreadingHTTPServer(('127.0.0.1',0),m.Handler)
 threading.Thread(target=srv.serve_forever,daemon=True).start()
 root='http://127.0.0.1:'+str(srv.server_port)
 def api(path,b=None,token=''):
  with urllib.request.urlopen(urllib.request.Request(root+'/api/'+path,json.dumps(b).encode() if b else None,{'Authorization':'Bearer '+token,'Content-Type':'application/json'})) as r:return json.load(r)
 room='';tokens=[]
 for i in range(3):
  r=api('join' if i else 'create',dict(name='T'+str(i),avatar=i+5,color=i,profile=dict.fromkeys(['a','p','sing','dance','runway','g'],65),room=room,mode='3human',lab33=True,campaignSync=True))
  room=r['room'];tokens.append(r['token'])
 def get(i):return api('state?room='+room,token=tokens[i])
 def act(i,a,v=None):
  f=get(i).get('film',{})
  return api('action',dict(room=room,action=a,value=v,cue=f.get('phase','')+str(f.get('round',''))),tokens[i])
 def all3(a,cb=lambda i:None):
  with concurrent.futures.ThreadPoolExecutor(3) as e:list(e.map(lambda i:act(i,a,cb(i)),range(3)))
 def wait(k):
  for _ in range(60):
   if all(get(i)['film']['phase']==('waiting39' if i and k in ('walk','throne','appeal1','appeal2','judge','message','reply') else k) for i in range(3)):print(k,flush=True);return
   time.sleep(.3)
  raise AssertionError(k)
 act(0,'start');wait('intro');all3('filmReady');wait('guests');wait('hello');wait('double');wait('shield');wait('script');all3('filmReady');wait('casting');all3('plan35',lambda i:[[0,1],[1,2],[2,3]]);wait('practice');all3('filmReady')
 for j in range(3):
  wait('take');time.sleep(33 if j!=1 else 39.3)
  all3('film',lambda i:dict(points=[0]*j+[23-i,19]+[0]*(2-j),ms=36000 if j==1 else 30000,help=0))
  wait('board')
  for i in range(3):assert get(i)['film']['records'][i][j]['total']==42-i-(15 if j==1 else 0)
  all3('filmReady')
 wait('choose');all3('sendFilm',lambda i:2);wait('third');wait('winner');wait('save');all3('filmReady');wait('nominate');act(1,'nom35',get(1)['teams'][1]['members'][3]['id']);act(2,'nom35',get(2)['teams'][2]['members'][3]['id']);wait('walk');wait('throne');wait('appeal1');wait('appeal2');wait('judge')
 f=get(0)['film'];act(0,'cutFilm',f['eligible'][:2]);wait('door');wait('reveal39');wait('final')
 for i in range(3):assert len(get(i)['film']['out'])==2 and all(f['safe'][j] in [p['id'] for p in t['members']] for j,t in enumerate(get(i)['teams']))
 srv.shutdown();print('PASS 3 HTTP players')
if __name__=='__main__':smoke()
