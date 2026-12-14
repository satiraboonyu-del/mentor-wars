import os,tempfile,json
from pathlib import Path
os.environ['MW_DB']=os.path.join(tempfile.mkdtemp(),'test.sqlite')
import server
from playwright.sync_api import sync_playwright
root=Path(__file__).parent
html=(root/'index.html').read_text().replace('<script src="/multiplayer.js"></script>','<script>'+ (root/'multiplayer.js').read_text()+'</script>').replace('<script>','<script>const localStorage=(()=>{let m={};return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=String(v),removeItem:k=>delete m[k]}})();window.fetch=async(path,opts)=>{let x=await pyFetch(path,opts);return {ok:x.ok,json:async()=>x.data}};',1)
def bridge(path,opts):
 try:return {'ok':True,'data':server.dispatch(path,opts.get('method','GET'),json.loads(opts['body']) if opts.get('body') else None,opts.get('headers',{}).get('Authorization','').removeprefix('Bearer '))}
 except (ValueError,KeyError,TypeError,IndexError) as e:return {'ok':False,'data':{'error':str(e)}}
with sync_playwright() as w:
 browser=w.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);errs=[];pages=[browser.new_context().new_page() for _ in range(2)]
 for i,p in enumerate(pages):
  p.on('pageerror',lambda e:errs.append(str(e)));p.expose_function('pyFetch',bridge);p.set_content(html,wait_until='domcontentloaded');p.locator('#scene51 button').click();p.get_by_role('button',name='🌐 Multiplayer',exact=True).click();p.locator('#mpName').fill('Browser '+str(i));p.locator('#mpColor').select_option(str(i));p.locator(f'[data-mp-avatar="{i}"]').click()
  if i==0:p.locator('#mpMode').select_option('2ai');p.get_by_role('button',name='สร้างห้อง',exact=True).click();p.wait_for_function('MP.active');room=p.evaluate('MP.session.room')
  else:p.locator('#mpCode').fill(room);p.get_by_role('button',name='เข้าร่วม',exact=True).click();p.wait_for_function('MP.active')
 pages[0].wait_for_function('MP.state.teams.length===2');pages[0].get_by_role('button',name='เริ่มซีซัน').click()
 for p in pages:
  p.wait_for_function('MP.state.stage==="audition" && MP.state.teams[2].ai');p.evaluate('audPage45(1)');p.get_by_role('button',name='เริ่มประมูล ›').click()
 for p in pages:p.wait_for_function('MP.state.stage==="auction"');p.wait_for_function('MP.state.live?.leader===2')
 pages[0].locator('#liveOffer').click();pages[1].wait_for_function('MP.state.live?.leader===0');pages[0].wait_for_function('MP.state.live?.leader===2');pages[0].locator('#livePass').click();pages[1].locator('#livePass').click();pages[0].wait_for_function('MP.state.lotResult?.w===2');assert not errs,errs
 print('BROWSER PASS two contexts, 2AI lobby, start, auto ready, AI bid, human outbid, AI counterbid, SOLD',flush=True)
 browser.close()
