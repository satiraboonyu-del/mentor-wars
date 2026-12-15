# MENTOR WARS / LIVE 22

ชุดเว็บเล่นเดี่ยว V22 จากไฟล์ต้นฉบับ Mentor-Wars-V22(1).html รวมภาพและมินิเกมใน index.html แล้ว ไม่ต้อง build หรือ install dependencies เพิ่ม

## GitHub Pages
1. แตก ZIP แล้วสร้าง repository ใหม่ (แนะนำแยกจากเกม Multiplayer เดิม)
2. Upload files: อัปโหลดไฟล์ใน ZIP ไปที่ root ของ repository (รวม .nojekyll หากสะดวก)
3. Commit changes แล้วไป Settings > Pages > Deploy from a branch > main > / (root) > Save
4. เปิด URL ที่ GitHub Pages แสดงหลัง deploy สำเร็จ

## เล่นในเครื่อง
เปิด index.html ในเบราว์เซอร์ หรือรัน `python3 -m http.server 8000` ในโฟลเดอร์นี้ แล้วเปิด http://localhost:8000

## Railway
สร้าง service แยก เชื่อม repository ใหม่ ใช้ Dockerfile ที่ให้มา (อ่าน PORT จาก environment) แล้วสร้าง public domain หากต้องการ ห้ามแทนที่ service Multiplayer เดิมโดยไม่ตรวจสอบ

## ขอบเขต
- แยก localStorage เป็น mw-season39-v22 และ mentorWarsMentorName-v22 เพื่อไม่ทับเซฟเก่าบน origin เดียวกัน
- ไม่ได้รวม Backend Multiplayer, ไม่ย้ายเซฟหรือห้องเดิม และไม่ได้ deploy จริง
- หากต้องการใช้กับ repository เดิมผ่าน /v22 โดยเก็บ Multiplayer ให้ใช้ PR #4: https://github.com/satiraboonyu-del/mentor-wars/pull/4 แทนการทับไฟล์ index.html หรือ Dockerfile ด้วย ZIP นี้
- Node syntax check ผ่าน; ทดสอบหน้าเปิดเกม Chromium ด้วย set_content และ localStorage จำลอง ไม่ใช่การทดสอบออนไลน์ทั้งซีซัน
