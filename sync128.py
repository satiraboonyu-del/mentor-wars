"""Per-room rendezvous. Repeated submissions return the initial accepted move."""
import json,re,math
def after_five(db,s):
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='stage128'").fetchone():return
    for prefix in (['film24:', ''] if s['code']=='E7DC05' else ['']):
        rows=db.execute('SELECT phase,move FROM stage128 WHERE room=? AND phase IN (?,?)',(s['code'],prefix+'academy5',prefix+'bcut'))
        roster,cut={},set()
        for key,move in rows:
            obj=json.loads(move)
            if key.endswith('academy5'):roster.update(obj)
            else:
                for x in obj.values():
                    if isinstance(x,list):cut.update(x)
        if cut and len(roster)==len(s['p']):
            return {i:[p['id'] for p in roster[str(i)] if p['id'] not in cut] for i in range(len(s['p']))}

def meet(db,s,seat,b,t):
    key=b.get('phase','')
    if not isinstance(key,str) or not s.get('live128') or s['k']!='native128' or not re.fullmatch(r'[a-z]{1,15}[0-9]{0,5}',key):
        raise ValueError('ช่วงเกมไม่ถูกต้อง')
    data=b.get('move')
    active=list(range(len(s['p'])))
    late=b.get('late25') is True or key=='break5'
    if late:
        if not re.fullmatch(r'(restartheart|coaching6|academy6|cast|hearttake|heart|finalist|boost|coach|readylook|order|stride|pose|introfinal|show|shownew|break)[0-9]*',key):raise ValueError('invalid phase')
        roster=after_five(db,s)
        if roster:active=[i for i,ids in roster.items() if ids]
    humans=[i for i in active if not s['p'][i].get('bot')]
    if not humans:raise ValueError('ไม่มีผู้เล่นในรอบนี้')
    leader=humans[0]
    def safe(x,d=0):
        if d>10:return False
        if isinstance(x,list):return len(x)<=150 and all(safe(v,d+1) for v in x)
        if isinstance(x,dict):return len(x)<=40 and all(re.fullmatch('[a-zA-Z0-9_]{1,30}',k) and k not in ('__proto__','prototype','constructor') and safe(v,d+1) for k,v in x.items())
        if isinstance(x,str):return len(x)<=180 and not any(c in x for c in '<>&"\x27\\')
        return x is None or isinstance(x,(float,int)) and math.isfinite(x) and abs(x)<1e12
    if not isinstance(data,dict) or not set(data)<=({str(seat)}|{str(i) for i,p in enumerate(s['p']) if seat==leader and p.get('bot')}) or not safe(data):raise ValueError('ข้อมูลไม่ถูกต้อง')
    db.execute('CREATE TABLE IF NOT EXISTS stage128(room TEXT,phase TEXT,seat INTEGER,move TEXT,at INTEGER,PRIMARY KEY(room,phase,seat))')
    if late and s['code']=='E7DC05':key='late25:'+key
    elif s['code']=='E7DC05' and b.get('filmReset24') is True:key='film24:'+key
    k=(s['code'],key)
    if seat in humans:db.execute('INSERT OR IGNORE INTO stage128 VALUES(?,?,?,?,?)',(*k,seat,json.dumps(data,ensure_ascii=False),t))
    rows=db.execute('SELECT seat,move,at FROM stage128 WHERE room=? AND phase=? ORDER BY at,seat',k).fetchall()
    rows=[row for row in rows if row[0] in humans]
    n=len(humans)
    ready=len(rows)==n
    return dict(arrived=[r[0] for r in rows],count=n,now=t,release=(rows[-1][2] if rows else t)+(350 if b['phase'].startswith(('show','pose')) else 900),values={i:json.loads(v) for i,v,_ in rows} if ready else None)

