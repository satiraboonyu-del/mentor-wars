const vm=require('vm'),assert=require('node:assert/strict')
const page=require('child_process').execFileSync('python',['-c',"import gzip,sync128;print(sync128.wire(gzip.open('star128.gz','rt').read()))"],{encoding:'utf8',maxBuffer:30000000})
const start=page.indexOf('const Film66=(()=>')
const script=page.slice(start,page.indexOf('\n})()',start)+5)
let time=0,frame,interval
const noop=()=>{},nodes={},$=id=>nodes[id]??={id,style:{setProperty:noop},firstElementChild:{animate:noop},setAttribute:noop,animate:noop,getContext:()=>null}
const c={app:{querySelector:()=>null},$,document:{addEventListener:noop,removeEventListener:noop},addEventListener:noop,removeEventListener:noop,
performance:{now:()=>time},requestAnimationFrame:fn=>frame=fn,cancelAnimationFrame:noop,setInterval:(fn,t)=>{if(t===100)interval=fn},clearInterval:noop,
matchMedia:()=>({matches:false}),G:{stage:'heart',teams:[{profile:{a:85,g:80},members:[{n:'V',s:[45,50,70,60,50,60]}]}]},scrollTo:noop,snd45:false,devMode:false,synth:noop,unlock45:noop,esc:String,portrait:String,shuffle8:a=>[...a]}
c.window=c
vm.createContext(c)
vm.runInContext(script.replace('return {academy,start,stop,hit,poster:',`return {prepare(a){g=G;teams=G.teams;finals=[];cast={0:a};chosen={i:0,p:teams[0].members[0]};take=[];r=0;how()},line,academy,start,stop,hit,poster:` )+';this.game=Film66',c)
function click(label){
 const btn=[...c.app.innerHTML.matchAll(/Film66.hit\((\d+),(\d+)\)">([^<]+)/g)].find(x=>x[3].includes(label))
 assert.ok(btn,label)
 c.game.hit(+btn[1],+btn[2])
}
for(let actor=0;actor<3;actor++){
 c.game.prepare(actor)
 click('ซ้อมให้ดอกไม้')
 assert.match(c.app.innerHTML,/arena91/)
 time+=2100;frame()
 assert.equal($('step91').textContent,'ข้อ 1 / 5')
 $('pad912').onpointerdown({button:0,preventDefault:noop})
 assert.match($('pad912').className,/hit91|fail91/)
 time+=9000;frame()
 click('ซ้อมดวลเวท')
 assert.match(c.app.innerHTML,/orb94/)
 time+=33000;frame()
 assert.match(c.app.innerHTML,/ซ้อมจบ/)
 for(let k=0;k<3;k++){
  c.game.line(k)
  assert.match(c.app.innerHTML,/THE CONFESSION/)
  if(k===1)click('ถัดไป')
  else {time+=4100;interval()}
  assert.match(c.app.innerHTML,/arena91/)
  assert.equal((c.app.innerHTML.match(/class="pad91"/g)||[]).length,[2,4,8][k])
  time+=2100;frame()
  assert.equal($('step91').textContent,'ข้อ 1 / '+5*(k+1))
  time+=30000;frame()
  assert.match(c.app.innerHTML,/DIRECTOR/)
 }
}
console.log('M6 practice, touch, countdown, manual next, all 3 actors passed')
