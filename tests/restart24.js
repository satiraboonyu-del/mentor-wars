const fs=require('fs'),assert=require('assert'),localStorage=new Map()
localStorage.getItem=localStorage.get;localStorage.setItem=localStorage.set
let s=fs.readFileSync('native.js','utf8')
eval(s.slice(s.indexOf('function restartFilm24'),s.indexOf('window.beginNative128=')))
for(let me=0;me<3;me++){
 let order=[me,...[0,1,2].filter(i=>i!==me)],data={academy3:{}},room={code:'E7DC05',live128:true,restartFilm24:data},game={campaignNo54:3,stage:'pending3',film:{round:2},history54:[{no:1},{no:2}],teams:order.map(id=>({members:[{id}]}))}
 for(let i=0;i<3;i++)data.academy3[i]=[{id:i,s:[65]}]
 let old=JSON.stringify(game)
 restartFilm24(game,{...room,code:'639B9B'},order,game,'other')
 assert.equal(JSON.stringify(game),old)
 restartFilm24(game,room,order,game,'test'+me)
 assert.equal(localStorage.get('test'+me+':before-film24'),old)
 assert(!game.film&&game.waitFilm24&&game.history54.length===2&&game.teams[0].members[0].id===me)
 game.film={round:2};delete game.waitFilm24
 restartFilm24(game,room,order,game,'test'+me)
 assert.equal(game.film.round,2)
}
console.log('3 seats, backup, isolation, repeated reload passed')