def wire(doc):
    # Fail at build/test time if a V128 hook moves.
    def patch(a,b):
        nonlocal doc
        if doc.count(a)!=1:raise ValueError((a,doc.count(a)))
        doc=doc.replace(a,b,1)
    def after(a,b):patch(a,a+b)
    patch("let msg=i?'AI พร้อม':'คุณ'", "let msg=i?(window.sdRoom&&!sdRoom.bot(i)?'ผู้เล่น':'AI พร้อม'):'คุณ'")
    patch("i?' ✓ AI พร้อม':' • คุณ'", "i?(window.sdRoom&&!sdRoom.bot(i)?' • ผู้เล่น':' ✓ AI พร้อม'):' • คุณ'")
    after("G.classDone51=true;G.acadTab46='private';", "if(window.sdRoom?.classGate)return sdRoom.coaching();")
    after('function setStage(s){',"""if(window.sdRoom&&G.stage==='academy'&&['campaign','pending3','zero','battle','heart'].includes(s)){
      delete G.training23;return sdRoom.academy(s,v=>{G.stage=v;save();render()})}""")
    patch("if(e.data?.type==='MW_CAMPAIGN_DONE'){collect54(e.data);","if(e.data?.type==='MW_CAMPAIGN_DONE'){if(window.sdRoom)return sdRoom.results(e.data);collect54(e.data);")
    after("function finish7(results,safeIds){if(G.stage!=='campaign'||campaignNo54()!==2)return;","if(window.sdRoom)return sdRoom.results({results},safeIds);")
    # Canonical nominations and winner's decision.
    after('function blackTick54(){','if(window.sdRoom?.waiting())return;')
    after("if(b.nominees.length===b.losers.length){","""if(window.sdRoom)return sdRoom.group('nom'+campaignNo54(),G.teams.map((t,i)=>{
    const n=b.nominees.find(x=>x.ti===i);return n?[n.id,n.brief]:null
    }),xs=>{b.nominees=b.losers.map(ti=>({ti,id:xs[ti][0],brief:xs[ti][1]}));blackPhase54('throne',13)});""")
    patch("function decide54(id,automatic=false){let b=G.black54;","""function decide54(id,automatic=false,synced=false){let b=G.black54;
    if(window.sdRoom&&!synced&&b?.phase==='judge')return sdRoom.pick('elim'+campaignNo54(),b.winner,id,x=>decide54(x,true,true));""")
    patch("function spell13(choice){","function spell13(choice,synced=false){")
    after("if(!b||b.phase!=='spell'||!['stress','grace'].includes(choice))return",""";if(window.sdRoom&&!synced)return sdRoom.pick('spell'+campaignNo54(),b.winner,choice,x=>spell13(x,true))""")
    # M03: a persistent, independently positioned four-way control for both modes.
    patch("""<div id="pad123">'+[...dirs].map((d,i)=>'<button id="arr123'+i+'" onclick="TVC.answer('+i+')">'+d+'</button>').join('')+'</div>""",
    """<div id="direction24" role="group" aria-label="กดลูกศรตามลำดับ">'+['บน','ขวา','ล่าง','ซ้าย'].map((d,i)=>'<button type="button" id="arr123'+i+'" aria-label="'+d+'" disabled><svg aria-hidden="true" viewBox="0 0 32 32" width="32" height="32" style="transform:rotate('+(90*i)+'deg)"><path d="M16 27V5M6 15L16 5L26 15" fill="none" stroke="currentColor" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/></svg></button>').join('')+'</div>""")
    patch(" x.scene=-1;paint123()", """ for(let i=0;i<4;i++)$('arr123'+i).onclick=()=>answer(i)
 x.scene=-1;paint123()""")
    patch(" $('film32').scrollIntoView?.({block:'center',behavior:'instant'})",""" const pad=$('direction24')
 const rect=pad.getBoundingClientRect()
 if(rect.top<0||rect.bottom>innerHeight||!x.j)pad.parentElement.scrollIntoView?.({block:'center',behavior:'instant'})""")
    patch("function active123(x,t)", """document.addEventListener('keydown',e=>{
 const i=['ArrowUp','ArrowRight','ArrowDown','ArrowLeft'].indexOf(e.key)
 if(i<0||!job||!$('direction24')||e.defaultPrevented||e.altKey||e.ctrlKey||e.metaKey||document.querySelector('dialog[open]')||/INPUT|TEXTAREA|SELECT/.test(e.target.tagName))return
 e.preventDefault()
 if(!e.repeat)answer(i)
})
function active123(x,t)""")
    patch(" if(!job)return\n step123()", """ if(!job)return
 if(['take','practice'].includes(f.phase)&&(!$('direction24')||[0,1,2,3].some(i=>!$('arr123'+i)))){show123();return}
 step123()""")
    patch(" job=data.job;show123()", """ if(!Array.isArray(data.job.seq)||data.job.seq.length!==lens[data.job.j]||!Number.isFinite(data.job.open)||!Number.isFinite(data.job.span))return false
 job=data.job;show123()""")
    patch(" }catch{return false}\n}\nlet s,f,me,net,key=", " }catch{job=null;return false}\n}\nlet s,f,me,net,key=")
    patch("let k=(s.code||'solo')+f.phase+f.start+me","let k=(window.sdRoom?window.roomKey128:(s.code||'solo'))+f.phase+f.start+me")
    patch("let data=JSON.parse(sessionStorage.getItem('mw33:'+key))", """let data=JSON.parse(sessionStorage.getItem('mw33:'+key))
 let legacy='solo'+f.phase+f.start+me
 if(!data&&window.sdRoom){let old=JSON.parse(sessionStorage.getItem('mw33:'+legacy));if(old?.key===legacy)data={...old,key}}""")
    # Mission 3
    patch("function phase(k){\n if(k==='nominate')","""function phase(k,shared=false){
 if(window.sdRoom&&!shared&&G.filmReset24&&k==='take')return sdRoom.group('filmstart'+f.round,[true,true,true],()=>phase(k,true))
 if(window.sdRoom&&!shared&&k==='walk')return sdRoom.group('filmnom',s.teams.map((t,i)=>f.nom[i]??(f.rank[0]!==i?fallback(i):null)),xs=>{f.nom=xs;phase(k,true)})
 if(k==='nominate')""")
    patch("function send(a,value){\n if(net)return mpAction", """function send(a,value,shared=false){
 if(window.sdRoom&&!shared){
 if(a==='cutFilm'||a==='message38')return sdRoom.pick(a.toLowerCase(),f.rank[0],value,x=>send(a,x,true))
 if(a==='sendFilm')return sdRoom.group('filmpick',f.records.map((arr,i)=>!i&&value!=null?value:arr.indexOf(arr.reduce((x,y)=>x.total>=y.total?x:y))),xs=>send(a,xs,true))
 }
 if(net)return mpAction""")
    patch('f.picks=f.records.map((a,i)=>!i&&value!=null?', 'f.picks=shared?value:f.records.map((a,i)=>!i&&value!=null?')
    patch('chosen(a).ms-chosen(b).ms)', 'chosen(a).ms-chosen(b).ms||(window.sdRoom?sdRoom.seat(a)-sdRoom.seat(b):0))')
    patch("ms:40000})}phase('board')", """ms:40000})}
 if(window.sdRoom)return sdRoom.group('take'+f.round,f.records.map((arr,i)=>[arr.at(-1).points,arr.at(-1).total,arr.at(-1).ms,f.plans[i]]),xs=>{
 xs.forEach(([points,total,ms,plan],i)=>{f.records[i][f.round-1]={points,total,ms};f.plans[i]=plan});phase('board')})
 phase('board')""")
    after("if(!$('film32')||net&&!MP.active){clearInterval(timer);clearInterval(beat);track34='';tempo109=0;return}","if(window.sdRoom?.waiting())return;")
    # Mission 4
    patch("go(a.solo||!r?'first':r===2?'last52':'sealed')","""const done=()=>go(a.solo||!r?'first':r===2?'last52':'sealed')
 if(window.sdRoom&&!a.solo)return sdRoom.group('zero'+r,a.rows[r],xs=>{a.rows[r]=xs;done()})
 done()""")
    patch('distance(a)-distance(b)).map','distance(a)-distance(b)||(window.sdRoom?sdRoom.seat(a.teamIndex)-sdRoom.seat(b.teamIndex):0)).map')
    # Mission 5
    patch("function settle(row,poseSummary=''){","""function settle(row,poseSummary='',shared=false){
 if(window.sdRoom&&!shared)return sdRoom.group('battle'+b().rounds.length,teams().map((_,i)=>row.find(x=>x.i===i)),xs=>settle(xs.map((x,i)=>x&&({...x,i})).filter(Boolean),poseSummary,true))
 """)
    patch('y.score-x.score||x.err-y.err||x.i-y.i','y.score-x.score||x.err-y.err||(window.sdRoom?sdRoom.seat(x.i)-sdRoom.seat(y.i):x.i-y.i)')
    patch("function throne(){\n let a=b();","function throne(shared=false){\n let a=b();")
    after('a.nom.push(x)\n',""" if(window.sdRoom&&shared!==true)return sdRoom.group('bnom',teams().map((_,i)=>a.nom.filter(x=>x.i===i).map(x=>x.id)),xs=>{a.nom=eligible().filter(x=>xs[x.i].includes(x.id));throne(true)})
 """)
    patch('function decide(){\n let a=b();','function decide(shared=false){\n let a=b();')
    patch(' a.survivor=a.nom.find(x=>!a.cut.includes(x.id))',""" if(window.sdRoom&&shared!==true)return sdRoom.pick('bcut',a.winner,a.cut,x=>{a.cut=x;decide(true)})
 a.survivor=a.nom.find(x=>!a.cut.includes(x.id))""")
    # Mission 6. Synchronize casting, score and duel-time arrays, finalists and boosts.
    patch('sort((a,b)=>wins(b)-wins(a))','sort((a,b)=>wins(b)-wins(a)||(window.sdRoom?sdRoom.seat(a)-sdRoom.seat(b):0))')
    patch('function assign(a){cast[i]=a;actor(j+1)}',"""function assign(a){
 const next=v=>{cast[i]=v;actor(j+1)}
 if(window.sdRoom)return sdRoom.pick('cast'+j,director,a,next)
 next(a)}""")
    patch('function studio(){\n stopSong109();',"""function studio(shared=false){
 if(window.sdRoom&&shared!==true)return sdRoom.group('heart',teams.map((_,i)=>rows.filter(x=>x.i===i).map(x=>[x.p.id,x.scores,x.times])),xs=>{
 for(const [id,scores,times] of xs.flat()){let x=rows.find(x=>x.p.id===id);if(x){x.scores=scores;x.times=times}}
 studio(true)})
 stopSong109();""")
    patch('rank=shuffle8(rows).sort(compare103)','rank=shuffle8(rows).sort((a,b)=>compare103(a,b)||(window.sdRoom?a.p.id-b.p.id:0))')
    patch('function boost(i,x,after,wildcard=false){\n function set(k){',"""function boost(i,x,after,wildcard=false,shared=false){
 if(window.sdRoom&&!shared)return sdRoom.pick('finalist'+finals.length,i,x.p.id,id=>boost(i,rows.find(y=>y.p.id===id),after,wildcard,true))
 function set(k,resolved=false){
 if(window.sdRoom&&!resolved)return sdRoom.pick('boost'+finals.length,i,k,v=>set(v,true))
 """)
    # Mission 7
    patch("function mode(){\n  return '<div class=\"opts113\">'","function mode(){\n  if(window.sdRoom)return '<small>V128 ONLINE · ฝึกเฉพาะดาวรุ่งในค่ายของคุณ</small>';return '<div class=\"opts113\">'")
    patch("if(!s.alias){let pool=shuffle8", "if(window.sdRoom){s.alias=teams.map(t=>t.name);s.guests=mentorPortraits.map((_,i)=>'กรรมการ '+(i+1))}if(!s.alias){let pool=shuffle8")
    patch("if(!human(i))trainAI(i)});s.index=0;go('intro')", """if(!human(i))trainAI(i)});s.index=0;
 if(window.sdRoom)return sdRoom.group('coach',teams.map((_,i)=>stars.map((p,j)=>owner(j)===i?p.s:null)),xs=>{
 stars.forEach((p,j)=>p.s=xs[owner(j)][j]);go('intro')})
 go('intro')""")
    after('grab114=take;refresh()',"""
  if(window.sdRoom){
   const run=epoch,owners=all.map(j=>sdRoom.seat(owner(j)))
   let pending=null,sending=false
   grab114=(j,k)=>{if(active&&!done&&open().includes(j)&&free().includes(k)){pending={model:j,item:k};pollGear()}}
   async function pollGear(){
    if(sending||done||run!==epoch)return
    sending=true
    const pick=pending;pending=null
    try{
     const q=await sdRoom.post({op:'wardrobe',round:r,owners,...pick})
     if(run!==epoch)return
     const ms=q.now-q.opens
     active=ms>=0
     if(pick&&q.gear[pick.model]===pick.item)note45(520+pick.item*90)
     g.splice(0,g.length,...q.gear.slice(0,stars.length));refresh()
     live('call114',ms<0?'เตรียมตัว · '+Math.ceil(-ms/1000):'เลือก'+(r?'รองเท้า':'ชุด')+' · '+Math.max(0,Math.ceil(15-ms/1000))+' วิ')
     if(!g.includes(null)){done=true;s.lastRound=r;save();live('call114','เลือกครบทุกคนแล้ว');delay(()=>go('recap'),1300);return}
    }catch(err){if(run===epoch)live('call114','กำลังเชื่อมต่อใหม่');if(!pending)pending=pick}
    finally{sending=false}
    if(run===epoch&&!done)delay(pollGear,pending?100:400)
   }
   pollGear();return
  }
 """)
    patch("if(auto)s.order=shuffle8(ids);go('standby')","if(auto)s.order=shuffle8(ids);if(window.sdRoom)return sdRoom.pick('order',i,s.order,x=>{s.order=x;go('standby')});go('standby')")
    after("s.results[j]={walk,pose,delta,ms:Math.round(ms),points:walk+pose}",""";if(window.sdRoom)return sdRoom.pick('pose'+j,owner(j),s.results[j],x=>{s.results[j]=x;go('finish')})""")
    # Mission 8
    patch("s.phase='m8';run8()", """s.phase='m8';if(window.sdRoom)return sdRoom.pick('introfinal',sdRoom.leader25(),[s.last8.judge,Math.random()<.5],v=>{s.last8.judge=v[0];s.last8.flip122=v[1];run8()});run8()""")
    patch("else f.gains[j][code?0:2]+=livePlayer?points:rnd(5,10)","""else f.gains[j][code?0:2]+=livePlayer?points:rnd(5,10)
  if(window.sdRoom&&(code||(ring?i===13:i===5)))return sdRoom.group('show'+f.i,teams.map(()=>f.gains),xs=>{
   for(const x of f.order)f.gains[x]=xs[owner(x)][x];next()
  })""")
    patch("(livePlayer?'':'AI　·　')","(livePlayer?'':window.sdRoom?'รับชม　·　':'AI　·　')")
    patch("for(let t of s.teams)if(t.members.length===2)","for(let t of (window.sdRoom?[...s.teams].sort((a,b)=>a.colorIndex-b.colorIndex):s.teams))if(t.members.length===2)")
    after("function finish(x=false){if(net55())return send55('z_finish',x);","if(window.sdRoom?.waiting())return;")
    patch("function walk(training=false){\n training59=training===true", """function walk(training=false,shared=false){
 if(window.sdRoom&&training!==true&&!shared)return sdRoom.group('fighters'+b().rounds.length,b().fighters,arr=>{b().fighters=arr;walk(false,true)})
 training59=training===true""")
    patch("function message(v){\n let a=b(),x=a.survivor", """function message(v,shared=false){
 let a=b(),x=a.survivor
 if(window.sdRoom&&!shared)return sdRoom.pick('bmessage',a.winner,v,x=>message(x,true))""")
    patch("function home8(){", """function home8(){if(window.sdRoom){location.assign('/v2');return}""")
    patch('function go(phase){reset();savePhase(phase);view()}',"""function go(phase){
 if(window.sdRoom&&phase==='dressIntro')return sdRoom.pick('readylook',sdRoom.leader25(),true,()=>{reset();savePhase(phase);view()})
 reset();savePhase(phase);view()}""")
    patch('let mid=(t.width/2+4)+Math.random()*(92-t.width)',"""let mid=(t.width/2+4)+(window.sdRoom?sdRoom.random('mid'+j+'-'+n):Math.random())*(92-t.width)""")
    patch("function resolve(ms){\n   if(!press)return", """function resolve(ms,shared=false){
   if(!press)return
   if(window.sdRoom&&!shared){
    cancelAnimationFrame(raf)
    return sdRoom.pick('stride'+j+String(n).padStart(2,'0')+a.tries,owner(j),ms,v=>resolve(v,true))
   }""")
    patch("delay(()=>a.round>15?go('pose'):walk(),h?470:330)", "delay(()=>a.round>15?go('pose'):walk(),h||window.sdRoom?470:330)")
    patch("const arrows=['↑','→','↓','←'],seq=Array.from({length:h?8:4},()=>rnd(0,3))","const arrows=['↑','→','↓','←'],seq=Array.from({length:h?8:4},(_,l)=>window.sdRoom?Math.floor(4*sdRoom.random('code'+f.i+'-'+l)):rnd(0,3))")
    patch("target=rnd(0,(spots||2)-1)","target=window.sdRoom?Math.floor((spots||2)*sdRoom.random('ring'+f.i)):rnd(0,(spots||2)-1)")
    patch("if(!livePlayer&&!ring&&ms>=step)", "if(!livePlayer&&!ring&&ms>=step&&(!window.sdRoom||sdRoom.bot(owner(j))))")
    patch("function openDev(){","function openDev(){if(window.sdRoom){alert('เปิดหน้าทดลองแยกจากห้องออนไลน์ที่หน้าหลัก');return}")
    expr='new TextDecoder().decode(Uint8Array.from(atob(campaignNo54()===2?runway64:campaign64),c=>c.charCodeAt(0)))'
    patch('frame.srcdoc='+expr,'const page23='+expr+';frame.srcdoc=campaignNo54()===1&&window.sdRoom?.photoDoc?sdRoom.photoDoc(page23):page23')
    # V2.5: keep four props available even on the three-person runway.
    patch("page('REHEARSAL',20,", "page('REHEARSAL',60,")
    patch("page('ซ้อมจบ',12,", "page('ซ้อมจบ',30,")
    patch("function select(){\n practice=false\n if(r>=3)return studio()", """function select(shared=false){
 practice=false
 if(r>=3)return studio()
 if(window.sdRoom&&shared!==true)return sdRoom.group('hearttake'+r,[true,true,true],()=>select(true))""")
    patch('if(finals.length<4)', 'if(finals.length<(order.length===2?3:4))')
    patch("cut('FINAL FOUR',still(3,0)", "cut(order.length===2?'FINAL THREE':'FINAL FOUR',still(3,0)")
    patch("ในรอบ 4 คนสุดท้าย","ในรอบรองชนะเลิศ")
    patch("cut('FAREWELL','<div class=\"blackRoom54 farewellRoom67", "if(!out.length)return summary(true);cut('FAREWELL','<div class=\"blackRoom54 farewellRoom67")
    patch("page('FINAL FOUR',first?6:0", "page(finals.length===3?'FINAL THREE':'FINAL FOUR',first?6:0")
    patch('4 ดาวรุ่งสู่รอบชิง', "'+finals.length+' ดาวรุ่งสู่รอบรองชนะเลิศ")
    patch("people.length?'FINAL FOUR'", "people.length?(finals.length===3?'FINAL THREE':'FINAL FOUR')")
    patch("บันทึก Final 4","บันทึกรายชื่อผู้ผ่านเข้ารอบ")
    patch("const ids=[0,1,2,3],items=[","const props25=[0,1,2,3],ids=props25.slice(),items=[")
    after("function init(){\n  const js=judges()", "\n  ids.splice(0,ids.length,...G.finalists66.map((_,i)=>i))")
    patch('G.finalists66.length!==4','![3,4].includes(G.finalists66.length)')
    patch('stars?.length!==4','![3,4].includes(stars?.length)')
    after('reset();s=G.semi7;stars=G.finalists66;teams=G.teams', '\n  ids.splice(0,ids.length,...(stars||[]).map((_,i)=>i))')
    patch("<h1>คลาสพิเศษ Final 4","<h1>คลาสพิเศษ Final '+ids.length+'")
    patch("""  }else{
   const [w,a,b,l]=rank()
   cuts=[""", """   if(ids.length===3){
    cuts.splice(1,0,[1,'เรน　/　HOST','หลังจบ Mission 5 มีหนึ่งค่ายที่ไม่มีดาวรุ่งเหลือ คืนนี้จึงไม่มีใครตกรอบครับ ทั้งสามคนจะเดินเพื่อเก็บคะแนนและจัดคิวรอบชิง','',8])
    const group=cuts.find(x=>x[1].includes('FINAL FOUR'))
    group[1]='DIRECTORS　／　FINAL THREE';group[2]='สามดาวรุ่ง สองค่าย บนเวทีเดียวกัน'
   }
  }else{
   const [w,a,b,l]=rank()
   cuts=ids.length===3?[
    [4,'THE JURY','ผลการเดินแบบมาแล้วครับ ผู้ชนะภารกิจนี้คือ…',jury(true),5],
    [5,'MISSION CHAMPION',person(w)+'　·　'+s.results[w].points+' คะแนน','<div class="solo113">'+star(w)+'</div>',6,'win'],
    [2,'เรน','ทั้งสามคนผ่านเข้ารอบครับ '+person(b)+' จะเริ่มก่อน ตามด้วย '+person(a)+' และ '+person(w)+' ค่ายที่มีสองคนจะเล่นแยกตามคิวของแต่ละคนครับ','',8],
    [8,'STAR DYNASTY','THE GRAND FINALE','',5,'cheer']
   ]:[""")
    patch('ลองเดินและโพส · 90 วินาที','ลองเดินและโพส · 120 วินาที')
    patch('s.practiceEnd=Date.now()+90000','s.practiceEnd=Date.now()+120000')
    patch('id="left114">90 s','id="left114">120 s')
    patch('free=()=>ids.filter(k','free=()=>props25.filter(k')
    patch('const cards=ids.map(k','const cards=props25.map(k')
    patch('for(const k of ids){','for(const k of props25){')
    patch("คนที่ 4 ได้ชิ้นสุดท้าย","'+(ids.length===3?'เลือกคนละชิ้น':'คนที่ 4 ได้ชิ้นสุดท้าย')+'")
    patch("person(3)+' รับชิ้นสุดท้าย · '","(ids.length===3?'':person(3)+' รับชิ้นสุดท้าย · ')")
    patch("g[3]=free()[0];done=true","if(ids.length===4)g[3]=free()[0];done=true")
    patch("live('call114','ครบทั้ง 4 คน')","live('call114','เลือกครบทุกคนแล้ว')")
    patch('s.order.length!==4','s.order.length!==ids.length')
    patch("s.turn<4","s.turn<ids.length")
    patch("(s.turn+1)+' / 04'","(s.turn+1)+' / 0'+ids.length")
    patch('s.out=stars[l].id','s.out=stars[l]?.id??null')
    patch("+'<h3>อำลาเวที</h3>'+standing115(l,3)", "+(l==null?'<p>ผ่านเข้ารอบทั้งสามคน</p>':'<h3>อำลาเวที</h3>'+standing115(l,3))")
    patch("out(7,stars[rank()[3]].n)", "if(ids.length===4)out(7,stars[rank()[3]].n)")
    patch("for(let i=0;i<10;i++)seq.push({type:'ring',i,music:'throne'})","for(const j of (ids.length===3?order:[null]))for(let i=0;i<10;i++)seq.push({type:'ring',i,j,music:'throne'})")
    patch("ring?'แตะ ⭐ ในวงของคุณพร้อมกัน · 10 ข้อ'", "ring?(j==null?'แตะ ⭐ ในวงของคุณพร้อมกัน · 10 ข้อ':person(j)+' · '+name(owner(j))+' · แตะ ⭐ 10 ข้อ')")
    patch("mine=ring?f.order.filter(manual)", "mine=ring?(j==null?f.order:[j]).filter(manual)")
    patch("mine.length?mine:[f.order[0]]","mine.length?mine:[j??f.order[0]]")
    patch("if(ring)for(const x of f.order)f.gains","if(ring)for(const x of (j==null?f.order:[j]))f.gains")
    patch("sec?sec+' s':'FINAL 4'", "sec?sec+' s':'FINAL '+finals.length")
    patch("||a.rounds.at(-1).findIndex(x=>x.i===i)", "||(window.sdRoom?sdRoom.seat(i)-sdRoom.seat(j):0)||a.rounds.at(-1).findIndex(x=>x.i===i)")
    patch("ใช้ลำดับเข้า Final 4","ใช้ลำดับเข้ารอบรองชนะเลิศ")
    patch("if(!team(0).members.length)return select();chosen=", "if(!team(0).members.length)return cut('SPECTATOR',still(3,2)+'<h2>ค่ายของคุณไม่มีดาวรุ่งเหลือ</h2><p>รับชมต่อได้เลย สองค่ายที่เหลือเล่นต่อได้โดยไม่ต้องรอคุณ</p>',select,5);chosen=")
    # The single M6 wheel has no M8 multi-player "mine" collection.
    patch('(mine.length>1?36:39)*Math.sin(i*Math.PI/4)', '39*Math.sin(i*Math.PI/4)')
    # Finale: seed challenges by scene and make each four-key block cover all directions.
    patch("const arrows=['↑','→','↓','←'],seq=Array.from({length:h?8:4},(_,l)=>window.sdRoom?Math.floor(4*sdRoom.random('code'+f.i+'-'+l)):rnd(0,3)),spots=[2,2,4,4,4,8,8,8,8,8][i]", """const arrows=['↑','→','↓','←'],seq=[],spots=i<2?2:i<5?4:8
 let seed27=window.sdRoom?(sdRoom.random('final27-'+f.i)*4294967296)>>>0:Math.floor(Math.random()*4294967296)
 function random27(){seed27=(Math.imul(seed27,1664525)+1013904223)>>>0;return seed27/4294967296}
 function mix27(list){for(let x=list.length-1;x>0;x--){let y=Math.floor(random27()*(x+1));[list[x],list[y]]=[list[y],list[x]]}return list}
 for(let block=0;block<2;block++){
  let dirs=mix27([0,1,2,3])
  if(dirs[0]===seq.at(-1)||dirs.every((v,l)=>seq[seq.length-4+l]===v))dirs.push(dirs.shift())
  if(dirs[0]===seq.at(-1))dirs.push(dirs.shift())
  seq.push(...dirs.slice(0,h||!block?4:2))
 }
 const half27=i===2?9:7,phase27=random27()*6.28,center27=t=>50+Math.sin(phase27+t/(i===2?850:570))*29
 const blanks27=[3+Math.floor((window.sdRoom?sdRoom.random('blankA27'):f.blankA27??=(Math.random()))*3),9+Math.floor((window.sdRoom?sdRoom.random('blankB27'):f.blankB27??=(Math.random()))*4)]
 const trap27=ring&&blanks27.includes(i)""")
    patch("for(let i=0;i<10;i++)seq.push({type:'ring'", "for(let i=0;i<14;i++)seq.push({type:'ring'")
    patch("ring?2100-i*110","ring?1650-i*65")
    patch("ring?'THRONE　'+tag(i+1)+' / 10'", "ring?'THRONE　'+tag(i+1)+' / 14'")
    patch("9+Math.floor(i*4/10)","9+Math.floor(i*4/14)")
    patch("แตะ ⭐ ในวงของคุณพร้อมกัน · 10 ข้อ","แตะ ⭐ พร้อมกัน 14 ข้อ · ไม่มีดาวให้รอ 2 ข้อ")
    patch(" · แตะ ⭐ 10 ข้อ"," · แตะ ⭐ 14 ข้อ · ไม่มีดาวให้รอ 2 ข้อ")
    patch("  label='⭐'", "  label='แตะ ⭐ เท่านั้น · ไม่มีดาวให้รอ'")
    patch("target=window.sdRoom?Math.floor((spots||2)*sdRoom.random('ring'+f.i)):rnd(0,(spots||2)-1)", """target=trap27?-1:Math.floor(random27()*spots)
 const shift27=2*Math.PI*random27()
 function pop27(good,value){
  flash(good)
  const el=$('feedback8');el.textContent=value
  el.animate?.([{opacity:0,transform:'translateY(6px) scale(.7)'},{opacity:1,transform:'scale(1.3)',offset:.35},{opacity:1,transform:'translateY(-3px)'}],{duration:340})
 }""")
    patch('let a=l*2*Math.PI/spots;', 'let a=shift27+l*2*Math.PI/spots;')
    patch("answers[x]=good?2:0;flash(good)", "answers[x]=good?2:0;pop27(good,good?'+2':'ผิด · 0')")
    patch("manual(x)?(answers[x]||0)", "manual(x)?(answers[x]??(trap27?2:0))")
    patch("points=Math.min(10,points+.5);flash(true);live('p80','✦ '+Math.round(points*2)+' / 20 ✦');if(points===10){keys8=null;delay(commit,350)}","points=++n*.25;flash(true);live('p80','✦ '+n+' ครั้ง ✦ ');")
    patch("||ms-last<65||mode==='tap'&&points>=10","||mode!=='tap'&&ms-last<65")
    patch("Math.abs(rate(ms)-mid)<=12","Math.abs(rate(ms)-center27(ms))<=half27")
    patch("mid=rnd(15,85);live('target8',(mid-12)+'%','left');lock=ms+320","lock=ms+320")
    patch("if(streak===3)delay(commit,530)", "if(streak===3)live('feedback8','+10')")
    patch("+(mid-12)+'%;width:24%", "+(center27(0)-half27)+'%;width:'+(2*half27)+'%")
    patch("if(mode==='bar')live('bar8cursor',rate(ms)+'%','left')","if(mode==='bar'){live('target8',(center27(ms)-half27)+'%','left');live('bar8cursor',rate(ms)+'%','left')}")
    patch("let good=found.includes(id);flash(good);points=cap(points+(good?1.25:-1),0,10)", "let good=found.includes(id),before=points;points=cap(points+(good?1.25:-1),0,10);pop27(good,(good?'+':'')+(points-before))")
    patch("found=shuffle8(Array.from({length:16},(_,l)=>l)).slice(0,8)", "found=mix27(Array.from({length:16},(_,l)=>l)).slice(0,8),cells27=mix27(Array.from({length:16},(_,l)=>l))")
    patch("12+l%4*25", "12+cells27[l]%4*25")
    patch("13+(l>>2)*24","13+(cells27[l]>>2)*24")
    patch("},555)\n  }\n  show()", "},h?370:450)\n  }\n  show()")
    patch("delay(show,185)", "delay(show,130)")
    patch("keys8=(id)=>hit(id)","""keys8=(id)=>hit(id)
 // A spectator can wait quietly for the answering Director from the first frame.
 if(code&&window.sdRoom&&!livePlayer&&!sdRoom.bot(owner(j))){
  loop(()=>{const left=Math.max(0,duration-clock());live('timer8',left*100/duration+'%','width');live('left118',left?'กำลังตอบ · '+Math.ceil(left/1000)+' วิ':'รอผลคำตอบ');return left>0})
  return commit()
 }""")
    patch("finished=true;keys8=null", """finished=true;keys8=null
  if(ring)for(const x of mine)if(answers[x]==null)pop27(trap27,trap27?'+2':'พลาด · 0')""")
    patch("  next()\n }\n function hit(id,auto=false)", "  if(ring)return delay(next,220)\n  next()\n }\n function hit(id,auto=false)")
    patch("  let ms=clock()\n  if(ms>=duration){commit();return false}", "  let ms=clock()\n  if(finished)return false\n  if(ms>=duration){commit();return false}")
    patch("return a.length?a.reduce((v,x)=>v+Number(x.score),0):null","return a.length?Math.max(...a.map(x=>Number(x.score))):null")
    patch("return f.order.map(j=>{\n  let pre=", """const peak27=Math.max(0,...f.order.map(j=>f.gains[j].reduce((a,b)=>a+b,0)))
 return f.order.map(j=>{
  let pre=""")
    patch("*40/(count||1)", "*30/(count||1)")
    patch("return {j,raw:raw[j],pre,last,sum:pre+.6*last}", "const finale=peak27?70*last/peak27:0;return {j,raw:raw[j],pre,last,finale,sum:pre+finale}")
    patch("M01–07 · 40%',pre,40)+meter120('M08 · 60%',last*.6,60)", "M01–07 · 30%',pre,30)+meter120('M08 · 70%',sum-pre,70)")
    patch("วิธีคิดคะแนน · 40% + 60%", "วิธีคิดคะแนน · 30% + 70%")
    patch("แต่ละด่าน M01–07 เทียบกับคะแนนสูงสุด", "ใช้ผลงานดีที่สุดของแต่ละคนใน M01–07 เทียบกับคะแนนสูงสุด")
    patch("M08 เต็ม 100 คูณ 0.6", "M08 รวมคะแนนทั้งสามเกมแล้วหารด้วยคะแนนรวมที่สูงที่สุดในรอบชิง คูณ 70")
    # M2 has its own embedded document, clock and progress bar.
    after("function mwBuild(i){\n let doc=mwIds[i].map(n=>mwLines[n]).join('\\n').replace(/@mw(\\d+)@/g,(_,k)=>mwPics[k])", """
 if(i===0)doc=doc.replace('fitDeadline6=Date.now()+90000','fitDeadline6=Date.now()+150000').replaceAll('fitLast6=91','fitLast6=151').replace('remaining/900)','remaining/1500)').replace('id="fitTime6">90 s','id="fitTime6">150 s').replace('rewards:[36000,30000,24000]','rewards:[54000,36000,27000]')
 if(i===1)doc=doc.replace('"prize0": 36000, "prize1": 30000, "prize2": 24000','"prize0": 54000, "prize1": 36000, "prize2": 27000')
 """)
    patch("memory124=[2000,2200,2400,2400]", "memory124=[3000,3000,3000,4000]")
    patch("ดูทั้งแถว 2–3 วิ","ดูทั้งแถว 3 วิ · 10 ตัว 4 วิ")
    patch("practice:120,take:80,board:10","practice:120,take:95,board:10")
    patch("open:at+memory,beat:memory/seq.length","open:at+memory+300,beat:memory/seq.length")
    after("if($('row123').innerHTML!==row)$('row123').innerHTML=row", """
 const opacity27=demo?Math.min(1,(x.open-t)/300):1
 $('row123').style.opacity=String(opacity27)""")
    # Quotes travel as Unicode code points, rendered exclusively by sdQuote.
    patch("function beginBlack54(){", """function pack27(s){return Array.from((s||'').slice(0,120),v=>v.codePointAt(0))}
function unpack27(a){return Array.isArray(a)?a.slice(0,120).filter(n=>Number.isInteger(n)&&n>=0&&n<=1114111).map(n=>String.fromCodePoint(n)).join(''):''}
function pause27(no,go){
 if(!window.sdRoom)return go()
 if(!sdRoom.waiting())sdRoom.group('break'+no,[true,true,true],()=>go())
}
function need27(i){return Math.min(campaignNo54()===4?2:1,allowed9(i).length)}
function sent27(b,i){return b.nominees.filter(n=>n.ti===i).length>=need27(i)}
function free27(i){return allowed9(i).filter(p=>!G.black54.nominees.some(n=>n.id===p.id))}
function beginBlack54(){""")
    patch("losers:rs.slice(1).map(r=>r.teamIndex),nominees:[],phase:'prep',deadline:Date.now()+60000", "losers:rs.slice(1).map(r=>r.teamIndex).filter(i=>need27(i)),nominees:[],phase:campaignNo54()===4?'brief27':'prep',deadline:Date.now()+(campaignNo54()===4?7000:60000)")
    patch("function autoNom54(ti){let p=lowest59(allowed9(ti)", "function autoNom54(ti){let p=lowest59(free27(ti)")
    patch("||b.nominees.some(x=>x.ti===0))return;let p=allowed9(0).find", "||sent27(b,0))return;let p=free27(0).find")
    patch("brief:blackBrief54,...(sdGet(b)?{quote79:sdGet(b)}:{})});save();blackView54()", "brief:blackBrief54,quote79:sdGet(b)});sdNotes.delete(b);blackPick54=null;blackBrief54=0;save();blackView54()")
    patch("if(b.phase==='prep'){let changed=false;", "if(b.phase==='brief27'){if(!left)blackPhase54('prep',75);return}if(b.phase==='prep'){let changed=false;")
    patch("if(!b.nominees.some(x=>x.ti===ti)&&(left===0", "while(!sent27(b,ti)&&(left===0")
    patch("b.nominees.push(autoNom54(ti));changed=true","let n=autoNom54(ti);if(!ti&&sdGet(b)){n.quote79=sdGet(b);sdNotes.delete(b)}b.nominees.push(n);changed=true")
    patch("if(b.nominees.length===b.losers.length){","if(b.losers.every(i=>sent27(b,i))){")
    patch("const n=b.nominees.find(x=>x.ti===i);return n?[n.id,n.brief]:null", "return b.nominees.filter(n=>n.ti===i).map(n=>[n.id,n.brief,pack27(n.quote79)])")
    patch("b.nominees=b.losers.map(ti=>({ti,id:xs[ti][0],brief:xs[ti][1]}))","b.nominees=b.losers.flatMap(ti=>{let a=xs[ti];return (Array.isArray(a[0])?a:[a]).map(([id,brief,q])=>({ti,id,brief,quote79:unpack27(q)}))})")
    patch("if(b.phase==='prep'){let own=b.losers.includes(0),sent=b.nominees.some(x=>x.ti===0);if(!allowed9(0).some(p=>p.id===blackPick54))blackPick54=allowed9(0)[0]?.id;", """if(b.phase==='brief27'){
 content=`<div class="host125"><div role="img" aria-label="พิธีกร" style="background-image:url(${Film66.host126})"></div><small>THE STAR COUNCIL · MISSION 04</small><h2>สองค่ายที่แพ้ ส่งดาวรุ่งค่ายละ 2 คน</h2><p>จากทั้ง 4 คน Director ผู้ชนะเลือกออกได้เพียง 1 คน ที่เหลือจะกลับค่ายครับ</p>${clock}</div>`
 }else if(b.phase==='prep'){let own=b.losers.includes(0),sent=sent27(b,0);if(!free27(0).some(p=>p.id===blackPick54))blackPick54=free27(0)[0]?.id;""")
    patch("เลือกสมาชิก 1 คน และบรีฟสิ่งที่จะพูดกับเมเทอร์ผู้ชนะ","เลือกตัวแทนทีละคนและยืนยันบทพูด · คนที่ '+(1+b.nominees.filter(n=>!n.ti).length)+' / '+need27(0)+'")
    patch("b.nominees.some(x=>x.ti===i)?'✓ ส่งตัวแทนแล้ว'", "sent27(b,i)?'✓ ส่งตัวแทนครบแล้ว'")
    patch("contestant54(p,0,!allowed9(0).includes(p)?", """contestant54(p,0,b.nominees.some(n=>n.id===p.id)?'<b>✓ ยืนยันแล้ว</b>':!allowed9(0).includes(p)?""")
    patch('onclick="lockNom54()">ยืนยันส่ง','onclick="lockNom54()">ยืนยันบทพูดและส่ง')
    patch("ก่อนเปิดประวัติและค่าสถานะของทั้งสองคน","ก่อนเปิดประวัติและค่าสถานะของทุกคน")
    patch("s.teams.map((t,i)=>f.nom[i]??(f.rank[0]!==i?fallback(i):null)),xs=>{f.nom=xs;phase(k,true)}", """s.teams.map((t,i)=>[f.nom[i]??(f.rank[0]!==i?fallback(i):null),f.lines38?.[i]||0,pack27(f.quotes79?.[i]||(!i?sdGet(f):''))]),xs=>{
 const a=xs.map(v=>Array.isArray(v)?v:[v,0,[]]);f.nom=a.map(v=>v[0]);f.lines38=a.map(v=>v[1]);f.quotes79=a.map(v=>unpack27(v[2]));phase(k,true)}""")
    patch("ok?'ยืนยันส่ง '+esc(p.n)+' เข้าห้องดำ'", "ok?'ยืนยันบทพูดและส่ง '+esc(p.n)+' เข้าสภา'")
    patch("a.nom.filter(x=>x.i===i).map(x=>x.id)),xs=>{a.nom=eligible().filter(x=>xs[x.i].includes(x.id));throne(true)}", """a.nom.filter(x=>x.i===i).map(x=>[x.id,i?0:a.brief58||0,pack27(i?'':sdGet(a))])),xs=>{
 a.nom=eligible().filter(x=>{const v=xs[x.i].find(y=>(Array.isArray(y)?y[0]:y)===x.id);if(v==null)return false
 if(Array.isArray(v)){x.brief=v[1];x.quote79=unpack27(v[2])}return true});throne(true)}""")
    patch("x.brief=x.i?j:(a.brief58||0);if(!x.i&&sdGet(a))", "if(!shared)x.brief=x.i?j:(a.brief58||0);if(!shared&&!x.i&&sdGet(a))")
    patch('onclick="Battle57.next()">ยืนยันส่งเข้าห้องดำ','onclick="Battle57.next()">ยืนยันบทพูดและส่งเข้าสภา')
    # Manual intermission after each council.
    patch("if(!left)nextTraining54()", "return")
    patch("if(b.phase==='survivor'&&b.deadline<=Date.now()&&!online8()){nextTraining54();return}", "if(b.phase==='survivor')return;")
    patch("||G.black54.deadline>Date.now())return;stopBlack54()", ")return;stopBlack54()")
    patch('<div class="auto19">ทุกทีมกลับ Academy อัตโนมัติใน ${clock} s<progress id="return19" max="20000" value="${Math.max(0,b.deadline-Date.now())}"></progress></div>', """<button class="gold" style="width:100%" onclick="pause27(campaignNo54(),nextTraining54)">พร้อมไป STAR ACADEMY ›</button>""")
    patch("if(G.stage==='pending3'&&G.film?.phase==='final')return [G.film,'academy4',20,Zero50.after]", "if(G.stage==='pending3'&&G.film?.phase==='final')return")
    patch('onclick="Zero50.after()"','onclick="pause27(3,Zero50.after)"')
    patch("btn('ไป Academy · Semi Final','next()'),20,Film66.academy", "btn('พร้อมไป STAR ACADEMY','next()'),0,()=>pause27(5,Film66.academy)")
    patch("screen('return','<section class=\"blackHero54\">'+reveal22(teams()[a.winner])", "screen('return','<section class=\"blackHero54\">'+reveal22(teams()[a.winner])".replace('blackHero54','blackHero54 return27'))
    patch("</div></div></section>',20,end)","</div></div></section>'+btn('ดูผลสรุป','next()'),0,end)")
    patch('<section class="b57" data-view="${k}">','<section class="b57 ${k===\'door\'?\'blackRoom54 door27\':\'\'}" data-view="${k}">')
    patch("first?6:0,()=>'<div class=\"title93", "0,()=>'<div class=\"title93")
    patch("()=>Semi113.begin())+' '", "()=>pause27(6,()=>Semi113.begin()))+' '")
    patch("lastWords57[(b.nominees[0].id+b.nominees.indexOf(n))%lastWords57.length]", "sdQuote(n.quote79||Zero50.lines()[n.brief]?.[1]||lastWords57[0])")
    patch('<button id="cut57${x.id}"', '<blockquote>“${sdQuote(x.quote79||lines58[(x.brief??0)%lines58.length][1])}”</blockquote><button id="cut57${x.id}"')
    # A sixth battle can finish tied 2-2-2. Free every surviving model for sudden death.
    patch('done=a.wins.includes(3)||a.rounds.length===6','done=a.wins.some(n=>n>=3)')
    after('function available(i,extra=[]){', "\n if(b().rounds.length>=6)return teams()[i].members.slice()")
    patch("หากครบ 6 รอบแต้มเสมอ จะเทียบค่าเฉลี่ยคะแนนรายคน คะแนนเดี่ยวสูงสุด แล้วจึงดูผลรอบล่าสุด","ใครถึง 3 แต้มก่อนชนะ ถ้าเสมอ 2–2–2 เปิดรอบตัดสิน เลือกใครก็ได้ในค่าย แม้เพิ่งลงแข่ง")
    patch('ชนะ 3 รอบก่อน เข้าสู่ไฟนอล','ค่ายแรกที่ได้ 3 แต้มชนะ')
    patch("Battle 0${r+1} · ${p?", "${r>=6?'รอบตัดสิน 2–2–2 · เลือกได้ทุกคน':'Battle 0'+(r+1)} · ${p?")
    patch("${a.wins[i]<3?'<p>ตัดสินด้วยคะแนนรายบุคคลเมื่อครบ 6 รอบ</p>':''}", "${a.rounds.length===7?'<p>ผู้ชนะรอบตัดสิน</p>':''}")
    patch("done?'ประกาศผู้ชนะ':'เลือกคนรอบถัดไป'", "done?'ประกาศผู้ชนะ':a.rounds.length===6?'รอบตัดสิน · ส่งใครก็ได้':'เลือกคนรอบถัดไป'")
    # A single ledger per season prevents duplicate awards on reload.
    patch('function collect54(data){', """function reward27(no,results){
 const ledger=G.rewards27??={}
 if(ledger[no])return ledger[no]
 const funds=G.teams.map(()=>0)
 for(const [i,r] of results.entries()){
  const team=G.teams[r.teamIndex]
  if(!team||team.eliminated||!team.members.length)continue
  r.reward=[54000,36000,27000][i]||0
  funds[r.teamIndex]=r.reward;team.fund=(team.fund||0)+r.reward
 }
 ledger[no]=funds
 return funds
}
function payline27(no){
 return '<div class="pay27">'+G.teams.map((t,i)=>({t,v:G.rewards27?.[no]?.[i]||0})).filter(x=>x.v).sort((a,b)=>b.v-a.v).map(({t,v})=>'<span style="color:'+COLORS[t.colorIndex]+'">'+esc(t.name)+' +'+cash(v)+' G</span>').join('')+'</div>'
}
function collect54(data){""")
    patch('t.fund+=r.reward||0;', '')
    patch("G.results=results;G.history54.push({no,results});", "reward27(no,results);G.results=results;G.history54.push({no,results});")
    patch("reward:0}))}];phase('third')", "reward:0}))}];reward27(3,G.history54.at(-1).results);phase('third')")
    patch("สรุปผลและ Safe Zone'}</h2>", "สรุปผลและ Safe Zone'}</h2>${payline27(3)}")
    patch("delete G.black54;beginBlack54()", "reward27(4,G.results);delete G.black54;beginBlack54()")
    patch("ที่เหลือจะกลับค่ายครับ</p>${clock}", "ที่เหลือจะกลับค่ายครับ</p>${payline27(4)}${clock}")
    after("G.history54=[...(G.history54||[]).filter(h=>h.no!==5),{no:5,results:G.results}]", ";reward27(5,G.results)")
    patch("points()+'<h2>อันดับรายบุคคล · คะแนนดีที่สุด", "points()+payline27(5)+'<h2>อันดับรายบุคคล · คะแนนดีที่สุด")
    after('champ=rank[0].i\n', """ const results27=[...new Set(rank.map(x=>x.i))].map((teamIndex,k)=>({teamIndex,rank:k+1,name:team(teamIndex).name,total:best(rank.find(x=>x.i===teamIndex)),shots:rank.filter(x=>x.i===teamIndex&&best(x)>=0).map(x=>({id:x.p.id,talent:x.p.n,score:best(x)}))}))
 reward27(6,results27)
 g.history54=[...(g.history54||[]).filter(h=>h.no!==6),{no:6,results:results27}]
 save()
""")
    patch("()=>remaining().length?chooseFrom(champ,remaining(),wild,true):wild(),15,'win'", """()=>page('MISSION 06　/　CHAMPION',6,()=>'<section class="champ27" style="--team:'+color(champ)+'"><div class="hosts27">'+still(3,2)+'</div><h2>“ดาวที่ทำให้เราทั้งสามเชื่อในความรักคืนนี้คือ '+esc(rank[0].p.n)+'”</h2><div class="pair27"><figure>'+mentor(champ)+'<figcaption>Director · '+name(champ)+'</figcaption></figure><figure>'+face(rank[0].p)+'<figcaption>'+esc(rank[0].p.n)+' · '+best(rank[0])+' คะแนน</figcaption></figure></div>'+payline27(6)+'</section>',()=>remaining().length?chooseFrom(champ,remaining(),wild,true):wild(),'win'),15,'win'""")
    patch("ฝึกเพิ่ม</p>'+mode()+row(choice)+panel+guide", """ฝึกเพิ่ม</p>'+mode()+row(choice)+panel+(i!=null&&G.rewards27?.[6]?.[i]&&!s.spent27?.[i]?btn('ใช้รางวัล M06 '+cash(G.rewards27[6][i])+' G เพิ่ม '+(G.rewards27[6][i]/9000)+' TP',()=>{
    const v=G.rewards27[6][i];if(s.spent27?.[i]||teams[i].fund<v||Date.now()>=s.end)return
    ;(s.spent27??={})[i]=true;teams[i].fund-=v;s.points[i]+=v/9000;save();training(true)
   },'prime113'):'')+guide""")
    patch("let grace=cap(.12+(.65*mix(4)+.35*mix(5)-60)*.006,.03,.4)", "let grace=cap(.12+(.65*mix(4)+.35*mix(5)-60)*.006,.03,.4)+.08")
    patch("if(ms>=(h?15000:ai))", "if(Math.abs(ms-10000)<=t.grace*1000)live('tap113','#168453','background');else live('tap113','','background');if(ms>=(h?15000:ai))")
    # Shared styles are injected with V128 to include both preview and online.
    patch('</style><header>', """
#app .door27{position:fixed;inset:0;z-index:9999;box-sizing:border-box;overflow:auto;max-width:none;width:100%;height:100dvh;padding:env(safe-area-inset-top) 8px env(safe-area-inset-bottom);background:radial-gradient(ellipse at bottom,#561525,#090615 73%);display:grid;align-content:center}
#app .door27 #door57{width:min(86vw,47dvh,580px);max-height:76dvh;margin:auto}
#app .door27 h1{font-size:clamp(16px,3vh,32px);margin:5px}
.pay27,.pair27{display:flex;justify-content:center;gap:10px;flex-wrap:wrap;margin:12px auto;font-weight:700}
.pay27 span{padding:8px 12px;border-radius:12px;background:#100c20}
.champ27{max-width:900px;margin:auto;text-align:center;background:radial-gradient(ellipse at center,#6b492f66,transparent)}
.champ27 .hosts27{height:min(24svh,215px);overflow:hidden;display:grid;place-content:center;grid-template-columns:min(90%,420px)}
.champ27 .pair27 figure{width:42%;margin:0;color:var(--team)}
#app .champ27 figure img{width:100%;height:min(30svh,320px);object-fit:cover;object-position:50% 22%;border:2px solid #ffd480;border-radius:18px;box-shadow:0 0 24px #e9ae4966}
#feedback8{display:inline-block}
</style><header>""")
    # Keep active saves aligned when a ten-question V2.6 throne sequence has already finished.
    patch('s.last8={order,i:0,judge:', 's.last8={order,v27:true,i:0,judge:')
    after("const throne=seq.length", """
 if(!f.v27){
  const start=throne+1,rings=ids.length===3?3:1
  if(f.i>=start)f.i+=4*Math.min(rings,Math.floor((f.i-start)/10))
  f.v27=true
 }""")
    patch("sdRoom.group('show'+f.i", "sdRoom.group('shownew'+f.i")
    patch("for(let i of losers)if(rest.some(x=>x.i===i)", "for(let i of losers.sort((i,j)=>window.sdRoom?sdRoom.seat(i)-sdRoom.seat(j):i-j))if(rest.some(x=>x.i===i)")
    patch("r.results.find(q=>q.teamIndex===i).shots=roster.flatMap((p,j)=>rec.points[j]?[{talent:p.n,score:rec.points[j],round:f.picks[i]+1,pose:'MY LIPS',success:true}]:[])", """r.results.find(q=>q.teamIndex===i).shots=roster.flatMap((p,j)=>{
  const best=Math.max(0,...f.records[i].map(x=>x.points[j]||0))
  return best?[{id:p.id,talent:p.n,score:best,round:f.records[i].findIndex(x=>x.points[j]===best)+1,pose:'MY LIPS',success:true}]:[]
 })""")
    patch("score:scores.length&&scores.length===shots.length?+sum(scores).toFixed(2):null", "score:scores.length?Math.max(...scores):null")
    patch("สองค่ายที่แพ้ ส่งดาวรุ่งค่ายละ 2 คน</h2><p>จากทั้ง 4 คน Director ผู้ชนะเลือกออกได้เพียง 1 คน ที่เหลือจะกลับค่ายครับ", """สองค่ายที่แพ้ ส่งดาวรุ่งค่ายละ 2 คน</h2><p>${b.losers.every(i=>need27(i)===2)&&b.losers.length===2?'จากทั้ง 4 คน':'ค่ายที่เหลือคนเดียวส่งได้ 1 คน'} Director ผู้ชนะเลือกออกได้เพียง 1 คน ที่เหลือจะกลับค่ายครับ""")
    patch("a=b();for(let x of eligible())if(!x.i&&a.nom.length", "a=b();if(!shared)for(let x of eligible())if(!x.i&&a.nom.length")
    patch('id="feedback8"', 'id="feedback8" aria-live="polite"')
    patch('#feedback8{display:inline-block}',"""#feedback8{display:inline-block}
#app .sf113 .formula8{gap:clamp(2px,.85vw,6px);max-width:100%}
#app .sf113 .formula8 i{min-width:0;padding:0;line-height:1.05;box-sizing:border-box}
#app .sf113 #target8{transition:none}""")
    patch("G.filmReset24&&k==='take'","k==='take'")
    patch("unlock45();a.k='live';a.wall=Date.now();a.pending=null;save();view()", """unlock45()
 const launch29=()=>{a.k='live';a.wall=Date.now();a.pending=null;save();view()}
 if(window.sdRoom&&!a.solo&&a.k==='choose')return sdRoom.group('zerostart'+a.r,[1,1,1],launch29)
 launch29()""")
    after("if(i===0)doc=doc.replace('fitDeadline6=Date.now()+90000','fitDeadline6=Date.now()+150000')", """
 .replace('function countdown3(){', "function countdown3(shared29=false){if(!shared29&&!tutorial&&host7.sdRoom){counting3=true;document.getElementById('walk').disabled=true;return host7.sdRoom.group('walkstart'+round,[1,1,1],()=>countdown3(true))}")
 .replace('progress7("score");tone(720,.4);', `if(host7.sdRoom&&!tutorial){
    let all=[records,...rivals]
    return host7.sdRoom.group('walkscore'+round,all.map(rows=>{let {m,perfect,raw,wow,score,pose}=rows.at(-1);return {m,perfect,raw,wow,score,pose}}),xs=>{
     xs.forEach((row,i)=>{all[i][round]={...row,round:round+1,name:teams7[i].members[row.m].n??teams7[i].members[row.m].name}})
     showScore29(records[round])
    })
   }
   showScore29(r)
 }
 function showScore29(r){let p=plan[round],pose=r.pose;progress7("score");tone(720,.4);`)
 .replace('all[a].map(r=>r.score))||a-b','all[a].map(r=>r.score))||(host7.sdRoom?host7.sdRoom.seat(a)-host7.sdRoom.seat(b):a-b)')
 """)
    patch("function gown13(w,k){", """function gown13(w,k){
 if(w.pictures29?.[k+1])return w.pictures29[k+1]
 if(w.pictures29?.[0])return w.pictures29[0]""")
    patch('function setupPage(){', """let images29=Array(5).fill(null),loading29=0
function readyPics29(){if(!loading29)return true;alert('กรุณารอให้รูปโหลดเสร็จ');return false}
function pictureFields29(){
 images29=Array(5).fill(null)
 return '<section><h3>รูป Director · สูงสุด 5 รูป</h3><p>รูปแรกใช้ระหว่างเล่น อีก 4 รูปใช้ตอนเข้าห้องตัดสินตามจำนวนครั้งที่ชนะ ผู้เล่นในห้องจะเห็นรูปที่เลือก</p><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(96px,1fr));gap:8px">'+images29.map((_,i)=>`<div style="text-align:center"><label style="cursor:pointer;display:block">${i?'ชนะ '+i+' ครั้ง':'รูปทั่วไป'}<div id="slot29${i}" style="border:1px dashed #ceac73;border-radius:10px;aspect-ratio:4/5;display:grid;place-items:center;background-size:cover;background-position:center;font-size:24px">＋</div><input style="width:100%;font-size:11px" type="file" accept="image/jpeg,image/png,image/webp" onchange="readPic29(this,${i})"></label><button type="button" onclick="clearPic29(this.parentNode.querySelector('input'),${i})">ลบ</button></div>`).join('')+'</div></section>'
}
function clearPic29(input,i){
 input.value='';images29[i]=null
 const slot=$('slot29'+i);slot.style.backgroundImage='';slot.textContent='＋'
}
async function readPic29(input,i){
 const file=input.files[0],set=images29
 if(!file)return
 loading29++
 const url=URL.createObjectURL(file)
 try{
  if(!['image/jpeg','image/png','image/webp'].includes(file.type)||file.size>15000000)throw Error()
  const img=new Image();img.src=url;await img.decode()
  const c=document.createElement('canvas'),scale=Math.min(1,512/Math.max(img.width,img.height))
  c.width=Math.max(1,Math.round(img.width*scale));c.height=Math.max(1,Math.round(img.height*scale))
  c.getContext('2d').drawImage(img,0,0,c.width,c.height)
  const value=c.toDataURL('image/jpeg',.82)
  if(value.length>270000)throw Error()
  if(set!==images29||input.files[0]!==file)return
  images29[i]=value
  const slot=$('slot29'+i);slot.style.backgroundImage='url('+value+')';slot.textContent=''
 }catch{if(set===images29&&input.files[0]===file){clearPic29(input,i);alert('กรุณาเลือกรูป JPG, PNG หรือ WebP ไม่เกิน 15 MB')}}
 finally{URL.revokeObjectURL(url);loading29--}
}
function setupPage(){""")
    patch('<label>หรืออัปโหลดรูปของคุณ<input type="file" accept="image/png,image/jpeg,image/webp" onchange="uploadAvatar(this)"></label>', '${pictureFields29()}')
    patch("function startSeason(){let n=", "function startSeason(){if(!readyPics29())return;let n=")
    patch("name:n,profile,avatar:draft.avatar,colorIndex:", "name:n,profile,avatar:images29[0]||draft.avatar,colorIndex:")
    patch("avatar:i?avatarArt(ids13[i-1]):draft.avatar", "pictures29:i?[]:images29.slice(),avatar:i?avatarArt(ids13[i-1]):images29[0]||draft.avatar")
    patch("if(ring)for(const x of (j==null?f.order:[j]))f.gains", """const before29=f.gains.map(row=>row.slice())
  if(ring)for(const x of (j==null?f.order:[j]))f.gains""")
    patch("if(window.sdRoom&&(code||(ring?i===13:i===5)))return sdRoom.group('shownew'+f.i,teams.map(()=>f.gains),xs=>{", """const details=f.details29??=stars.map(()=>[[],[],[]])
  const part=code?0:ring?1:2
  for(const x of (j==null?f.order:[j]))details[x][part][code?h:i]=f.gains[x][part]-before29[x][part]
  if(window.sdRoom&&(code||(ring?i===13:i===5)))return sdRoom.group('shownew'+f.i,teams.map(()=>f.gains.map((row,x)=>[...row,details[x]])),xs=>{""")
    patch("for(const x of f.order)f.gains[x]=xs[owner(x)][x];next()", """for(const x of f.order){let row=xs[owner(x)][x];f.gains[x]=row.slice(0,3);if(row[3])details[x]=row[3]}next()""")
    patch("+'　·　โชว์ '+f.gains[j][2]+'</small></section>'", """+'　·　โชว์ '+fmt(f.gains[j][2])+'</small><details style="overflow-wrap:anywhere"><summary>แจกแจงคะแนน Mission 08 · '+fmt(last)+' คะแนน</summary>'+['สัมภาษณ์','เก็บดาว','โชว์'].map((label,k)=>'<p>'+label+' · '+(f.details29?.[j]?.[k]?.map(v=>fmt(v??0)).join(' + ')||'ยอดรวม')+' = '+fmt(f.gains[j][k])+'</p>').join('')+'<p>คะแนนรอบชิง '+fmt(last)+(list.some(x=>x.last>0)?' ÷ '+fmt(Math.max(...list.map(x=>x.last)))+' × 70 = '+fmt(sum-pre):' · ไม่มีคะแนน')+'</p><b>รวม '+fmt(pre)+' + '+fmt(sum-pre)+' = '+fmt(sum)+'</b></details></section>'""")
    return doc

