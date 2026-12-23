// Separate network mode; existing single-player UI remains available.
const MP={active:false,session:null,state:null,busy:false,polling:false,cat:0,page:0,draft:100,plea:0,frameKey:'',lastRev:-1,offset:0,localStage:'',lastClock:null,generation:0,lastSeen8:0};
const SOLO={render,save,startSeason,scout,toggleFav46,audPage45,setStage,liveOffer,livePass,liveAdd,nextAuction,confirmFill50,commitTeam53,commitClass51,private44,category46,lockNom54,enterJudge57,advancePlea57,decide54,nextTraining54,blackTick54,fillView50,liveView};
const mpButton=document.createElement('button');mpButton.className='gold';mpButton.textContent='🌐 Multiplayer';mpButton.onclick=mpOpen;document.querySelector('header').append(mpButton);
const mpBanner=document.createElement('div');mpBanner.style='position:sticky;top:0;z-index:3;background:#241b30;padding:8px 14px;color:#efd092;text-align:center;display:none';document.querySelector('header').after(mpBanner);
const RKEY='mw-runway42';const LABKEY='mw-my-lips-room';const MPKEY='mw22-room';
const mpRecovery=document.createElement('button');mpRecovery.textContent='↻ กู้คืน Campaign 1';mpRecovery.className='gold';mpRecovery.style='display:none;margin:6px auto;width:min(95%,480px);position:relative;z-index:10';mpBanner.after(mpRecovery);mpRecovery.onclick=()=>{location.assign('/recover')};
const mpReconnect22=document.createElement('button');mpReconnect22.textContent='↻ เชื่อม Campaign ใหม่ (ไม่ล้างคะแนน)';mpReconnect22.className='gold';mpReconnect22.style='display:none;position:relative;z-index:10;margin:6px auto';mpRecovery.after(mpReconnect22);mpReconnect22.onclick=()=>{if(MP.active&&MP.state?.stage==='campaign'){MP.photoLink=null;MP.frameKey='';mpCampaign()}};
function mpStored(){try{return JSON.parse(localStorage.getItem(MPKEY)||localStorage.getItem('mw59-room')||'null')}catch{return null}}
function mpMsg(s){if(mpBanner.textContent!==s)mpBanner.textContent=s;mpBanner.style.display='block'}
let joining40=false,lookup40=0
function mpOpen(){
 if(MP.active||joining40)return
 if(devMode)exitDev()
 closeScene51();clearInterval(liveTimer);stopBlack54();frame.hidden=true;app.hidden=false
 if($('bar8'))$('bar8').style.display='none';$('menu7').hidden=true;mpButton.hidden=true;$('status').textContent='MULTIPLAYER'
 let saved;try{saved=mpStored()}catch{}
 history.replaceState(null,'','#multiplayer')
 app.innerHTML=`<style>
 #hub40{max-width:1080px;margin:auto;padding:12px 0 36px;color:#f9f4fc;text-align:left}
 #hub40 .hero40{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;margin-bottom:18px}
 #hub40 h1{font:normal clamp(34px,6vw,62px) Georgia;color:#ffe0ab;margin:4px 0;letter-spacing:-1px}
 #hub40 small{color:#dfb987;letter-spacing:3px}#hub40 h2{font-size:21px;margin:0 0 14px}
 #hub40 .grid40{display:grid;grid-template-columns:1.18fr 1fr;gap:18px;align-items:start}
 #hub40 .card40{padding:clamp(15px,2vw,26px);border:1px solid #ffffff23;background:linear-gradient(145deg,#332638,#191724);border-radius:22px;min-width:0}
 #hub40 label{display:block;margin:13px 0;font-size:14px;color:#e4d8e8}
 #hub40 input:not([type=checkbox]),#hub40 select{display:block;width:100%;box-sizing:border-box;padding:12px;border-radius:10px;background:#100f1b;color:white;border:1px solid #57475e;font-size:16px;margin-top:5px}
 #hub40 .faces40{display:grid;grid-template-columns:repeat(4,1fr);gap:9px}
 #hub40 .faces40 button{margin:0;padding:3px;border:2px solid transparent;border-radius:14px;position:relative}
 #hub40 .faces40 img{width:100%;aspect-ratio:4/5;display:block;border-radius:10px;object-fit:cover}
 #hub40 [aria-pressed=true]{border-color:#ffd78a!important;background:#573f34;color:#ffdc9b}
 #hub40 .faces40 [aria-pressed=true]:after{content:'✓';position:absolute;right:6px;bottom:6px;background:#ffda97;color:#180c15;border-radius:50%;width:24px}
 #hub40 button:disabled{filter:grayscale(1);opacity:.4}
 #hub40 .tabs40{display:grid;grid-template-columns:1fr 1fr;gap:6px}
 #hub40 #mpCode{text-align:center;letter-spacing:7px;font: bold 26px monospace}
 #hub40 summary{cursor:pointer;padding:14px 0;color:#ffda99}
 #hub40 #go40{width:100%;margin:10px 0 0;font-size:18px}
 #hub40 #mpError{color:#ff9eab;white-space:normal}
 #hub40 .resume40{margin:0 0 16px;border-color:#67bda0;color:#98f1cf}
 @media(max-width:760px){#hub40 .grid40{grid-template-columns:1fr}#hub40 .card40{padding:14px}}
 </style><div id="hub40"><div class="hero40"><div><small>STAR DYNASTY · M01–06</small><h1>Multiplayer</h1></div><button onclick="back40()">← กลับหน้าแรก</button></div>
 ${saved?'<button class="resume40" onclick="mpResume()">↻ กลับห้องเดิม · '+esc(saved.room)+'</button>':''}
 ${rwSaved42()?'<button class="resume40" onclick="mpResume(false,rwSaved42())">↻ Runway · '+esc(rwSaved42().room)+'</button>':''}
 ${labStored()?'<button class="resume40" onclick="mpResume(true)">↻ MY LIPS · '+esc(labStored().room)+'</button>':''}
 <div class="grid40"><section class="card40"><h2>01　สร้างเมนเทอร์</h2>
 <label>ชื่อเมนเทอร์<input id="mpName" maxlength="24" placeholder="ชื่อที่เพื่อนเห็น" autocomplete="nickname"></label>
 <label>สีทีม<select id="mpColor">${COLOR_NAMES.map((c,i)=>`<option value="${i}">${c}</option>`).join('')}</select></label>
 <div class="faces40">${mentorPortraits.map((x,i)=>`<button data-mp-avatar="${i}" onclick="mpAvatar(${i})"><img src="${x}" alt="เมนเทอร์ ${i+1}"></button>`).join('')}</div><input type="hidden" id="mpAvatar" value="0">
 <details><summary>ปรับสายและทักษะ · เริ่มต้นสมดุล 390 แต้ม</summary><div id="mpRadar"></div>${board24('mp_')}</details></section>
 <section class="card40"><h2>02　เลือกห้อง</h2><div class="tabs40"><button id="host40" onclick="mode40(true)">สร้างห้อง</button><button id="guest40" onclick="mode40(false)">เข้าห้องเพื่อน</button></div>
 <div id="make40"><label>จำนวนผู้เล่น<select id="mpMode"><option value="2ai">2 คน + AI 1 ทีม</option><option value="3human">3 คน</option></select></label><label>เริ่มเกมจาก<select id="mode42"><option value="0">เล่นเต็มซีซัน</option><option value="2">ทดลอง Campaign 02 · Runway</option><option value="3">ทดลอง Campaign 03 · MY LIPS</option><option value="4">ทดลอง Campaign 04 · ZERO GRAVITY</option><option value="5">ทดลอง Campaign 05 · RUNWAY BATTLE</option><option value="6">ทดลอง Campaign 06 · HEARTSPELL</option></select></label><p>สร้างห้องแล้วแชร์รหัส 6 ตัวให้เพื่อน</p></div>
 <div id="enter40" hidden><label>รหัสห้องจากเพื่อน<input id="mpCode" maxlength="6" placeholder="ABC123" autocapitalize="characters" oninput="inspect40()"></label><p id="hint40"></p></div>
 <button class="gold" id="go40" onclick="mpJoin(!$('make40').hidden)">สร้างห้อง</button><p id="mpError" role="alert"></p><p>หากเน็ตหลุด ให้กลับมาด้วยเบราว์เซอร์เดิม ระบบจะใช้ที่นั่งเดิมของคุณ</p></section></div></div>`
 mpAvatar(0);mpRadar();mode40(true);scrollTo(0,0)
}
function stable129(id,html){const node=$(id);if(node&&node.last129!==html){node.innerHTML=html;node.last129=html}}
function back40(){if(joining40)return;if(location.pathname.startsWith('/rooms'))return location.assign('/v128');lookup40++;history.replaceState(null,'',location.pathname);location.reload()}
function mode40(host){if(joining40)return;$('make40').hidden=!host;$('enter40').hidden=host;$('host40').setAttribute('aria-pressed',host);$('guest40').setAttribute('aria-pressed',!host);$('go40').textContent=host?'สร้างห้องและรับรหัส':'เข้าร่วมเกม';$('mpError').textContent='';inspect40()}
async function inspect40(){
 const id=++lookup40,box=$('mpCode'),hint=$('hint40')
 box.value=box.value.toUpperCase().replace(/[^A-Z0-9]/g,'');hint.textContent=''
 const faces=[...document.querySelectorAll('[data-mp-avatar]')],colors=[...$('mpColor').options]
 for(let el of [...faces,...colors])el.disabled=false
 if($('enter40').hidden||box.value.length!==6)return
 try{let r=await mpFetch('/api/availability?room='+box.value);if(id!==lookup40||!$('hub40'))return
 faces.forEach((el,i)=>el.disabled=r.faces.includes(i));colors.forEach((el,i)=>el.disabled=r.colors.includes(i))
 if(faces[+$('mpAvatar').value].disabled&&faces.some(x=>!x.disabled))mpAvatar(faces.findIndex(x=>!x.disabled))
 if(colors[+$('mpColor').value].disabled&&colors.some(x=>!x.disabled))$('mpColor').value=colors.findIndex(x=>!x.disabled)
 hint.textContent=r.open?'เลือกสีและรูปที่ว่างให้แล้ว · เปลี่ยนได้ก่อนเข้าห้อง':'ห้องเต็มหรือเริ่มเกมแล้ว'
 }catch(e){if(id===lookup40)hint.textContent=e.message}
}
function lock40(v){joining40=v;document.querySelectorAll('#hub40 button').forEach(el=>{if(!el.hasAttribute('data-mp-avatar'))el.disabled=v});if(v)$('mpError').textContent='กำลังเชื่อมต่อ…'}
function err40(e){if($('mpError')){$('mpError').textContent=e.message;$('mpError').scrollIntoView({block:'center'})}}
function mpAvatar(i){$('mpAvatar').value=i;document.querySelectorAll('[data-mp-avatar]').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.mpAvatar===i)))}
function mpRadar(){paint24('mp_');let v=AXES.map(([k])=>+$('mp_'+k).value),sum=v.reduce((a,b)=>a+b,0);$('mpSum').textContent=sum+'/390';$('mpSum').className=sum>390?'warn':'good';let pt=(i,n)=>[120+Math.sin(i*Math.PI/3)*n*.78,105-Math.cos(i*Math.PI/3)*n*.78],poly=v=>v.map((n,i)=>pt(i,n).join(',')).join(' ');$('mpRadar').innerHTML=`<svg viewBox="0 0 240 215" style="max-width:270px;display:block;margin:auto">${[20,40,60,80,100].map(n=>`<polygon points="${poly(Array(6).fill(n))}" fill="none" stroke="#675376"/>`).join('')}<polygon points="${poly(v)}" fill="#efd09244" stroke="#efd092" stroke-width="2"/>${v.map((n,i)=>`<text x="${pt(i,118)[0]}" y="${pt(i,118)[1]+4}" fill="white" text-anchor="middle" font-size="12">${AXES[i][2]} ${n}</text>`).join('')}</svg>`}
async function mpFetch(path,b){let headers={'Content-Type':'application/json'};if(MP.session)headers.Authorization='Bearer '+MP.session.token;let ctl=new AbortController(),timer=setTimeout(()=>ctl.abort(),path.startsWith("/api/state")?6500:15000);try{let r=await fetch(path,{method:b?'POST':'GET',headers,body:b?JSON.stringify(b):undefined,cache:'no-store',signal:ctl.signal});let j=await r.json();if(!r.ok)throw Object.assign(Error(j.error||'เชื่อมต่อไม่สำเร็จ'),{status:r.status});return j}catch(e){if(e.name==='AbortError')throw Error('เซิร์ฟเวอร์ตอบช้า • ลองเชื่อมต่อใหม่');throw e}finally{clearTimeout(timer)}}
async function mpJoin(create){if(joining40||MP.active)return;lock40(true);try{
if(!$('mpName').value.trim())throw Error('กรุณาใส่ชื่อเมนเทอร์')
if(!create&&$('mpCode').value.length!==6)throw Error('กรอกรหัสห้อง 6 ตัว')
if(location.protocol==='file:')throw Error('ต้องเปิดเกมจากเซิร์ฟเวอร์ก่อน');let profile=Object.fromEntries(AXES.map(([k])=>[k,+$('mp_'+k).value]));let r=await mpFetch('/api/'+(create?'create':'join'),{room:$('mpCode').value.trim(),name:$('mpName').value,color:+$('mpColor').value,avatar:+$('mpAvatar').value,profile,mode:$('mpMode').value,campaignSync:true,lab78:create&&$('mode42').value==='6',lab60:create&&$('mode42').value==='5',lab55:create&&$('mode42').value==='4',lab33:create&&$('mode42').value==='3',lab42:create&&$('mode42').value==='2'});MP.session={room:r.room,token:r.token};try{localStorage.setItem(r.state.lab42?RKEY:r.state.lab33?LABKEY:MPKEY,JSON.stringify(MP.session))}catch{}mpStart(r.state)}catch(e){err40(e)}finally{lock40(false)}}
function rwSaved42(){try{return JSON.parse(localStorage.getItem(RKEY))}catch{return null}}
function labStored(){try{return JSON.parse(localStorage.getItem(LABKEY))}catch{return null}}
async function mpResume(lab=false,existing=null){if(joining40||MP.active)return;lock40(true);try{MP.session=existing||(lab?labStored():mpStored());if(!MP.session)throw Error('ไม่พบเซฟห้อง');let s=await mpFetch('/api/state?room='+MP.session.room);try{localStorage.setItem(s.lab42?RKEY:s.lab33?LABKEY:MPKEY,JSON.stringify(MP.session))}catch{}mpStart(s)}catch(e){err40(e)
 const saved=MP.session
 if(saved?.token&&(!e.status||e.status>=500))setTimeout(()=>{
 if(!MP.active&&!joining40&&MP.session===saved&&$('hub40'))mpResume(lab,saved)
 },3500)
}finally{lock40(false)}}
function mpStart(s){try{localStorage.setItem('mw62-'+s.code,JSON.stringify(MP.session))}catch{};if($('bar8')){$('bar8').hidden=false;$('bar8').style.display=''}lookup40++;mpButton.hidden=false;try{sessionStorage.setItem('mw40active',JSON.stringify(MP.session))}catch{};clearInterval(MP.timer);MP.generation++;MP.active=true;MP.lastRev=-1;MP.state=null;MP.drawLot=null;MP.retryAt=MP.failures=0;MP.polling=false;MP.busy=false;MP.frameKey='';MP.photoLink=null;MP.rwReady=false;MP.lastLeader=-1;MP.lastClock=null;MP.draft=100;MP.plea=0;MP.solo=G;mpButton.textContent='🌐 ออกจากห้อง (กลับมาได้)';mpButton.onclick=mpLeave;document.querySelectorAll('header button,header label').forEach(el=>{if(el!==mpButton&&el.id!=='seasonSound')el.hidden=true});$('menu7').hidden=true;$('devPanel').close();closeScene51();lastScene51='';MP.timer=setInterval(mpPoll,650);try{mpAccept(s)}catch(e){mpMsg('⚠ กำลังลองโหลดสถานะห้องใหม่ • '+e.message)}}
function mpLeave(){Film66.stop();MP.heartKey=null;Battle57.stop();Zero50.stop();MP.zeroKey=null;tools42.hidden=true;try{sessionStorage.removeItem('mw40active')}catch{}history.replaceState(null,'',location.pathname);mpReconnect22.style.display='none';MP.photoLink=null;mpRecovery.style.display='none';clearInterval(MP.timer);MP.generation++;MP.polling=false;MP.busy=false;MP.rwReady=false;frame.removeAttribute('src');MP.active=false;MP.state=null;MP.frameKey='';frame.onload=null;frame.removeAttribute('srcdoc');stopBlack54();clearInterval(music45);G=MP.solo;lastScene51='';MP.lastRev=-1;mpBanner.style.display='none';mpButton.textContent='🌐 Multiplayer';mpButton.onclick=mpOpen;document.querySelectorAll('header button,header label').forEach(el=>el.hidden=false);$('menu7').hidden=false;if($('bar8'))$('bar8').hidden=true;mpOpen()}
async function mpPoll(){if(Date.now()<MP.retryAt||!MP.active||MP.polling||MP.busy||navigator.onLine===false)return;let gen=MP.generation,room=MP.session.room;MP.polling=true;try{let s=await mpFetch('/api/state?room='+room);if(MP.active&&MP.generation===gen&&MP.session.room===room)mpAccept(s)}catch(e){if(MP.active&&MP.generation===gen){
 MP.retryAt=Date.now()+Math.min(5000,800*2**Math.min(4,MP.failures++))
 if(MP.failures>=2)mpMsg('⚠ กำลังเชื่อมกลับห้องเดิม • '+e.message)
}}finally{if(MP.generation===gen)MP.polling=false}}
async function mpAction(action,value,extra={}){if(!MP.active||MP.busy)return false;MP.busy=true;let room=MP.session.room,gen=MP.generation;try{let data={room,action,value,...extra,op40:Array.from(crypto.getRandomValues(new Uint32Array(4))).join('-')},s
try{s=await mpFetch('/api/action',data)}catch(e){
 if(e.status&&e.status<500||!MP.active||MP.generation!==gen)throw e
 mpMsg('กำลังตรวจสอบคำสั่งล่าสุด…')
 s=await mpFetch('/api/action',data)
}if(!MP.active||MP.generation!==gen||MP.session.room!==room)return false;mpAccept(s);return true}catch(e){if(MP.active&&MP.generation===gen)mpMsg('⚠ '+e.message);return false}finally{if(MP.generation===gen)MP.busy=false}}
function zeroProject55(s,ids){
 let q=s.zero,k=q.phase,u=q.seats?.[s.me],local=G?.zero,old=MP.zeroPhase,off=MP.offset
 MP.zeroPhase=q.phase+q.r
 if(k==='choose'&&q.ready.includes(s.me)||k==='live'&&u.done)k='wait'
 else if(k==='live'&&u.locked)k='lock'
 let a={k,r:q.r,rows:q.rows.map(row=>ids.map(i=>row[i])),id:u?.id,help:q.help[s.me],used:q.used[s.me],wall:q.start-off,pickEnd:q.end-off,until:q.end-off,lockEnd:u?.lockEnd-off,pending:u?.time,hint:u?.hint}
 if(k==='choose'&&old===MP.zeroPhase&&['practice','sample'].includes(local?.k)&&Date.now()<a.pickEnd){for(let key of ['k','practiceWall','sample','sampleUntil'])a[key]=local[key]}
 return a
}
function mpProject(s){let ids=[s.me,...s.teams.map((_,i)=>i).filter(i=>i!==s.me)],ix=i=>i<0?i:ids.indexOf(i),mine=s.teams[s.me];let feed=f=>(f||[]).map(x=>({...x,i:ix(x.i)})),lot=r=>r?{...r,w:ix(r.w),feed:feed(r.feed)}:null,rs=a=>(a||[]).map(r=>({...r,teamIndex:ix(r.teamIndex)}));let b=s.black?{...s.black,winner:ix(s.black.winner),losers:s.black.losers.map(ix),nominees:s.black.nominees.map(n=>({...n,ti:ix(n.ti)})),survivors:s.black.survivors?.map(n=>({...n,ti:ix(n.ti)})),eliminated:s.black.eliminated?{...s.black.eliminated,ti:ix(s.black.eliminated.ti)}:undefined,deadline:s.black.deadline-MP.offset,pleaIndex57:MP.plea}:null;
if(b?.phase==='prep')for(let ti of s.black.sent||[])if(ti!==s.me)b.nominees.push({ti:ix(ti)});
return {stage:s.stage,safe9:ids.map(i=>s.runway?.safeIds?.[i]),name:mine.name,profile:mine.profile,colorIndex:mine.colorIndex,teams:ids.map(i=>({...s.teams[i],avatar:avatarArt(s.teams[i].avatarIndex)})),pool:s.pool,index:s.index,scouts:mine.scouts,seen:mine.seen,favorites46:mine.favorites,audPage45:MP.page,greetings45:greetings45.slice(0,s.pool.length),tp:mine.tp,acadCat46:MP.cat,group54:MP.cat,zero:s.stage==='zero'?zeroProject55(s,ids):undefined,private8:mine.private8,classDone51:mine.classDone,acadLog:mine.log,trainingBefore52:mine.before,campaignNo54:s.campaign,history54:s.history.map(h=>({...h,results:rs(h.results)})),results:rs(s.results),fillOrder50:(s.fillOrder||[]).map(ix),black54:b,live:s.live?{...s.live,index:s.index,leader:ix(s.live.leader),passed:ids.map(i=>s.live.passed[i]),feed:feed(s.live.feed),left:Math.max(0,Math.ceil((s.live.deadline-s.serverTime)/1000)),draft:MP.draft}:null,lotResult:lot(s.lotResult),bidArchive46:s.archive.map(lot),last:s.lotResult?(s.lotResult.w<0?'ไม่มีผู้ซื้อ':s.teams[s.lotResult.w].name+' • '+cash(s.lotResult.price)+' G'):''}}
function mpAccept(s){if(s.rev<MP.lastRev||(s.rev===MP.lastRev&&s.serverTime<MP.state?.serverTime))return;MP.failures=MP.retryAt=0;let old=MP.state,changed=s.rev!==MP.lastRev;if(old?.stage==='academy'&&(s.stage!=='academy'||old.teams[old.me].trainEnd23!==s.teams[s.me].trainEnd23)){close23();scrollTo(0,0)}
if(changed && old && old.code===s.code && ['academy','campaign','runway'].includes(old.stage)){
 const team=s.teams[s.me]
 for(const member of team.members){
  const previous=old.teams[old.me].members.find(p=>p.id===member.id)
  if(previous && member.rank!==previous.rank)promote28(member,previous.rank)
 }
}
let delta129=s.serverTime-Date.now();if(!old||Math.abs(delta129-MP.offset)>400)MP.offset=delta129;MP.state=s;info42(s);mpRecovery.style.display=s.stage==='campaign'&&s.campaign===1&&s.me===0?'block':'none';mpReconnect22.style.display=s.stage==='campaign'?'block':'none';if(s.stage!=='campaign')MP.photoLink=null;MP.lastSeen8=Date.now();
if(s.stage==='heart'){clearInterval(liveTimer);MP.lastRev=s.rev;Film66.network78(s);state8();return}
if(old?.stage==='battle'&&s.stage!=='battle')Battle57.stop()
if(s.stage==='campaign'&&s.campaign===1){
 if(['waiting','countdown'].includes(s.recovery?.phase)){location.replace('/recover');return}
 clearInterval(liveTimer);G=mpProject(s);MP.lastRev=s.rev
 $('status').textContent='MULTIPLAYER • CAMPAIGN 01'
 $('bar8').hidden=false;state8()
 mpMsg('ห้อง '+s.code+' · '+s.teams[s.me].name+' · '+(s.campaignReady?.length<3?'พร้อม '+s.campaignReady.length+'/3 ทีม':'ภาพ '+s.round+'/5 · ส่งแล้ว '+s.shotCounts.filter(n=>n>=s.round).length+'/3 ทีม'))
 mpRelease();return
}
if(!old||old.index!==s.index){MP.draft=100;MP.lastClock=null;MP.lastLeader=-1;if(s.live)auctionCue47('lot',-1)}if(s.lotResult&&!old?.lotResult)auctionCue47(s.lotResult.w>=0?'sold':'unsold',s.lotResult.w,s.lotResult.price);if(s.live)MP.draft=Math.max(MP.draft,s.live.price+100);if(old?.black?.phase!==s.black?.phase){MP.plea=0;if($('plea57').open)$('plea57').close()}if(s.stage==='battle'){clearInterval(liveTimer);Battle57.network(s);MP.lastRev=s.rev;$('bar8').hidden=true;return}// Runway heartbeats refresh presence and clocks without rebuilding the iframe state.
const heartbeat42=s.stage==='runway'&&old?.stage==='runway'&&old.code===s.code&&!changed;
if(!heartbeat42)G=mpProject(s);mpMsg('🌐 ห้อง '+s.code+' • '+s.teams.filter(t=>!t.ai).length+'/'+s.humanLimit+' ผู้เล่น'+(s.mode==='2ai'?' + AI':'')+' • เชื่อมต่อแล้ว');if(heartbeat42){state8();return}$('saved').textContent='✓ เซฟบนเซิร์ฟเวอร์';if(old?.black?.phase==='spell'&&s.black?.phase!=='spell')$('plea57').close();if(s.stage==='zero'){let key=[s.zero.phase,s.zero.r,G.zero.k,G.zero.id,G.zero.help,G.zero.used,s.zero.ready.length].join('|');if(MP.zeroKey!==key||!old||old.stage!=='zero'){MP.zeroKey=key;mpRender()}else mpClock()}else {MP.zeroKey=null;Zero50.stop();if(changed||!old)mpRender();else mpClock();}clock23();if(old?.stage==='fill'&&changed){
 const member=G.teams[0].members.find(p=>!old.teams[s.me].members.some(q=>q.id===p.id))
 if(member)welcome8(member,G.teams[0])
}
if(s.stage==='campaign')mpRelease();if(s.stage==='runway')mpRunwayPush();state8();MP.lastRev=s.rev}
function mpClock(){let s=MP.state;if(!s)return;if(s.live&&$('liveClock')){G.live.left=Math.max(0,Math.ceil((s.live.deadline-(Date.now()+MP.offset))/1000));if(G.live.left!==MP.lastClock&&G.live.left>0&&G.live.left<=10)auctionCue47('tick',-1,G.live.left);MP.lastClock=G.live.left;refreshAuction()}if(s.black&&$('blackClock54')){let n=Math.max(0,Math.ceil((s.black.deadline-(Date.now()+MP.offset))/1000));$('blackClock54').textContent=String(n).padStart(2,'0');if(s.black.phase==='pleas'&&s.black.winner===s.me&&G.black54&&$('sec17')){G.black54.deadline=Math.min(G.black54.deadline,Date.now()+8000);timer17(G.black54)}if($('spellClock13')){$('spellClock13').textContent=n;if(s.black.phase!=='spell')$('plea57').close()}if(s.black.phase==='door'&&n<=3){$('door57')?.classList.add('open57');if($('doorStatus57'))$('doorStatus57').textContent='ประตูกำลังเปิด…'}if(s.black.phase==='survivor'){if($('return19'))$('return19').value=n*1000;if(n===0)stopAudio57()}}}
function mpReadyList(list){return `<div class="row">${MP.state.teams.map((t,i)=>`<b style="color:${COLORS[t.colorIndex]}">${esc(t.name)} • ${list.includes(i)?'✓ พร้อม':'⏳ รอ'}</b>`).join('')}</div>`}
function mpRender(){let s=MP.state;if(s?.stage==='heart')return Film66.network78(s);if(s?.stage==='battle')return Battle57.network(s);if(!s)return;if(s.stage==='campaign'&&['waiting','countdown'].includes(s.recovery?.phase)){location.assign('/recover');return}clearInterval(liveTimer);$('status').textContent='MULTIPLAYER • '+s.stage;if(s.stage==='runway'){mpRunway();return}if(s.stage==='campaign'){mpCampaign();return}if(MP.frameKey){MP.frameKey='';MP.rwReady=false;frame.onload=null;frame.removeAttribute('src');frame.removeAttribute('srcdoc')}app.hidden=false;frame.hidden=true;if(s.stage!=='blackroom')stopBlack54();stageSound45();switch(s.stage){case'zero':Zero50.view();break;case'tvc':TVC.sync(s);break;case'lobby':app.innerHTML=`<section class="panel"><h1>รหัสห้อง ${s.code}</h1><button onclick="navigator.clipboard.writeText(MP.state.code).then(()=>this.textContent='✓ คัดลอกแล้ว').catch(()=>this.textContent=MP.state.code)">คัดลอกรหัสห้อง</button> <button onclick="copyRoom129(this)">คัดลอกลิงก์ชวนเพื่อน</button>${s.lab78?"<h2>HEARTSPELL • เจ้าของห้องเลือกคู่แสดงให้ทุกทีม</h2>":s.lab60?"<h2>ทดลอง Campaign 05 · RUNWAY BATTLE</h2>":s.lab55?"<h2>ทดลอง Campaign 04 · ZERO GRAVITY</h2>":s.lab42?"<h2>ทดลอง Campaign 02 · Runway</h2>":s.lab33?"<h2>ทดลอง MY LIPS · Campaign 03</h2>":""}<p>${s.mode==='2ai'?'2 ผู้เล่น + AI 1 ทีม • ส่งรหัสนี้ให้เพื่อน 1 คน • AI จะเข้าทีมเมื่อเริ่มเกม':'3 ผู้เล่นจริง • ส่งรหัสนี้ให้เพื่อน 2 คน'}</p>${teambar()}<button class="gold" ${s.me!==0||s.teams.length!==s.humanLimit?'disabled':''} onclick="mpAction('start')">${s.lab78?"เริ่ม HEARTSPELL":s.lab60?"เริ่ม RUNWAY BATTLE":s.lab55?"เริ่ม ZERO GRAVITY":s.lab42?"เริ่ม Runway":s.lab33?"เริ่ม MY LIPS":"เริ่มซีซัน"}</button></section>`;break;case'audition':audition45();app.insertAdjacentHTML('afterbegin',`<section class="panel">${mpReadyList(s.ready)}${s.ready.includes(s.me)?'<p>พร้อมแล้ว • รอทีมอื่น</p>':''}</section>`);break;case'auction':mpAuction();break;case'fill':fillView50();if(fillTurn50()!==0){let b=app.querySelector('button[onclick="aiFill50()"]');if(b){b.disabled=true;b.textContent=G.teams[fillTurn50()]?.ai?'🤖 AI กำลังเลือกสมาชิก':'⏳ รอเมเทอร์คนนี้เลือก'}}break;case'academy':if(s.teams[s.me].trainingDone)app.innerHTML=`<section class="panel"><h1>✓ ฝึกเสร็จแล้ว</h1>${mpReadyList(s.teams.flatMap((t,i)=>t.trainingDone?[i]:[]))}</section>${teambar()}`;else academyView();break;case'results':case'done':if(s.stage==='done'&&s.campaign===2&&s.runwayV6){app.innerHTML='<section class="panel"><h1>MY LIPS · Campaign 03</h1>'+(s.me===0?'<button class="gold" onclick="mpAction(&quot;continue3&quot;)">เข้า Academy ก่อนถ่ายทำ</button>':'รอเจ้าของห้องเริ่ม')+'</section>';break}app.innerHTML=`<section class="panel"><h1>${s.stage==='done'?'🏆 จบซีซัน':'🏆 ผลแคมเปญ '+s.campaign}</h1>${s.results.map(r=>`<article style="border-color:${COLORS[s.teams[r.teamIndex].colorIndex]}"><h2 style="color:${COLORS[s.teams[r.teamIndex].colorIndex]}">${r.rank}. ${esc(r.name)} • ${r.total} คะแนน</h2><b class="good">+${cash(r.reward)} G</b>${(()=>{let best=[...r.shots].sort((a,b)=>b.score-a.score)[0],p=s.teams[r.teamIndex].members.find(p=>p.n===best?.talent);return p?`<div class="row" style="margin:12px 0"><img src="${portrait(p)}" style="width:95px;aspect-ratio:1;object-fit:cover;border-radius:9px"><div><b>★ ผลงานดีที่สุด • ${esc(p.n)}</b><p>${best.score} คะแนน</p></div></div>`:''})()}${r.shots.map(x=>`<p>ภาพ ${x.round} • ${esc(x.talent)} • ${x.score}</p>`).join('')}</article>`).join('')}${s.stage==='results'?`${mpReadyList(s.ready)}<button class="gold" ${s.ready.includes(s.me)?'disabled':''} onclick="mpAction('ready')">${s.campaign===1?'เข้าสู่ห้องดำ':'จบซีซัน'} ›</button>`:''}</section>${teambar()}`;break;case'blackroom':if(['throne','pleas','judge','spell'].includes(s.black.phase)&&s.black.winner!==s.me){blackLoop54(s.black.phase);app.innerHTML='<section class="blackHero54 blackRoom54"><h2>รอคำตัดสิน</h2>'+doorWait45()+'<p>รอผลหลังประตูเปิด</p><h2 id="blackClock54"></h2></section>';mpClock()}else{blackView54();clearInterval(blackTimer54);if(s.black.phase==='throne'){let b=app.querySelector('button[onclick="enterJudge57()"]');if(b)b.disabled=true}if(s.black.phase==='survivor'&&s.black.ready.includes(s.me)&&$('survivorNext57'))$('survivorNext57').disabled=true;mpClock()}break}}
async function copyRoom129(btn){
 const url=location.origin+'/rooms?room='+encodeURIComponent(MP.state.code)
 try{await navigator.clipboard.writeText(url);btn.textContent='✓ คัดลอกลิงก์แล้ว'}catch{prompt('ลิงก์ชวนเพื่อน',url)}
}
function mpAuction(){let s=MP.state,key=s.code+':'+s.index;if(s.lotResult){if(MP.drawLot!=='sold'+key||!$('next8')){SOLO.liveView();clearInterval(liveTimer);MP.drawLot='sold'+key}let btn=app.querySelector('button[onclick="nextAuction()"]');if(btn&&s.lotResult.ready.includes(s.me)){btn.disabled=true;btn.textContent=s.teams[s.me].members.length>=4?'ทีมครบ · ไปต่ออัตโนมัติ':'พร้อมแล้ว · รอทีมอื่น'}return}if(!G.live)return;let old=MP.lastLeader;if(old!==undefined&&old!==G.live.leader&&G.live.leader>=0)auctionCue47(G.live.leader===0?'own':old===0?'outbid':'bid',G.live.leader,G.live.price);MP.lastLeader=G.live.leader;if(MP.drawLot!==key||!$('liveClock')){SOLO.liveView();clearInterval(liveTimer);MP.drawLot=key}mpClock()}
// Campaign transport: idempotent initialization and retry of an unacknowledged shot.
function mpPhotoKey(s){return s.code+'-'+s.campaign+'-'+(s.campaignEpoch||0)}
function mpPhotoStorage(key,name,value){try{let k='mw22-'+name+'-'+key;if(arguments.length===3){if(value===null)localStorage.removeItem(k);else localStorage.setItem(k,JSON.stringify(value));return}return JSON.parse(localStorage.getItem(k)||'null')}catch{return null}}
function mpPhotoPending(s){let key=mpPhotoKey(s),p=MP.pendingPhoto;if(!p||p.key!==key||p.me!==s.me)p=mpPhotoStorage(key,'pending');return p?.key===key&&p.me===s.me?p:null}
function mpPhotoClear(p){if(MP.pendingPhoto===p||MP.pendingPhoto?.key===p.key&&MP.pendingPhoto?.round===p.round)MP.pendingPhoto=null;mpPhotoStorage(p.key,'pending',null)}
function mpPhotoCommit(s,p){if(s.shotCounts[s.me]>=p.round){if(p.state&&p.round===s.shotCounts[s.me])mpPhotoStorage(p.key,'check',p.state);mpPhotoClear(p);return true}return false}
async function mpPhotoFlush(){let s=MP.state;if(!MP.active||s?.stage!=='campaign'||['waiting','countdown'].includes(s.recovery?.phase))return;let p=mpPhotoPending(s);if(!p)return;if(mpPhotoCommit(s,p))return;if(p.round!==s.round||p.round!==s.shotCounts[s.me]+1||MP.busy||MP.photoSending||Date.now()<(MP.photoRetryAt||0))return;let gen=MP.generation;MP.photoSending=true;MP.photoRetryAt=Date.now()+2000;try{await mpAction('shot',p.shot,{round:p.round,campaign:s.campaign,epoch:s.campaignEpoch||0});if(MP.active&&MP.generation===gen&&MP.state?.stage==='campaign'&&mpPhotoKey(MP.state)===p.key){if(!mpPhotoCommit(MP.state,p))frame.contentWindow.postMessage({type:'MW_MP_RETRY'},'*')}}finally{MP.photoSending=false}}
function mpPhotoSend(link){let s=MP.state;if(!MP.active||!link||link!==MP.photoLink||s?.stage!=='campaign'||mpPhotoKey(s)!==link.key||link.acked||!link.loaded)return;let now=Date.now();if(now-link.lastSend<700)return;link.lastSend=now;frame.contentWindow.postMessage({...link.init,serverRound:s.round,ownShots:s.shots[s.me]},'*')}
function installSync63(epoch,nonce){
 let waiting=0,openRound=0,timer=null,last=-Infinity
 function request(){
   if(performance.now()-last<900)return
   last=performance.now()
   parent.postMessage({type:'MW_MP_PHOTO_READY',round:waiting,epoch,nonce},'*')
 }
 window.waitPhoto63=function(){
   if(openRound===S.round)return false
   clearSelectionClock()
   if(!waiting){
     waiting=S.round;last=-Infinity
     popup('<h2>พร้อมถ่ายภาพ '+waiting+' / 5</h2><p id="roster63"></p><h1 class="gold" id="count63">รอทุกทีมยืนยัน</h1>')
     request()
   }
   return true
 }
 function count(at,offset,id,done){
   if(timer!==null)return
   const tick=()=>{
     let n=Math.ceil((at-Date.now()-offset)/1000)
     if(n>0){if($(id))$(id).textContent='เริ่มพร้อมกันใน '+n;return}
     clearInterval(timer);timer=null;done()
   }
   timer=setInterval(tick,40);tick()
 }
 window.begin63=d=>count(d.startAt63||0,d.offset63||0,'mpReadyText',()=>{mpWaitingStart=false;choose()})
 window.addEventListener('message',e=>{
   let d=e.data
   if(e.source!==parent||!waiting||d?.type!=='MW_MP_RELEASE'||d.epoch!==epoch||d.round!==waiting||d.nonce63!==nonce)return
   if($('roster63'))$('roster63').textContent=d.names63.join('　')
   if(!d.confirmed63){request();return}
   if(d.shootAt63)count(d.shootAt63,d.offset63,'count63',()=>{openRound=waiting;waiting=0;startRound()})
 })
}
function mpCampaign(){let s=MP.state;if(!MP.active||s?.stage!=='campaign')return;let epoch=s.campaignEpoch||0,key=mpPhotoKey(s);if(MP.frameKey===key&&MP.photoLink)return;
let pending=mpPhotoPending(s);if(pending&&!mpPhotoCommit(s,pending)&&pending.round===s.round&&pending.round===s.shotCounts[s.me]+1){app.hidden=false;frame.hidden=true;app.innerHTML='<section class="panel"><h2>กำลังกู้คะแนนภาพล่าสุด</h2><p>รอเซิร์ฟเวอร์ยืนยันก่อนกลับเข้าแคมเปญ</p></section>';mpPhotoFlush();return}
let t=G.teams[0],teams=[{...t,members:t.members.map(p=>({...p,after:portrait(p)}))}],checkpoint=mpPhotoStorage(key,'check');try{if(!checkpoint&&!epoch)checkpoint=JSON.parse(localStorage.getItem('mw22-check-'+s.code+'-'+s.campaign)||localStorage.getItem('mw59-check-'+key)||localStorage.getItem('mw59-check-'+s.code+'-'+s.campaign)||'null');if(checkpoint&&(checkpoint.round!==s.shotCounts[s.me]||checkpoint.teams?.length!==1||checkpoint.teams[0].name!==t.name||checkpoint.teams[0].results?.length!==checkpoint.round))checkpoint=null}catch{checkpoint=null}
let html=new TextDecoder().decode(Uint8Array.from(atob(campaign64),c=>c.charCodeAt(0)));const replace=(a,b)=>{if(!html.includes(a))throw Error('Campaign bridge missing: '+a.slice(0,45));html=html.replace(a,b)};
// Keep tutorial within the authenticated frame, independent of solo timers and demo teams.
html=html.replace('function campaignCutscene(idx=0){',`function campaignCutscene(idx=0){
 if(mpChild){
 clearPre();clearFX();stopMusic();modal.innerHTML='';
 const order=[0,1,2,4,3,5,6,7],i=order[idx],done=idx===7
 let art='';try{art=cutSceneVisual(i)}catch(e){art='<h2>'+safe(CFG.campaign_th)+'</h2>'}
 app.innerHTML='<section class="panel cutPanel"><div class="tag">วิธีเล่น　'+(idx+1)+' / 8</div><h2>'+safe(CFG['tut'+i+'_title'])+'</h2><p>'+safe(CFG['tut'+i+'_desc'])+'</p><div class="cutVisual">'+art+'</div><div class="row"><button id="skip41">ข้ามและพร้อมเล่น</button><button class="gold" id="next41">'+(done?'พร้อมเล่น':'ถัดไป ›')+'</button></div></section>';
 let closed=false;function advance(skip){if(closed)return;closed=true;clearPre();clearFX();stopMusic();if(done||skip)mpFirstReady();else campaignCutscene(idx+1)}
 $('skip41').onclick=()=>advance(true);$('next41').onclick=()=>advance(false);if(!done)preTimer=setTimeout(()=>advance(false),9000);try{animateTutorial(i)}catch(e){}return
 }
`)
const nonce=key+'-'+Date.now()+'-'+Math.random().toString(36).slice(2);let init={type:'MW_START_CAMPAIGN',nonce,teams,checkpoint,campaignNo:s.campaign,multiplayer:true,serverRound:s.round,ownShots:s.shots[s.me],resumeReady:s.campaignReady?.includes(s.me),recoveredStart:s.recovery?.phase==='started'&&s.recovery.epoch===epoch};
// The original listener is wrapped, so duplicate initialization never resets a live round.
replace("window.addEventListener('message',e=>{if(e.source===parent&&e.data?.type==='MW_START_CAMPAIGN'){", "let mpInitNonce22=null;window.addEventListener('message',e=>{if(e.source===parent&&e.data?.type==='MW_START_CAMPAIGN'){if(mpInitNonce22){if(mpInitNonce22===e.data.nonce)parent.postMessage({type:'MW_MP_INIT_ACK',epoch:"+epoch+",nonce:mpInitNonce22},'*');return}try{");
replace("S.round=e.data.ownShots.length;mpWaitRound();}}});", "S.round=e.data.ownShots.length;mpWaitRound();}else if(e.data.resumeReady||e.data.recoveredStart){clearPre();clearFX();mpFirstReady();}mpInitNonce22=e.data.nonce;parent.postMessage({type:'MW_MP_INIT_ACK',epoch:"+epoch+",nonce:mpInitNonce22},'*')}catch(err){parent.postMessage({type:'MW_MP_INIT_ERROR',epoch:"+epoch+",nonce:e.data.nonce,message:String(err.message||err)},'*')}}});");
html=html.replace('คู่แข่ง AI จำลอง • เมื่อครบทุกทีมเริ่มทันที','ดูสถานะทุกทีมด้านบน • ยืนยันแล้วรอทุกทีม • นับ 3–2–1 ก่อนถ่ายพร้อมกัน')
html=html.replace('ทีมจากการประมูลพร้อมลงสนาม • ถ่ายเดี่ยว 5 ภาพ','ทุกทีมแข่งในห้องเดียวกัน • ถ่าย 5 ภาพ รอครบทุกทีมก่อนขึ้นภาพถัดไป')
html=html.replace('เข้าสู่แคมเปญ ›</button>', 'ดูวิธีเล่น ›</button><button class="wide gold" id="direct62">พร้อมเล่น · ข้ามวิธีเล่น</button>')
html=html.replace("$('linkedStart').onclick=", "if($('direct62'))$('direct62').onclick=()=>{unlockAudio();mpFirstReady()};$('linkedStart').onclick=")
if(Array.isArray(s.campaignReady))replace('const go=()=>{clearPre(); clearFX(); choose();};','const go=()=>{clearPre(); clearFX(); mpFirstReady();};');
replace("type:'MW_MP_SHOT',round:S.round","type:'MW_MP_SHOT',epoch:"+epoch+",round:S.round");
replace('intro();\n</script>',`let mpWaitingStart=false;function mpFirstReady(){if(mpWaitingStart)return;mpWaitingStart=true;clearPre();clearFX();modal.innerHTML='';app.innerHTML='<section class="panel hero"><h2>พร้อมเริ่ม Campaign 1</h2><p id="mpReadyText">กำลังรอเมเทอร์ทุกทีม</p></section>';parent.postMessage({type:'MW_MP_READY',epoch:${epoch}},'*')}window.addEventListener('message',e=>{if(e.source!==parent||!mpWaitingStart||e.data?.type!=='MW_MP_RELEASE'||e.data.epoch!==${epoch})return;if(e.data.ready){begin63(e.data)}else{if($('mpReadyText'))$('mpReadyText').textContent='พร้อม '+e.data.readyCount+'/3 ทีม · '+(e.data.roster62||[]).join('　');if(!e.data.ownReady)parent.postMessage({type:'MW_MP_READY',epoch:${epoch}},'*')}});intro();\nparent.postMessage({type:'MW_MP_BOOT',epoch:${epoch},nonce:${JSON.stringify(nonce)}},'*');\n</script>`);
replace('const teams=(S&&S.teams?', 'const teams=mpChild?"":(S&&S.teams?')
replace('function statuses(){return','function statuses(){if(mpChild)return "";return')
replace('<div class="teamstatus">${S.teams.map(t=>`<div class="${t.ready?', '<div style="display:none">${S.teams.map(t=>`<div class="${t.ready?')
replace('function startRound(){if(S.busy||!S.shot)return;', 'function startRound(){if(S.busy||!S.shot)return;if(mpChild&&waitPhoto63())return;')
replace('let mpWaitingStart=false;', 'let mpWaitingStart=false;('+installSync63.toString()+')('+epoch+','+JSON.stringify(nonce)+');')
let link={key,nonce,init,acked:false,loaded:false,lastSend:0,created:Date.now(),attempt:MP.photoLink?.key===key?MP.photoLink.attempt+1:1};MP.photoLink=link;MP.frameKey=key;app.innerHTML='';app.hidden=true;frame.hidden=false;frame.removeAttribute('src');frame.onload=()=>{if(MP.photoLink!==link)return;link.loaded=true;mpPhotoSend(link)};frame.srcdoc=html;window.scrollTo(0,0);
}
function mpRelease(){let s=MP.state;if(s?.stage!=='campaign'||['waiting','countdown'].includes(s.recovery?.phase))return;mpPhotoFlush();let link=MP.photoLink;if(!link||link.key!==mpPhotoKey(s)){mpCampaign();return}if(!link.acked){if(Date.now()-link.created>12000&&link.attempt<3){MP.frameKey='';mpCampaign();return}mpPhotoSend(link);mpMsg(link.attempt>=3&&Date.now()-link.created>8000?'⚠ แคมเปญยังไม่ตอบกลับ • กดเชื่อม Campaign ใหม่ (ไม่ล้างคะแนน)':'กำลังเชื่อม Campaign '+s.campaign+' • ห้อง '+s.code);return}frame.contentWindow.postMessage({type:'MW_MP_RELEASE',epoch:s.campaignEpoch||0,nonce63:link.nonce,startAt63:s.campaignStart63||0,offset63:MP.offset,shootAt63:s.shootAt63||0,confirmed63:s.confirmed63?.includes(s.me),names63:s.teams.map((t,i)=>t.name+(s.shotCounts[i]>=s.round?' ✓ ส่งแล้ว':s.online8?.[i]===false&&!t.ai?' รอเชื่อมต่อ':t.ai||s.confirmed63?.includes(i)?' ✓ พร้อม':' กำลังเลือก')),ready:!Array.isArray(s.campaignReady)||s.campaignReady.length===3,roster62:s.teams.map((t,i)=>t.name+(s.online8?.[i]===false?' รอเชื่อมต่อ':s.campaignReady?.includes(i)?' ✓':' รอพร้อม')),readyCount:s.campaignReady?.length??3,ownReady:s.campaignReady?.includes(s.me)??true,round:s.round,counts:s.shotCounts,ownCount:s.shotCounts[s.me],scores:s.round>2?s.shots.map((x,i)=>({name:s.teams[i].name,color:COLORS[s.teams[i].colorIndex],total:Math.round(x.reduce((a,b)=>a+b.score,0)*10)/10})):null},'*')}
window.addEventListener('message',async e=>{if(!MP.active||e.source!==frame.contentWindow||MP.state?.stage!=='campaign')return;let d=e.data,s=MP.state,link=MP.photoLink,epoch=s.campaignEpoch||0;if(!d||d.epoch!==epoch||!link||link.key!==mpPhotoKey(s))return;if(d.type==='MW_MP_BOOT'||d.type==='MW_MP_INIT_ACK'||d.type==='MW_MP_INIT_ERROR'){if(d.nonce!==link.nonce)return;if(d.type==='MW_MP_BOOT'){link.loaded=true;mpPhotoSend(link)}else if(d.type==='MW_MP_INIT_ACK'){link.acked=true;mpRelease()}else{mpMsg('⚠ โหลดแคมเปญไม่สำเร็จ • '+String(d.message||'').slice(0,100));link.created=0}return}if(d.type==='MW_MP_PHOTO_READY'){if(link.nonce===d.nonce&&d.round===s.round&&!s.confirmed63?.includes(s.me)&&s.shotCounts[s.me]<s.round)await mpAction('photoready63',null,{epoch,round:s.round});return}if(d.type==='MW_MP_READY'){if(Array.isArray(s.campaignReady)&&!s.campaignReady.includes(s.me))await mpAction('campaignready',null,{epoch});return}if(d.type!=='MW_MP_SHOT')return;let count=s.shotCounts[s.me];if(d.round===count+1&&d.round===s.round){let p=mpPhotoPending(s);if(!p){let state=null;try{state=JSON.parse(JSON.stringify(d.state,(k,v)=>['roster','avatar','portrait'].includes(k)?undefined:v))}catch{}p={key:link.key,me:s.me,round:d.round,shot:d.shot,state};MP.pendingPhoto=p;mpPhotoStorage(link.key,'pending',p)}await mpPhotoFlush()}else if(d.round===count){mpRelease()}});
// Override actions, only when connected. Offline game remains unchanged.
render=function(){if(MP.active)mpRender();else SOLO.render()};save=function(){if(!MP.active)SOLO.save()};
scout=function(i){if(MP.active){cue45('scout');mpAction('scout',i)}else SOLO.scout(i)};toggleFav46=function(i){if(MP.active)mpAction('fav',i);else SOLO.toggleFav46(i)};audPage45=function(n){if(MP.active){MP.page=n;G.audPage45=n;audition45();window.scrollTo(0,0)}else SOLO.audPage45(n)};
setStage=function(s){if(MP.active){if(s==='auction')mpAction('ready');else if(s==='campaign')mpAction('traindone')}else SOLO.setStage(s)};
liveAdd=function(n){if(MP.active){MP.draft=Math.min(G.teams[0].money,Math.max(MP.draft,G.live.price+100)+n);G.live.draft=MP.draft;refreshAuction()}else SOLO.liveAdd(n)};liveOffer=function(){if(MP.active)mpAction('bid',MP.draft,{lot:MP.state.index});else SOLO.liveOffer()};livePass=function(){if(MP.active)mpAction('pass',null,{lot:MP.state.index});else SOLO.livePass()};nextAuction=function(){if(MP.active)mpAction('nextlot',null,{lot:MP.state.index});else SOLO.nextAuction()};
confirmFill50=function(id){if(MP.active){$('fillDialog50').close();mpAction('pick',id)}else SOLO.confirmFill50(id)};
commitTeam53=function(i){if(MP.active){$('fillDialog50').close();mpAction('learn',i)}else SOLO.commitTeam53(i)};commitClass51=function(){if(MP.active){$('fillDialog50').close();mpAction('classdone')}else SOLO.commitClass51()};private44=function(k){if(MP.active)mpAction('private',acadId,{skill:k});else SOLO.private44(k)};category46=function(k){if(MP.active){MP.cat=k;G.group54=k;academyView()}else SOLO.category46(k)};
lockNom54=function(){if(MP.active)mpAction('nominate',blackPick54,{brief:blackBrief54});else SOLO.lockNom54()};enterJudge57=function(){if(!MP.active)SOLO.enterJudge57()};advancePlea57=function(){if(MP.active){$('plea57').close();MP.plea++;G.black54.pleaIndex57=MP.plea;if(MP.plea>=G.black54.nominees.length)mpAction('pleasdone');else showPlea57()}else SOLO.advancePlea57()};decide54=function(id,automatic=false){if(MP.active){$('plea57').close();mpAction('eliminate',id)}else SOLO.decide54(id,automatic)};nextTraining54=function(){if(MP.active)mpAction('survivornext');else SOLO.nextTraining54()};blackTick54=function(){if(MP.active)mpClock();else SOLO.blackTick54()};

