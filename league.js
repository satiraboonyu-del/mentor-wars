;(()=>{
const url=new URLSearchParams(location.search)
if(!url.has('online')){
 if(G.stage!=='setup'){
  const a=document.createElement('button')
  a.className='online129';a.textContent='Multiplayer 1–8';a.onclick=()=>location.assign('/v129?online=1')
  document.querySelector('header')?.appendChild(a)
 }
 return
}
const titles=['STAR DISCOVERY','ICONIC SHOT','RULE THE RUNWAY','SELL THE STORY','THE SPOTLIGHT','BEYOND LIMITS','CHEMISTRY IN ACTION','STELLAR RUNWAY','THE GRAND FINALE']
const instructions=['','จับจังหวะชัตเตอร์ในช่องเขียว 5 ภาพ ยิ่งใกล้กลางยิ่งดี','เดิน 10 จังหวะ แล้วหยุดเวลาให้ใกล้ 10 วินาที','จำลูกศร 4 • 6 • 8 • 10 ตัว แล้วกดตามลำดับ กดผิดจะพักชั่วครู่','จับเวลา 15 วินาที 3 ครั้ง เวลาจะหายหลัง 4 วินาที','ดวลจังหวะ 5 รอบ แล้วกดรัว 2 รอบ','หา 💙 เท่านั้น ถ้าไม่มีให้รอ จากนั้นยิงเวทตอนปลอดภัย','เลือกชุดและรองเท้า เดิน 15 จังหวะ แล้วโพสให้ตรง 10 วินาที','สัมภาษณ์ • เก็บดาวบนบัลลังก์ • โชว์ 7 ซีน เก็บ 60% สุดท้าย']
const palette=['#8edbff','#ff9dd6','#ffdc86'],arrows=['↑','→','↓','←'],icon=['💎','✨','💜','💛','🔥','🌙','❤️','🌟']
const formats={flower:'ให้ดอกไม้',hug:'กอด',kiss:'สารภาพรัก',throne:'THE THRONE',photo:'กดชัตเตอร์',walk:'ก้าว',runway:'เดินแบบ',battle:'ดวลท่าโพส',spot:'เก็บจังหวะ',cue:'SELL THE STORY',interview:'TOP 3 INTERVIEW'}
const cash=n=>n.toLocaleString('en-US'),image=id=>'<img alt="" src="'+portrait({pic:id})+'">',face=id=>'<img alt="" src="'+avatarArt(id)+'">',btn=(label,v=0,c='gold wide129')=>'<button class="'+c+'" data-v="'+v+'">'+label+'</button>'
const invite=url.has('invite'),code=(url.get('room')||'').toUpperCase(),saved=key=>{try{return localStorage.getItem(key)}catch{return ''}}
const save=(key,value)=>{try{localStorage.setItem(key,value)}catch{}}
const session=(key,value)=>{try{if(value===undefined)return sessionStorage.getItem(key);if(value===null)sessionStorage.removeItem(key);else sessionStorage.setItem(key,value)}catch{}}
let ticket=session('sd129:'+code)||(!invite?saved('sd129:'+code):''),state,offset=0,seq=0,avatar=Math.max(0,Math.min(7,Number(saved('sd129avatar'))||0)),fail=0,next=0,busy=false,pending=[],signature='',lastCue='',lockUntil=0,stamp=0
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
function setup(){
 app.innerHTML='<section class="box129"><small>✦ STAR DYNASTY / V129</small><h1>Multiplayer</h1><p>2 คน + AI หรือ 3 คน · เล่นพร้อมกันทั้ง 8 Mission</p>'+
 connHtml+'<div id="directorStep129">'+
 '<h2>เลือก Director ของคุณ</h2><div class="directorPreview129"><img id="avatar129" alt="Director ที่เลือก"><div><b id="selected129"></b><small>แตะรูปด้านล่างเพื่อเปลี่ยนตัวละคร</small></div></div>'+
 '<div class="grid129 four129" id="avatarGrid129">'+Array.from({length:8},(_,i)=>'<button type="button" class="mini129 avatar129" aria-label="Director '+(i+1)+'" aria-pressed="false" data-a="'+i+'">'+face(i)+'<span class="portraitLabel129">Director '+(i+1)+'</span><span class="avatarCheck129" aria-hidden="true">✓</span></button>').join('')+'</div>'+
 '<label for="who129">ชื่อ Director</label><input id="who129" maxlength="22" placeholder="ชื่อ Director" autocomplete="nickname">'+skillBoard()+
 '<div id="directorError129" role="status"></div><div class="nextDock129"><button type="button" id="next129" class="online129 wide129">ถัดไป · เลือกห้อง →</button></div></div>'+
 '<div id="roomStep129" hidden><div class="directorPreview129"><img id="roomAvatar129" alt="Director ของคุณ"><div><b id="roomName129"></b><small id="roomSkill129"></small></div></div><h2>เลือกห้องแข่งขัน</h2>'+
 '<button type="button" id="create129" class="gold wide129">สร้างห้องใหม่</button><label for="code129">รหัสห้องเพื่อน</label><input id="code129" maxlength="6" placeholder="รหัสห้อง 6 ตัว" autocapitalize="characters" autocomplete="off"><button type="button" id="join129" class="online129 wide129">เข้าห้องเพื่อน</button><div id="notice129" role="status"></div><button type="button" id="editDirector129">← แก้ไข Director</button></div></section>'
 const pick=i=>{
  avatar=i
  for(let el of $('avatarGrid129').querySelectorAll('[data-a]')){
   const selected=+el.dataset.a===i
   el.classList.toggle('pick129',selected);el.setAttribute('aria-pressed',String(selected))
  }
  $('avatar129').src=avatarArt(i)
  put('selected129','Director '+(i+1)+' · เลือกแล้ว')
 }
 $('avatarGrid129').onclick=e=>{let el=e.target.closest('button[data-a]');if(el)pick(+el.dataset.a)}
 pick(avatar)
 $('code129').value=code.slice(0,6);$('who129').value=saved('sd129name')||''
 try{const q=JSON.parse(saved('director129'));if(q&&AXES.every(([k])=>Number.isInteger(q[k])&&q[k]>=40&&q[k]<=90)&&AXES.reduce((n,[k])=>n+q[k],0)===390)AXES.forEach(([k])=>$('mp'+k).value=q[k])}catch{}
 function formData(){
  const name=$('who129').value.trim(),profile=readSkills()
  if(!name){put('directorError129','กรุณาใส่ชื่อ Director');$('who129').focus();return null}
  const v=Object.values(profile)
  if(v.some(n=>!Number.isInteger(n)||n<40||n>90)||v.reduce((a,b)=>a+b,0)!==390){put('directorError129','กรุณาจัดทักษะให้ครบ 390 แต้ม');return null}
  return {name,avatar,profile}
 }
 $('next129').onclick=()=>{
  const data=formData();if(!data)return
  try{localStorage.setItem('sd129avatar',String(avatar));localStorage.setItem('sd129name',data.name);localStorage.setItem('director129',JSON.stringify(data.profile))}catch{}
  $('roomAvatar129').src=avatarArt(avatar);put('roomName129',data.name);put('roomSkill129',$('mplabel24').textContent+' · 390 แต้ม')
  $('directorStep129').hidden=true;$('roomStep129').hidden=false;scrollTo(0,0)
 }
 $('editDirector129').onclick=()=>{if(busy||entryAttempt)return;$('roomStep129').hidden=true;$('directorStep129').hidden=false;put('directorError129','');scrollTo(0,0)}
 for(let op of ['create','join'])$(op+'129').onclick=()=>{
  if(busy||entryAttempt)return
  const data=formData();if(!data){$('editDirector129').click();return}
  let room=$('code129').value.trim().toUpperCase()
  if(op==='join'&&!/^[A-Z0-9]{6}$/.test(room)){notice('กรุณาใส่รหัสห้อง 6 ตัว');$('code129').focus();return}
  if(op==='join'&&(session('sd129:'+room)||(!invite&&saved('sd129:'+room))))return location.assign('/v129?online=1&room='+encodeURIComponent(room))
  soundSafe(unlock45);notice(op==='create'?'กำลังสร้างห้อง…':'กำลังเข้าห้อง…')
  entryAttempt={op,code:room,...data,entry:entryId()}
  session('sd129entry',JSON.stringify(entryAttempt))
  entryControls();pump()
 }
 window.mpRadar()
 footer();connectionStatus(connection);entryControls()
}
function footer(){
 const el=document.createElement('div')
 el.innerHTML='<button id="return129">← หน้าหลัก / ทดลอง</button>'
 let last=saved('sd129room')
 if(!state&&last&&(session('sd129:'+last)||saved('sd129:'+last)))el.innerHTML+='<button id="resume129">กลับห้อง '+esc(last)+'</button>'
 app.appendChild(el)
 $('return129').onclick=()=>{session('sd129entry',null);location.assign('/v129')}
 if($('resume129'))$('resume129').onclick=()=>location.assign('/v129?online=1&room='+encodeURIComponent(last))
}
function notice(t){if($('notice129'))$('notice129').textContent=t}
function entryControls(){
 for(const id of ['create129','join129','editDirector129'])disable($(id),!!entryAttempt)
}
function schedule(ms){
 clearTimeout(next)
 if((ticket&&(state?.k!=='end'||!rendered))||entryAttempt)next=setTimeout(pump,Math.max(20,ms))
}
function valid(q){
 if(!state)return false
 if(q.op==='start')return state.k==='lobby'
 if(q.op!=='play'||q.i!==state.i||now()>=state.end+350||state.p[state.me].done)return false
 return (q.batch||[q]).some(x=>x.seq>state.p[state.me].seq)
}
function pump(){
 clearTimeout(next)
 if(busy)return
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
     const room=state?.code||code
     try{if(saved('sd129:'+room)===ticket)localStorage.removeItem('sd129:'+room)}catch{}
     session('sd129:'+room,null);ticket='';state=null;retryPacket=null;pending=[];rendered='';connection='';setup();put('directorError129',r.error+' · โปรดเลือกห้องอีกครั้ง')
    }else if(b.op==='create'||b.op==='join'){
     entryAttempt=null;session('sd129entry',null);entryControls();fail=0;connectionStatus('')
     if(!$('notice129')||$('roomStep129')?.hidden){setup();put('directorError129',r.error)}else notice(r.error)
    }else if(b.op==='poll'){throw Error('temporary response')}
    else {notice(r.error||'คำสั่งไม่สำเร็จ');fail=0;connectionStatus('')}
    return
   }
   throw Error('temporary response')
  }
  if(!r.p?.[r.me]||!Number.isFinite(r.now)||!Number.isInteger(r.i))throw Error('invalid response')
  if(r.token){
   ticket=r.token;entryAttempt=null;session('sd129entry',null);session('sd129:'+r.code,ticket)
   if(!invite||!saved('sd129:'+r.code))save('sd129:'+r.code,ticket);save('sd129room',r.code);save('sd129name',r.p[r.me].name);save('sd129avatar',String(r.p[r.me].avatar));save('director129',JSON.stringify(r.p[r.me].profile))
   try{history.replaceState(null,'','/v129?online=1&room='+r.code)}catch{}
  }
  let received=Date.now(),diff=r.now-(received+t)/2
  if(!state)offset=diff
  else if(received-t<700)offset+=Math.max(-65,Math.min(65,(diff-offset)*.4))
  else if(fail||Math.abs(diff-offset)>1800)offset=diff
  fail=0;lastSync=received;connectionStatus('');success=true
  const changed=state?.i!==r.i||state?.code!==r.code
  state=r;seq=Math.max(seq,r.p[r.me].seq||0)
  if(changed){pending=pending.filter(q=>q.i===r.i);lockUntil=0;stamp=0;lastCue=''}
  const key=r.code+':'+r.i
  try{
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
  if(b.op==='play'||b.op==='start')retryPacket=b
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
 return '<div class="chip129" style="--c:'+palette[i]+'">'+face(p.avatar)+'<b>'+esc(p.name)+(i===state.me?' • คุณ':'')+'</b><div id="line129'+i+'"></div></div>'
}
function teams(){
 const el=$('teams129')
 if(!el)return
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
 if(s.rank)for(let [lab,fn] of [['40%',i=>s.p[i].scores.slice(0,7).reduce((a,b)=>a+b,0)*.4/7],['60%',i=>s.p[i].scores[7]*.6],['รวม',i=>s.totals[i]]])rows+='<b>'+lab+'</b>'+list.map(i=>'<b style="color:'+palette[i]+'">'+fn(i).toFixed(2)+'</b>').join('')
 const w=s.p[list[0]]
 return stage(image(w.star),(s.rank?'✦ SUPREME DIRECTOR · ':'MISSION CHAMPION · ')+esc(w.name)+' / '+names[w.star],8)+'<div class="score129">'+rows+'</div>'
}
function ring(inner,labels,vals){
 return '<div class="ring129"><div class="core129">'+inner+'</div>'+labels.map((x,i)=>{let a=Math.PI*2*i/labels.length+(labels.length===2?-Math.PI/2:0);return '<button id="pad129'+i+'" style="left:'+(50+39*Math.sin(a))+'%;top:'+(50-39*Math.cos(a))+'%" data-v="'+(vals?.[i]??i)+'">'+x+'</button>'}).join('')+'</div>'
}
function task(){
 let s=state,{k,m,j}=s,p=s.p[s.me]
 const card=(i,sub='')=>image(i)+names[i]+'<small>'+sub+'</small>'
 if(k==='lobby')return '<div class="skills129">'+AXES.map(([key,n,em])=>'<span>'+em+' '+(key==='g'?'สมาธิ':n)+' '+(p.profile?.[key]??65)+'</span>').join('')+'</div><h1 style="letter-spacing:.16em">'+s.code+'</h1><button id="copy129">คัดลอกลิงก์ชวนเพื่อน</button><p>รอเพื่อนเข้าห้อง · เริ่มตอนมี 2 คน ระบบจะเพิ่ม AI</p>'+(s.me===0?'<button id="start129" class="gold wide129">เริ่มซีซัน</button>':'รอเจ้าของห้องเริ่มซีซัน')
 if(k==='scout')return '<p>ประมูลตามลำดับนี้ · คนละ 10,000 G · ครบค่ายละ 4 คน</p><div class="grid129 four129">'+s.deck.map(i=>'<div class="mini129">'+card(i)+'</div>').join('')+'</div>'
 if(k==='auction')return stage(image(s.lot),names[s.lot]+' · '+(j+1)+'/12')+'<h2 id="price129"></h2><div id="bid129">'+[100,500,1000].map(v=>btn('+'+cash(v),v,'gold')).join('')+'</div><p>งบ '+cash(p.cash)+' G · '+p.stars.map(i=>names[i]).join(' / ')+'</p><small>บิดช่วง 3 วินาทีสุดท้าย ต่อเวลาเป็น 4 วินาที</small>'
 if(k==='academy')return '<h2>'+(m===7?'EXCLUSIVE COACHING':'STAR ACADEMY')+'</h2><p>เลือกตัวแทน 1 คน · ✦ เพิ่มพื้นที่สีเขียวหรือเวลารับคะแนนเต็มในเกมหัวใจ</p><div class="grid129 four129">'+p.stars.map(i=>btn(card(i,'✦'.repeat(1+(i*7+m*3)%4)),i,'mini129')).join('')+'</div><p>'+instructions[m]+'</p>'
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
 signature=''
 soundSafe(music7,s.m===8?'last8':s.m===7?'orchestra114':s.k==='result'?'reveal':s.m?'catwalk':'setup')
 if(s.k==='intro'||s.k==='result'||s.k==='winner')soundSafe(cue45,'open')
 if(s.k==='third'||s.k==='pair')soundSafe(music7,'ten')
 if(s.k==='winner'||s.k==='crown')soundSafe(music7,'reveal')
 app.innerHTML='<small>✦　'+s.code+'　 /　'+(s.m?'MISSION 0'+s.m:'SEASON 01')+'</small><h1>'+(s.k==='lobby'?'DIRECTORS':s.k==='auction'?'LIVE STAR AUCTION':titles[s.m])+'</h1>'+connHtml+'<div class="grid129" id="teams129"></div><div class="box129"><div id="clock129"></div><div class="time129" '+(!s.end?'hidden':'')+'><i id="rail129"></i></div><div id="notice129" role="status"></div><div id="task129">'+task()+'</div></div>'
 teams();connectionStatus(connection)
 footer()
 if($('start129'))$('start129').onclick=()=>{if(state.p.length<2)return;disable($('start129'),true);notice('กำลังเริ่มซีซัน…');if(!pending.some(q=>q.op==='start'))pending.push({op:'start'});pump()}
 if($('copy129'))$('copy129').onclick=async()=>{const link=new URL(location.href);link.searchParams.set('invite','1');try{await navigator.clipboard.writeText(link.href);notice('คัดลอกลิงก์แล้ว')}catch{prompt('คัดลอกลิงก์',link.href)}}
 if($('again129'))$('again129').onclick=()=>location.assign('/v129?online=1')
 $('task129').onclick=e=>{let el=e.target.closest('button[data-v]');if(el)play(+el.dataset.v+(s.k==='auction'?state.price:0))}
 scrollTo(0,0)
}
function put(id,text){let a=$(id);if(a&&a.textContent!==text)a.textContent=text}
function refresh(){
 const s=state,p=s.p[s.me]
 if(s.k==='lobby'){teams();disable($('start129'),s.p.length<2||pending.some(q=>q.op==='start')||retryPacket?.op==='start')}
 s.p.forEach((x,i)=>put('line129'+i,s.k==='lobby'?(i?'พร้อม':'เจ้าของห้อง'):s.k==='auction'?x.stars.length+'/4 · '+x.cash+' G':(names[x.star]||'')+(x.done?' ✓':'')))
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
 if(!state||e.repeat||['INPUT','TEXTAREA','SELECT'].includes(e.target.tagName))return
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
