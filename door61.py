"""Campaign 5: reuse the Black Room opening sting and impact from the shared door scene."""
def patch61(html):
    def change(old, new):
        nonlocal html
        assert html.count(old)==1, old[:100]
        html=html.replace(old,new)
    change("if(e>=6&&step57<6){wood57();fxTone11(89,.8,.17,'sine',0,28);step57=6}",
           "if(e>=6&&step57<6){doorImpact61();step57=6}")
    change("function hit57(){const tone57=fxTone11",
           "function doorImpact61(){wood57();fxTone11(89,.8,.17,'sine',0,28)}\nfunction hit57(){const tone57=fxTone11")
    change("function stop(keep=false){if(keep!==true)hush59();",
           "function stop(keep=false){if(scene==='door')stopAudio57();if(keep!==true)hush59();")
    change(""" let count=0
 const foot=()=>{if(scene!=='door')return
 let elapsed=9-left+Math.min(left,(sec()-at)/1000)
 if(elapsed>=6){$('door57')?.classList.add('open57');$('doorStatus57').textContent='ประตูกำลังเปิด…';if(snd45&&ac45?.state==='running')wood57();return}
 let n=[.6,1.65,2.65,3.55,4.4,5.15].filter(t=>t<=elapsed).length
 if(n>count){count=n;if(snd45&&ac45?.state==='running')foot57(.035+n*.025)}
 revealTimer58=setTimeout(foot,80)}
 foot()""", """ // Use the shared Black Room door sound. Keep the orchestral sting to the
 // actual opening (last 3 seconds), and leave the approach as footsteps/heartbeat.
 unlock45()
 let count=0,opened=false,impact=false,clip=null,decoding=false,clipStarted=false,volume=null,beatAt=0
 const serial=token59,valid=()=>scene==='door'&&serial===token59&&G.stage==='battle'
 const elapsed61=()=>9-left+Math.min(left,(sec()-at)/1000)
 const foot=()=>{
 if(!valid())return
 let elapsed=elapsed61()
 let audible=snd45&&ac45?.state==='running'&&!document.hidden
 if(audible&&musicLevel&&!clip&&!decoding){
 decoding=true
 ac45.decodeAudioData(Uint8Array.from(atob(dread17),x=>x.charCodeAt(0)).buffer).then(buf=>{if(valid())clip=buf}).catch(()=>{})
 }
 if(elapsed>=6){
 if(!opened){opened=true;$('door57')?.classList.add('open57');$('doorStatus57').textContent='ประตูกำลังเปิด…'}
 if(audible&&!impact){impact=true;doorImpact61()}
 if(audible&&clip&&!clipStarted&&musicLevel&&elapsed<9){
 const bus=bus57(),offset=Math.max(6,elapsed),duration=Math.min(9-offset,clip.duration-offset)
 if(bus&&duration>0){
 const source=ac45.createBufferSource();volume=ac45.createGain();source.buffer=clip
 volume.gain.value=.69*musicLevel
 source.connect(volume);volume.connect(bus);source.start(0,offset,duration);clipStarted=true
 }}
 if(volume)volume.gain.value=.69*musicLevel
 }else{
 let n=[.6,1.65,2.65,3.55,4.4,5.15].filter(t=>t<=elapsed).length
 if(n>count){count=n;if(audible)foot57(.035+(n-1)*.029)}
 }
 if(audible&&elapsed>=beatAt){heart57(.48);beatAt=elapsed+(elapsed>4?.51:.78)}
 if(elapsed<9)revealTimer58=setTimeout(foot,80)
 }
 foot()""")
    return html.replace('TRIAL 60','TRIAL 61').replace('mw-trial60','mw-trial61')
