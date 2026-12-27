const vm=require('vm'),fs=require('fs'),assert=require('node:assert/strict')
const page=require('child_process').execFileSync('python',['-c',"import gzip,sync128; print(sync128.wire(gzip.open('star128.gz','rt').read()))"],{encoding:'utf8',maxBuffer:30000000})
const code=page.slice(page.indexOf('const TVC=(()=>'),page.indexOf('\n})()',page.indexOf('const TVC=(()=>'))+5)
let ms=1000
const nodes={},$=id=>nodes[id]??=( {parentElement:{},getBoundingClientRect:()=>({top:10,bottom:200}),style:{setProperty(){}},dataset:{},scrollIntoView(){},addEventListener(){},querySelectorAll(){return []}} )
const c={innerHeight:740,$,app:{},frame:{},Date:{now:()=>ms},G:{teams:[0,1,2].map(i=>({name:'A'+i,colorIndex:i,profile:{},members:Array.from({length:3},(_,j)=>({id:i*3+j,n:'X'+j,s:Array(6).fill(65)}))}))},COLORS:[],sharedBlack65:false,clearInterval(){},setInterval(){},snd45:false,grade8:()=>1,esc:String,portrait:()=>'',scrollTo(){},stopAudio57(){},feedback123(){},sessionStorage:{getItem(){return null},setItem(){}},sdRoom:{waiting:()=>false},save(){},document:{addEventListener(){}},console}
c.window=c; c.addEventListener=()=>{}
vm.createContext(c)
vm.runInContext(code.replace('return {pickLine49','return {tick,job:()=>job,pickLine49')+';this.tv=TVC',c)
for(let phase of ['practice','take']){
 ms+=100000
 c.G.film={round:1,ready:[],records:[[],[],[]],plans:[[ [0,1] ],[[0,1]],[[0,1]]],start:ms,end:ms+80000,phase}
 c.tv.sync()
 if(phase==='practice')c.tv.run(0,false)
 for(let j=0;j<4;j++){
 let job=c.tv.job()
 assert.equal(job.seq.length,4+2*j)
 assert.equal(job.open-job.at-job.extra*job.seq.length,j===3?4300:3300)
 assert.equal(($('body32').innerHTML.match(/id="arr123[0123]"/g)||[]).length,4)
 assert.equal($('arr1230').disabled,true)
 ms=job.open+50;c.tv.tick()
 assert.equal($('arr1230').disabled,false)
 c.tv.answer((job.seq[0]+1)%4);assert.equal(job.n,0)
 ms+=501;c.tv.tick()
 for(let dir of job.seq)$('arr123'+dir).onclick()
 assert.equal(job.n,4+2*j)
 ms=job.hold+1;if(j<3)c.tv.tick()
 }
 console.log(phase,'ok')
}
