// Execute the actual network functions with deferred responses to simulate switching rooms.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync(require('node:path').join(__dirname, 'multiplayer.js'), 'utf8');
const MP = {active:true, session:{room:'OLD'}, generation:1, busy:false, polling:false};
const pending = [], accepted = [], messages = [];
const ctx = vm.createContext({MP, mpFetch:()=>new Promise((resolve,reject)=>pending.push({resolve,reject})), mpAccept:s=>accepted.push(s), mpMsg:s=>messages.push(s)});
for (const name of ['mpPoll','mpAction']) {
  const line = source.split('\n').find(s=>s.startsWith('async function '+name+'('));
  assert.ok(line, name); vm.runInContext(line,ctx);
}
async function run(){
  const oldPoll=ctx.mpPoll();
  MP.generation++; MP.session={room:'NEW'}; MP.polling=false;
  const newPoll=ctx.mpPoll();
  pending.shift().resolve({code:'OLD',rev:100}); await oldPoll;
  assert.deepEqual(accepted,[]); assert.equal(MP.polling,true);
  pending.shift().resolve({code:'NEW',rev:1}); await newPoll;
  assert.deepEqual(accepted,[{code:'NEW',rev:1}]); assert.equal(MP.polling,false);
  const oldAction=ctx.mpAction('ready');
  MP.generation++; MP.busy=false;
  const newAction=ctx.mpAction('ready');
  pending.shift().reject(new Error('old error')); assert.equal(await oldAction,false);
  assert.deepEqual(messages,[]); assert.equal(MP.busy,true);
  pending.shift().resolve({code:'NEW',rev:2}); assert.equal(await newAction,true);
  assert.equal(MP.busy,false); assert.equal(accepted.at(-1).rev,2);
  console.log('PASS: stale poll/action ignored across room switch and same-room rejoin');
}
run().catch(e=>{console.error(e);process.exitCode=1});
