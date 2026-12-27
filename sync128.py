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
    late=b.get('late25') is True
    if late:
        if not re.fullmatch(r'(restartheart|coaching6|academy6|cast|hearttake|heart|finalist|boost|coach|readylook|order|stride|pose|introfinal|show)[0-9]*',key):raise ValueError('invalid phase')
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
    return dict(arrived=[r[0] for r in rows],count=n,now=t,release=(rows[-1][2] if rows else t)+900,values={i:json.loads(v) for i,v,_ in rows} if ready else None)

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
  if(window.sdRoom)return sdRoom.group('show'+f.i,teams.map(()=>f.gains),xs=>{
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
