// Local team 0 is always the current Director. The wire always uses room seats.
function connect128(room,token,order,bar){
 const seat=i=>order[i],local=i=>order.indexOf(i),source=i=>room.p[seat(i)].bot?0:seat(i)
 const busy=new Set(),wait=document.createElement('dialog')
 document.body.append(wait)
 wait.oncancel=e=>e.preventDefault()
 wait.style.cssText='width:min(86vw,460px);padding:24px;text-align:center;border:1px solid #d8b371;background:#171020;color:#ffe5ad;border-radius:20px'
 const pause=n=>new Promise(r=>setTimeout(r,n))
 const post=async body=>{
  const ctl=new AbortController(),id=setTimeout(()=>ctl.abort(),8500)
  try{
   const r=await fetch('/api/v129',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify({...body,code:room.code}),signal:ctl.signal})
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
   const x=await post({op:'replay'})
   sessionStorage.setItem('sd129:'+x.code,x.token)
   if(!localStorage.getItem('sd129:'+x.code))localStorage.setItem('sd129:'+x.code,x.token)
   localStorage.setItem('sd129room',x.code)
   location.assign('/v2?online=1&room='+x.code)
  }catch(e){alert(e.message)}
 }
 async function join(phase,move,done){
  if(busy.has(phase))return
  busy.add(phase)
  status('✦ กำลังรวมผลจากทุกค่าย · '+room.code)
  back.hidden=true
  const later=setTimeout(()=>{back.hidden=false},12000)
  if(!wait.open)wait.showModal()
  let q
  for(;;){
   try{
    q=await post({op:'meet',phase,move})
    if(q.values)break
    const names=room.p.filter((x,i)=>!x.bot&&!q.arrived.includes(i)).map(x=>x.name)
    status('✦ พร้อม '+q.arrived.length+'/'+q.count+' · รอ '+names.join(' และ ')+' · '+room.code)
   }catch(e){status('กำลังเชื่อมต่อห้อง '+room.code+' ใหม่ · '+e.message);await pause(1400)}
   await pause(550)
  }
  await pause(Math.max(0,q.release-q.now))
  clearTimeout(later);busy.delete(phase);wait.close()
  const get=i=>q.values[source(i)][seat(i)]
  try{done(get,q.values[0],q.arrived.map(local))}
  catch(error){console.error('V128 checkpoint',phase,error);status('เกิดข้อผิดพลาด · '+room.code+' · '+phase);back.hidden=false;wait.showModal()}
 }
 function group(key,list,cb){
  const obj={}
  list.forEach((x,i)=>{if(source(i)===room.me)obj[seat(i)]=x??null})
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
   const results=rows.map((x,i)=>({...x,name:G.teams[i].name,teamIndex:i})).sort((x,y)=>y.total-x.total||seat(x.teamIndex)-seat(y.teamIndex))
   results.forEach((r,j)=>r.reward=rewards[j])
   delete G.pending128;collect54({results});rest13()
  })
 }
 window.sdRoom={classGate:room.classGate128,post,group,pick,seat,local,source,results,bot:i=>!!room.p[seat(i)].bot,random:key=>{let x=31;for(const c of room.code+key)x=Math.imul(x^c.charCodeAt(0),16777619);return ((x^(x>>>16))>>>0)/4294967296},waiting:()=>busy.size>0,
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