def wardrobe(db,s,seat,b,t):
    r=b.get('round')
    owners=b.get('owners')
    if not (s.get('live128') and s['k']=='native128' and type(r)==int and r in (0,1) and isinstance(owners,list) and len(owners)==3 and all(type(x)==int and x in range(3) for x in owners)):
        raise ValueError('ข้อมูลการเลือกไม่ถูกต้อง')
    db.execute('CREATE TABLE IF NOT EXISTS wardrobe128(room TEXT,collection INTEGER,owners TEXT,gear TEXT,opens INTEGER,PRIMARY KEY(room,collection))')
    key=(s['code']+(':late25' if s['code']=='E7DC05' and b.get('late25') is True else ''),r)
    db.execute('INSERT OR IGNORE INTO wardrobe128 VALUES(?,?,?,?,?)',(*key,json.dumps(owners),'[null,null,null,null]',t+3000))
    who,old,start=db.execute('SELECT owners,gear,opens FROM wardrobe128 WHERE room=? AND collection=?',key).fetchone()
    owners=json.loads(who)
    g=json.loads(old)
    j,k=b.get('model'),b.get('item')
    def free():return [v for v in range(4) if v not in g]
    if start<=t<start+15000 and type(j)==int and j in range(3) and owners[j]==seat and type(k)==int and k in free() and g[j] is None:
        g[j]=k
    for i,owner in enumerate(owners):
        if g[i] is None and (t>=start+15000 or s['p'][owner].get('bot') and t>=start+2200+i*420):
            g[i]=free()[0]
    if None not in g[:3] and g[3] is None:g[3]=free()[0]
    if json.dumps(g)!=old:db.execute('UPDATE wardrobe128 SET gear=? WHERE room=? AND collection=?',(json.dumps(g),*key))
    return dict(gear=g,now=t,opens=start)
