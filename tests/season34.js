const fs=require('fs'),vm=require('vm'),noop=()=>{},nodes={}
function node(id){
 return nodes[id]??={id,style:{setProperty:noop},classList:{add:noop,toggle:noop,remove:noop},open:false,dataset:{},appendChild:noop,append:noop,removeAttribute:noop,setAttribute:noop,querySelector:()=>null,querySelectorAll:()=>[],addEventListener:noop,removeEventListener:noop,close(){this.open=false},showModal(){this.open=true},animate:noop,scrollIntoView:noop,click(){c.SemiPlay?.()},innerHTML:''}
}
let c={console,TextEncoder,TextDecoder,atob,btoa,URLSearchParams,location:{search:'?online=1'},localStorage:{getItem:()=>null,setItem:noop},sessionStorage:{getItem:()=>null,setItem:noop},navigator:{},document:{...node('doc'),getElementById:node,createElement:node,head:node('head'),body:node('body'),documentElement:node('root')},setInterval:noop,clearInterval:noop,setTimeout:(fn,t)=>{c.later=fn},clearTimeout:noop,requestAnimationFrame:f=>{c.raf=f},cancelAnimationFrame:noop,performance:{now:()=>c.ms},ms:1000,addEventListener:noop,removeEventListener:noop,matchMedia:()=>({matches:false}),scrollTo:noop,innerWidth:390,innerHeight:844,structuredClone}
c.window=c;vm.createContext(c)
let html=require('child_process').execFileSync('python',['-c',"import gzip,server;print(gzip.decompress(server.full129(True)).decode())"],{encoding:'utf8',maxBuffer:30000000})
.replace('return {play,start8,','return {play8,standings8,report8,start8,')
.replace('return {line58,view','return {settle,door,end,throne,judge,line58,view')
.replace(" const half27=", " window.check27={seq,blanks:()=>blanks27}; const half27=")
.replace('const page=seq[f.i];save()', 'window.seq27=seq;const page=seq[f.i];save()')
.replace('return {pic,academy,','return {announce,studio,pic,academy,')
let src=html.split('<script>')[1].split('sdInstall(document);avatars20();')[0].replace('return {play8,standings8','return {press27:id=>keys8(id),play8,standings8')
function call(src){return vm.runInContext(src,c)}
call(src)
const assert=require('node:assert/strict')
const eq=(expr,expected)=>assert.deepEqual(JSON.parse(JSON.stringify(call(expr))),expected,expr)
call('snd45=false')
eq("[atob(runway64).includes('fitDeadline6=Date.now()+150000'),atob(runway64).includes('remaining/1500'),atob(campaign64).includes('54000')]",[true,true,true])
call(`devBlack54('lose');G.campaignNo54=4;G.black54=null;beginBlack54();let council=G.black54`)
eq('council.phase','brief27')
call(`council.deadline=0;blackTick54()
 let msg='บทพูด "จริง" <&> 🧡'
 sdNotes.set(council,msg);lockNom54();lockNom54();council.aiAt=0
 window.sdRoom={seat:i=>i,local:i=>i,pick:(k,w,id,cb)=>cb(id),waiting:()=>false,group:(key,rows,cb)=>cb(JSON.parse(JSON.stringify(rows)))}
 blackTick54()`)
eq('[council.phase,council.nominees.length,new Set(council.nominees.map(x=>x.id)).size,council.nominees[0].quote79===msg]',['throne',4,4,true])
call(`delete window.sdRoom;council.phase='judge';decide54(council.nominees[1].id,true);blackPhase54('survivor',0);blackTick54()`)
eq("[G.stage,council.survivors.length,app.innerHTML.includes('pause27')]",['blackroom',3,true])
call(`stopBlack54();G.stage='battle';G.campaignNo54=5;G.b57=Battle57.init()
 for(let k=0;k<7;k++){
 const row=G.teams.map((t,i)=>({i,id:t.members[k%t.members.length].id,walk:k%3===i?60:30,post:10,err:0}))
 if(k<5)Battle57.record(row);else Battle57.settle(row)
 if(k===5)window.before27=[...G.b57.wins,G.b57.phase,Battle57.available(0).length===G.teams[0].members.length]
 }
 Battle57.stop()`)
