const assert=require('assert/strict'),fs=require('fs'),vm=require('vm')
const c={};vm.createContext(c);vm.runInContext(fs.readFileSync('styling34.js','utf8'),c)
for(let seed=0;seed<100;seed++){
 const rand=k=>{let h=seed;for(let x of k)h=Math.imul(h^x.charCodeAt(0),16777619);return (h>>>0)/4294967296}
 let log={},prev=[]
 for(let n=1;n<=5;n++){
 let shown=c.draw36(log,n,rand)
 assert.equal(shown.join(),c.draw36(log,n,rand).join())
 assert.equal(new Set(shown).size,8);assert.equal(shown.slice(0,4).join(),'0,1,2,3')
 let choices=shown.slice(4);assert(choices.every(i=>i>=4&&i<20&&!prev.includes(i)&&c.options34(log,n%3)[i]==='ok'))
 log[n]=[n%3,choices[0]];prev=choices
 }
}
console.log('500 rounds passed')
