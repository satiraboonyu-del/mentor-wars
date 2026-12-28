function child34(doc,i){
 const style='<style>.grid.g2 .card .portrait{width:clamp(48px,12vw,88px);height:auto;aspect-ratio:4/5;object-fit:cover}.grid.g2 .card{min-width:0}.grid.g2 .card .info{font-size:13px}.cutVisual,.cutPanel,.briefGrid{margin-inline:auto;max-width:960px}.cutVisual img,.briefGrid img{object-fit:cover}.cutPanel .cutVisual{max-height:48svh;overflow:auto}.briefGrid img{max-height:112px}.cutControls,.readyBanner{position:sticky;bottom:calc(22px + env(safe-area-inset-bottom));z-index:50;background:#0c1224;padding:8px;border-radius:14px}.fit4 .wide4:enabled{background:linear-gradient(120deg,#ffe7ae,#d7a251);color:#201930}@media(max-width:720px){body{padding-bottom:calc(112px + env(safe-area-inset-bottom))!important}.cutControls{bottom:calc(55px + env(safe-area-inset-bottom))}.cutControls button{padding:10px}.cutPanel .cutVisual{max-height:38svh}#linkedStart{position:sticky;bottom:calc(56px + env(safe-area-inset-bottom));z-index:55;margin-bottom:85px}}</style>'
 if(!i)doc=doc.replace('slot++;tune(\'lock\');fitting()', "slot++;tune('lock');fitting();window.scrollTo(0,0)")
 .replace('FITTING ROOM • จัดโชว์ 5 รอบ</h2>',"FITTING ROOM • จัดโชว์ 5 รอบ</h2><p>Finale ใช้คนที่เดินรอบ 1 หรือ 2 เท่านั้น เพราะคนรอบหลังเปลี่ยนชุดไม่ทัน</p>")
 .replace('function startWarm10(){','let second34=false;function startWarm10(){second34=false;')
 .replace('พร้อมเข้า Fitting Room ›','ซ้อมรอบ 2 · โพส ›')
 .replace('if(!warmed10)return\n if(passNetwork10)',"if(!warmed10)return\n if(!second34){second34=true;practicePose();return}\n if(passNetwork10)")
 .replace('posePractice?(posePractice=false,guide())','posePractice?(posePractice=false,second34?(plan=practicePlan4,practicePlan4=null,tutorial=false,warmNext10()):guide())')
 .replace("let b=el10('pass10');","let b=el10('pass10')||document.querySelector('button.gold')||document.createElement('button');")
 return doc.replace('</head>',style+'</head>')
}
