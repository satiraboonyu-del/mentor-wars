;(()=>{
const url=new URLSearchParams(location.search)
if(!url.has('online')){
 if(G.stage!=='setup'){
  const a=document.createElement('button')
  a.className='online129';a.textContent='Multiplayer 1–8';a.onclick=()=>location.assign('/v2?online=1')
  document.querySelector('header')?.appendChild(a)
 }
 return
}
const titles=['STAR DISCOVERY','ICONIC SHOT','RULE THE RUNWAY','SELL THE STORY','THE SPOTLIGHT','BEYOND LIMITS','CHEMISTRY IN ACTION','STELLAR RUNWAY','THE GRAND FINALE']
const instructions=['','จับจังหวะชัตเตอร์ในช่องเขียว 5 ภาพ ยิ่งใกล้กลางยิ่งดี','เดิน 10 จังหวะ แล้วหยุดเวลาให้ใกล้ 10 วินาที','จำลูกศร 4 • 6 • 8 • 10 ตัว แล้วกดตามลำดับ กดผิดจะพักชั่วครู่','จับเวลา 15 วินาที 3 ครั้ง เวลาจะหายหลัง 4 วินาที','ดวลจังหวะ 5 รอบ แล้วกดรัว 2 รอบ','หา 💙 เท่านั้น ถ้าไม่มีให้รอ จากนั้นยิงเวทตอนปลอดภัย','เลือกชุดและรองเท้า เดิน 15 จังหวะ แล้วโพสให้ตรง 10 วินาที','สัมภาษณ์ • เก็บดาวบนบัลลังก์ • โชว์ 7 ซีน เก็บ 60% สุดท้าย']
const palette=['#8edbff','#ff9dd6','#ffdc86'],arrows=['↑','→','↓','←'],icon=['💎','✨','💜','💛','🔥','🌙','❤️','🌟']
const formats={flower:'ให้ดอกไม้',hug:'กอด',kiss:'สารภาพรัก',throne:'THE THRONE',photo:'กดชัตเตอร์',walk:'ก้าว',runway:'เดินแบบ',battle:'ดวลท่าโพส',spot:'เก็บจังหวะ',cue:'SELL THE STORY',interview:'TOP 3 INTERVIEW'}
const cash=n=>n.toLocaleString('en-US'),image=id=>'<img alt="" src="'+portrait({pic:state?.pool?.[id]?.pic??id})+'">',face=id=>'<img alt="" src="'+avatarArt(id)+'">',btn=(label,v=0,c='gold wide129')=>'<button class="'+c+'" data-v="'+v+'">'+label+'</button>'
const invite=url.has('invite'),code=(url.get('room')||'').toUpperCase(),saved=key=>{try{return localStorage.getItem(key)}catch{return ''}}
const save=(key,value)=>{try{localStorage.setItem(key,value)}catch{}}
const session=(key,value)=>{try{if(value===undefined)return sessionStorage.getItem(key);if(value===null)sessionStorage.removeItem(key);else sessionStorage.setItem(key,value)}catch{}}
let ticket=invite?'':(session('sd129:'+code)||saved('sd129:'+code)),state,offset=0,seq=0,avatar=Math.max(0,Math.min(7,Number(saved('sd129avatar'))||0)),fail=0,next=0,busy=false,pending=[],signature='',lastCue='',lockUntil=0,stamp=0
let entryAttempt=null,retryPacket=null,rendered='',connection='',lastSync=0
try{const x=JSON.parse(session('sd129entry'));if(!ticket&&x&&['create','join'].includes(x.op)&&(!code||x.code===code))entryAttempt=x}catch{}
if(ticket&&code)session('sd129:'+code,ticket)
const rapidKinds=['dance','flash','stars','duel']
const now=()=>Date.now()+offset,age=()=>Math.max(0,now()-state.start)
const connHtml='<div id="conn129" role="status" aria-live="polite"></div>'
function connectionStatus(t){connection=t;put('conn129',t)}
function disable(el,v){if(el&&el.disabled!==Boolean(v))el.disabled=Boolean(v)}
function soundSafe(fn,...args){try{fn(...args)}catch(e){console.warn('Audio',e)}}
function entryId(){return globalThis.crypto?.randomUUID?.()||Array.from(globalThis.crypto.getRandomValues(new Uint8Array(24)),v=>v.toString(16).padStart(2,'0')).join('')}

document.body.classList.add('league')
app.hidden=false;frame.hidden=true
for(let id of ['bar8','menu7','back7','saved'])if($(id))$(id).style.display='none'
$('status').textContent='ONLINE · 1–8'
app.setAttribute('data-verbatim','')
function readSkills(){return Object.fromEntries(AXES.map(([k])=>[k,+$('mp'+k).value]))}
function skillBoard(){
 const raw=board24('mp')
 return '<section id="build129">'+raw.slice(0,raw.indexOf('</section>')+10).replace('MENTOR　 /　 01','DIRECTOR　 /　 ONLINE').replace('เลือกสายเมนเทอร์','สร้างทักษะ Director').replaceAll('การนำเสนอ','สมาธิ').replace('ชัตเตอร์แรง','จับเวลาแม่น')+
 '<div id="radar129"></div></div></section>'
}
window.mpRadar=()=>{
 const q=readSkills(),v=Object.values(q),sum=v.reduce((a,b)=>a+b,0)
 // The online card omits the single-player demo selector and its preview.
 // Render only elements contained in this card.
 AXES.forEach(([k])=>{
  const n=q[k],level=n>=75?'strong':n>=55?'average':'weak',score=$('mp'+k+'v'),fill=$('mp'+k+'fill')
  score.textContent=n;score.setAttribute('aria-label',n+' แต้ม');fill.style.width=n+'%';fill.dataset.level=level
 })
 const ix=paths24.findIndex(p=>p[2].every((n,i)=>n===v[i]))
 paths24.forEach((_,i)=>$('mppath24'+i).setAttribute('aria-pressed',String(ix===i)))
 put('mplabel24',paths24[ix]?.[0]||'กำหนดเอง')
 put('mpSum',sum+' / 390 แต้ม')
 const pt=(i,r)=>[158+Math.sin(i*Math.PI/3)*r,131-Math.cos(i*Math.PI/3)*r]
 const poly=a=>a.map((n,i)=>pt(i,n).join(',')).join(' ')
 $('radar129').innerHTML='<svg viewBox="0 0 316 270" role="img" aria-label="ทักษะ Director"><g fill="none" stroke="#69557b">'+[30,60,90].map(r=>'<polygon points="'+poly(v.map(()=>r))+'"/>').join('')+'</g><polygon points="'+poly(v)+'" fill="#71caff44" stroke="#91dcff" stroke-width="2"/>'+AXES.map(([k,n],i)=>{const [x,y]=pt(i,114);return '<text x="'+x+'" y="'+y+'" text-anchor="middle" fill="#fff" font-size="13">'+(k==='g'?'สมาธิ':n)+'<tspan x="'+x+'" dy="16" fill="#95dfff">'+q[k]+'</tspan></text>'}).join('')+'</svg>'
 const signed=x=>(x>0?'+':'')+Number(x.toFixed(2))
 const e=skills24(q)
 $('mpadvice24').textContent='เทียบกับค่า 65 · ช่องถ่ายแบบ '+signed(e.width)+' จุด · ช่องเดินแบบ '+signed(e.stride)+' จุด · ความเร็วเข็มเดิน '+signed((e.pace-1)*100)+'% · เวลาพักเมื่อกดลูกศรผิด '+(500-4*(q.g-65))+' มิลลิวินาที · ช่วงจับเวลา '+(2500+10*(q.p+q.sing-130))+' มิลลิวินาที · เวลารับคะแนนเต็มหัวใจและดาว '+signed(4*(q.a-65))+' มิลลิวินาที'
}
function copyInvite(){
 const link=new URL(location.href);link.searchParams.set('invite','1')
 navigator.clipboard?.writeText(link.href).then(()=>notice('คัดลอกลิงก์แล้ว'),()=>prompt('คัดลอกลิงก์',link.href)) || prompt('คัดลอกลิงก์',link.href)
}
function updatePicker(){
 const taken=state.p.filter(x=>x.avatar!=null&&x.avatar!==8)
 for(const el of $('avatarGrid129').querySelectorAll('[data-a]')){
  const i=+el.dataset.a,owner=taken.find(x=>x.avatar===i)
  el.setAttribute('aria-disabled',String(!!owner))
  const label=el.querySelector('.portraitLabel129'),txt=i===8?'อัปโหลดเอง':owner?'เลือกแล้ว · '+owner.name:'Director '+(i+1)
  if(label.textContent!==txt){label.textContent=txt;el.style.opacity=owner?'.45':'1'}
 }
 const blocked=taken.some(x=>x.avatar===avatar)
 disable($('next129'),blocked||pending.some(q=>q.op==='director')||retryPacket?.op==='director')
 if(blocked)put('directorError129','มีคนเลือก Director นี้แล้ว กรุณาเลือกใหม่')
}
function setup(picking=false){
 app.innerHTML='<section class="box129"><small>✦ STAR DYNASTY / V3.4</small><h1>Multiplayer</h1><p>2 คน + AI หรือ 3 คน · V128 ออนไลน์ · ประมูลร่วมกันและรอผลจากทุกค่าย · คะแนนสะสม 30% + รอบชิง 70%</p>'+
 connHtml+(picking?'<div id="task129"><h2>ห้อง '+state.code+'</h2><button id="copy129">คัดลอกลิงก์ชวนเพื่อน</button><div id="notice129" role="status"></div></div><div id="directorStep129">'+
 '<h2>เลือก Director ของคุณ</h2><div class="directorPreview129"><img id="avatar129" alt="Director ที่เลือก"><div><b id="selected129"></b><small>แตะรูปด้านล่างเพื่อเปลี่ยนตัวละคร</small></div></div>'+
 '<div class="grid129 four129" id="avatarGrid129">'+Array.from({length:9},(_,i)=>'<button type="button" class="mini129 avatar129" aria-label="Director '+(i+1)+'" aria-pressed="false" data-a="'+i+'">'+face(i)+'<span class="portraitLabel129">Director '+(i+1)+'</span><span class="avatarCheck129" aria-hidden="true">✓</span></button>').join('')+'</div>'+
 '<label for="who129">ชื่อ Director</label><input id="who129" maxlength="22" placeholder="ชื่อ Director" autocomplete="nickname">'+skillBoard()+
 '<div id="directorError129" role="status"></div><div class="nextDock129"><button type="button" id="next129" class="online129 wide129">ยืนยัน Director และทักษะ →</button></div></div>':
 '<div id="roomStep129"><h2>เลือกห้องแข่งขัน</h2>'+
 '<p>ใช้กติกา V128 · เปิดห้องไว้จนจบการแข่งขัน</p><button type="button" id="create129" class="gold wide129">สร้างห้องใหม่</button><label for="code129">รหัสห้องเพื่อน</label><input id="code129" maxlength="6" placeholder="รหัสห้อง 6 ตัว" autocapitalize="characters" autocomplete="off"><button type="button" id="join129" class="online129 wide129">เข้าห้องเพื่อน</button><div id="notice129" role="status"></div></div>')+'</section>'
 if(picking){
 $('copy129').onclick=copyInvite
 const pick=i=>{
  put('directorError129','')
  avatar=i
  if($("pics34"))$("pics34").hidden=i!==8
  for(let el of $('avatarGrid129').querySelectorAll('[data-a]')){
   const selected=+el.dataset.a===i
   el.classList.toggle('pick129',selected);el.setAttribute('aria-pressed',String(selected))
  }
  $('avatar129').src=avatarArt(i)
  put('selected129',i===8?'รูปของคุณ':'Director '+(i+1)+' · รอยืนยัน');updatePicker()
 }
 $('avatarGrid129').onclick=e=>{let el=e.target.closest('button[data-a]');if(el?.getAttribute('aria-disabled')==='true'){put('directorError129','รูปนี้มีผู้เลือกแล้ว กรุณาเปลี่ยนรูป');return alert('รูปนี้มีผู้เลือกแล้ว กรุณาเปลี่ยนรูป')}if(el)pick(+el.dataset.a)}
 if(state.p.some(x=>x.avatar===avatar))avatar=Array.from({length:8},(_,i)=>i).find(i=>!state.p.some(x=>x.avatar===i))
 pick(avatar)
 $('avatarGrid129').insertAdjacentHTML('afterend',pictureFields29())
 $('who129').value=saved('sd129name')||''
 try{const q=JSON.parse(saved('director129'));if(q&&AXES.every(([k])=>Number.isInteger(q[k])&&q[k]>=40&&q[k]<=90)&&AXES.reduce((n,[k])=>n+q[k],0)===390)AXES.forEach(([k])=>$('mp'+k).value=q[k])}catch{}
 function formData(){
  const name=$('who129').value.trim(),profile=readSkills()
  if(!name){put('directorError129','กรุณาใส่ชื่อ Director');$('who129').focus();return null}
  const v=Object.values(profile)
  if(v.some(n=>!Number.isInteger(n)||n<40||n>90)||v.reduce((a,b)=>a+b,0)!==390){put('directorError129','กรุณาจัดทักษะให้ครบ 390 แต้ม');return null}
  return {name,avatar,profile}
 }
 $('next129').onclick=()=>{
  const data=formData();if(!data||!readyPics29())return
  if(avatar===8&&!images29[0])return put('directorError129','กรุณาอัปโหลดรูปทั่วไป')
  data.pictures29=avatar===8?images29.slice():[]
  pending.push({op:'director',...data});updatePicker();pump()
 }
 window.mpRadar()
 }else{
 $('code129').value=code.slice(0,6)
 for(let op of ['create','join'])$(op+'129').onclick=()=>{
  if(busy||entryAttempt)return
  const data={photo23:true,roomFirst:true,name:'Guest '+entryId().slice(0,6)}
  let room=$('code129').value.trim().toUpperCase()
  if(op==='join'&&!/^[A-Z0-9]{6}$/.test(room)){notice('กรุณาใส่รหัสห้อง 6 ตัว');$('code129').focus();return}
  if(op==='join'&&!invite&&(session('sd129:'+room)||saved('sd129:'+room)))return location.assign('/v2?online=1&room='+encodeURIComponent(room))
  soundSafe(unlock45);notice(op==='create'?'กำลังสร้างห้อง…':'กำลังเข้าห้อง…')
  entryAttempt={op,code:room,...data,entry:entryId(),live128:true,useNative:false}
  session('sd129entry',JSON.stringify(entryAttempt))
  entryControls();pump()
 }
 }
 footer();connectionStatus(connection);entryControls()
}
function footer(){
 const el=document.createElement('div')
 el.innerHTML='<button id="return129">← หน้าหลัก</button>'
 let last=saved('sd129room')
 if(!state&&!invite&&last&&(session('sd129:'+last)||saved('sd129:'+last)))el.innerHTML+='<button id="resume129">กลับห้อง '+esc(last)+'</button>'
 if(state?.i>=13){
  const replay=document.createElement('button')
  replay.textContent=state.me===0?'เปิดห้องสำเนา · เริ่ม Mission 1 ใหม่':'ตามเจ้าของห้องไปยังสำเนา Mission 1'
  replay.onclick=async()=>{
   replay.disabled=true
   try{
    const res=await fetch('/api/v129',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+ticket},body:JSON.stringify({code:state.code,op:'replay',live128:true,photo23:true})})
    const x=await res.json()
    if(!res.ok||!x.token)throw Error(x.error||'เปิดสำเนาไม่ได้')
    session('sd129:'+x.code,x.token)
    if(!saved('sd129:'+x.code))save('sd129:'+x.code,x.token)
    save('sd129room',x.code)
    location.assign('/v2?online=1&room='+x.code)
   }catch(e){notice(e.message);replay.disabled=false}
  }
  el.appendChild(replay)
 }
 app.appendChild(el)
 if(!state&&!invite){
  const dev=document.createElement('button')
  dev.textContent='ผู้พัฒนา';dev.style.cssText='display:block;margin:28px auto;font-size:13px;color:#c0b8ce;background:transparent;border:0'
  dev.onclick=()=>location.assign('/v2?developer=1');app.appendChild(dev)
 }
 $('return129').onclick=()=>{session('sd129entry',null);location.assign('/v2')}
 if($('resume129'))$('resume129').onclick=()=>location.assign('/v2?online=1&room='+encodeURIComponent(last))
}
function notice(t){if($('notice129'))$('notice129').textContent=t}
function entryControls(){
 for(const id of ['create129','join129','editDirector129'])disable($(id),!!entryAttempt)
}
function schedule(ms){
 clearTimeout(next)
 if(window.nativeStarted)return
 if((ticket&&(state?.k!=='end'||!rendered))||entryAttempt)next=setTimeout(pump,Math.max(20,ms))
}
function valid(q){
 if(!state)return false
 if(q.op==='director')return state.k==='lobby'&&state.p[state.me].avatar==null
 if(q.op==='start')return state.k==='lobby'
 if(q.cmd==='fav')return q.i===state.i
 if(q.op!=='play'||q.i!==state.i||now()>=state.end+350||state.p[state.me].done)return false
 return (q.batch||[q]).some(x=>x.seq>state.p[state.me].seq)
}
function pump(){
 clearTimeout(next)
 if(busy||window.nativeStarted)return
 if(navigator.onLine===false){connectionStatus('● ออฟไลน์ · จะกลับห้องเดิมอัตโนมัติ');schedule(1200);return}
 if(entryAttempt){request(entryAttempt);return}
 if(!ticket||(state?.k==='end'&&rendered))return
 if(fail){request({op:'poll'});return}
 if(retryPacket){
  const q=retryPacket;retryPacket=null
  if(valid(q)){request(q);return}
 }
 pending=pending.filter(valid)
 if(pending.length){
  const q=pending.shift()
  if(q.op==='play'&&rapidKinds.includes(state.k)){
   const items=[q,...pending.splice(0,11)]
   request({...q,batch:items})
  }else request(q)
 }else request({op:'poll'})
}
async function request(b){
 if(busy){if(b.op==='start'&&!pending.some(q=>q.op==='start'))pending.push(b);return}
 clearTimeout(next);busy=true
 let t=Date.now(),ctl=new AbortController(),timer=setTimeout(()=>ctl.abort(),5500),delay=450,success=false
 try{
  const res=await fetch('/api/v129',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+(ticket||'')},body:JSON.stringify({code:state?.code||code,...b}),signal:ctl.signal,cache:'no-store'})
  if(res.status>=500||res.status===429)throw Error('temporary server')
  const r=await res.json()
  if(!res.ok){
   if(res.status===400){
    if(b.op==='poll'&&['ไม่พบห้อง','กรุณาเข้าห้องใหม่'].includes(r.error)){
     if(fail<2)throw Error('Rechecking room')
     const room=state?.code||code
     try{if(saved('sd129:'+room)===ticket)localStorage.removeItem('sd129:'+room)}catch{}
     session('sd129:'+room,null);ticket='';state=null;retryPacket=null;pending=[];rendered='';connection='';setup();notice(r.error+' · โปรดเลือกห้องอีกครั้ง')
    }else if(b.op==='create'||b.op==='join'){
     entryAttempt=null;session('sd129entry',null);entryControls();fail=0;connectionStatus('')
     if(!$('notice129')||$('roomStep129')?.hidden){setup();notice(r.error)}else notice(r.error)
    }else if(b.op==='poll'){throw Error('temporary response')}
    else if(b.op==='director'){put('directorError129',r.error);fail=0;connectionStatus('')}
    else {notice(r.error||'คำสั่งไม่สำเร็จ');fail=0;connectionStatus('')}
    return
   }
   throw Error('temporary response')
  }
  if(!r.p?.[r.me]||!Number.isFinite(r.now)||!Number.isInteger(r.i))throw Error('invalid response')
  const expected=b.op==='create'?null:b.op==='join'?b.code:state?.code||code
  if((expected&&r.code!==expected)||(state&&r.me!==state.me))throw Error('Room or seat mismatch')
  if(r.token){
   ticket=r.token;entryAttempt=null;session('sd129entry',null);session('sd129:'+r.code,ticket)
   if(!invite||!saved('sd129:'+r.code))save('sd129:'+r.code,ticket);save('sd129room',r.code);
   try{history.replaceState(null,'','/v2?online=1&room='+r.code)}catch{}
  }
  const mine=r.p[r.me]
  if(mine.avatar!=null&&(!state||state.p[state.me].avatar==null)){
   save('sd129name',mine.name);save('sd129avatar',String(mine.avatar));save('director129',JSON.stringify(mine.profile))
  }
  let received=Date.now(),diff=r.now-(received+t)/2
  if(!state)offset=diff
  else if(received-t<700)offset+=Math.max(-65,Math.min(65,(diff-offset)*.4))
  else if(fail||Math.abs(diff-offset)>1800)offset=diff
  fail=0;lastSync=received;connectionStatus('');success=true
  if(r.k==='native128'){
   pending=[];clearTimeout(next);
   try{window.beginNative128(r,ticket);state=null}
   catch(err){console.error('V128 startup',err);window.nativeStarted=false;app.hidden=false;app.innerHTML='<section class="panel"><h2>เปิดฉากไม่สำเร็จ</h2>'+(err.message==='ต้องเปิดจากอุปกรณ์และเบราว์เซอร์เดิมที่เล่น Mission 5'?'<p>กรุณาใช้เครื่องและเบราว์เซอร์เดิมที่เล่น Mission 5 เพื่อเรียกเซฟของคุณ</p>':'')+'<button onclick="location.reload()">กลับเข้าห้องเดิม</button></section>';ticket=''}
   return
  }
  const changed=state?.i!==r.i||state?.code!==r.code
  state=r;seq=Math.max(seq,r.p[r.me].seq||0)
  if(changed){pending=pending.filter(q=>q.i===r.i);lockUntil=0;stamp=0;lastCue=''}
  const key=r.code+':'+r.i
  try{
   if(r.k==='lobby'&&r.roomFirst&&mine.avatar==null){
    if(rendered!==key+':pick'||!$('avatarGrid129')){setup(true);rendered=key+':pick';scrollTo(0,0)}
    updatePicker();delay=700;return
   }
   if(rendered!==key||!$('task129')){draw();rendered=key}
   refresh()
   if(r.error)notice(r.error)
   else if(b.op==='play'&&!r.p[r.me].done&&!r.p[r.me].mark&&!rapidKinds.includes(r.k)&&!r.pattern?.length&&r.k!=='auction')notice('')
  }catch(e){console.error('Render retry',e);rendered='';connectionStatus('กำลังปรับหน้าจอ…');delay=1100;return}
  delay=r.end?Math.max(70,Math.min(450,r.end-now()+350)):850
 }catch(e){
  console.warn('Network retry',e)
  delay=Math.min(5000,400*2**Math.min(fail++,5))
  connectionStatus('● สัญญาณไม่เสถียร · '+(ticket?'กำลังกลับห้องเดิม':'กำลังเชื่อมต่อห้อง')+' อัตโนมัติ')
  if(['play','start','director'].includes(b.op))retryPacket=b
 }finally{
  busy=false;clearTimeout(timer);entryControls()
  if(success&&rendered&&(!fail)&&(pending.some(valid)||retryPacket))schedule(20)
  else schedule(delay)
 }
}
function play(v){
 if(!state||!ticket||navigator.onLine===false||Date.now()-lastSync>2200||now()>=state.end||now()<lockUntil||state.p[state.me].done)return
 if(state.pattern?.length&&(age()<state.mask||now()<state.p[state.me].blocked))return
 soundSafe(unlock45)
 const rapid=rapidKinds.includes(state.k)
 lockUntil=now()+(rapid?80:state.pattern?.length?100:250)
 const a=Math.round(age())
 if(state.wave)v=a
 const q={op:'play',v,i:state.i,seq:++seq,age:a}
 if(pending.length<32)pending.push(q)
 if(!rapid&&!state.pattern?.length&&state.k!=='auction')notice('กำลังส่งคำตอบ…')
 if(!busy&&!fail)pump()
}
function teamCard(p,i){
 return '<div class="chip129" style="--c:'+palette[i]+'">'+(p.avatar==null?'✦':p.pictures29?.[0]?'<img src="'+p.pictures29[0]+'">':face(p.avatar))+'<b>'+esc(p.name)+(i===state.me?' • คุณ':'')+'</b><div id="line129'+i+'"></div></div>'
}
function teams(){
 const el=$('teams129')
 if(!el)return
 if(state.k==='lobby'){
  const key=JSON.stringify(state.p.map(x=>[x.name,x.avatar]))
  if(signature===key)return
  signature=key;el.innerHTML=state.p.map(teamCard).join('');return
 }
 // Seats only append; do not re-create large portrait elements on polls.
 for(let i=el.children.length;i<state.p.length;i++)el.insertAdjacentHTML('beforeend',teamCard(state.p[i],i))
}
function stage(inner='',caption='',index=5){
 return '<div class="stage129">'+Semi113.art(index)+inner+(caption?'<strong>'+caption+'</strong>':'')+'</div>'
}
function chart(){
 let s=state,list=s.rank||s.p.map((_,i)=>i).sort((a,b)=>s.p[b].scores.at(-1)-s.p[a].scores.at(-1))
 let rows='<b>Mission</b>'+list.map(i=>'<b style="color:'+palette[i]+'">'+esc(s.p[i].name)+'</b>').join('')
 for(let j=0;j<s.p[0].scores.length;j++)rows+='<b>M0'+(j+1)+'</b>'+list.map(i=>'<span>'+s.p[i].scores[j].toFixed(1)+'</span>').join('')
 if(s.rank)for(let [lab,fn] of [['30%',i=>s.p[i].scores.slice(0,7).reduce((a,b)=>a+b,0)*.3/7],['70%',i=>s.p[i].scores[7]*.7],['รวม',i=>s.totals[i]]])rows+='<b>'+lab+'</b>'+list.map(i=>'<b style="color:'+palette[i]+'">'+fn(i).toFixed(2)+'</b>').join('')
 const w=s.p[list[0]]
 return stage(image(w.star),(s.rank?'✦ SUPREME DIRECTOR · ':'MISSION CHAMPION · ')+esc(w.name)+' / '+names[w.star],8)+'<div class="score129">'+rows+'</div>'
}
function ring(inner,labels,vals){
 return '<div class="ring129"><div class="core129">'+inner+'</div>'+labels.map((x,i)=>{let a=Math.PI*2*i/labels.length+(labels.length===2?-Math.PI/2:0);return '<button id="pad129'+i+'" style="left:'+(50+39*Math.sin(a))+'%;top:'+(50-39*Math.cos(a))+'%" data-v="'+(vals?.[i]??i)+'">'+x+'</button>'}).join('')+'</div>'
}
let page128=0,offer128=100,view128='',liveKey128='',lastSecond128=-1
function command128(cmd,v=0){
 if(!state||state.i>=-1||now()>=state.end||pending.length>=24)return
 soundSafe(unlock45)
 pending.push({op:'play',cmd,v,i:state.i,seq:++seq})
 if(!busy&&!fail)pump()
}
function stableHTML(id,html){const el=$(id);if(el&&el.last128!==html){el.innerHTML=html;el.last128=html}}
function recruit128(s,mode){
 const me=s.p[s.me],app={innerHTML:''},ix=[s.me,...s.p.map((_,i)=>i).filter(i=>i!==s.me)],local=i=>ix.indexOf(i)
 const pool=s.deck.map(id=>({...s.pool[id],id,n:names[id]})),get=id=>pool.find(x=>x.id===id)
 const feed=a=>a.map(x=>({...x,i:local(x.i)}))
 const archive=s.archive.map(x=>({...x,w:local(x.w),name:names[x.id],feed:feed(x.feed)}))
 const G={stage:s.k==='scout'?'audition':['fill','confirm'].includes(s.k)?'fill':'auction',teams:ix.map(i=>{let p=s.p[i];return {...p,colorIndex:i,money:p.cash,avatar:p.pictures29?.[0]||avatarArt(p.avatar),members:p.stars.map(get)}}),pool,index:s.j,scouts:4-me.seen.length,seen:me.seen.map(id=>s.deck.indexOf(id)),favorites46:me.fav,audPage45:page128,greetings45:s.deck.map(id=>greetings45[(s.greetings||s.deck).indexOf(id)]),bids125:s.quotes.map(v=>bids125[v]),bidArchive46:archive,lotResult:s.k==='sold'?archive.at(-1):null}
 const r=archive.at(-1)
 G.last=r?(r.w<0?r.name+' ยังไม่มีค่าย':r.name+' → '+G.teams[r.w].name+' ('+cash(r.price)+' G)'):''
 const online8=()=>false,ensureGreetings45=()=>{},fillOrder50=()=>s.order.map(local),fillTurn50=()=>s.k==='confirm'?undefined:local(s.turn)
 const remaining=()=>pool.filter(x=>!s.p.some(p=>p.stars.includes(x.id)))
 const quote125=p=>esc(G.bids125[G.index]||'')
 function summary28(){return '<div class="summary28"><b>แรงค์เริ่มต้นซีซันนี้</b>'+Object.entries(recruitment28).map(([rank,n])=>'<span>'+rank+' <strong>'+n+'</strong> คน</span>').join('')+'</div>'}
 function stats(p){return ['ร้องเพลง','เต้น','แสดง','เดินแบบ','ถ่ายแบบ','นำเสนอ'].map((n,i)=>n+' '+p.s[i]).join(' • ')}
function card(p,detail=false){return `<article><img class="memberPhoto" src="${portrait(p)}" alt="${esc(p.n)}"><h3>${esc(p.n)} ${detail?`<span class="rank">${p.rank}</span>`:''}</h3><small>${detail?stats(p):'ยังไม่เปิดทักษะ'}</small>${detail?details46(p):''}${G.stage==='auction'?`<div id="auctionFav46">${favButton46(p)}</div>`:''}</article>`}function teambar(){return `<div class="grid teamFrames">${G.teams.map((t,i)=>`<article class="teamFrame" style="border-color:${COLORS[t.colorIndex??i]}"><div class="teamHead">${t.avatar?`<img src="${esc(t.avatar)}" alt="เมเทอร์">`:''}<div><b style="color:${COLORS[t.colorIndex??i]}">${esc(t.name)}</b><br><small style="color:${COLORS[t.colorIndex??i]}">ทีมสี${COLOR_NAMES[t.colorIndex??i]}</small></div></div><p>${t.members.length}/4 คน • <b style="color:${COLORS[t.colorIndex??i]}">${cash(t.money)} G</b></p><div class="teamRoster">${Array.from({length:4},(_,j)=>{let p=t.members[j],fresh=p&&G.lotResult?.w===i&&G.lotResult.id===p.id;return `<div class="teamSlot ${fresh?'new':''}">${p?`<img src="${portrait(p)}" alt="${esc(p.n)}"><b>${esc(p.n)} · ${p.rank||"?"}</b>${fresh?'<br><span class="rank">★ สมาชิกใหม่</span>':''}`:'<small>＋<br>ว่าง</small>'}</div>`}).join('')}</div></article>`).join('')}</div>`}
function blindCard28(p){
 const known=G.seen.includes(G.pool.findIndex(m=>m.id===p.id))&&p.s
 return `<article class="audCard"><img class="memberPhoto" src="${portrait(p)}" alt="${esc(p.n)}">
 <h3>${esc(p.n)} ${favButton46(p)}</h3>
 ${known?`<b class="rank">${p.rank}</b><p>${stats(p)}</p>${details46(p)}`:'<p>🔒 ยังไม่ได้ Scout</p>'}
 <button class="gold" onclick="pickMember(${p.id})">เลือกเข้าทีม</button></article>`
}
function fillView50(){let turn=fillTurn50(),left=remaining(),t=G.teams[turn];app.innerHTML=`<button onclick="showFav8()">★ รายการโปรด</button><h1>👥 จัดทีมให้ครบ 4 คน</h1><section class="panel"><h2>เลือกสมาชิกที่เหลือ</h2><p>เลือกฟรีจนครบ 4 คน • เห็นแรงค์เฉพาะคนที่ Scout ไว้ • หากเหลือหลายทีม ทีมที่มีเงินมากสุดเลือกก่อน</p>${fillOrder50().map((i,j)=>`<p style="color:${COLORS[G.teams[i].colorIndex??i]}">${j+1}. ${esc(G.teams[i].name)} • ${cash(G.teams[i].money)} G • ${G.teams[i].members.length}/4 ${i===turn?' ← กำลังเลือก':''}</p>`).join('')}</section>${t?`<h2 style="color:${COLORS[t.colorIndex??turn]}">ถึงคิว ${esc(t.name)}</h2>`:'<h2>✓ ทุกทีมครบแล้ว</h2>'}${turn===0?`<div class="audGrid">${left.map(blindCard28).join('')}</div>`:turn!==undefined?`<p>รอ ${esc(t.name)} เลือกสมาชิก</p>`:`<button class="gold" onclick="finishFill()">ยืนยันทีม • ไป Academy</button>`}<h2>สรุปทีม</h2>${teambar()}`}
function audition45(){ensureGreetings45();const perPage=Math.ceil(G.pool.length/2);let pg=Math.max(0,Math.min(1,G.audPage45||0));let names=['ร้องเพลง','เต้น','แสดง','เดินแบบ','ถ่ายแบบ','นำเสนอ'];app.innerHTML=`<h1>BLIND AUDITION</h1>${summary28()}<button onclick="showFav8()">★ รายการโปรด</button><section class="panel row audNav"><div><h2>รอบ ${pg+1}/2 • คนที่ ${pg*perPage+1}–${(pg+1)*perPage}</h2><small>ผู้เข้าแข่งขัน ${G.pool.length} คน • เปิดแรงก์และทักษะด้วย Scout</small></div><b>🔎 Scout เหลือ ${G.scouts}/${G.scouts+G.seen.length} • ⭐ Favorite ${(G.favorites46||[]).length}</b></section><div class="audGrid">${G.pool.slice(pg*perPage,(pg+1)*perPage).map((p,j)=>{let i=pg*perPage+j,seen=G.seen.includes(i);return `<article class="audCard"><img class="memberPhoto" src="${portrait(p)}" alt="${esc(p.n)}"><span class="rankBox" style="--rankColor:${seen?({SS:'#ffe17b',S:'#f4a9ec',A:'#80d3ff',B:'#b9c3ca',F:'#ff8f98'}[p.rank]||'#ccc'):'#aaa'}">${seen?p.rank:'?'}</span><h3>${esc(p.n)}</h3><div class="greeting">💬 <b>ถึงเมเทอร์</b><br>${esc(G.greetings45[i])}</div>${seen?`<div class="skillTiles">${p.s.map((v,k)=>`<div class="skillTile"><span>${icon45[k]} ${names[k]}</span><b>${v}</b></div>`).join('')}</div>${details46(p)}`:'<small>🔒 เปิดข้อมูลทักษะด้วย Scout</small>'}${favButton46(p)}<button onclick="scout(${i})" ${seen||!G.scouts?'disabled':''}>${seen?'✓ เปิดข้อมูลแล้ว':'🔎 Scout'}</button></article>`}).join('')}</div><section class="panel row audNav"><button onclick="audPage45(0)" ${pg===0?'disabled':''}>‹ รอบแรก</button>${pg===0?'<button class="gold" onclick="audPage45(1)">รอบ 2 • อีก 8 คน ›</button>':`<button class="gold" onclick="setStage('auction')">เริ่มประมูล ›</button>`}</section>`}
function details46(p){let a=p.other||[0,0,0];return `<div class="skillTiles">${[['🌟 ชื่อเสียง',a[0]],['✨ เสน่ห์',a[1]],['💪 ความมั่นใจ',a[2]]].map(([n,v])=>`<div class="skillTile"><span>${n}</span><b>${v}</b></div>`).join('')}</div><div class="trait46">🔒 อีโก้ • ความพยายามในการเรียนรู้ • ศักยภาพ • ความเข้ากันกับเมเทอร์</div>`}
function fav46(id){return (G.favorites46||[]).includes(id)}
function favButton46(p){return `<button class="fav46 ${fav46(p.id)?'on':''}" onclick="toggleFav46(${p.id})">${fav46(p.id)?'★ Favorite':'☆ Favorite'}</button>`}
function history46(feed){return (feed||[]).map(x=>typeof x==='string'?`<p>${esc(x)}</p>`:`<div class="bid46" style="color:${COLORS[G.teams[x.i].colorIndex??x.i]}"><small>${Math.max(0,(x.duration??20)-x.left)} s</small><b>${esc(G.teams[x.i].name)}</b><strong>${x.amount==null?'PASS':cash(x.amount)+' G'}</strong></div>`).join('')||'<p>รอข้อเสนอแรก</p>'}
function reveal8(p,t){
 let color=COLORS[t.colorIndex],mate=t.members.find(x=>x.id!==p.id),other=G.teams.find(x=>x.name!==t.name),who='เมเทอร์'+esc(t.name),you=mate?esc(mate.n):other?'เมเทอร์'+esc(other.name):who;
 let phrases=p.ego>=51?[`${who} คืนนี้ค่ายคุณได้ตัวเปิดโชว์แล้วค่ะ`,mate?`${you} ถ้าอยากยืนตรงกลาง เราคงต้องดวลกันสักรอบ`:`${you} จำชื่อนี้ไว้ค่ะ เราจะเจอกันในรอบชิง`]:p.ego>=35?[`${who} หนูขอลองคิวที่ยากที่สุดก่อนค่ะ`,mate?`${you} มาออกแบบตอนจบให้คนพูดถึงทั้งคืนกัน`:`${who} ให้ผลงานแรกเป็นคำขอบคุณนะคะ`]:[`ขอบคุณ${who} ที่เห็นแสงเล็ก ๆ ในตัวหนูค่ะ`,mate?`${you} พรุ่งนี้เจอกันห้องซ้อมก่อนใครนะ`:`${who} หนูยังมือสั่น แต่จะไม่ถอยค่ะ`];
 let pt=(i,r)=>[163+Math.sin(i*Math.PI/3)*r,127-Math.cos(i*Math.PI/3)*r],poly=a=>a.map((v,i)=>pt(i,v*.89).join(',')).join(' ');
 const line128=phrases[(p.id+t.members.length)%2]
 return `<section class="join8 ${G.lotResult?'sold125':''}" style="--team8:${color}"><div><img src="${portrait(p)}" alt="${esc(p.n)}"><strong>${p.rank}</strong>${G.lotResult?'<div class="sub125">“'+line128+'”</div>':''}</div><div><small>NEW TALENT　 /　 EGO ${p.ego}</small><h2>${esc(p.n)} → ทีม${esc(t.name)}</h2>${G.lotResult?'':'<blockquote>“'+line128+'”</blockquote>'}<svg viewBox="0 0 326 260" aria-label="ทักษะ 6 ด้าน">${[20,40,60,80,100].map(v=>`<polygon points="${poly(Array(6).fill(v))}" stroke="#ffffff35" fill="none"/>`).join('')}${p.s.map((v,i)=>`<line x1="163" y1="127" x2="${pt(i,89)[0]}" y2="${pt(i,89)[1]}" stroke="#ffffff25"/>`).join('')}<polygon class="poly8" points="${poly(p.s)}" stroke="${color}" stroke-width="2.5" fill="${color}" fill-opacity=".35"/>${p.s.map((v,i)=>{let [x,y]=pt(i,112);return `<text x="${x}" y="${y}" fill="#fff" font-size="13" text-anchor="middle">${skill44[i]}<tspan x="${x}" dy="17" fill="${color}" font-weight="bold">${v} • ${grade8(v)}</tspan></text>`}).join('')}</svg></div></section>`
}
function favList8(){
 return G.pool.filter(p=>fav46(p.id)).sort((a,b)=>a.id-b.id).map(p=>{let t=G.teams.find(t=>t.members.some(m=>m.id===p.id)),now=G.stage==='auction'&&!G.lotResult&&G.pool[G.index]?.id===p.id,past=G.bidArchive46?.some(x=>x.id===p.id)||G.stage==='fill',color=t?COLORS[t.colorIndex]:now?'#ffdf90':'#cdc5d6';
 return `<div class="favItem8" style="border-color:${color};color:${color}"><img style="${past?'filter:grayscale(1);opacity:.55':''}" src="${portrait(p)}"><span style="${past?'color:#a39ea8':''}">${esc(p.n)}</span><b>${t?'● ทีม'+esc(t.name):now?'กำลังประมูล':past?'ผ่านแล้ว':'ยังไม่มา'}</b></div>`}).join('')||'<small>กด ☆ ที่การ์ดเพื่อเพิ่มรายชื่อ</small>'
}
function refreshAuction(){let l=G.live;if(!l||!$('livePrice'))return;$('livePrice').textContent=cash(l.price)+' G';$('livePrice').style.color=l.leader<0?'#efd092':COLORS[G.teams[l.leader].colorIndex??l.leader];if($('limit7')){let left=G.teams[0].money-l.draft;$('limit7').textContent=l.passed[0]?'ถอนตัวแล้ว':l.leader===0?'คุณกำลังนำ • หากชนะจะเหลือ '+cash(G.teams[0].money-l.price)+' G':left<0?'งบไม่พอ': 'หากชนะจะเหลือ '+cash(left)+' G　 ·　 เหลือที่ว่าง '+(4-G.teams[0].members.length)+' คน'}$('liveDraft').style.color=COLORS[G.teams[0].colorIndex??0];$('liveDraft').textContent=cash(l.draft)+' G';$('liveLead').textContent=l.leader<0?'ยังไม่มีข้อเสนอ':G.teams[l.leader].name+' กำลังนำ';clock125(l);$('liveClock').textContent=l.left+' s';if($('overtime43')&&l.extensions)$('overtime43').textContent='⏱ ต่อเวลาครั้งที่ '+l.extensions+' · 4 s';$('liveClock').classList.toggle('urgent47',l.left<=10);$('liveRail').classList.toggle('urgentRail47',l.left<=10);$('liveRail').style.width=Math.min(1,l.left/auctionSeconds29)*100+'%';const statesHTML=G.teams.map((t,i)=>`<span style="color:${l.passed[i]?'#aaa':COLORS[t.colorIndex??i]}">${esc(t.name)} • ${l.leader===i?'👑 นำ':l.passed[i]?'PASS':'กำลังตัดสินใจ'}</span>`).join('');stableHTML('liveStates',statesHTML);stableHTML('liveFeed',history46(l.feed));let locked=l.passed[0]||l.leader===0;for(let id of ['min7','live100','live1000','livePass'])$(id).disabled=locked;$('liveOffer').disabled=locked||l.draft>G.teams[0].money||l.draft<l.price+100;$('liveOffer').textContent=l.leader===0?'👑 คุณกำลังนำ':l.passed[0]?'PASS แล้ว':l.draft>G.teams[0].money?'เงินไม่พอ • กด PASS':'ยืนยันประมูล '+cash(l.draft)+' G'}
function soldView(){let r=G.lotResult,p=G.pool.find(p=>p.id===r.id);app.innerHTML=`<section class="panel" style="text-align:center"><h1 class="${r.w>=0?'sold47':''}">${r.w>=0?'🔨 SOLD!':'ไม่มีผู้ประมูล'}</h1>${r.w>=0&&p.s?reveal8(p,G.teams[r.w]):'<h2>'+esc(r.name)+'</h2>'}<p>${esc(G.last)}</p><p id="next8">กำลังนับถอยหลัง</p><button class="gold" onclick="nextAuction()">${G.teams[0].members.length===4?'ทีมครบ · ไปต่ออัตโนมัติ':G.teams.filter(t=>t.members.length<4).length<=1?'จัดทีมให้ครบ ›':'คนถัดไป ›'}</button></section>${teambar()}<section class="panel"><h2>LIVE BID HISTORY • รอบนี้</h2>${history46(r.feed)}</section>`}
function auctionView(){ let p=G.pool[G.index];app.innerHTML=`<h1>LIVE AUCTION • ${G.index+1}/${G.pool.length}</h1><section class="panel auctionDock"><button style="float:right" onclick="showFav8()">★ รายการโปรด</button><div class="row"><h2 id="liveClock"></h2><small id="overtime43" style="color:#ffdf97">บิดใน 3 s สุดท้าย → เริ่มนับใหม่ 4 s</small><span style="color:${COLORS[G.teams[0].colorIndex??0]}">งบของคุณ ${cash(G.teams[0].money)} G</span></div><div class="rail"><i id="liveRail"></i></div><div class="row" id="liveStates"></div><div class="row" style="justify-content:space-between"><div><small>ราคานำสด</small><h1 id="livePrice"></h1><small id="liveLead"></small></div><div><small>ข้อเสนอของคุณ</small><h2 id="liveDraft"></h2></div></div><div class="row"><button id="min7" onclick="minimum8()">ขั้นต่ำ</button><button id="live100" onclick="liveAdd(100)">+100</button><button id="live1000" onclick="liveAdd(1000)">+1,000</button><button id="livePass" onclick="livePass()">PASS</button><button id="liveOffer" type="button" class="gold" onclick="liveOffer()">เสนอราคา</button></div><div id="limit7"></div><small>กดเสนอราคาเพื่อส่งราคาทันที • หักเงินเฉพาะเมื่อชนะล็อต</small></section><div class="auctionLayout"><section>${card(p,G.seen.includes(G.index)).replace(/<img [^>]*>/,'<div style="position:relative">$&<div class="sub125" hidden id="sub125">“'+quote125(p)+'”</div></div>')}<p>เสนอราคาใหม่ได้เมื่อถูกแซง • ผู้ชนะเท่านั้นที่จ่าย</p></section><section class="panel"><h2>● LIVE BID HISTORY</h2><div id="liveFeed" class="history46"></div><details><summary>ประวัติล็อตก่อนหน้า</summary>${(G.bidArchive46||[]).map(r=>`<details><summary>${esc(r.name)} • ${r.w<0?"ไม่มีผู้ซื้อ":esc(G.teams[r.w].name)+" / "+cash(r.price)+" G"}</summary>${history46(r.feed)}</details>`).join("")}</details><small>${esc(G.last||'')}</small></section></div><h2>👥 สรุปทีมเมเทอร์</h2>${teambar()}`}
 if(mode==='favorites')return favList8()
 if(s.k==='scout')audition45()
 else if(s.k==='fill'||s.k==='confirm')fillView50()
 else if(s.k==='sold')soldView()
 else {
  offer128=Math.max(offer128,s.price+100)
  G.live={left:Math.max(0,Math.ceil((s.end-now())/1000)),price:s.price,draft:offer128,leader:local(s.leader),passed:ix.map(i=>s.p[i].done),feed:feed(s.feed),extensions:s.extensions}
  if(mode==='update'){refreshAuction();return}
  auctionView()
 }
 return app.innerHTML.replaceAll('BLIND AUDITION','STAR DISCOVERY').replaceAll('LIVE AUCTION','LIVE STAR AUCTION').replaceAll('เมเทอร์','Director').replaceAll('นำเสนอ','สมาธิ').replaceAll('อีก 8 คน','อีก 10 คน').replace(/onclick="(\w+)\(([^"]*)\)"/g,(_,fn,arg)=>'data-action="'+fn+'" data-arg="'+arg+'"')
}
function recruitDraw(s){
 const box=$('task129')
 box.innerHTML=recruit128(s)
 box.onclick=e=>{
  const b=e.target.closest('[data-action]');if(!b||b.disabled||state.i!==s.i)return
  const a=b.dataset.action,v=Number(b.dataset.arg)
  if(a==='audPage45'){soundSafe(cue45,'page');page128=v;view128='';recruitRefresh(state);scrollTo(0,0)}
  else if(a==='scout'){soundSafe(cue45,'scout');command128('scout',state.deck[v])}
  else if(a==='toggleFav46')command128('fav',v)
  else if(a==='showFav8'){
   const d=$('fav8');d.innerHTML='<div class="row"><h2>★ รายการโปรด</h2><button>ปิด</button></div><div>'+recruit128(state,'favorites')+'</div>';d.querySelector('button').onclick=()=>d.close();d.showModal()
  }else if(a==='minimum8'||a==='liveAdd'){
   offer128=a==='minimum8'?state.price+100:Math.min(state.p[state.me].cash,offer128+v)
   recruit128(state,'update')
  }else if(a==='livePass')command128('pass')
  else if(a==='liveOffer')command128('bid',offer128)
  else if(a==='pickMember'){
   const d=$('fillDialog50');d.innerHTML=image(v)+'<h2>ยืนยันรับ '+esc(names[v])+' เข้าค่าย?</h2><p>ไม่เสียเงินเพิ่ม</p><button>ยกเลิก</button><button class="gold">ยืนยันเข้าค่าย</button>'
   d.querySelector('img').style.width='150px';const buttons=d.querySelectorAll('button');buttons[0].onclick=()=>d.close();buttons[1].onclick=()=>{d.close();command128('pick',v)};d.showModal()
  }else if(['setStage','nextAuction','finishFill'].includes(a))command128('ready')
 }
}
function recruitRefresh(s){
 const p=s.p[s.me],key=JSON.stringify([page128,p.seen,p.fav])
 if(view128!==key){view128=key;recruitDraw(s);liveKey128=''}
 if(s.k==='auction'){
  const key2=[s.feed.length,s.price,p.fav.join(',')].join(':')
  if(liveKey128!==key2){liveKey128=key2;recruit128(s,'update');if(s.feed.length)soundSafe(cue45,s.feed[0].amount==null?'pass':'bid')}
 }else if(s.k!=='fill'){
  const n=s.p.filter(x=>x.done&&!x.bot).length
  notice((p.done?'✓ รอผู้เล่นอื่น · ':'')+'พร้อม '+n+'/'+s.p.filter(x=>!x.bot).length)
  for(const b of $('task129').querySelectorAll('[data-action]'))if(['scout','setStage','nextAuction','finishFill'].includes(b.dataset.action)&&p.done)disable(b,true)
 }
}