// Campaign 2 network iframe, isolated from the original photography game.
const tools42=document.createElement('div');mpBanner.after(tools42);tools42.style.cssText='text-align:center;padding:5px;background:#201826;color:#ffe1af';tools42.hidden=true
tools42.innerHTML='<span id="state42"></span> <button onclick="MP.frameKey=&quot;&quot;;mpRunway()">โหลดรันเวย์ใหม่</button> <button id="skip42" hidden>ไปต่อแทนทีมที่ยังไม่พร้อม</button>'
$('skip42').onclick=()=>{let s=MP.state,r=s.runway;if(confirm('ให้ระบบเล่นแทนทีมที่ยังไม่พร้อมในช่วงนี้เท่านั้น?'))mpAction('rw_continue',null,{round:s.round,phase:r.phase})}
function info42(s){
 tools42.hidden=s?.stage!=='runway';if(tools42.hidden)return
 let r=s.runway,k=r.phase,sec=Math.max(0,Math.ceil((r.deadline-s.serverTime)/1000))
 const label42=(MP.rwReady?({intro:'ซ้อมเดิน',fitting:'เลือกชุด',strategy:'เลือกสกิล',walk:'เดินรอบ '+s.round,midpoint:'พักครึ่ง',final:'สรุปผล'}[k]||'Runway'):'กำลังเชื่อมต่อรันเวย์')+' · '+(sec?sec+' s':'รอทุกทีม')
 if($('state42').textContent!==label42)$('state42').textContent=label42
 $('skip42').hidden=!!sec||s.me!==0||['midpoint','final'].includes(k)
}
function mpRunway(){let key=MP.state.code+'-runway';app.hidden=true;frame.hidden=false;if(MP.frameKey===key)return;MP.frameKey=key;MP.rwReady=false;frame.onload=null;frame.removeAttribute('srcdoc');frame.src='/runway'}
function mpRunwayPush(full=false){let s=MP.state;if(!MP.active||!MP.rwReady||s?.stage!=='runway')return;let d={type:'MW_RW_STATE',state:s};if(full)d.portraits=Object.fromEntries(s.teams.flatMap(t=>t.members.map(p=>[p.n,portrait(p)])));frame.contentWindow.postMessage(d,location.origin)}
window.addEventListener('message',async e=>{if(e.origin!==location.origin||e.source!==frame.contentWindow||!MP.active||MP.state?.stage!=='runway')return;let d=e.data;if(d?.type==='MW_RW_HELLO'){MP.rwReady=true;mpRunwayPush(true);return}if(d?.type!=='MW_RW_ACTION'||!['rw_ready','rw_draft','rw_plan','rw_lock','rw_walk'].includes(d.action))return;let gen=MP.generation,win=e.source,ok=await mpAction(d.action,d.value,{phase:d.phase,round:d.round});if(MP.active&&MP.generation===gen&&MP.state?.stage==='runway')win.postMessage({type:'MW_RW_ACK',id:d.id,ok},location.origin)});
const baseBlackRW=blackView54;blackView54=function(){let s=MP.state,id=MP.active&&s?.stage==='blackroom'?s.runway?.safeIds?.[s.me]:null;if(id&&G.black54?.phase==='prep'&&blackPick54===id)blackPick54=G.teams[0].members.find(p=>p.id!==id)?.id;baseBlackRW();if(id&&G.black54?.phase==='prep'){let b=app.querySelector('button[onclick="blackPick54='+id+';blackView54()"]');if(b){b.disabled=true;b.textContent='🛡️ SAFE ZONE • ห้ามส่ง'}}};

