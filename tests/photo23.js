const fs=require('fs'),vm=require('vm'),assert=require('assert')
eval(fs.readFileSync('bridge.js','utf8'))
const html=photoDocument23(fs.readFileSync(0,'utf8'))
const js=html.split('<script>')[1].split('</script>')[0],config=html.split('application/json">')[1].split('</script>')[0]
new vm.Script(js)
for(const n of [2,3]){
 const waiting={},clients=[],saves={}
 for(let me=0;me<n;me++){
 const order=[me,...[0,1,2].filter(x=>x!==me)]
 const source=i=>order[i]===n?0:order[i]
 const net={source,seat:i=>order[i],photoSave(s,p){saves[me]=p},group(key,rows,go){
 const a=waiting[key]??={arr:[],data:[]}
 rows.forEach((v,i)=>{if(source(i)===me)a.data[order[i]]=v})
 a.arr.push(()=>go(order.map(i=>a.data[i])))
 if(a.arr.length===n)a.arr.forEach(f=>f())
 }}
 const ctx={parent:{sdRoom:net},document:{body:{insertBefore(){},appendChild(){},append(){}},createElement:()=>({style:{},addEventListener(){}}),getElementById:()=>({textContent:config,addEventListener(){}}),addEventListener(){}},addEventListener(){},clearInterval(){},console};ctx.window=ctx
 vm.createContext(ctx)
 vm.runInContext(js.replace('\n(function photo23()',`
 S={teams:[0,1,2].map((i)=>team(String(i),i)),round:1}
 let event=''
 choose=()=>event='choose'
 startRound=()=>{S.busy=true;event='ready'}
 spin=()=>event='spin'
 final=()=>event='final'
 clearSelectionClock=()=>{}
 ;(function photo23()`).replace('const soloRoundResults=roundResults;', "const soloRoundResults=()=>{S.busy=false;event='score'};").replace(/intro\(\);\s*$/, ''),ctx)
 clients.push(s=>vm.runInContext(s,ctx))
 }
 for(let i=1;i<=5;i++){
 for(const [cmd,expected] of [['S.round='+i+';S.shot={};choose()','choose'],['S.shot={};startRound()','ready'],['spin()','spin'],["S.teams.forEach((t,i)=>{t.done=parent.sdRoom.source(i)===parent.sdRoom.seat(0);if(t.done)t.results.push({score:10+parent.sdRoom.seat(i)})});roundResults()",'score']]){
 clients.forEach((run,j)=>{run("event='';"+cmd);if(j<n-1)assert.equal(run('event'),'')})
 clients.forEach(run=>assert.equal(run('event'),expected))
 }
 clients.forEach(run=>assert(run('S.teams.every((t,i)=>t.total===(10+parent.sdRoom.seat(i))*S.round)')))
 }
 clients.forEach(run=>run('final()'));clients.forEach(run=>assert.equal(run('event'),'final'))
 console.log(n,'players, all 5 shots aligned')
}
