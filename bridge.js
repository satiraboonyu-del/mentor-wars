// Local team 0 is always the current Director. The wire always uses room seats.
function connect128(room,token,order,bar){
 const seat=i=>order[i],local=i=>order.indexOf(i),late=()=>G.campaignNo54>=6
 const eligible=i=>!late()||(room.roster25?room.roster25[i].length>0:G.teams[local(i)].members.length>0)
 const leader=()=>room.p.findIndex((p,i)=>!p.bot&&eligible(i))
 const source=i=>room.p[seat(i)].bot?leader():seat(i)
 const busy=new Set(),wait=document.createElement('dialog')
 document.body.append(wait)
 wait.oncancel=e=>e.preventDefault()
 wait.style.cssText='width:min(86vw,460px);padding:24px;text-align:center;border:1px solid #d8b371;background:#171020;color:#ffe5ad;border-radius:20px'
 const pause=n=>new Promise(r=>setTimeout(r,n))
 const post=async body=>{
  const ctl=new AbortController(),id=setTimeout(()=>ctl.abort(),8500)
  try{
   const r=await fetch('/api/v129',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify({...body,code:room.code,late25:late()||body.phase==='break5'}),signal:ctl.signal})
   const q=await r.json();if(!r.ok)throw Error(q.error||'network');return q
  }finally{clearTimeout(id)}
 }
 bar.textContent='● '+room.code+(room.practice?' · ซ้อมออนไลน์':' · V128 ออนไลน์')
 bar.title='เปิดห้องสำเนาเริ่ม Mission 1'
 const message=document.createElement('p'),back=document.createElement('button')
 back.textContent='พักเกม · กลับหน้าห้อง'
 back.onclick=()=>location.assign('/v2?online=1')
 wait.append(message,back)
 const status=text=>{if(message.textContent!==text)message.textContent=text}
 bar.onclick=async()=>{
  if(!confirm('เปิดห้องสำเนาเริ่ม Mission 1 โดยเก็บทีมเดิมไว้? เจ้าของห้องต้องสร้างก่อน แล้วให้เพื่อนกดตามจากห้องเดิม'))return
  try{
   const x=await post({op:'replay',photo23:true})
   sessionStorage.setItem('sd129:'+x.code,x.token)
   if(!localStorage.getItem('sd129:'+x.code))localStorage.setItem('sd129:'+x.code,x.token)
   localStorage.setItem('sd129room',x.code)
   location.assign('/v2?online=1&room='+x.code)
  }catch(e){alert(e.message)}
 }
 async function join(phase,move,done){
  if(busy.has(phase))return
  busy.add(phase)
  const councilWait=/^(bcut|bmessage)$/.test(phase),viewing=phase.startsWith('pose'),quiet=councilWait||/^(show|stride|pose)/.test(phase)
  const label=phase.startsWith('break')||phase==='introfinal'?'พักระหว่างภารกิจ · คุณพร้อมแล้ว':quiet?'กำลังรับผลการแข่งขัน':phase.startsWith('photo')?'📷 Mission 1 · '+(phase.match(/[1-5]$/)?'ภาพ '+phase.slice(-1)+'/5':'เตรียมเริ่ม'):'✦'
  status(label+' · กำลังซิงก์ทุกค่าย · '+room.code)
  back.hidden=true
  const later=councilWait||viewing?null:setTimeout(()=>{back.hidden=false;if(!wait.open)wait.showModal()},quiet?22000:12000)
  if(!quiet&&!wait.open)wait.showModal()
  let q,latency=0
  for(;;){
   try{
    const sent=performance.now()
    q=await post({op:'meet',phase,move,filmReset24:!!G.filmReset24})
    latency=(performance.now()-sent)/2
    if(q.values)break
    const names=room.p.filter((x,i)=>!x.bot&&eligible(i)&&(phase!=='break5'||G.teams[local(i)].members.length)&&!q.arrived.includes(i)).map(x=>x.name)
    status(label+' · พร้อม '+q.arrived.length+'/'+q.count+' · รอ '+names.join(' และ ')+' · '+room.code)
    if(councilWait&&$('councilWait35'))$('councilWait35').textContent='รอคำตัดสินจาก Director ผู้ชนะ · '+q.arrived.length+'/'+q.count
   }catch(e){status('กำลังเชื่อมต่อห้อง '+room.code+' ใหม่ · '+e.message);await pause(1400)}
   await pause(viewing?1250:councilWait?800:quiet?300:550)
  }
  await pause(Math.max(0,q.release-q.now-latency))
  clearTimeout(later);busy.delete(phase);if(wait.open)wait.close()
  const get=i=>eligible(seat(i))?q.values[source(i)]?.[seat(i)]:[]
  try{done(get,q.values[0],q.arrived.map(local))}
  catch(error){console.error('V128 checkpoint',phase,error);status('เกิดข้อผิดพลาด · '+room.code+' · '+phase);back.hidden=false;wait.showModal()}
 }
 function group(key,list,cb){
  const obj={}
  list.forEach((x,i)=>{if((key==='break5'?seat(i):source(i))===room.me)obj[seat(i)]=x??null})
  return join(key,obj,(get,host,arrived)=>cb(order.map((_,i)=>get(i)),arrived))
 }
 function pick(key,i,x,cb){const list=[null,null,null];list[i]=x;return group(key,list,a=>cb(a[i]))}
 function results(data,shield){
  const m=campaignNo54(),a=G.teams.map((t,i)=>{
   const r=data.results.find(x=>x.teamIndex===i)||data.results.find(x=>x.name===t.name)
   return {total:r.total,shield:shield?.[i]??null,shots:(r.shots||[]).map(x=>({talent:x.talent,score:x.score,round:x.round,pose:x.pose,success:x.success}))}
  })
  G.pending128={data:{results:data.results.map(({teamIndex,name,total,reward,shots})=>({teamIndex,name,total,reward,shots:shots?.map(({talent,score,round,pose,success})=>({talent,score,round,pose,success}))}))},mission:m,shield}
  save()
  const rewards=data.results.map(r=>r.reward||0)
  group('results'+m,a,rows=>{
   if(m===2)G.safe9=rows.map(r=>r.shield)
   const peak=i=>m===1&&room.photo23?Math.max(0,...(G.checkpoint?.teams[i]?.results||[]).map(x=>x.raw)):0
   const results=rows.map((x,i)=>({...x,name:G.teams[i].name,teamIndex:i})).sort((x,y)=>y.total-x.total||peak(y.teamIndex)-peak(x.teamIndex)||seat(x.teamIndex)-seat(y.teamIndex))
   results.forEach((r,j)=>r.reward=rewards[j])
   delete G.pending128;collect54({results});rest13()
  })
 }
 window.sdRoom={leader25:()=>local(leader()),classGate:room.classGate128,post,group,pick,seat,local,source,results,leaveEliminated(){
  if(G.teams[0].members.length&&room.roster25?.[room.me]?.length!==0)return
  if(!((G.stage==='battle'&&['door','end'].includes(G.b57?.phase))||G.campaignNo54>=6))return
  save();try{const k='sd129:'+room.code;localStorage.removeItem(k);sessionStorage.removeItem(k);if(localStorage.getItem('sd129room')===room.code)localStorage.removeItem('sd129room');sessionStorage.removeItem('sd129entry')}catch{}
  location.assign('/v2')
 },bot:i=>!!room.p[seat(i)].bot,random:key=>{let x=31;for(const c of room.code+key)x=Math.imul(x^c.charCodeAt(0),16777619);return ((x^(x>>>16))>>>0)/4294967296},waiting:()=>busy.size>0,
  photoDoc:room.photo23?photoDocument23:null,
  photoSave(s,pending){
   // Reattach the large portraits from the roster on reload.
   G.checkpoint={round:s.round,busy:false,talent:-1,pose:0,power:-1,gradeMode:false,shot:null,pendingPhoto23:pending,
    teams:s.teams.map(({avatar,roster,...team})=>structuredClone(team))}
   save()
  },
  coaching(){
   delete G.training23
   G.waitClass128=true
   save()
   group('coaching'+campaignNo54(),[true,true,true],()=>{
    delete G.waitClass128
    lastScene51='academy'
    save();render()
   })
  },
  academy(stage,go){
   G.start128=stage;save()
   const teams=G.teams.map(t=>t.members.map(p=>({id:p.id,s:p.s,other:p.other,ego:p.ego})))
   group('academy'+campaignNo54(),teams,rows=>{
    rows.forEach((a,i)=>a.forEach(x=>{const p=G.teams[i].members.find(y=>y.id===x.id);if(p)Object.assign(p,x)}))
    delete G.start128;G.trainedRound28=campaignNo54();go(stage)
   })
  }}
}

