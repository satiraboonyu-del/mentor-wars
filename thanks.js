function demoThanks(results){
 const copy={
 th:['ขอบคุณที่ร่วมปั้นดาว','คุณเล่นครบทั้ง 3 ภารกิจแล้ว','ชอบเกมนี้ไหม? เพิ่มเพื่อนทาง LINE เพื่อสนับสนุนผู้พัฒนา หรือบอกเราว่าอยากเห็นอะไรในภารกิจต่อไป','สนับสนุนผู้พัฒนาทาง LINE','ดูคะแนน Mission 3','กลับหน้าหลัก'],
 en:['Thank you for playing','All three missions complete','Add us on LINE to support the developer or share your ideas for the next mission.','Support us on LINE','Mission 3 results','Back to home'],
 vi:['Cảm ơn bạn đã chơi','Bạn đã hoàn thành cả 3 nhiệm vụ','Kết bạn trên LINE để ủng hộ nhà phát triển hoặc góp ý cho nhiệm vụ tiếp theo.','Ủng hộ qua LINE','Điểm nhiệm vụ 3','Về trang chủ']
 }
 const [title,sub,desc,line,result,home]=copy[localStorage.getItem('sdLanguage34')]||copy.th
 return `<style>
 #film32[data-act=final] .top32{display:none}
 #demoEnd{margin:1rem auto;max-width:670px;box-sizing:border-box;text-align:center;border:1px solid #ab8e61;border-radius:24px;padding:clamp(22px,5vw,56px) 6%;background:radial-gradient(ellipse at top,#423250 0,transparent 65%),linear-gradient(145deg,#100e20,#0e1933);color:#fff8e4}
 #demoEnd small{letter-spacing:.21em;color:#f1cb86;font-size:11px}
 #demoEnd h1{font:normal clamp(25px,6vw,46px) Georgia,serif;letter-spacing:.08em;color:#ffdfa4;margin:14px 0}
 #demoEnd h2{font-size:clamp(22px,5vw,32px);margin:12px auto}
 #demoEnd p{color:#ded5e8;max-width:410px;margin:12px auto 24px;line-height:1.7}
 #demoEnd a{display:block;max-width:360px;margin:10px auto 16px;background:#08ce67;color:#042a1a;padding:15px 8px;border-radius:14px;font-weight:750;text-decoration:none}
 #demoEnd summary{cursor:pointer;color:#ffdfa4;padding:12px}
 #demoEnd+details summary{cursor:pointer;padding:14px;text-align:center;color:#ffdfa4}
 </style><section id="demoEnd" data-verbatim><small>✦　DEMO COMPLETE　✦</small><h1>STAR DYNASTY</h1><div aria-hidden="true" style="color:#ffe7af;font-size:26px">✦　✦　✦</div><h2>${title}</h2><b>${sub}</b><p>${desc}</p><a href="https://lin.ee/7wvfryP" target="_blank" rel="noopener noreferrer">${line} ↗</a><button onclick="if(!window.sdRoom)localStorage.removeItem(KEY);location.assign('/v2')">${home}</button></section><details><summary>${result} ▾</summary>${results}</details>`
}
