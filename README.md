# MENTOR WARS LIVE V38

Local testing only. Run python3 server.py and visit http://localhost:8000. Campaign 03 includes casting, two leads per take, guest substitutes for short rosters and one nominee per losing team.

MY LIPS • กดไปต่อเพื่อเปิดตัวแขกรับเชิญ อ่านคำประกาศ 3 ช่วง ช่วงละ 5 s ดูบททั้ง 8 คิว แล้วจึงเริ่มซ้อม 90 s เมื่อทุกทีมพร้อม หลัง Academy มี Private Class 40 s หลังพักเซฟจะเข้าห้องดำรอบที่ 3 ผู้ชนะมีสิทธิ์เลือกออกได้ 1–2 คน

Multiplayer → ทดลอง Campaign 03 · MY LIPS โดยตรง → สร้างห้อง ทดสอบได้ทั้ง 3 คนและ 2 คน + AI เซฟแยกจากฤดูกาลหลัก หากหลุดระหว่างเทค ใช้แท็บเดิมรีเฟรชแล้วเลือกกลับห้องทดลอง เวลาเดินต่อระหว่างหลุด

Campaign 03 • MY LIPS — ทดลองแต่ละด่าน → Campaign 3 · MY LIPS หรือเล่นต่อหลังห้องดำ 2. ซ้อม 90 s ถ่าย 3 เทค เลือกส่ง 1 เทค คะแนนสูงสุดรายทีมในเทคที่ส่งปลอดภัย ผู้ชนะเลือกออก 1–2 คน เมื่อหมดเวลาระบบเลือก 2 คนแรกตามลำดับทีมอันดับ 3 แล้วอันดับ 2. คะแนนรายคิวคำนวณบนเครื่องผู้เล่น เซิร์ฟเวอร์ตรวจเพดานและหักคะแนนเวลา เหมาะกับห้องเพื่อนเล่น

Academy และ Private Class มีเวลาอย่างละ 40 วินาทีต่อทีม เมื่อหมดเวลาจะใช้ผลที่ยืนยันแล้วและไปต่ออัตโนมัติ ภาพผู้ชนะหลังเปิดประตูใช้ชุดเดียวกับหน้าตัดสิน วงล้อชะลอ 3 วินาที โค้ดวงล้อและสรุปภาพอัตโนมัติอยู่ใน index.html แล้ว ให้ใช้ server.py คู่กับไฟล์ในชุดนี้

## เปิดเล่น
- Railway / Python server: `python3 server.py` (Python 3.10+), เปิด `http://localhost:8000` หรือโดเมน Railway ของบริการเดิม
- Docker: ใช้ Dockerfile ที่ให้มา; PORT ของ Railway ถูกอ่านอัตโนมัติ
- GitHub Pages เปิด `index.html` แบบเล่นเดี่ยวเท่านั้น เนื่องจาก Pages ไม่รัน Python/SQLite
- กด Multiplayer → สร้างห้อง 2 คน + AI หรือ 3 คนจริง → ส่งรหัสให้เพื่อน → เริ่มซีซัน
- ใช้ URL `/` หรือ `/v22` สำหรับเวอร์ชันออนไลน์; API เดิมยังใช้ `/api/*`

## Autosave / Resume
- เซิร์ฟเวอร์ commit SQLite ทุกครั้งที่สถานะห้องเปลี่ยน (ประมูล, Academy, ส่งคะแนน, Runway, ห้องดำ) พร้อม WAL และ synchronous FULL
- เบราว์เซอร์บันทึก token ห้องไว้ใน localStorage แยกจากเซฟเล่นเดี่ยว และรองรับอ่าน token เวอร์ชันเก่า `mw59-room` ถ้ายังไม่มี `mw22-room` บนออริจินเดียวกัน
- กด Multiplayer → กลับเข้าห้องล่าสุด; กู้จังหวะกดกลางมินิเกมไม่ได้ทั้งหมด แต่คะแนนที่เซิร์ฟเวอร์รับแล้วไม่ต้องส่งใหม่
- **Railway ต้องมี Persistent Volume**: ตรวจค่า `MW_DB` และ Volume เดิมก่อน; หากมีเซฟเดิม ให้สำรองและคงพาธเดิม ห้ามย้าย DB โดยไม่คัดลอกข้อมูลอย่างถูกต้อง ถ้าบริการใหม่ให้ mount Volume ที่ `/data` และตั้ง `MW_DB=/data/rooms.sqlite3` ตั้งแต่เริ่มใช้งาน
- ไม่แนบ DB/token จริงใน ZIP หรือ GitHub; GitHub เก็บโค้ด ไม่ใช่เซฟห้อง
- ใช้ server instance เดียว (SQLite และ in-process lock)

## ขอบเขตและการทดสอบ
- โหมดเดี่ยว V22 คงไว้; HTTP server เพิ่มปุ่ม Multiplayer และโหลด adapter โดยไม่แก้ไฟล์ HTML ต้นฉบับ
- ห้องใหม่มี Campaign 2 Runway; ห้องเก่าที่ไม่มี runwayV6 ใช้กติกา Campaign 2 เดิม
- รองรับ host recovery / synchronized Campaign 1 start; ไม่ได้ทดสอบครบทุกหน้าจอกับผู้เล่นจริง
- `python3 test_runway.py` — state machine 4 tests
- `python3 test_autosave.py` — ทดสอบ restart process และกู้เซฟห้อง
- `python3 test_v22_browser.py` — smoke test โดย Playwright + Chromium; จำลอง HTTP transport; ยังไม่ยืนยัน full season บน Railway
- คะแนนมินิเกมมาจาก client และตรวจรูปแบบฝั่ง server ไม่ใช่ anti-cheat สมบูรณ์
- สาขาทดสอบ ไม่ merge/deploy อัตโนมัติจนกว่าจะตรวจสอบระบบจริงและ Volume

เลือกสายเมนเทอร์ได้ 6 สาย ย้าย 1 หรือ 5 แต้มได้ในหน้าเลือกสาย เกจตัวอย่างแสดงจังหวะแรกและรันเวย์ชุดแรก เปิดอินเทอร์เน็ตเพื่อโหลดฟอนต์จาก Google Fonts
