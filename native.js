;(()=>{
const qs=new URLSearchParams(location.search)
const m=Number(qs.get('trial128'))
if(Number.isInteger(m)&&m>=1&&m<=8){
 const preview=()=>{if(m===7)Semi113.trial(0);else if(m===8)Semi113.start8(1);else jumpDev(['','campaign','campaign','pending3','zero','battle','heart'][m],m)}
 preview();return
}
if(!qs.has('online')){
 const nav=document.createElement('section')
 nav.className='panel';nav.style='max-width:920px;margin:20px auto;text-align:center'
 nav.innerHTML='<h2>ทดสอบ Mission · V128</h2>'+Array.from({length:8},(_,i)=>'<button data-test="'+(i+1)+'">M0'+(i+1)+'</button>').join(' ')
 nav.onclick=e=>{if(e.target.dataset.test)location.assign('/v2?trial128='+e.target.dataset.test)}
 if(G.stage==='setup')app.append(nav)
 return
}
window.beginNative128=(room,token)=>{
 if(window.nativeStarted)return
 window.nativeStarted=true
 const me=room.me,order=[me,...room.p.map((_,i)=>i).filter(i=>i!==me)]
 const key=(room.live128?'live128:':'season128:')+room.code+':'+me
 const pool=room.deck.map(id=>({...room.pool[id],id:id+1,n:names[id]}))
 const teams=order.map(i=>{
 const p=room.p[i]
 return {name:p.name,profile:{...p.profile,name:p.name},money:p.cash,fund:100000,colorIndex:i,avatar:avatarArt(p.avatar),avatarIndex:p.avatar,members:p.stars.map(id=>pool.find(x=>x.id===id+1))}
 })
 const own=teams[0]
 window.roomKey128=key
 let stored
 try{stored=JSON.parse(localStorage.getItem(key))}catch{}
 const fresh={stage:'academy',name:own.name,profile:own.profile,avatar:own.avatar,colorIndex:me,teams,pool,index:pool.length,scouts:0,seen:[],tp:20,checkpoint:null,campaignNo54:1,history54:[],host125:true,roster113:teams.map(t=>t.members.map(p=>p.id)),acadTab46:'class',classDone51:false}
 G=stored?.teams?.length===3&&stored.stage!=='setup'?stored:fresh
 draft={colorIndex:me,avatar:own.avatar,avatarIndex:own.avatarIndex}
 document.body.classList.remove('league');app.classList.remove('recruiting128');app.removeAttribute('data-verbatim')
 for(const id of ['bar8','menu7','back7','saved'])if($(id))$(id).style.display=''
 if(room.live128){for(const id of ['fav8','fillDialog50'])if($(id)?.open)$(id).close();const status=document.createElement('button');document.querySelector('header').append(status);connect128(room,token,order,status);save()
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
