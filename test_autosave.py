"""Actual process restart, persistent DB and token recovery."""
import json, os, subprocess, sys, tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    env=dict(os.environ, MW_DB=str(Path(tmp)/'data'/'rooms.sqlite3'))
    def proc(code, args=()):
        return subprocess.check_output([sys.executable,'-c',code,*args],env=env,cwd=Path(__file__).parent,text=True)
    create="""import server,json
p={k:65 for k in ('sing','dance','a','runway','p','g')}
r=server.dispatch('/api/create','POST',dict(name='Test',color=0,avatar=0,profile=p,mode='2ai',campaignSync=True))
print(json.dumps({'room':r['room'],'token':r['token'],'rev':r['state']['rev']}))"""
    r=json.loads(proc(create))
    resume="""import server,json,sys
r=json.loads(sys.argv[1]);s=server.dispatch('/api/state?room='+r['room'],'GET',token=r['token'])
assert s['code']==r['room'] and s['rev']==r['rev'] and s['teams'][s['me']]['name']=='Test'
assert 'token' not in s['teams'][s['me']]
assert 'onclick=\"mpOpen()\"' in server.live_index()
print('PASS: process restart, same room/token/revision, no token leakage, V22 multiplayer entry')"""
    print(proc(resume,[json.dumps(r)]).strip())
