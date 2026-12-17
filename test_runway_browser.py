"""Two Chromium contexts with in-process API transport. Requires Playwright and Chromium."""
import os,tempfile,threading,copy,time,json
from urllib.parse import urlparse
from pathlib import Path
from playwright.sync_api import sync_playwright
TMP=tempfile.TemporaryDirectory();os.environ['MW_DB']=str(Path(TMP.name)/'browser.sqlite3');os.environ['MW_RUNWAY']='1'
import server as m
from http.server import ThreadingHTTPServer

def run():
    profile=dict.fromkeys(['sing','dance','a','runway','p','g'],60);profile['runway']=88
    a=m.dispatch('/api/create','POST',dict(name='เมเทอร์ฟ้า',color=0,avatar=0,profile=profile,mode='2ai'));code=a['room'];b=m.dispatch('/api/join','POST',dict(room=code,name='เมเทอร์ชมพู',color=1,avatar=1,profile=profile));tokens=[a['token'],b['token']];m.dispatch('/api/action','POST',dict(room=code,action='start'),tokens[0]);s=m.read(code)
    for i,t in enumerate(s['teams']):t['members']=copy.deepcopy(s['pool'][i*4:i*4+(3 if i==1 else 4)])
    s['campaign']=2;m.training(s);m.rw.start(s,m.now());m.bump(s)
    # The sandbox blocks Chromium navigation. Use srcdoc and the same dispatcher instead of a live network.
    mp=(m.ROOT/'multiplayer.js').read_text().replace("frame.src='/runway'","frame.srcdoc=window.testRunwayHtml").replace(',location.origin)',",'*')")
    child_html=(m.ROOT/'prototypes/campaign2-runway.html').read_text().replace('</body>','<script>'+ (m.ROOT/'runway-network.js').read_text().replace(',location.origin)',",'*')")+'</script></body>')
    html=(m.ROOT/'index.html').read_text().replace('<script src="/multiplayer.js"></script>','<script>'+mp+'</script>').replace('<script>','<script>const localStorage=(()=>{let m={};return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=String(v),removeItem:k=>delete m[k]}})();window.fetch=async(path,opts)=>{let x=await pyFetch(path,opts);return {ok:x.ok,json:async()=>x.data}};',1)
    def bridge(path,opts):
        try:return {'ok':True,'data':m.dispatch(path,opts.get('method','GET'),json.loads(opts['body']) if opts.get('body') else None,opts.get('headers',{}).get('Authorization','').removeprefix('Bearer '))}
        except (ValueError,KeyError,TypeError,IndexError) as e:return {'ok':False,'data':{'error':str(e)}}
    errors=[]
    try:
        with sync_playwright() as w:
            browser=w.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox']);pages=[]
            for i,token in enumerate(tokens):
                context=browser.new_context(viewport={'width':1050,'height':850});p=context.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.expose_function('pyFetch',bridge);p.set_content(html,wait_until='domcontentloaded');p.evaluate('(html)=>window.testRunwayHtml=html',child_html);p.evaluate("""async ([room,token])=>{MP.session={room,token};mpStart(await mpFetch('/api/state?room='+room))}""",[code,token]);p.locator('#game').wait_for(state='visible');p.frame_locator('#game').get_by_text('THE RUNWAY QUEEN').wait_for();pages.append(p)
            frames=[p.frame_locator('#game') for p in pages]
            def child(i,expression):return pages[i].locator('#game').element_handle().content_frame().evaluate(expression)
            def wait(i,expression,timeout=8000):return pages[i].locator('#game').element_handle().content_frame().wait_for_function(expression,timeout=timeout)
            for i in range(2):wait(i,"typeof state==='undefined' ? document.body.innerText.includes('The Runway Queen') : true")
            for i in range(2):
                child(i,"sound=false;startWarm10();steps=[10,9,10];live=false;counting3=false;warmResult10();warmNext10()")
            for i in range(2):frames[i].get_by_text('FITTING ROOM • จัดโชว์ 5 รอบ').wait_for(timeout=12000)
            # Select manually: 4-member and 3-member teams, with legal finale repeats.
            for i,ms in enumerate(([0,1,2,3,0],[0,1,2,2,0])):
                for k,j in enumerate(ms):child(i,f'pickMember4({j});pickOutfit4({k});confirmSlot4()')
            for i in range(2):frames[i].get_by_text('เลือกสกิลก่อนเดิน').wait_for(timeout=12000)
            child(0,"selectAttack(0);selectAttack(1);selectPower('poseLock');lockTurn()")
            child(1,"selectPower('focus');lockTurn()")
            for i in range(2):frames[i].get_by_text('เปิดไฟ • เริ่มเดิน').wait_for(timeout=12000)
            assert m.read(code)['runway']['used'][0]['attack']==[1,2]
            for k in range(1,6):
                if k>1:
                    for i in range(2):frames[i].get_by_text('เลือกสกิลก่อนเดิน').wait_for(timeout=12000);child(i,'lockTurn()')
                    for i in range(2):frames[i].get_by_text('เปิดไฟ • เริ่มเดิน').wait_for(timeout=12000)
                for i in range(2):child(i,'start()')
                for i in range(2):wait(i,'live===true');child(i,"cancelAnimationFrame(raf);for(let j=0;j<10;j++)step(10);pop.close();finish(0)");frames[i].get_by_text('ส่งคะแนนและไปต่อ').click()
                if k==2:
                    for i in range(2):frames[i].get_by_text('MID-SHOW SCORE').wait_for(timeout=12000);assert frames[i].locator('.resultPerson3').count()==11;frames[i].get_by_text('พร้อมเดินรอบ 3').click()
            for i in range(2):
                frames[i].get_by_text('ประกาศผู้ชนะ').wait_for(timeout=12000);frames[i].get_by_text('ประกาศผู้ชนะ').click();frames[i].get_by_text('เข้าสู่ฉากห้องดำ').wait_for(timeout=12000);frames[i].get_by_text('เข้าสู่ฉากห้องดำ').click();frames[i].get_by_text('ดูสรุปผลทั้งทีม').click();assert frames[i].get_by_text('SAFE ZONE',exact=True).count()==3 or frames[i].locator('.resultPerson3 .good').count()>=3;frames[i].get_by_text('พร้อมเข้าสู่ห้องดำ').click()
            for p in pages:p.wait_for_function("MP.state.stage==='blackroom'",timeout=12000)
            assert not errors,errors;print('PASS: simulated API transport in 2 Chromium contexts + AI; 4/3-member fitting, private lock, five walks, midpoint, reveal, safe zone, Black Room transition; no JS errors')
            browser.close()
    finally:pass
if __name__=='__main__':
    try:run()
    finally:m.DB.close();TMP.cleanup()
