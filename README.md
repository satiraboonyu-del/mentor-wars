# MENTOR WARS LIVE V22 — Multiplayer integration candidate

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
