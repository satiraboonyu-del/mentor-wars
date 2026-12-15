"""Test the actual served photo wheel using a deterministic JS clock (Node required)."""
import os, subprocess, tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    os.environ['MW_DB']=str(Path(tmp)/'test.sqlite3')
    import server
    html=server.live_index()
    assets=html[html.index('const mwPics'):html.index('function runwayMix10')]
    js=assets+r'''
const vm=require('node:vm'),assert=require('node:assert/strict');
const photo=Buffer.from(mwBuild(1),'base64').toString('utf8');
const spin=photo.slice(photo.indexOf('function spin(token)'),photo.indexOf('function countdown(title'));
assert(spin.includes('ms=3000,'));assert(!spin.includes('3000*arc/speed'));assert(spin.includes('autoStop=setTimeout(stop,duration*1000)'));
function test({manual=false,forced=true,power=-1,stale=false,retry=false}={}){
 let time=0,seq=0,queue=new Map(),els={},next=0,fail=0,popups=0;
 const timeout=(f,ms)=>{let id=++seq;queue.set(id,{f,t:time+ms});return id};
 function advance(to){for(;;){let e=[...queue].sort((a,b)=>a[1].t-b[1].t)[0];if(!e||e[1].t>to)break;queue.delete(e[0]);time=e[1].t;e[1].f()}time=to}
 const c={document:{documentElement:{style:{setProperty(){}}}},lens22:[''],clearFX(){},CFG:{wheel_time:2},S:{shot:{power,p:0,m:{chance:96},t:{id:'Test',portrait:''},readyLine:'hi'},teams:[{name:'Team'}]},dev:{active:true,force:forced},performance:{now:()=>time},popup(){popups++;els=Object.fromEntries(['wheel','spinResult','stopWheel','wheelClock','wheelHelp'].map(x=>[x,{style:{},isConnected:true}]))},$:id=>els[id],statuses:()=>'',poses:[{thai:'pose'}],safe:x=>x,randomLine:()=>'',music(){},fx(){},stopMusic(){},fxNote(){},setTimeout:timeout,clearTimeout:id=>queue.delete(id),requestAnimationFrame:()=>++seq,cancelAnimationFrame(){},roundToken:1,dialogueScene(){next++},startTiming(){},failureChoice(){fail++},Math};
 vm.createContext(c);vm.runInContext(spin+'\nspin(1);',c);advance(1100);assert.equal(els.stopWheel.disabled,false);
 if(manual){advance(1200);els.stopWheel.onclick();els.stopWheel.onclick();assert.equal(els.stopWheel.disabled,true)}
 if(stale){c.roundToken=2;advance(20000);assert.equal(next+fail,0);return}
 const stoppedAt=manual?1200:3100;advance(stoppedAt+3055);assert(els.wheel.style.transform.startsWith('rotate('));
 if(retry){advance(stoppedAt+3955);assert.equal(popups,2);assert.equal(c.S.shot.retried,true);advance(25000);assert.equal(next+fail,1);return}
 advance(stoppedAt+4055);assert.equal(next,forced?1:0);assert.equal(fail,forced?0:1);advance(20000);assert.equal(next+fail,1);
}
test({manual:true});test();test({forced:false});test({manual:true,stale:true});test({forced:false,power:3,retry:true});
console.log('PASS: manual stop, automatic stop with frozen animation frames, failure, stale round, one retry, no duplicate continuation');
'''
    p=Path(tmp)/'wheel.js';p.write_text(js)
    subprocess.run(['node',str(p)],check=True)
