const fs=require('fs'),vm=require('vm'),noop=()=>{},nodes={}
function node(id){
 return nodes[id]??={id,style:{setProperty:noop},classList:{add:noop,toggle:noop,remove:noop},open:false,dataset:{},appendChild:noop,append:noop,removeAttribute:noop,setAttribute:noop,querySelector:()=>null,querySelectorAll:()=>[],addEventListener:noop,removeEventListener:noop,close(){this.open=false},showModal(){this.open=true},animate:noop,scrollIntoView:noop,click(){c.SemiPlay?.()},innerHTML:''}
}
let c={console,TextEncoder,TextDecoder,atob,btoa,URLSearchParams,location:{search:'?online=1'},localStorage:{getItem:()=>null,setItem:noop},sessionStorage:{getItem:()=>null,setItem:noop},navigator:{},document:{...node('doc'),getElementById:node,createElement:node,head:node('head'),body:node('body'),documentElement:node('root')},setInterval:noop,clearInterval:noop,setTimeout:(fn,t)=>{c.later=fn},clearTimeout:noop,requestAnimationFrame:f=>{c.raf=f},cancelAnimationFrame:noop,performance:{now:()=>c.ms},ms:1000,addEventListener:noop,removeEventListener:noop,matchMedia:()=>({matches:false}),scrollTo:noop,innerWidth:390,innerHeight:844,structuredClone}
c.window=c;vm.createContext(c)
const assert=require('node:assert/strict')
const html=require('child_process').execFileSync('python',['-c',"import gzip,server;print(gzip.decompress(server.full129(True)).decode())"],{encoding:'utf8',maxBuffer:30000000})
const src=html.split('<script>')[1].split('sdInstall(document);avatars20();')[0]
 .replace('return {line58,view','return {maxCut35,validateCut35,waitingDoor35,decide,judge,door,end,throne,line58,view')
 .replace('return {play,start8,','return {press35:t=>press?.(t),tune,current,calculate,posePoints,trackKey35,storeTrack35,restoreTrack35,walk,pose,spectator35,play,start8,')
function call(src){return vm.runInContext(src,c)}
c.Image=function(){};call(src);call('snd45=false')
const eq=(expr,expected)=>assert.deepEqual(JSON.parse(JSON.stringify(call(expr))),expected,expr)
call('let noms={nom:[{id:1,score:10},{id:2,score:20},{id:3,score:30}]}')
eq('[Battle57.maxCut35(noms),Battle57.validateCut35(noms,[]),Battle57.validateCut35(noms,[2]),Battle57.validateCut35(noms,[2,3]),Battle57.validateCut35(noms,[3,3,99,2,1])]',[2,[1],[2],[2,3],[3,2]])
eq('Battle57.validateCut35({nom:noms.nom.slice(0,2)},[1,2])',[1])
call("devBlack54('lose');G.stage='battle';G.campaignNo54=5;G.b57=Battle57.init();G.b57.nom=[]")
assert(call("Battle57.waitingDoor35('รอคำตัดสิน')").includes('id="door57"'))
assert(call("Battle57.waitingDoor35('รอคำตัดสิน')").includes('councilWait35'))
assert(html.includes("councilWait||viewing?null:setTimeout"))
assert(html.includes('sdRoom.leaveEliminated()'))
assert(html.includes("const width=.70*cap"))
eq('Semi113.posePoints(10000,{grace:.24})',25)
eq('Semi113.posePoints(15000,{grace:.24})',0)
assert(call("Semi113.calculate({s:Array(6).fill(60)},{},2,3).width")<20)
for(let a=0;a<3;a++){
 for(let k=0;k<2;k++)assert(call('Film66.pic(1,'+(a+3*k)+')').includes('/art35/r'+a+'-'+k+'.webp'))
 assert(call('Film66.pic(4,'+a+')').includes('/art35/r'+a+'-2.webp'))
 assert(call('Film66.pic(7,'+(a+3)+')').includes('/art35/r'+a+'-3.webp'))
 assert(call('Film66.pic(2,'+a+')').includes('/art35/f'+a+'-0.webp'))
 for(let k=0;k<6;k++)assert(fs.existsSync('art35/f'+a+'-'+k+'.webp'))
}
assert(html.includes('/art35/hand-right.png'))
assert(html.includes('function feedbackSound35(hit)'))
assert(html.includes('event.timeStamp'))
assert(html.includes('delay(()=>submitPose35(j),420)'))
assert(html.includes('ทีมอื่นกำลังเดินและโพส'))
assert(html.includes('logoArt35'))
// Simulated local player's whole 15-step run: no shared result before final pose.
call("delete window.sdRoom;Semi113.trial(3);G.semi7.order=[0,1,2,3];G.semi7.turn=0;G.semi7.track={round:1,score:0,tries:0};G.semi7.phase='walk';window.meets35=[];window.sdRoom={seat:i=>i,source:i=>i,bot:()=>false,random:()=>.5,pick:(k,i,x,cb)=>{meets35.push([k,i,x]);cb(x)}};Semi113.view()")
for(let n=1;n<=15;n++){
 const rate=call('Semi113.tune(0).speed*(.90+1.35*((G.semi7.track.round-1)/14)**1.45)')
 const start=c.ms
 c.ms+=500/rate
 call('Semi113.press35('+c.ms+')')
 eq('meets35.length',0)
 eq('G.semi7.track.score',5*n)
 c.ms+=360;c.later()
}
eq('G.semi7.phase','pose')
c.ms+=3001;c.raf()
c.ms+=9999
call('Semi113.press35('+c.ms+')')
eq('meets35.length',0)
c.ms+=420;c.later()
eq('meets35.length',1)
eq('meets35[0][0]','pose0')
eq('meets35[0][2].points',100)
console.log('V3.5 targeted council limits, same door, exit/release, HD paths, pose timing, runway difficulty, sound + logo hooks passed')