// Recovery lobby returns to the existing authenticated browser session.

function wake40(){MP.retryAt=0;if(MP.active&&!document.hidden){if(MP.state?.stage==='campaign'&&MP.photoLink?.acked&&!frame.contentDocument?.getElementById('app')){MP.photoLink=null;MP.frameKey=''}mpPoll()}}
window.addEventListener('online',wake40)
window.addEventListener('pageshow',wake40)
document.addEventListener('visibilitychange',wake40)
window.addEventListener('offline',()=>{if(MP.active)mpMsg('ออฟไลน์ · จะเชื่อมกลับห้องเดิมเมื่อมีสัญญาณ')})
setTimeout(()=>{
 let ticket
 try{ticket=JSON.parse(sessionStorage.getItem('mw40active'))}catch{}
 const params62=new URLSearchParams(location.search),code62=(params62.get('room')||'').toUpperCase()
 if(/^[A-Z0-9]{6}$/.test(code62)){
 let saved;try{saved=JSON.parse(localStorage.getItem('mw62-'+code62))}catch{}
 let existing=[ticket,saved,mpStored()].find(t=>t?.room===code62&&t.token)
 mpOpen()
 if(existing)mpResume(false,existing)
 else{mode40(false);$('mpCode').value=code62;inspect40()}
 }
 else if(params62.get('recover')==='1'){mpOpen();mpResume(false,ticket?.token?ticket:null)}
 else if(ticket?.room&&ticket.token){mpOpen();mpResume(false,ticket)}
 else if(location.hash==='#multiplayer'||location.pathname.startsWith('/rooms'))mpOpen()
},0)
