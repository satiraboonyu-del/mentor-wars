"""Deterministic 7-second photo transition regression using actual served game (Node required)."""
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
const solo=photo.slice(photo.indexOf('function photoAutoNext22('),photo.indexOf('let audio=null, revealTimer='));
const mp=photo.slice(photo.indexOf('function mpUnlock(){'),photo.indexOf("window.addEventListener('message',e=>{if(e.source!==parent||!mpChild)return;"));
function test(round,online=false,manual=false,stale=false){
 let now=0,seq=0,q=new Map(),calls=0,finals=0,bars=[],els={};
 const el=(label='')=>({textContent:label,dataset:{},style:{},isConnected:true,disabled:false,setAttribute(){},insertAdjacentElement(_,e){bars.push(e)}});
 const advance=to=>{for(;;){let e=[...q].sort((a,b)=>a[1].t-b[1].t)[0];if(!e||e[1].t>to)break;q.delete(e[0]);now=e[1].t;e[1].f()}now=to};
 const c={S:{round,busy:true,teams:[{results:[{talent:'T',pose:'P',success:true,score:99}],total:99}]},roundToken:1,linkedSeason:false,modal:{innerHTML:''},document:{createElement:()=>el()},$:id=>els[id],performance:{now:()=>now},setTimeout:(f,ms)=>{let id=++seq;q.set(id,{f,t:now+ms});return id},clearTimeout:id=>q.delete(id),contact22:()=>'',board:()=>'',magicText:()=>'',popup(){els.next=el('ไปต่อ')},final(){finals++},choose(){calls++},roundDrama(){calls++}};
 vm.createContext(c);vm.runInContext(solo+'\n'+mp,c);
 if(online){els.mpNext=el('เข้าสู่ภาพถัดไป');els.mpNext.disabled=true;els.mpWait=el();advance(10000);assert.equal(calls,0);vm.runInContext('mpUnlock()',c)}else vm.runInContext('roundResults()',c);
 const b=els[online?'mpNext':'next'],start=now;assert.match(b.textContent,/7 วิ/);assert.equal(bars.length,1);
 advance(start+3500);assert.match(b.textContent,/4 วิ/);assert.equal(bars[0].value,3500);
 if(online){vm.runInContext('mpUnlock()',c);assert.equal(bars.length,1)}
 if(stale){c.roundToken++;advance(start+15000);assert.equal(calls+finals,0);return}
 if(manual){b.onclick();b.onclick()}else{advance(start+6999);assert.equal(calls+finals,0);advance(start+7000)}
 assert.equal(calls+finals,1);assert.equal(finals,round===5?1:0);assert.equal(c.S.round,round===5?5:round+1);advance(start+20000);assert.equal(calls+finals,1);
}
for(let r=1;r<=5;r++)test(r);for(let r=1;r<5;r++)test(r,true);test(4,true,true);test(2,false,true);test(3,true,false,true);
console.log('PASS: 5 solo rounds, 4 multiplayer transitions, manual skip, polling does not reset, stale timer, single advance');
'''
    p=Path(tmp)/'auto.js';p.write_text(js)
    subprocess.run(['node',str(p)],check=True)
