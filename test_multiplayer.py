import subprocess,os,time,json,urllib.request,tempfile,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
env={**os.environ,'MW_DB':str(Path(tempfile.gettempdir())/('test59-'+str(os.getpid())+'.sqlite')),'PORT':'8765'}
os.environ.update(env);sys.path.insert(0,str(root));import server
base='http://mentor.test'
def req(path,body=None,token=None,fail=False):
 try:x=server.dispatch(path,'POST' if body is not None else 'GET',body,token or '')
 except (ValueError,KeyError,TypeError,IndexError) as e:
  assert fail,(path,body,str(e));return {'error':str(e)}
 assert not fail,(path,body,x);return x
try:
 prof=dict.fromkeys(['sing','dance','a','runway','p','g'],65)
 players=[]
 for i in range(3):
  x=req('/api/create' if i==0 else '/api/join',dict(name='Mentor '+str(i),color=i,avatar=i,profile=prof,room=players[0]['room'] if players else ''));players.append(x)
 room=players[0]['room'];tok=[x['token'] for x in players]
 def state(i=0):return req('/api/state?room='+room,token=tok[i])
 def act(i,a,v=None,fail=False,**kw):return req('/api/action',dict(room=room,action=a,value=v,**kw),tok[i],fail)
 act(1,'start',fail=True);act(0,'start');assert len(state()['pool'])==20 and 's' not in state()['pool'][0];act(0,'scout',0);assert 's' in state()['pool'][0] and 's' not in state(1)['pool'][0];act(0,'fav',state()['pool'][0]['id']);assert len(state()['teams'][0]['favorites'])==1
 for i in range(3):act(i,'ready')
 act(0,'bid',100,lot=0);act(1,'bid',100,lot=0,fail=True);act(1,'bid',200,lot=0);act(0,'pass',lot=0);act(2,'pass',lot=0);s=state();assert s['lotResult']['w']==1 and s['teams'][1]['money']==9800
 for i in range(3):act(i,'nextlot',lot=0)
 for k in range(1,20):
  for i in range(3):act(i,'pass',lot=k)
  for i in range(3):act(i,'nextlot',lot=k)
 s=state();assert s['stage']=='fill' and s['fillOrder']==[0,2,1];act(1,'pick',s['pool'][1]['id'],fail=True)
 for i in [0,2,1]:
  while state()['stage']=='fill' and len(state()['teams'][i]['members'])<4:
   ss=state();owned={p['id'] for t in ss['teams'] for p in t['members']};act(i,'pick',next(p['id'] for p in ss['pool'] if p['id'] not in owned))
 assert state()['stage']=='academy';act(0,'private',state()['teams'][0]['members'][0]['id'],skill=4,fail=True)
 for i in range(3):
  act(i,'learn',12+i);act(i,'learn',0);act(i,'learn',0,fail=True);act(i,'classdone');act(i,'learn',0,fail=True);act(i,'private',state()['teams'][i]['members'][0]['id'],skill=4);act(i,'traindone')
 assert state()['stage']=='campaign';print('API PASS lobby, scout privacy, auction, fill priority, academy',flush=True)
 for rnd in range(1,6):
  for i in range(3):
   s=state(i);shot=dict(talent=s['teams'][i]['members'][0]['n'],score=80-i*10,success=True,pose='ท่าพิเศษ');act(i,'shot',shot,round=rnd,campaign=1)
   if i==0:act(i,'shot',shot,round=rnd,campaign=1,fail=True)
 s=state();assert s['stage']=='results' and s['results'][0]['teamIndex']==0 and s['teams'][0]['fund']==112000
 for i in range(3):act(i,'ready')
 for i in [1,2]:act(i,'nominate',state(i)['teams'][i]['members'][0]['id'],brief=i)
 assert state(1)['black']['nominees']==[] and len(state()['black']['nominees'])==2
 # use DB to accelerate only scene delays; real transitions still through HTTP
 import sqlite3
 def expire():
  with sqlite3.connect(env['MW_DB']) as db:
   raw=json.loads(db.execute('select state from rooms where code=?',(room,)).fetchone()[0]);raw['black']['deadline']=0;db.execute('update rooms set state=? where code=?',(json.dumps(raw),room));db.commit()
 expire();assert state()['black']['phase']=='pleas';act(1,'pleasdone',fail=True);act(0,'pleasdone');id=state()['black']['nominees'][0]['id'];act(1,'eliminate',id,fail=True);act(0,'eliminate',id);assert 'eliminated' not in state(1)['black'];assert sum(len(t['members']) for t in state(1)['teams'])==12
 expire();assert state()['black']['phase']=='survivor' and sum(len(t['members']) for t in state()['teams'])==11;act(0,'survivornext',fail=True);expire()
 for i in range(3):act(i,'survivornext')
 assert state()['campaign']==2 and state()['stage']=='academy' and state(1)['teams'][1]['tp']==20
 for i in range(3):act(i,'classdone');act(i,'traindone')
 for rnd in range(1,6):
  for i in range(3):act(i,'shot',dict(talent=state(i)['teams'][i]['members'][0]['n'],score=70,success=True,pose='ท่าพื้นฐาน'),round=rnd,campaign=2)
 for i in range(3):act(i,'ready')
 assert state()['stage']=='done' and len(state()['history'])==2
 print('API PASS 10 synchronized rounds, rewards, nomination privacy, winner-only elimination, 15s lock, campaign 2, final result',flush=True)
 def bridge(path,opts):
  try:return {'ok':True,'data':server.dispatch(path,opts.get('method','GET'),json.loads(opts['body']) if opts.get('body') else None,opts.get('headers',{}).get('Authorization','').removeprefix('Bearer '))}
  except (ValueError,KeyError,TypeError,IndexError) as e:return {'ok':False,'data':{'error':str(e)}}
 html=(root/'index.html').read_text().replace('<script src="/multiplayer.js"></script>','<script>'+ (root/'multiplayer.js').read_text()+'</script>').replace('<script>','<script>const localStorage=(()=>{let m={};return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=String(v),removeItem:k=>delete m[k]}})();window.fetch=async(path,opts)=>{let x=await pyFetch(path,opts);return {ok:x.ok,json:async()=>x.data}};',1)
 with sync_playwright() as w:
  browser=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
  pages=[browser.new_context().new_page() for _ in range(3)];errs=[]
  for i,page in enumerate(pages):
   page.on('pageerror',lambda e:errs.append(str(e)));page.expose_function("pyFetch",bridge);page.set_content(html,wait_until="domcontentloaded",timeout=15000);page.locator('#scene51 button').click(timeout=5000);page.get_by_role('button',name='🌐 Multiplayer',exact=True).click();page.locator('#mpName').fill('Browser '+str(i));page.locator('#mpColor').select_option(str(i));page.locator(f'[data-mp-avatar="{i}"]').click();
   if i==0:page.locator("#mpMode").select_option("3human");page.get_by_role('button',name='สร้างห้อง',exact=True).click();page.wait_for_function('MP.active');code=page.evaluate('MP.session.room')
   else:page.locator('#mpCode').fill(code);page.get_by_role('button',name='เข้าร่วม',exact=True).click();page.wait_for_function('MP.active')
  pages[0].wait_for_function('MP.state.teams.length===3');pages[0].get_by_role('button',name='เริ่มซีซัน').click()
  for page in pages:page.wait_for_function('MP.state.stage==="audition"');page.evaluate("audPage45(1)");page.get_by_role('button',name='เริ่มประมูล ›').click()
  for page in pages:page.wait_for_function('MP.state.stage==="auction"');page.locator('#liveOffer').wait_for()
  pages[0].locator('#live100').click();pages[0].locator('#liveOffer').click();pages[1].wait_for_function('MP.state.live.price===200');pages[1].locator('#liveOffer').click();pages[0].wait_for_function('MP.state.live.leader===1');pages[0].locator('#livePass').click();pages[2].locator('#livePass').click();pages[0].wait_for_function('MP.state.lotResult!==null');assert pages[0].get_by_text('SOLD!',exact=False).count()>0
  print('BROWSER PASS 3 isolated contexts create/join, live bid and sold',flush=True)
  # advance browser test room by actual server API, preserve client tokens; exercise rest of UI via real actions.
  room=code;tok=[page.evaluate('MP.session.token') for page in pages]
  for i in range(3):act(i,'nextlot',lot=0)
  for k in range(1,20):
   for i in range(3):act(i,'pass',lot=k)
   for i in range(3):act(i,'nextlot',lot=k)
  for i in state()['fillOrder']:
   while state()['stage']=='fill' and len(state()['teams'][i]['members'])<4:
    ss=state();owned={p['id'] for t in ss['teams'] for p in t['members']};act(i,'pick',next(p['id'] for p in ss['pool'] if p['id'] not in owned))
  for page in pages:page.wait_for_function('MP.state.stage==="academy"');assert page.locator('.classCard52').count()==3
  pages[0].get_by_role('button',name='ส่งทั้งทีมไปเรียน').first.click();pages[0].locator('#fillDialog50 button.gold').click();pages[0].wait_for_function('MP.state.teams[0].fund===88000')
  for page in pages:page.evaluate("mpAction('classdone')");page.wait_for_function('MP.state.teams[MP.state.me].classDone');assert page.locator('.privateCard52').count()==4;page.evaluate("mpAction('traindone')")
  for page in pages:page.wait_for_function('MP.state.stage==="campaign"');page.frame_locator('#game').locator('#linkedStart').wait_for(timeout=10000)
  for i,page in enumerate(pages):
   child=page.frames[-1];child.evaluate("S.round=1;S.busy=true;S.teams[0].done=false;record(S.teams[0],{talent:talents[0].id,pose:'ท่าพื้นฐาน',success:true,raw:80});roundResults()")
  for page in pages:page.frame_locator('#game').locator('#mpNext').wait_for();page.wait_for_function('MP.state.round===2');assert page.frame_locator('#game').locator('#mpNext').is_enabled()
  print('BROWSER PASS Academy purchase, Private Class, actual iframe bridge and round barrier',flush=True)
  # Exercise browser black room after 5 rounds (round 2–5 are deterministic test scores).
  for rnd in range(2,6):
   for i in range(3):act(i,'shot',dict(talent=state(i)['teams'][i]['members'][0]['n'],score=100-i*10,success=True,pose='ท่าพื้นฐาน'),round=rnd,campaign=1)
  for page in pages:page.wait_for_function('MP.state.stage==="results"');assert page.locator('#app h1').inner_text().startswith('🏆 ผลแคมเปญ')
  for i in range(3):act(i,'ready')
  for i in [1,2]:
   page=pages[i];page.wait_for_function('MP.state.stage==="blackroom"');page.locator('.briefGrid54 button').nth(i).click();page.get_by_role('button',name='ยืนยันส่ง',exact=False).click();page.wait_for_function('MP.state.black.sent.includes(MP.state.me)')
  pages[0].wait_for_function('MP.state.black?.phase==="throne"');expire();pages[0].wait_for_function('MP.state.black?.phase==="pleas"');pages[0].locator('#plea57 button').click();pages[0].locator('#plea57 button').click();pages[0].wait_for_function('MP.state.black?.phase==="judge"');assert pages[0].locator('.judgeGrid54 .blackMember54').count()==2
  assert pages[1].locator('.judgeGrid54').count()==0
  pages[0].locator('.judgeGrid54 .eliminate54').first.click();assert pages[0].locator('#plea57 .lastPlea57 article').count()==1;pages[0].locator('#plea57 .eliminate54').click();pages[0].wait_for_function('MP.state.black?.phase==="door"');expire()
  for page in pages:page.wait_for_function('MP.state.black?.phase==="survivor"');assert page.locator('#survivorNext57').is_disabled()
  expire()
  for page in pages:page.wait_for_function('!document.getElementById("survivorNext57")?.disabled');page.locator('#survivorNext57').click()
  for page in pages:page.wait_for_function('MP.state.campaign===2 && MP.state.stage==="academy"')
  print('BROWSER PASS nomination, private judge, single final plea, reveal and second Academy',flush=True)
  # Exit/rejoin on same browser using saved token.
  pages[0].evaluate('mpLeave();mpOpen()');pages[0].get_by_role('button',name='กลับเข้าห้องล่าสุด').click();pages[0].wait_for_function('MP.active && MP.state.campaign===2');print('BROWSER PASS saved token rejoin',flush=True)
  assert not errs,errs
  browser.close()
finally:
 server.DB.close()
