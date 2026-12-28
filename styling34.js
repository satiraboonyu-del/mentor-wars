// One immutable choice per mission. Base looks are personal, specials are season-wide.
function options34(log,seat,custom=false){
 const old=Object.values(log),own=old.filter(a=>a[0]===seat),unlock=Math.min(4,own.length+1)
 return Array.from({length:8},(_,i)=>i>=4&&custom?'custom':i<4&&i>=unlock?'locked':(i<4?own:old).some(a=>a[1]===i)?'used':'ok')
}
function automatic34(q){
 return [3,2,1,0,4,5,6,7].find(i=>q[i]==='ok')??-1
}
function lookSrc34(t,id){
 const d=t.avatarIndex??mentorPortraits.indexOf(t.avatar)
 if(d<0||d>=8||t.pictures29?.[0])return t.pictures29?.[id+1]||t.avatar
 return id<0?t.avatar:id<4?looks13[d*4+id]:'/art34/d'+d+'-'+(id-4)+'.webp'
}
let pendingLook34=false
function wardrobe34(no,w,go){
 const log=G.looks34??={},t=G.teams[w],seat=window.sdRoom?sdRoom.seat(w):w
 if(log[no])return go()
 if(pendingLook34)return
 pendingLook34=true
 const q=options34(log,seat,!!t.pictures29?.[0]),auto=automatic34(q)
 let timer,dialog,submitted=false
 function finish(id){
  if(submitted)return
  submitted=true;clearInterval(timer);dialog?.remove()
  const apply=n=>{
   log[no]=[seat,q[n]==='ok'?n:auto];pendingLook34=false;save();go()
  }
  if(window.sdRoom)sdRoom.pick('look'+no,w,id,apply);else apply(id)
 }
 if(w!==0||auto===-1||!document.createElement('dialog').showModal)return finish(auto)
 const end=(G.lookClock34??={})[no]??=Date.now()+60000
 save()
 dialog=document.createElement('dialog');dialog.className='dress34'
 dialog.innerHTML='<small>✦ STAR DYNASTY　/　WARDROBE</small><h2>เลือกชุดเปิดตัว · <time>60</time> วิ</h2><p>ชุดหลักปลดล็อกตามชัยชนะ · ชุดพิเศษใช้ได้ชุดละหนึ่งครั้งทั้งซีซัน</p><div>'+q.map((reason,i)=>reason==='custom'?'':'<button '+(reason==='ok'?'':'disabled')+' data-look="'+i+'"><img class="'+reason+'" src="'+esc(lookSrc34(t,i))+'">'+(i<4?'ชุดหลัก '+(i+1):['Onyx','Pearl','Sapphire','Ruby'][i-4])+'<br>'+(reason==='locked'?'🔒 ชนะ '+(i+1)+' ครั้ง':reason==='used'?'ใช้แล้ว':i===auto?'อัตโนมัติ':'เลือก')+'</button>').join('')+'</div><button class="gold" disabled id="wear34">ยืนยันชุด</button>'
 document.body.append(dialog);dialog.oncancel=e=>e.preventDefault();dialog.showModal()
 const ok=dialog.querySelector('#wear34')
 for(let b of dialog.querySelectorAll('[data-look]:enabled'))b.onclick=()=>{
  dialog.querySelector('.chosen')?.classList.remove('chosen');b.classList.add('chosen');ok.disabled=false;ok.onclick=()=>finish(+b.dataset.look)
 }
 timer=setInterval(()=>{let left=Math.max(0,Math.ceil((end-Date.now())/1000));dialog.querySelector('time').textContent=left;if(!left)finish(auto)},200)
}
