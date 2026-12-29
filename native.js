;(()=>{
const qs=new URLSearchParams(location.search)
const m=Number(qs.get('trial128'))
if(Number.isInteger(m)&&m>=1&&m<=8){
 const preview=()=>{if(m===7)Semi113.trial(0);else if(m===8)Semi113.start8(1);else jumpDev(['','campaign','campaign','pending3','zero','battle','heart'][m],m)}
 preview();return
}
if(!qs.has('online')){
 if(qs.has('developer')&&window.developer30)openDev()
 return
}
function restartFilm24(game,room,order,stored,key){
 if(room.code!=='E7DC05'||!room.live128||game.filmReset24)return
 const data=room.restartFilm24
 const local=game.stage==='pending3'&&game.campaignNo54===3
 if(!data&&!local)return
 if(stored){
  const copy=key+':before-film24'
  if(!localStorage.getItem(copy))localStorage.setItem(copy,JSON.stringify(stored))
 }
 const history=(game.history54||[]).filter(x=>x.no<3)
 for(const no of [1,2]){
  if(history.some(x=>x.no===no)||!data)continue
  const results=order.map((seat,i)=>({...data['results'+no][seat],teamIndex:i,name:game.teams[i].name}))
  results.sort((a,b)=>b.total-a.total||order[a.teamIndex]-order[b.teamIndex])
  results.forEach((x,i)=>x.rank=i+1)
  history.push({no,results})
 }
 game.teams.forEach((t,i)=>{
  const roster=data?.academy3[order[i]]
  if(roster)t.members=roster.map(x=>{
   const p=t.members.find(y=>y.id===x.id)||game.pool.find(y=>y.id===x.id)
   if(!p)throw Error('Missing M3 member')
   const member={...p,...x}
   delete member.guest35
   member.edge=(member.edge||0)-(member.rally38||0)-(member.morale38||0)
   delete member.rally38;delete member.morale38
   return member
  })
 })
 for(const k of ['film','training23','start128','pending128','waitClass128','black54','results','zero','b57','film66','semi7','finalists66'])delete game[k]
 Object.assign(game,{stage:'pending3',campaignNo54:3,history54:history,checkpoint:null,filmReset24:true,waitFilm24:true})
}
function restartHeart25(game,room,order,stored,key){
 if(room.code!=='E7DC05'||!room.live128||game.heartReset25)return
 if(!room.roster25&&!(stored&&game.campaignNo54>=6))return
 if(!stored||game.campaignNo54<5)throw Error('ต้องเปิดจากอุปกรณ์และเบราว์เซอร์เดิมที่เล่น Mission 5')
 const backup=key+':before-heart25'
 if(!localStorage.getItem(backup))localStorage.setItem(backup,JSON.stringify(stored))
 game.teams.forEach((team,i)=>{
  const ids=room.roster25?.[order[i]]
  if(ids)team.members=ids.map(id=>{
   const p=team.members.find(x=>x.id===id)||game.pool.find(x=>x.id===id)
   if(!p)throw Error('ไม่พบดาวรุ่งจาก Mission 5')
   return p
  })
  team.eliminated=!team.members.length
  for(const p of team.members){delete p.finalBuff66;delete p.finalTeam66}
 })
 for(const k of ['film66','semi7','finalists66','finalists7','cast77','pending128','start128','training23','waitClass128','waitFilm24','checkpoint'])delete game[k]
 Object.assign(game,{stage:'heart',campaignNo54:6,step36:0,history54:(game.history54||[]).filter(x=>x.no<=5),heartReset25:true,waitHeart25:true})
}
window.beginNative128=(room,token)=>{
 if(window.nativeStarted)return
 window.nativeStarted=true
 const me=room.me,order=[me,...room.p.map((_,i)=>i).filter(i=>i!==me)]
 const key=(room.live128?'live128:':'season128:')+room.code+':'+me
 const pool=room.deck.map(id=>({...room.pool[id],id:id+1,n:names[id]}))
 const teams=order.map(i=>{
 const p=room.p[i]
 return {name:p.name,profile:{...p.profile,name:p.name},money:p.cash,fund:100000,colorIndex:i,pictures29:p.pictures29,avatar:p.pictures29?.[0]||avatarArt(p.avatar),avatarIndex:p.avatar,members:p.stars.map(id=>pool.find(x=>x.id===id+1))}
 })
 const own=teams[0]
 window.roomKey128=key
 let stored
 try{stored=JSON.parse(localStorage.getItem(key))}catch{}
 const fresh={stage:'academy',name:own.name,profile:own.profile,avatar:own.avatar,colorIndex:me,teams,pool,index:pool.length,scouts:0,seen:[],tp:20,checkpoint:null,campaignNo54:1,history54:[],host125:true,roster113:teams.map(t=>t.members.map(p=>p.id)),acadTab46:'class',classDone51:false}
 G=stored?.teams?.length===3&&stored.stage!=='setup'?stored:fresh
 restartHeart25(G,room,order,stored,key)
 if(!G.heartReset25)restartFilm24(G,room,order,stored,key)
 draft={colorIndex:me,avatar:own.avatar,avatarIndex:own.avatarIndex}
 document.body.classList.remove('league');app.classList.remove('recruiting128');app.removeAttribute('data-verbatim')
 for(const id of ['bar8','menu7','back7','saved'])if($(id))$(id).style.display=''
 if(room.live128){for(const id of ['fav8','fillDialog50'])if($(id)?.open)$(id).close();const status=document.createElement('button');document.querySelector('header').append(status);connect128(room,token,order,status);save()
 if((G.campaignNo54>=6||G.stage==='battle'&&['door','end'].includes(G.b57?.phase))&&((room.roster25&&room.roster25[me]?.length===0)||!G.teams[0].members.length)){
   app.hidden=false;frame.hidden=true
   app.innerHTML='<section class="blackHero54"><small>THE STAR COUNCIL</small><h1>จบการแข่งขันของค่ายคุณ</h1><p>ดาวรุ่งในค่ายตกรอบทั้งหมดแล้ว คุณสามารถออกจากห้องโดยไม่กระทบผู้เล่นคนอื่น</p><button class="gold" onclick="sdRoom.leaveEliminated()">ออกจากห้อง</button></section>'
   return
 }

 if(G.waitHeart25){
  sdRoom.group('restartheart',G.teams.map(t=>t.members.map(({id,s,other,ego})=>({id,s,other,ego}))),rows=>{
   rows.forEach((row,i)=>row.forEach(x=>Object.assign(G.teams[i].members.find(p=>p.id===x.id),x)))
   delete G.waitHeart25;save();render()
  })
  return
 }
 if(G.waitFilm24){
  sdRoom.group('restartfilm',[true,true,true],()=>{delete G.waitFilm24;save();render()})
  return
 }
 if(G.stage==='academy'&&G.waitClass128)return sdRoom.coaching()
 const resume=G.pending128
 if(resume?.mission===campaignNo54()&&G.stage==='campaign'){sdRoom.results(resume.data,resume.shield);return}
 if(G.stage==='academy'&&G.start128){sdRoom.academy(G.start128,v=>{G.stage=v;save();render()});return}
 render();return}
 const bar=document.createElement('button'),panel=document.createElement('dialog')
 document.body.append(panel);document.querySelector('header').append(bar)
 bar.textContent='ห้อง '+room.code+' · คะแนนร่วม'
 let last='',busy=false
 bar.onclick=()=>panel.showModal()
 async function sync(){
 if(busy||devMode)return
 busy=true
 try{
 const scores={}
 for(const h of G.history54||[]){
 const q=h.results?.find(x=>x.teamIndex===0)
 if(h.no>=1&&h.no<=8&&Number.isFinite(q?.total))scores[h.no]=q.total
 else if(h.no===8)scores[8]=0
 }
 if(G.film66?.done)scores[6]=Math.max(0,...G.film66.scores.filter(x=>x.team===0).flatMap(x=>x.scores).filter(Number.isFinite))
 const res=await fetch('/api/v129',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify({code:room.code,op:'score128',scores,mission:campaignNo54()})})
 if(!res.ok)throw Error('sync')
 const data=await res.json()
 bar.textContent='ห้อง '+room.code+' · คะแนนร่วม'
 const sig=JSON.stringify(data)
 if(sig!==last){
 last=sig
 panel.innerHTML='<button style="float:right">ปิด</button><h2>คะแนนผู้เล่นในห้อง</h2><p>เล่นแต่ละค่ายแยกกันกับ AI ใน V128 แล้วเทียบคะแนนจริงของผู้เล่นเมื่อจบภารกิจ</p>'+data.players.map((p,i)=>'<section class="panel"><b style="color:'+COLORS[p.color]+'">'+esc(p.name)+'</b> · M0'+p.mission+'<p>'+Array.from({length:8},(_,j)=>'M0'+(j+1)+' '+(p.scores[j+1]??'—')).join('　')+'</p></section>').join('')
 panel.querySelector('button').onclick=()=>panel.close()
 }
 }catch{bar.textContent='ห้อง '+room.code+' · กำลังเชื่อมต่อใหม่'}finally{busy=false}
 }
 save();render();sync();setInterval(sync,3000)
}
})()
