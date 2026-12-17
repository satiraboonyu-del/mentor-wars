import os,json,tempfile,copy
from pathlib import Path
from playwright.sync_api import sync_playwright
TMP=tempfile.TemporaryDirectory();os.environ['MW_DB']=str(Path(TMP.name)/'test.sqlite3')
import server as m

def bridge(path,opts):
 try:return {'ok':True,'data':m.dispatch(path,opts.get('method','GET'),json.loads(opts['body']) if opts.get('body') else None,opts.get('headers',{}).get('Authorization','').removeprefix('Bearer '))}
 except (ValueError,KeyError,TypeError,IndexError) as e:return {'ok':False,'data':{'error':str(e)}}

def main():
 mp=(m.ROOT/'multiplayer.js').read_text().replace("location.protocol==='file:'","false").replace("frame.src='/runway'","frame.srcdoc=window.testRunwayHtml").replace(',location.origin)',",'*')")
 child_html=(m.ROOT/'prototypes/campaign2-runway.html').read_text().replace('</body>','<script>'+ (m.ROOT/'runway-network.js').read_text().replace(',location.origin)',",'*')")+'</script></body>')
 html=m.live_index().replace('<script src="/multiplayer.js"></script>','<script>'+mp+'</script>').replace('<script>','<script>const localStorage=(()=>{let m={};return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=String(v),removeItem:k=>delete m[k]}})();window.fetch=async(path,opts)=>{let x=await pyFetch(path,opts);return {ok:x.ok,json:async()=>x.data}};',1)
 errors=[]
 with sync_playwright() as w:
  browser=w.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);pages=[]
  for i in range(2):
   p=browser.new_context(viewport={'width':1100,'height':900}).new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.expose_function('pyFetch',bridge);p.set_content(html,wait_until='domcontentloaded',timeout=20000);p.evaluate('(html)=>window.testRunwayHtml=html',child_html);print('loaded',i,p.title(),p.evaluate('typeof MP'),flush=True);pages.append(p);p.evaluate('mpOpen()');p.locator('#mpName').fill('Tester '+str(i));p.locator('#mpColor').select_option(str(i));p.evaluate(f'mpAvatar({i})')
   if i==0:p.locator('#mpMode').select_option('2ai');p.evaluate('mpJoin(true)');p.wait_for_function('MP.active',timeout=8000);code=p.evaluate('MP.session.room')
   else:p.locator('#guest40').click();p.locator('#mpCode').fill(code);p.evaluate('mpJoin(false)');p.wait_for_function('MP.active',timeout=8000)
   print('joined',i,code,errors,flush=True)
  p,q=pages;p.wait_for_function('MP.state.teams.length===2');p.evaluate("mpAction('start')");q.wait_for_function('MP.state.stage===\"audition\"');print('audition sync',errors,flush=True)
  for x in pages:x.evaluate("mpAction('ready')")
  for x in pages:x.wait_for_function('MP.state.stage===\"auction\"');print('auction sync',errors,flush=True)
  q.evaluate('mpLeave()');q.evaluate('mpOpen()');q.evaluate('mpResume()');q.wait_for_function('MP.active&&MP.state.stage===\"auction\"');assert q.evaluate('MP.session.room')==code
  print('rejoin PASS',errors,flush=True)
  s=m.read(code)
  for i,t in enumerate(s['teams']):t['members']=copy.deepcopy(s['pool'][i*4:i*4+4])
  m.training(s);m.bump(s)
  for x in pages:x.wait_for_function('MP.state.stage===\"academy\"');print('academy sync',errors,flush=True)
  s=m.read(code);s['stage']='campaign';m.bump(s)
  for x in pages:
   x.wait_for_function('MP.state.stage===\"campaign\"');x.frame_locator('#game').locator('#linkedStart').wait_for(timeout=12000)
  print('photo iframe PASS',errors,flush=True)
  s=m.read(code);s['campaign']=2;m.training(s);m.rw.start(s,m.now());m.bump(s)
  for x in pages:x.wait_for_function('MP.state.stage===\"runway\"');x.frame_locator('#game').get_by_text('THE RUNWAY QUEEN',exact=True).wait_for(timeout=12000)
  print('runway iframe PASS',errors,flush=True)
  assert not errors,errors
  browser.close()
if __name__=='__main__':main()
