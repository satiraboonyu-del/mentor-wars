(()=>{
const lang=localStorage.getItem('sdLanguage34')||'th'
document.documentElement.lang=lang
const strings=`เริ่มเล่นเกม · โหมดเล่นคนเดียว|Start game · Solo|Bắt đầu · Chơi đơn
โหมดเล่นร่วมกันกับเพื่อน|Play with friends|Chơi cùng bạn bè
เล่น 2 คน กับ 1 AI หรือเล่นพร้อมกัน 3 คน|2 players + 1 AI, or 3 players|2 người + 1 AI hoặc 3 người
เพิ่มเพื่อน & แจ้งผู้พัฒนา|Add friend & contact developer|Kết bạn và liên hệ nhà phát triển
รับรหัสเล่นออนไลน์ทาง LINE|Get your online code on LINE|Nhận mã chơi qua LINE
ปั้นดาวของคุณ ครองบัลลังก์วงการ|Build Your Stars. Rule the Industry.|Đào tạo ngôi sao. Làm chủ sân khấu.
ผู้พัฒนา|Developer|Nhà phát triển
สร้างDirector ของคุณ|Create your Director|Tạo Giám đốc của bạn
สร้างตัวตน Director|Set up your Director|Tạo hồ sơ Giám đốc
เลือกชื่อ รูป สีค่าย และทักษะเพื่อเริ่มเส้นทางสู่แชมป์|Choose your name, portrait, agency color and skills.|Chọn tên, ảnh, màu công ty và kỹ năng.
เข้าสู่พาร์ท|Continue|Tiếp tục
สร้าง Director ของคุณ|Create your Director|Tạo Giám đốc của bạn
เลือกตัวตน สีทีม และวางแผนทักษะทั้ง 6 ด้าน|Choose a portrait, agency color and six skills|Chọn ảnh, màu công ty và sáu kỹ năng
เลือก Director ของคุณ|Choose your Director|Chọn Giám đốc
ยืนยัน Director และทักษะ|Confirm Director & skills|Xác nhận Giám đốc và kỹ năng
สร้างทักษะ Director|Director skills|Kỹ năng Giám đốc
เลือกห้องแข่งขัน|Choose room|Chọn phòng
สร้างห้องใหม่|Create room|Tạo phòng mới
รหัสห้อง|Room code|Mã phòng
ชื่อ Director|Director name|Tên Giám đốc
เสียงเปิด|Sound on|Bật âm thanh
เสียงปิด|Sound off|Tắt âm thanh
เลือกชุดเปิดตัว|Choose an outfit|Chọn trang phục
ทีมอื่นกำลังเล่น|Another agency is playing|Đội khác đang chơi
ถึงตาทีมคุณ|Your turn|Đến lượt bạn
ถัดไป|Next|Tiếp
ย้อนกลับ|Back|Quay lại
ยืนยัน|Confirm|Xác nhận
เริ่มเกม|Start|Bắt đầu
เข้าเกม|Join|Tham gia
เข้าห้อง|Join room|Vào phòng
หน้าหลัก|Home|Trang chủ
เลือกชุด|Choose outfit|Chọn trang phục
เล่นอีกครั้ง|Play again|Chơi lại
ลองอีกครั้ง|Retry|Thử lại
รูปทั่วไป|Main photo|Ảnh chính
อัปโหลดเอง|Upload|Tải lên
แก้ไข|Edit|Sửa
บันทึก|Save|Lưu
ประมูล|Bid|Đấu giá
คะแนน|Points|Điểm
การแสดง|Acting|Diễn xuất
ร้องเพลง|Singing|Ca hát
เดินแบบ|Runway|Trình diễn
ถ่ายแบบ|Modeling|Chụp ảnh
เต้น|Dance|Nhảy
สมาธิ|Focus|Tập trung
พร้อม|Ready|Sẵn sàng
เมนู|Menu|Trình đơn
ซ้อม|Practice|Tập luyện
ข้าม|Skip|Bỏ qua
ปิด|Close|Đóng
ยกเลิก|Cancel|Hủy
เริ่ม|Start|Bắt đầu
เลือก|Select|Chọn`
const words=new Map(strings.split('\n').map(r=>{const [t,e,v]=r.split('|');return [t,lang==='en'?e:v]}))
const panel=document.createElement('nav')
panel.className='lang34';panel.dataset.verbatim=''
panel.innerHTML=['🇹🇭 ไทย','🇬🇧 English','🇻🇳 Tiếng Việt'].map((x,i)=>'<button aria-pressed="'+(['th','en','vi'][i]===lang)+'">'+x+'</button>').join('')+'<small>'+({th:'อังกฤษและเวียดนามแปลโดย AI',en:'English and Vietnamese translated by AI',vi:'Tiếng Anh và tiếng Việt được dịch bằng AI'})[lang]+'</small>'
Array.from(panel.children).slice(0,3).forEach((b,i)=>b.onclick=()=>{localStorage.setItem('sdLanguage34',['th','en','vi'][i]);location.reload()})
function init(){
 const op=document.querySelector('.opening')
 if(op&&!panel.isConnected)op.before(panel)
}
init()
const cache=new Map()
let translator
if(lang!=='th'&&window.Translator){
 const opts={sourceLanguage:'th',targetLanguage:lang}
 document.addEventListener('click',async()=>{try{translator=await Translator.create(opts);scan(document.body)}catch{}},{once:true})
}
function translate(node){
 if(lang==='th'||!node.parentElement||node.parentElement.closest('script,style,textarea,input,svg,[data-verbatim]:not(#app),[contenteditable],q,output'))return
 const t=node.data.trim()
 if(!/[ก-๙]/.test(t)||t.length>450||G.teams?.some(x=>x.name===t||x.members?.some(p=>p.n===t)))return
 const write=v=>{if(v&&node.data.trim()===t&&v!==t)node.data=node.data.replace(t,()=>v)}
 if(words.has(t))return write(words.get(t))
 if(lang==='en'&&t.startsWith('ปั้นดาวของคุณ'))return write(' ')

 if(translator&&!/\d/.test(t)){
  if(!cache.has(t))cache.set(t,translator.translate(t).catch(()=>null))
  cache.get(t).then(write);return
 }
 for(const [key,v] of words)if(t.startsWith(key)&&/^[\s·✦›→•0-9]/.test(t.slice(key.length)))return write(v+t.slice(key.length))
}
function scan(n){
 if(n.nodeType===3)return translate(n)
 if(n.nodeType!==1)return
 if(n.matches('iframe'))n.addEventListener('load',()=>{try{watch(n.contentDocument.body)}catch{}})
 if(lang!=='th')for(const x of n.childNodes)scan(x)
}
function watch(body){
 scan(body)
 new MutationObserver(ms=>{for(const m of ms){if(m.type==='characterData')translate(m.target);else for(const n of m.addedNodes){if(n.nodeType===1&&(n.matches('.opening')||n.querySelector('.opening')))init();scan(n)}}}).observe(body,{childList:true,subtree:true,characterData:lang!=='th'})
}
watch(document.body)
document.body.insertAdjacentHTML('beforeend','<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><filter id="sharp34" color-interpolation-filters="sRGB"><feConvolveMatrix order="3" kernelMatrix="0 -.14 0 -.14 1.56 -.14 0 -.14 0" preserveAlpha="true"/></filter></defs></svg>')
document.addEventListener('click',e=>{
 const b=e.target.closest('button')
 if(!b||b.disabled)return
 if(['auction','fill','setup','audition'].includes(G.stage)||document.body.classList.contains('league')||b.closest('.dress34')){try{note45(b.classList.contains('gold')?850:620,.07)}catch{}}
},true)
})()