// Installed in the Mission 1 frame only for rooms speaking the per-shot protocol.
function photo23(){
 const net=parent.sdRoom
 const runIntro=campaignCutscene,runBrief=briefing
 campaignCutscene=function(idx=0){if(idx)return runIntro(idx);net.group('photointro',[true,true,true],()=>runIntro(0))}
 briefing=function(){net.group('photobrief',[true,true,true],()=>runBrief())}
 const localChoose=choose,localStart=startRound,localSpin=spin,localFinal=final
 let opened=0
 const gate=(key,next)=>net.group(key+S.round,[true,true,true],next)
 choose=function(){
  if(opened===S.round)return localChoose()
  gate('photoopen',()=>{opened=S.round;S.shot=null;localChoose()})
 }
 startRound=function(){
  if(S.busy||!S.shot)return
  clearSelectionClock()
  gate('photoready',()=>{S.teams.forEach(t=>t.ready=true);localStart()})
 }
 spin=function(token){gate('photospin',()=>localSpin(token))}
 final=function(){gate('photofinal',localFinal)}
 // Only the host simulates Nova. A human seat always supplies its own record.
 const complete=()=>S.teams.every((t,i)=>net.source(i)!==net.seat(0)||t.done)
 roundResults=function(){
  if(!S.busy||!complete())return
  const rows=S.teams.map(t=>({results:t.results,magic:t.magic,used:t.used,last:t.last,feedback:t.feedback}))
  net.photoSave(S,true)
  net.group('photoscore'+S.round,rows,all=>{
   S.teams.forEach((t,i)=>{
    const r=all[i]
    Object.assign(t,r,{done:true,total:Math.round(r.results.reduce((n,x)=>n+x.score,0)*10)/10})
   })
   net.photoSave(S,false)
   soloRoundResults()
  })
 }
 window.photoComplete23=complete
}
function photoDocument23(html){
 function edit(old,value){
  if(!html.includes(old))throw Error('Missing photo hook: '+old)
  html=html.replaceAll(old,()=>value)
 }
 edit('if(i&&now>=botReadyAt[i])','if(i&&parent.sdRoom.bot(i)&&now>=botReadyAt[i])')
 edit('S.teams.every(t=>t.ready)&&S.shot','S.teams[0].ready&&S.shot')
 edit('คู่แข่ง AI จำลอง','รอผู้เล่นจริงทุกค่าย')
 edit('i++)simulateBot(S.teams[i],i,token)','i++)if(parent.sdRoom.bot(i)&&parent.sdRoom.seat(0)===0)simulateBot(S.teams[i],i,token)')
 edit('if(S.teams.every(t=>t.done))roundResults()', 'if(window.photoComplete23())roundResults()')
 edit("if(linkedSeason)parent.postMessage({type:'MW_CHECKPOINT',state:S,season:linkedSeason},'*');",'')
 edit('if(mpChild){mpWaitRound();}else if(S.round>=5)', 'if(S.pendingPhoto23){delete S.pendingPhoto23;S.busy=true;roundResults()}else if(S.round>=5)')
 edit('Math.max(...a.results.map(r=>r.raw)))','Math.max(...a.results.map(r=>r.raw))||a.colorIndex-b.colorIndex)')
 edit('sort((a,b)=>b.total-a.total);','sort((a,b)=>b.total-a.total||a.colorIndex-b.colorIndex);')
 edit("$('skipReveal').onclick=reveal;", "$('skipReveal').hidden=true;")
 edit("if(!winner){S.reveal=0;showReveal()}else finalSummary()", "$('revealNext').disabled=true;parent.sdRoom.group('photoreveal'+i,[true,true,true],()=>{if(!winner){S.reveal=0;showReveal()}else finalSummary()})")
 edit('\nintro();','\n('+photo23.toString()+')();\nintro();')
 return html
}
