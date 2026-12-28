import hashlib,hmac,secrets,time,os,threading
from http.cookies import SimpleCookie,CookieError
from collections import OrderedDict
from urllib.parse import urlparse,parse_qs
import sqlite3,re
key=secrets.token_bytes(32)
attempts=OrderedDict()
lock=threading.Lock()
def sign(stamp):
    return hmac.new(key,stamp.encode(),'sha256').hexdigest()
def valid(h):
    try:
        c=SimpleCookie(h.headers.get('Cookie',''))
        stamp,sig=c['sd29'].value.split('.')
        return int(stamp)>time.time() and hmac.compare_digest(sig,sign(stamp))
    except (KeyError,ValueError,TypeError, CookieError):return False
def send(h,status,body,mime='text/html; charset=utf-8',cookie=None):
    h.send_response(status)
    if cookie:h.send_header('Set-Cookie',cookie)
    h.send_header('Content-Type',mime)
    h.send_header('Cache-Control','private, no-store')
    h.send_header('X-Content-Type-Options','nosniff')
    h.send_header('Content-Length',str(len(body)))
    h.end_headers();h.wfile.write(body)
def gate(h,path):
    if path=='/unlock' and h.command=='POST':
        n=int(h.headers.get('Content-Length','0')) if h.headers.get('Content-Length','').isdigit() else 0
        if not 0<n<=300:return send(h,400,b'')
        ip=h.headers.get('X-Forwarded-For',h.client_address[0]).split(',')[-1].strip()
        password=parse_qs(h.rfile.read(n).decode(errors='ignore')).get('pass',[''])[0]
        with lock:
            now=time.time()
            a=attempts[ip]=[t for t in attempts.get(ip,[]) if t>now-900]
            if len(attempts)>4096:attempts.popitem(last=False)
            if len(a)>=10:return h.reply(429,dict(error='ล็อกหน้าผู้พัฒนาแล้ว กรุณาลองใหม่ใน 15 นาที'))
            a.append(now)
        if not secrets.compare_digest(hashlib.pbkdf2_hmac('sha256',password.encode(),b'star29beta',240000).hex(),'865cb8120774d477b1cf76d13e880a695b86dba392c3474982fd37491af07135'):
            return h.reply(403,dict(error='รหัสไม่ถูกต้อง'))
        with lock:attempts.pop(ip,None)
        stamp=str(int(time.time())+3600)
        return send(h,200,b'{}','application/json','sd29='+stamp+'.'+sign(stamp)+'; HttpOnly; Path=/; SameSite=Lax; Secure; Max-Age=3600')
    if h.command!='GET' or path.startswith(('/api','/portrait/')):return h.reply(403,dict(error='กรุณารีเฟรชและใส่รหัสทดสอบ'))
    send(h,200,'''<!doctype html><html lang="th"><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>STAR DYNASTY · Developer</title>
<style>*{box-sizing:border-box}body{margin:0;color:#ffdf9e;background:radial-gradient(ellipse at top,#273753,#090c18 70%);display:grid;place-items:center;min-height:100svh;font:16px system-ui;text-align:center}form{width:min(87vw,390px)}small{letter-spacing:4px}h1{font:42px Georgia;letter-spacing:4px}input,button{font:inherit;width:100%;padding:14px;border:1px solid #926f45;border-radius:12px;margin:7px 0;text-align:center;background:#111628;color:white}button{background:linear-gradient(105deg,#ffebbd,#e8b76c);color:#221407;font-weight:bold;cursor:pointer}p{color:#ffc6bf;min-height:28px}</style>
<form method=post action=/unlock><small>✦　DEVELOPER　✦</small><h1>STAR DYNASTY</h1><label>รหัสผู้พัฒนา<input type=password maxlength=60 required name=pass autocomplete=current-password></label><button>เลือกฉากทดสอบ　→</button><p role=alert></p><a style="color:#e0d4c9" href="/v2">← กลับหน้าหลัก</a></form><script>document.forms[0].onsubmit=async function(e){e.preventDefault();let b=this.querySelector('button');b.disabled=true;try{let r=await fetch('/unlock',{method:'POST',body:new URLSearchParams(new FormData(this))});if(r.ok)return location.reload();this.querySelector('p').textContent=(await r.json()).error;if(r.status===429){this.querySelector('input').disabled=true;b.hidden=true}}catch{this.querySelector('p').textContent='เชื่อมต่อไม่ได้ กรุณาลองอีกครั้ง'}finally{b.disabled=false}}</script></html>'''.encode())
def allow_photos(h,obj):
    if not isinstance(obj,dict) or not obj.get("code"):return
    for player in obj.get("p",[]):
        if not isinstance(player,dict):continue
        for path in player.get("pictures29") or []:
            if path and re.fullmatch('/portrait/[a-f0-9]{40}',path):
                h.send_header('Set-Cookie','sdPic='+sign(path)+'; HttpOnly; Secure; SameSite=Lax; Path='+path+'; Max-Age=604800')

def photo(h,path,dbpath):
    c=SimpleCookie(h.headers.get('Cookie',''))
    if not valid(h) and ('sdPic' not in c or c['sdPic'].value!=sign(path)):return h.send_error(403)
    if not re.fullmatch('/portrait/[a-f0-9]{40}',path):return h.send_error(404)
    with sqlite3.connect(str(dbpath)) as db:
        if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='portraits29'").fetchone():return h.send_error(404)
        row=db.execute("select data from portraits29 where id=?",(path[10:],)).fetchone()
    if row:send(h,200,row[0],'image/jpeg')
    else:h.send_error(404)
