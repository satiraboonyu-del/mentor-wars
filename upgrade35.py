from pathlib import Path
import re
root=Path(__file__).parent
def upgrade(s):
    def p(a,b):
        nonlocal s
        if a not in s:raise ValueError(a[:110])
        s=s.replace(a,b,1)
    # M5: use THE STAR COUNCIL door (same component and layout as M1–4).
    p("['door','wait'].includes(k)?'blackRoom54 door27':''","['door','wait','throneWait35'].includes(k)?'blackRoom54 door27 council35':''")
    p("<b>05　/　RUNWAY BATTLE</b><span id=\"timer57\"></span>","<b>${['door','wait','throneWait35','judge','spell'].includes(k)?'05　/　THE STAR COUNCIL':'05　/　RUNWAY BATTLE'}</b><span id=\"timer57\"></span>")
    p("if(n<=0){if(k==='judge')b().cut=[];next()}","if(n<=0){next()}")
    p("function throne(shared=false){", """function waitingDoor35(text){
      const a=b(),own=(a.nom||[]).filter(x=>!x.i)
      return '<section class="blackHero54 councilDoor35"><small>MISSION 05　/　THE STAR COUNCIL</small><h2>'+text+'</h2>'+doorWait45()+'<p id="councilWait35" role="status">รอผลจาก Director ผู้ชนะ</p><div class="quotes35">'+own.map(x=>x.quote79?'<blockquote>“'+sdQuote(x.quote79)+'”</blockquote>':'').join('')+'</div></section>'
    }
    function maxCut35(a){return Math.max(0,Math.min(2,a.nom.length-1))}
    function validateCut35(a,values){
      const accepted=[...new Set(Array.isArray(values)?values:[])].filter(id=>a.nom.some(x=>x.id===id)).slice(0,maxCut35(a))
      return accepted.length||!maxCut35(a)?accepted:[lowest59(a.nom,x=>x.score)[0].id]
    }
    function throne(shared=false){""")
    p("screen('throne',a.winner?'<h2>ห้องดำ · รอคำตัดสิน</h2>'+entrance58():film14","screen(a.winner?'throneWait35':'throne',a.winner?waitingDoor35('รอคำตัดสิน'):film14")
    p("throne:'throne',plea:'pleas'","throne:'throne',throneWait35:'throne',plea:'pleas'")
    # Keep wait screen in place during verdict and buff synchronization. Human winner chooses; AI auto-picks a single nominee.
    p("let a=b();a.cut=[];let n=a.nom.length-1\n if(a.winner){a.cut=lowest59(a.nom,x=>x.score).slice(0,n).map(x=>x.id);let chosen=a.nom.filter(x=>!x.i);return screen('wait',doorWait45()+'<p>เมนเทอร์ผู้ชนะกำลังตัดสิน</p>'+chosen.map(x=>`<p>${esc(member(0,x.id).n)} · “${sdQuote(x.quote79||lines58[x.brief][1])}”</p>`).join(''),7,decide)}","""let a=b();a.cut=Array.isArray(a.cut)?a.cut:[];let n=maxCut35(a)
 if(!n)return end()
 if(a.winner){
  a.cut=[lowest59(a.nom,x=>x.score)[0].id]
  screen('wait',waitingDoor35('รอคำตัดสิน'),window.sdRoom?0:6,decide)
  if(window.sdRoom)decide()
  return
 }""")
    p('เลือกออก 1–${n} คน · ต้องเลือกอย่างน้อย 1 คน','เลือกออก 1${n===2?\'–2\':\'\'} คน · ต้องเลือกอย่างน้อย 1 คน')
    p('หมดเวลา ระบบเลือกคนคะแนนต่ำสุด 1 คน · คะแนนเท่ากันจะสุ่ม','เลือก 1 คน หรือใช้สิทธิ์เพิ่มอีก 1 คนได้หากมีผู้ถูกเสนอชื่อ 3 คน · เมื่อหมดเวลาใช้รายชื่อที่เลือกไว้ หากยังไม่ได้เลือกจะตัดคนคะแนนต่ำสุด 1 คน')
    p('id="confirm57" class="gold" disabled onclick="Battle57.next()">ยืนยัน STAR FALL', '''id="confirm57" class="gold" ${a.cut.length?'':'disabled'} onclick="Battle57.next()">ยืนยัน STAR FALL''')
    p('id="cut57${x.id}" onclick="Battle57.cut(${x.id})">เลือกคัดออก', '''id="cut57${x.id}" aria-pressed="${a.cut.includes(x.id)}" onclick="Battle57.cut(${x.id})">${a.cut.includes(x.id)?'✕ คัดออก · กดยกเลิก':'เลือกคัดออก'}''')
    p("el.setAttribute('aria-pressed',a.cut.includes(id));$('confirm57').disabled=a.cut.length<1}","el.setAttribute('aria-pressed',a.cut.includes(id));$('confirm57').disabled=a.cut.length<1;save()}")
    p("else if(a.cut.length<a.nom.length-1)a.cut.push(id);else return","else if(a.cut.length<maxCut35(a))a.cut.push(id);else return")
    p("let a=b();if(!a.cut.length)a.cut=[lowest59(a.nom,x=>x.score)[0].id]","let a=b();a.cut=validateCut35(a,a.cut);if(!a.cut.length)return end()")
    # Remove an eliminated director only after shared verdict + message have completed.
    p("if(b().winner)return message('grace')","if(b().winner){if(window.sdRoom)screen('wait',waitingDoor35('กำลังสรุปคำตัดสิน'),0,null);return message('grace')}")
    p("if(window.sdRoom&&!teams()[0].members.length","if(window.sdRoom&&!teams()[0].members.length") if False else None
    exit_btn='<button class="gold" onclick="sdRoom.leaveEliminated()">ออกจากห้อง · จบการแข่งขัน</button>'
    p("""'<button class="gold" onclick="localStorage.removeItem(&quot;sd129room&quot;);location.assign(&quot;/v2&quot;)">ออกจากห้อง</button>'""",repr(exit_btn))
    p("""+btn('ดูผลสรุป','next()'),0,end)""","""+(window.sdRoom&&!teams()[0].members.length?`<p class="out35">ดาวรุ่งของค่ายคุณตกรอบทั้งหมดแล้ว คุณออกจากห้องได้ทันที</p>${'"""+exit_btn+"""'}`:'')+btn('ดูผลสรุป','next()'),0,end)""")
    p("0,()=>pause27(5,Film66.academy))","0,()=>window.sdRoom&&!teams()[0].members.length?sdRoom.leaveEliminated():pause27(5,Film66.academy))")
    # M7: same branding SVG from landing page; unique gradient ID.
    logo=re.search(r'<h1 class="sdLogo" aria-label="STAR DYNASTY">(.+?)</h1>',s).group(1).replace('sdG','semi35G')
    p("""function title(text){return '<div class="logo113"><strong>STAR DYNASTY</strong><span>✦　'+text+'　✦</span></div>'}""",
      "function title(text){return '<div class=\"logo113 logo35\"><div class=\"logoArt35\">"+logo+"<i></i></div><span>✦　'+text+'　✦</span></div>'}")
    # Reuse existing original synth cue and cheer; play once when entering first cut.
    p("if(opening&&!s.index){note45(494,.35);note45(740,.36,.16);note45(988,.7,.32)}","if(opening&&!s.index){unlock45();note45(220,.6,0,.10);note45(554,.35,.65);note45(740,.45,.83);note45(1108,.8,1.1);synth(1800,.6,.06,'air',1.1);}")
    # M7 rhythm game: narrower green target with sensible minimum, faster cursor,
    # small resumable step checkpoint, no server calls during 15 steps.
    p("const width=.82*cap((24+","const width=.70*cap((24+")
    p("rate=t.speed*(.76+1.18*((n-1)/14)**1.45)","rate=t.speed*(.90+1.35*((n-1)/14)**1.45)")
    p("function walk(){\n  reset()\n  let j=current()", """function walk(){
  reset()
  if(!s.run35){s.run35=String(Date.now());save()}
  restoreTrack35()
  let j=current()""")
    p("function walk(){\n", (root/'runway35.js').read_text()+"\n function walk(){\n")
    p("const start=()=>{s.track={round:1,score:0,tries:t.tries};go('walk')}","const start=()=>{s.track={round:1,score:0,tries:t.tries};s.run35??=String(Date.now());clearTrack35();go('walk')}")
    p("if(window.sdRoom&&sdRoom.source(owner(j))!==sdRoom.seat(0)){\n screen('STELLAR RUNWAY',scene(5,model(j,n),'short113 walk115')+'<h2>'+person(j)+' · ทีมอื่นกำลังเดินและโพส</h2>')\n return sdRoom.pick('pose'+j,owner(j),null,x=>{s.results[j]=x;go('finish')})\n }","""if(window.sdRoom&&sdRoom.source(owner(j))!==sdRoom.seat(0))return spectator35(j)
 if(n>15)return go('pose')""")
    p("if(hit){note45(750,.1);note45(1125,.2,.05)}else note45(155,.2)","feedbackSound35(hit)")
    p("if(a.round>15)s.phase='pose'\n   save()\n   delay(()=>a.round>15?go('pose'):walk(),h||window.sdRoom?470:330)","""if(a.round>15)s.phase='pose'
   storeTrack35()
   delay(()=>a.round>15?go('pose'):walk(),h||window.sdRoom?360:250)""")
    p("screen('STEP　'+tag(n)+' / 15',body,'',n===1)\n  start=now()\n  press=()=>resolve(now()-start)","""const existing=$('cursor113')&&app.querySelector('.walkRound35')
 if(existing&&existing.dataset.turn===String(j)&&Number(existing.dataset.round)!==n&&n!==6){
  existing.dataset.round=n
  const top=app.querySelector('.top113 b');if(top)top.textContent='STEP　'+tag(n)+' / 15'
  $('stride115').outerHTML=model(j,n).split('<div class="who114">',1)[0]
  const greenEl=app.querySelector('.lane113 .green113');greenEl.style.left=(mid-t.width/2)+'%';greenEl.style.width=t.width+'%'
  const speedEl=app.querySelector('.pace113 span');if(speedEl)speedEl.textContent='×'+rate.toFixed(2)
  app.querySelectorAll('.dots113 i').forEach((dot,i)=>dot.className=i<n-1?'past113':i===n-1?'here113':'')
  $('result113').textContent=h?'เล็งสีเขียว':'กำลังเดิน';$('points113').textContent=score()
  if($('tap113')){const button=$('tap113');button.disabled=false;button.setAttribute('onpointerdown','Semi113.tap(event,'+epoch+')');button.setAttribute('onclick','Semi113.tap(event,'+epoch+')')}
 }else screen('STEP　'+tag(n)+' / 15','<div class="walkRound35" data-turn="'+j+'" data-round="'+n+'">'+body+'</div>','',n===1)
 start=now()
 press=stamp=>resolve(Math.max(0,(stamp??now())-start))""")
    p("function pose(){\n  reset()\n  const j=current()","""function pose(){
  reset()
  restoreTrack35()
  const j=current()""")
    p("screen('FINAL POSE　/　25','<h2>โพสที่วินาที 10</h2>'","""if(window.sdRoom&&sdRoom.source(owner(j))!==sdRoom.seat(0))return spectator35(j)
  if(s.results[j]&&s.pendingPose35===j)return submitPose35(j)
  screen('FINAL POSE　/　25','<h2>โพสที่วินาที 10</h2>'""")
    p("let delta=Math.abs(ms-10000)/1000,pose=posePoints(ms,t);note45(pose?800:158,.18);live('count113',(ms/1000).toFixed(2))","""let delta=Math.abs(ms-10000)/1000,pose=posePoints(ms,t);feedbackSound35(pose>0)
   live('count113','1','opacity');live('count113',(ms/1000).toFixed(2))
   if($('tap113')){$('tap113').disabled=true;$('tap113').textContent=pose?'✓ '+pose+' / 25':'พลาด · 0 / 25'}""")
    p("s.results[j]={walk,pose,delta,ms:Math.round(ms),points:walk+pose};if(window.sdRoom)return sdRoom.pick('pose'+j,owner(j),s.results[j],x=>{s.results[j]=x;go('finish')})\n   note45(590);synth(4000,.2,.14,'air')\n   go('finish')","""s.results[j]={walk,pose,delta,ms:Math.round(ms),points:walk+pose}
   s.pendingPose35=j;storeTrack35()
   delay(()=>submitPose35(j),420)""")
    p("press=()=>finishPose(now()-base-3000)","press=stamp=>finishPose(Math.max(0,(stamp??now())-base-3000))")
    p("event.preventDefault();press()","""event.preventDefault();let stamp=Number(event.timeStamp),t=now()
  if(stamp>1e12&&performance.timeOrigin)stamp-=performance.timeOrigin
  press(Number.isFinite(stamp)&&stamp>0&&stamp<=t&&t-stamp<1500?stamp:t)""")
    s,n=re.subn(r'<img id="hand92"[^>]*>', '',s,count=1)
    if not n:raise ValueError('hand')
    p("hand=$('hand92'),","")
    s=re.sub(r"  hand[.]style[.]transform=[^\n]+","",s)
    p("$('palm109').src=$('hand92').src","$('palm109').src='/art35/hand-right.png'")
    # HD assets go into the image paths, without changing scoring or cut timing.
    p('function how(){\n const x=chosen,b=skills111(x)', 'function how(){\n const x=chosen,b=skills111(x);preloadHeart35(cast[x.i])')
    p('function pic(a,k=0){', (root/'heart35.js').read_text()+"\nfunction pic(a,k=0){\n const hd=heartHD35(a,k);if(hd)return hd")
    p('const floor98=art[2]','const floor98=art[2]')
    p("return '<div class=\"end96\"><img alt=\"'+actors[a]+'\" style=\"left:-'+100*a+'%\" src=\"'+floor98+'\"></div>'","return '<div class=\"end96 hdEnd35\"><img alt=\"'+actors[a]+'\" src=\"'+fightSrc35(a,1)+'\"></div>'")
    p('style="left:-\'+(a*100)+\'%" src="\'+floor98+\'"','style="left:0;top:0;width:100%;height:100%" src="\'+fightSrc35(a,1)+\'"')
    p('style="left:-\'+(a*100)+\'%;top:0" src="\'+art96+\'"','style="left:0;top:0;width:100%;height:100%" src="\'+fightSrc35(a,2)+\'"')
    p("$('host94').style.top=frame>0?(-100*frame)+'%':'0'","if(frame>=0)$('host94').src=fightSrc35(a,frame+2)")
    p("const image=fight?pic(2,a)","if(fight)preloadFight35(a)\n const image=fight?pic(2,a)")
    return s