function task(){
 let s=state,{k,m,j}=s,p=s.p[s.me]
 const card=(i,sub='')=>image(i)+names[i]+'<small>'+sub+'</small>'
 if(k==='lobby'&&s.replayLobby)return '<h2>MISSION 01 · ICONIC SHOT</h2><p>ค่ายเดิม · เริ่มคะแนนใหม่ · ห้อง '+s.code+'</p><p>ให้เพื่อนเปิดสำเนาจากห้องเดิมก่อนเริ่ม</p>'+(s.me===0?'<button id="start129" class="gold wide129">เริ่มซีซัน</button>':'รอเจ้าของห้องเริ่ม')
 if(k==='lobby')return (s.useNative?'<p>V128 · เล่นแยกค่ายหลังประมูล เทียบคะแนนร่วมกัน</p>':s.live128?'<p>V3.4 · V128 ออนไลน์</p>':'<p>V3.4 · ห้องรุ่นเดิม</p>')+'<div class="skills129">'+AXES.map(([key,n,em])=>'<span>'+em+' '+(key==='g'?'สมาธิ':n)+' '+(p.profile?.[key]??65)+'</span>').join('')+'</div><h1 style="letter-spacing:.16em">'+s.code+'</h1><button id="copy129">คัดลอกลิงก์ชวนเพื่อน</button><p>รอเพื่อนเข้าห้อง · เริ่มตอนมี 2 คน ระบบจะเพิ่ม AI</p>'+(s.me===0?'<button id="start129" class="gold wide129">เริ่มซีซัน</button>'+(s.live128&&window.developer30?'<button id="fast128" class="wide129">ซ้อมออนไลน์ · จัดค่ายอัตโนมัติ เริ่ม Mission 1</button>':''):'รอเจ้าของห้องเริ่มซีซัน')
 if(k==='scout')return '<p>ประมูลตามลำดับนี้ · คนละ 10,000 G · ครบค่ายละ 4 คน</p><div class="grid129 four129">'+s.deck.map(i=>'<div class="mini129">'+card(i)+'</div>').join('')+'</div>'
 if(k==='auction')return stage(image(s.lot),names[s.lot]+' · '+(j+1)+'/12')+'<h2 id="price129"></h2><div id="bid129">'+[100,500,1000].map(v=>btn('+'+cash(v),v,'gold')).join('')+'</div><p>งบ '+cash(p.cash)+' G · '+p.stars.map(i=>names[i]).join(' / ')+'</p><small>บิดช่วง 3 วินาทีสุดท้าย ต่อเวลาเป็น 4 วินาที</small>'
 if(k==='academy'){
 const axis=[4,3,2,5,1,2,3][m-1],skill=['sing','dance','a','runway','p','g'][axis]
 const boost=i=>{const n=s.pool[i].s[axis];return ['ร้องเพลง','เต้น','การแสดง','เดินแบบ','ถ่ายแบบ','สมาธิ'][axis]+' '+n+' · '+'✦'.repeat(1+[50,60,70].filter(v=>n+(p.profile[skill]-65)*.25>=v).length)}
 return '<h2>'+(m===7?'EXCLUSIVE COACHING':'STAR ACADEMY')+'</h2><p>เลือกตัวแทน 1 คน · ✦ เพิ่มพื้นที่สีเขียวหรือเวลารับคะแนนเต็มในเกมหัวใจ</p><div class="grid129 four129">'+p.stars.map(i=>btn(card(i,boost(i)),i,'mini129')).join('')+'</div><p>'+instructions[m]+'</p>'
 }
 if(k==='intro')return stage(image(p.star),names[p.star]+' · '+esc(p.name),m%9)+'<h2>เตรียมตัว</h2><p>'+instructions[m]+'</p>'
 if(k==='third')return '<h2>อันดับ 3</h2><div class="third129">'+stage(image(s.p[s.third].star),esc(s.p[s.third].name),2)+'</div>'
 if(k==='pair')return '<h2>FINAL TWO</h2>'+Semi113.art8(13)+'<div class="pair129">'+s.pair.map(i=>'<div>'+image(s.p[i].star)+'<br>'+esc(s.p[i].name)+'</div>').join('')+'</div>'
 if(['winner','stairs','walkup','crown','fade'].includes(k)){
  const w=s.p[s.rank[0]],caption=names[w.star]+' · '+esc(w.name)
  return '<h2>'+(k==='fade'?'The End':'✦ ULTIMATE STAR')+'</h2>'+Semi113.art8(({winner:15,stairs:14,walkup:15,crown:16,fade:17})[k],['winner','crown'].includes(k)?'<div class="champ129">'+image(w.star)+'</div>':'',k==='fade'?'dim129':'')+'<h2>'+caption+'</h2>'
 }
 if(k==='result'||k==='end')return chart()+(k==='end'?'<h1>The End</h1><button id="again129">เล่นซีซันใหม่</button>':'')
 if(['dress','shoe'].includes(k)){
  let shoe=k==='shoe'
  return '<h2>เลือก'+(shoe?'รองเท้า':'ชุด')+'ที่ใช่ของคุณ</h2><p>เลือกพร้อมกัน ใครกดก่อนรับสิทธิ์ก่อน</p><div class="grid129 four129">'+(shoe?['ส้นตึก · ช้า','แก้ว · เร็ว +1 สิทธิ์','ส้นแหลม · เร็ว','คลาสสิก']:['ว่ายน้ำ · ง่าย','ราตรี · ยาก','อวกาศ · ปกติ','แต่งงาน · +1 สิทธิ์']).map((x,i)=>btn(Semi113.prop(i+(shoe?4:0))+x,i,'mini129')).join('')+'</div>'
 }
 if(s.wave){
  let model=image(p.star)
  if(k==='runway')model='<div class="show114 look115 shoe'+p.gear[1]+'" style="--from116:'+Semi113.runway116(j)+';--to116:'+Semi113.runway116(j+1)+';--shoe:#ffdaae">'+('<div class="figure115" style="background-position-x:'+p.gear[0]*100/3+'%"></div>').repeat(2)+'<i class="toe115"></i></div>'
  return stage(model,names[p.star]+' · '+(j+1)+' / '+({photo:5,walk:10,battle:5,runway:15,spot:2}[k]))+'<p>แตะตอนเส้นขาวอยู่กลางสีเขียว'+(k==='spot'?' · เก็บได้ 3 ครั้ง':'')+'</p><div class="track129"><i style="left:50%;width:'+s.wave[1]*200+'%"></i><b id="cursor129"></b></div>'+btn(formats[k])
 }
 if(k==='pose'||k==='gravity')return stage(image(p.star),k==='pose'?'FINAL POSE':'ZERO GRAVITY')+'<h1 id="watch129">0.00</h1>'+btn('หยุดที่ '+(k==='pose'?10:15)+' วินาที')+'<small>ตัวเลขจะค่อย ๆ หายไปหลัง 3 วินาที</small>'
 if(s.pattern.length)return '<b>'+formats[k]+' · '+(j+1)+' / '+(m===3?4:2)+'</b><p id="prompt129"></p><h2 id="dots129"></h2>'+ring(image(p.star),arrows)
 if(s.n)return '<p>'+formats[k]+' · '+(m===8?'กดเฉพาะ ⭐':'กดเฉพาะ 💙 ไม่มีให้รอ')+'</p>'+ring(m===8?Semi113.art8(9+Math.floor(j*4/10),'','orb118'):Film66.pic(k==='flower'?1:k==='hug'?4:7,s.me),Array.from({length:s.n},(_,a)=>a===s.target?(m===8?'⭐':'💙'):icon[(j+a)%icon.length]))
 if(k==='duel')return '<div id="spell129" class="stage129">'+Film66.pic(2,s.me)+'<strong id="warning129"></strong></div><p id="hp129"></p>'+btn('✦ ยิงเวท · หยุดเมื่อแสงแดงขึ้น')
 if(k==='stars')return Semi113.art8(s.me*3+1)+'<p>เลือกเฉพาะ ⭐ บนเวที</p><div class="grid129">'+icon.slice(0,6).map((x,i)=>btn(x,i,'mini129')).join('')+'</div>'
 if(k==='bow')return stage(image(p.star),'✦　FINAL BOW',8)
 return (k==='dance'?Semi113.art8(s.me*3)+'<h2>'+['WHITE / ORBIT','SILVER / PULSE','GOLD / FLARE'][s.me]+'</h2>':stage(image(p.star),'RUNWAY BATTLE'))+btn('แตะรัวเพื่อเก็บคะแนน')
}
function draw(){
 let s=state
 if(s.i < -1){
  app.classList.add('recruiting128')
  for(const id of ['fav8','fillDialog50'])if($(id)?.open)$(id).close()
  view128='';liveKey128='';offer128=100;lastSecond128=-1
  soundSafe(music7,s.k==='scout'?'audition':'auction')
  if(s.k==='sold')soundSafe(cue45,s.leader<0?'unsold':'sold')
  app.innerHTML=connHtml+'<div id="notice129" role="status"></div><div id="clock129" '+(s.k==='auction'?'hidden':'')+'></div><div id="task129" class="native128"></div>'
  footer();scrollTo(0,0);return
 }
 if($('fav8')?.open)$('fav8').close()
 app.classList.remove('recruiting128')
 signature=''
 soundSafe(music7,s.m===8?'last8':s.m===7?'orchestra114':s.k==='result'?'reveal':s.m?'catwalk':'setup')
 if(s.k==='intro'||s.k==='result'||s.k==='winner')soundSafe(cue45,'open')
 if(s.k==='third'||s.k==='pair')soundSafe(music7,'ten')
 if(s.k==='winner'||s.k==='crown')soundSafe(music7,'reveal')
 app.innerHTML='<small>✦　'+s.code+'　 /　'+(s.m?'MISSION 0'+s.m:'SEASON 01')+'</small><h1>'+(s.k==='lobby'?'DIRECTORS':s.k==='auction'?'LIVE STAR AUCTION':titles[s.m])+'</h1>'+connHtml+'<div class="grid129" id="teams129"></div><div class="box129"><div id="clock129"></div><div class="time129" '+(!s.end?'hidden':'')+'><i id="rail129"></i></div><div id="notice129" role="status"></div><div id="task129">'+task()+'</div></div>'
 teams();connectionStatus(connection)
 footer()
 if($('start129'))$('start129').onclick=()=>{if(state.p.length<2)return;disable($('start129'),true);notice('กำลังเริ่มซีซัน…');if(!pending.some(q=>q.op==='start'))pending.push({op:'start'});pump()}
 if($('fast128'))$('fast128').onclick=()=>{
  if(state.p.length<2||pending.some(q=>q.op==='start'))return
  disable($('fast128'),true);disable($('start129'),true)
  pending.push({op:'start',practice:true});pump()
 }
 if($('copy129'))$('copy129').onclick=async()=>{const link=new URL(location.href);link.searchParams.set('invite','1');try{await navigator.clipboard.writeText(link.href);notice('คัดลอกลิงก์แล้ว')}catch{prompt('คัดลอกลิงก์',link.href)}}
 if($('again129'))$('again129').onclick=()=>location.assign('/v2?online=1')
 $('task129').onclick=e=>{let el=e.target.closest('button[data-v]');if(el)play(+el.dataset.v+(s.k==='auction'?state.price:0))}
 scrollTo(0,0)
}
function put(id,text){let a=$(id);if(a&&a.textContent!==text)a.textContent=text}
function refresh(){
 const s=state,p=s.p[s.me]
 if(s.i < -1)return recruitRefresh(s)
 if(s.k==='lobby'){teams();disable($('fast128'),s.p.length<2||s.p.some(x=>x.avatar==null)||pending.some(q=>q.op==='start')||retryPacket?.op==='start');disable($('start129'),s.p.length<2||s.p.some(x=>x.avatar==null)||pending.some(q=>q.op==='start')||retryPacket?.op==='start')}
 s.p.forEach((x,i)=>put('line129'+i,s.k==='lobby'?(x.avatar==null?'กำลังเลือก Director':i?'พร้อม':'เจ้าของห้อง'):s.k==='auction'?x.stars.length+'/4 · '+x.cash+' G':(names[x.star]||'')+(x.done?' ✓':'')))
 if(s.k==='auction'){
  put('price129',cash(s.price)+' G · '+(s.leader<0?'เปิดประมูล':s.p[s.leader].name))
  for(let b of $('bid129').querySelectorAll('button'))disable(b,p.stars.length>=4||s.leader===s.me||s.price+(+b.dataset.v)>p.cash)
 }
 if(['academy','shoe','dress'].includes(s.k)){
  for(let b of $('task129').querySelectorAll('button')){
   let v=+b.dataset.v,owner=s.k==='academy'?s.p.findIndex(x=>x.done&&x.star===v):s.p.findIndex(x=>x.gear[+(s.k==='shoe')]===v)
   disable(b,p.done||owner>=0)
   if(owner>=0){if(b.dataset.owner!==String(owner)){b.dataset.owner=owner;b.style.borderColor=palette[owner];b.style.opacity='1'}}
  }
  if(p.done)notice('✓ เลือกแล้ว · รอเริ่มพร้อมกัน')
 }
 if(p.mark&&p.mark!==stamp){
  stamp=p.mark;const ok=p.feedback==='✓'
  notice(ok?'✓ '+(p.done?'สำเร็จ':'ถูกต้อง'):'✕ '+(s.pattern?.length?'ลองใหม่':'พลาด'))
  $('notice129').style.color=ok?'#81f4cc':'#ff8282';soundSafe(note45,ok?840:165,.13)
 }
 if(!s.pattern?.length&&!['auction','academy','shoe','dress'].includes(s.k)&&p.done){
  for(const b of $('task129').querySelectorAll('button[data-v]'))disable(b,true)
  if(!p.mark)notice('✓ ส่งแล้ว · รอรอบถัดไป')
 }
 if(s.k==='duel')put('hp129','💙'.repeat(p.hp)+' · ปีศาจ '+(40-p.hits)+' / 40')
}
function animate(){
 requestAnimationFrame(animate)
 if(state?.i < -1){
  const left=Math.max(0,Math.ceil((state.end-now())/1000))
  if(lastSecond128!==left){
   lastSecond128=left
   put('clock129',left+' s')
   if(state.k==='auction'&&$('liveClock')){recruit128(state,'update');if(left>0&&left<=10)soundSafe(note45,480,.06)}
   if(state.k==='sold')put('next8','ไปต่ออัตโนมัติใน '+left+' s')
  }
  return
 }
 if(!state||!state.end||!$('rail129')||rendered!==state.code+':'+state.i)return
 let s=state,p=s.p[s.me],t=age(),left=Math.max(0,s.end-now()),hidden=['pose','gravity'].includes(s.k)
 $('rail129').style.transform='scaleX('+(hidden?1:Math.min(1,left/(s.end-s.start)))+')'
 put('clock129',hidden?'✦':Math.ceil(left/1000)+' s'+(s.m&&s.m<8&&!['intro','result','academy'].includes(s.k)?'　·　'+p.points.toFixed(1)+' / 100':''))
 if(s.wave&&$('cursor129')&&!p.done)$('cursor129').style.left=(Math.abs(t/s.wave[0]%2-1)*100)+'%'
 if(hidden&&$('watch129')){put('watch129',t<4000?(t/1000).toFixed(2):'✦');$('watch129').style.opacity=t<4000?Math.min(1,(4000-t)/1000):1}
 if(s.pattern?.length){
  let show=t<s.mask,index=Math.floor(t/s.mask*s.pattern.length),light=show?s.pattern[index]:-1
  put('prompt129',show?'จำทิศที่สว่างทีละตัว':'กดตามลำดับ · กดผิดจะพักชั่วครู่')
  put('dots129',s.pattern.map((_,i)=>i<p.hits?'●':i===index&&show?'✦':'○').join(' '))
  for(let i=0;i<4;i++){
   let a=$('pad129'+i);if(!a)continue;disable(a,show||p.done||now()<p.blocked||left===0)
   a.classList.toggle('lit129',i===light&&(t%(s.mask/s.pattern.length))<s.mask/s.pattern.length*.82)
  }
  if(show&&lastCue!==index){lastCue=index;soundSafe(note45,360+light*100,.1)}
 }
 if(s.k==='duel'){
  const red=s.danger.some(a=>t>=a*1000&&t<a*1000+1700),soon=s.danger.some(a=>t>=a*1000-800&&t<a*1000)
  if(lastCue!==red){lastCue=red;if(red)soundSafe(note45,130,.35)}
  $('spell129').classList.toggle('danger129',red||soon)
  put('warning129',red?'หยุดยิง!':soon?'เตรียมหยุด':'ยิงได้')
 }
 if(s.k==='stars'){
  let a=(s.i+Math.floor(t/800))%6
  if(lastCue!==a){lastCue=a;for(let el of $('task129').querySelectorAll('button')){el.style.fontSize='32px';el.textContent=+el.dataset.v===a?'⭐':icon[+el.dataset.v]}}
 }
}
window.addEventListener('keydown',e=>{
 if(!state||state.i < -1||e.repeat||['INPUT','TEXTAREA','SELECT'].includes(e.target.tagName))return
 const ix=['ArrowUp','ArrowRight','ArrowDown','ArrowLeft'].indexOf(e.key)
 if(state.pattern?.length&&ix>=0){e.preventDefault();if(age()>=state.mask)play(ix)}
 else if(e.target.tagName!=='BUTTON'&&e.code==='Space'&&(state.wave||['pose','gravity','dance','flash','duel'].includes(state.k))){e.preventDefault();play(0)}
})
for(let e of ['online','pageshow'])window.addEventListener(e,()=>{if(ticket||entryAttempt)schedule(10)})
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&(ticket||entryAttempt))schedule(10)})
window.addEventListener('offline',()=>connectionStatus('● ออฟไลน์ · จะกลับห้องเดิมอัตโนมัติ'))
if(ticket||entryAttempt){app.innerHTML='<section class="box129"><h2>กำลังกลับเข้าห้อง…</h2>'+connHtml+'</section>';footer();pump()}else setup()
animate()
})()