eq('[before27,G.b57.wins,G.b57.phase]',[[2,2,2,'pick',true],[3,2,2],'award'])
call(`let before=G.teams.map(t=>t.fund);let list=[0,1,2].map(teamIndex=>({teamIndex}));reward27(5,list);reward27(5,list)`)
eq('G.teams.map((t,i)=>t.fund-before[i])',[54000,36000,27000])
call(`Semi113.start8(1);let final=G.semi7.last8;window.calls=[]
 window.sdRoom={random:()=>.4,bot:()=>false,group:(k,m,cb)=>{calls.push(k);cb(m)}}
 window.j27=final.order.find(j=>G.finalists66[j].team===0)??final.order[0]
 G.semi7.local=true
 function scene27(type,i,h=0){Semi113.stop();Semi113.play8({type,j:j27,k:0,i,h},()=>window.done27=true)}`)
eq("seq27.filter(x=>x.type==='ring').reduce((n,p)=>n+p.group.length,0)",42)
call("scene27('show',0);for(let n=0;n<44;n++)Semi113.press27(0)")
eq("[$('p80').textContent,calls]",['✦ 44 ครั้ง ✦ ',[]])
c.ms+=4300;c.raf()
eq('[final.gains[j27][2],calls]',[11,[]])
call("scene27('show',2)")
c.ms+=200;c.raf()
const x=nodes.target8.style.left
c.ms+=300;c.raf()
assert.notEqual(nodes.target8.style.left,x)
eq("app.innerHTML.includes('width:18%')",true)
call("scene27('show',5)")
c.ms+=5500;c.raf()
eq('calls.length',1)
call("scene27('code',0,0)")
eq("check27.seq.length",6)
eq("new Set(check27.seq).size",4)
call("scene27('code',0,1)")
eq('check27.seq.length',8)
eq('[0,4].map(n=>new Set(check27.seq.slice(n,n+4)).size)',[4,4])
for(let i=0;i<16;i++)c.later()
for(let key of c.check27.seq){c.ms+=95;call('Semi113.press27('+key+')')}
c.later()
eq('calls.length',2)
eq('final.gains[j27][0]',10)
let traps=0
for(let i=0;i<14;i++){
 call("scene27('ring',"+i+")")
 if(!nodes.app.innerHTML.includes('>⭐</button>'))traps++
 c.ms+=1800;c.raf()
 eq("calls.length",i<13?2:3)
}
assert.equal(traps,2)
call("Semi113.stop();final.order.forEach((x,j)=>final.gains[x]=[10*j,0,0]);let rank27=Semi113.standings8();Semi113.report8(rank27)")
assert(nodes.app.innerHTML.includes('แจกแจงคะแนน'))
eq('rank27.map(x=>x.finale)',[70,35,0])
eq('rank27.every(x=>x.pre<=30&&x.sum<=100)',true)
console.log('V2.8 timing, council, sudden death, rewards, finale batches and scores passed')
call(`delete window.sdRoom;jumpDev('heart',6,3);Film66.announce()
 for(let z=0;z<3;z++){
  const m=app.innerHTML.match(/Film66.hit\\((\\d+),(\\d+)\\)">ถัดไป/)
  Film66.hit(+m[1],+m[2])
 }`)
eq("[app.innerHTML.includes('champ27'),app.innerHTML.includes('6 s'),app.innerHTML.includes('ถัดไป')]",[true,true,false])
console.log('M6 champion reveal passed')
eq("Array.from({length:4},(_,i)=>gown13({pictures29:['base','a','b','c','d']},i))",['a','b','c','d'])
eq("gown13({pictures29:['base']},2)",'base')
eq("final.details29[j27][1].length",14)
eq("final.details29[j27][2][0]",11)
const walk29=Buffer.from(call('runway64'),'base64').toString()
assert(walk29.includes('walkstart')&&walk29.includes('walkscore'))
for(let m of walk29.matchAll(/<script>([\s\S]*?)<\/script>/g))new vm.Script(m[1])
console.log('V2.9 report, runway gates, portraits passed')
eq("options34({1:[0,4]},1).slice(0,8)",['ok','locked','locked','locked','used','ok','ok','ok'])
eq("options34({1:[0,0],2:[1,5]},0).slice(0,8)",['used','ok','locked','locked','ok','used','ok','ok'])
eq("automatic34(options34({1:[0,4]},0))",1)
eq("automatic34(options34({1:[0,0],2:[0,1],3:[0,2],4:[0,3]},0))",4)
eq("automatic34(options34({1:[0,4],2:[1,5],3:[2,6],4:[2,7]},1))",1)
assert(walk29.includes('second34=true;practicePose()'))
assert(walk29.includes('เปลี่ยนชุดไม่ทัน'))
console.log("V3.4 costume exclusivity, auto selection, M2 pose practice passed")
