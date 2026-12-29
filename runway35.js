// Tiny per-turn checkpoint avoids serializing the entire season at every click.
 function trackKey35(){
  return (window.roomKey128||KEY)+':stride35:'+s.run35+':'+s.turn+':'+stars[current()]?.id
 }
 function clearTrack35(){try{localStorage.removeItem(trackKey35())}catch{}}
 function storeTrack35(){
  if(devMode)return
  try{localStorage.setItem(trackKey35(),JSON.stringify({track:s.track,pose:s.pendingPose35===current()?s.results[current()]:null}))}catch{}
 }
 function restoreTrack35(){
  if(!s.run35||devMode)return
  try{let q=JSON.parse(localStorage.getItem(trackKey35()))
   if(!q||!q.track||q.track.round<(s.track?.round||1))return
   s.track=q.track
   if(q.pose){s.pendingPose35=current();s.results[current()]=q.pose}
  }catch{}
 }
 function feedbackSound35(hit){
  if(hit){note45(780,.095,0,.13);note45(1160,.16,.06,.10)}else{note45(188,.15,0,.13);note45(126,.12,.035,.07)}
 }
 function completePose35(j,x){
  if(!x||!Number.isFinite(x.points))return
  s.results[j]=x;delete s.pendingPose35;clearTrack35();go('finish')
 }
 function spectator35(j){
  screen('STELLAR RUNWAY',scene(5,model(j,Math.min(s.track?.round||1,15)),'short113 walk115')+'<h2>'+person(j)+' · ทีมอื่นกำลังเดินและโพส</h2><p>รอผลคะแนน · ไม่มีแถบจังหวะระหว่างรับชม</p>')
  return sdRoom.pick('pose'+j,owner(j),null,x=>completePose35(j,x))
 }
 function submitPose35(j){
  if(window.sdRoom)return sdRoom.pick('pose'+j,owner(j),s.results[j],x=>completePose35(j,x))
  completePose35(j,s.results[j])
 }
