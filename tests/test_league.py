"""Deterministic concurrent regression for two- and three-seat online seasons."""
import concurrent.futures, json, pathlib, sqlite3, sys, tempfile, unittest
from unittest.mock import patch
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import league

class SeasonTests(unittest.TestCase):
    def run_season(self, count):
        with tempfile.TemporaryDirectory() as tmp:
            path=pathlib.Path(tmp)/'rooms.sqlite'
            now=[1700000000000]
            with patch.object(league.time,'time',lambda:now[0]/1000), concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
                profile=dict(sing=70,dance=60,a=70,runway=60,p=65,g=65)
                create=dict(op='create',name='Director1',avatar=4,profile=profile,entry='entry_create_0000000000000000000')
                host=league.dispatch(path,create,'')
                self.assertEqual(host['p'][0]['profile'],profile)
                self.assertEqual(host,league.dispatch(path,create,''))
                room=host['code'];tokens=[host['token']];seq=[0]*count
                for i in range(1,count):
                    q=dict(op='join',code=room,name=f'Director{i+1}',avatar=i,entry=f'entry_join_{i:024d}')
                    a,b=list(pool.map(lambda _:league.dispatch(path,q,''),range(2)))
                    self.assertEqual(a['token'],b['token']);self.assertEqual(len(a['p']),i+1)
                    tokens.append(a['token'])
                def call(seat,op='poll',**kw):
                    return league.dispatch(path,dict(op=op,code=room,**kw),tokens[seat])
                def sync():
                    r=list(pool.map(call,range(count)))
                    self.assertEqual(len({(x['i'],x['k'],x['start'],x['end']) for x in r}),1)
                    self.assertEqual({x['me'] for x in r},set(range(count)))
                    return r
                def send(i,v,age=None):
                    seq[i]+=1
                    return call(i,'play',i=r['i'],seq=seq[i],v=v,age=now[0]-r['start'] if age is None else age)
                call(0,'start');self.assertEqual(call(0,'start')['k'],'scout')
                self.assertEqual(league.dispatch(path,create,'')['token'],tokens[0])
                stages=set();missions=set();rapid=False;grace=False;previous=-1
                while True:
                    clients=sync();r=clients[0];k=r['k'];stages.add(k);missions.add(r['m'])
                    self.assertGreater(r['i'],previous);previous=r['i']
                    if k=='end':break
                    now[0]=r['start']+500
                    if k=='auction':
                        list(pool.map(lambda i:send(i,(i+1)*100),range(count)))
                    elif k=='academy':
                        list(pool.map(lambda i:send(i,clients[i]['p'][i]['stars'][0]),range(count)))
                    elif k in ('dress','shoe'):
                        got=list(pool.map(lambda i:send(i,0),range(count)))
                        # Exactly one owner can win the race for the same prop.
                        chosen=sync()[0]['p'];idx=int(k=='shoe')
                        self.assertEqual(sum(p['gear'][idx:idx+1]==[0] for p in chosen),1)
                    elif k in league.bars:
                        if k=='photo' and not grace:
                            # A tap in the final visible milliseconds arrives slightly late.
                            now[0]=r['end']+100
                            out=send(0,r['end']-r['start']-20,r['end']-r['start']-20)
                            self.assertEqual(out['i'],r['i']);self.assertTrue(out['p'][0]['done']);grace=True
                        else:
                            list(pool.map(lambda i:send(i,500),range(count)))
                    elif k in ('pose','gravity'):
                        now[0]=r['start']+(10000 if k=='pose' else 15000)
                        list(pool.map(lambda i:send(i,0),range(count)))
                    elif k in ('cue','interview'):
                        pattern=r['pattern'];now[0]=r['start']+r['mask']+10
                        # All seats see identical prompt and can finish with their own seq.
                        for v in pattern:
                            now[0]+=110;list(pool.map(lambda i:send(i,v),range(count)))
                        self.assertTrue(all(p['done'] for p in sync()[0]['p'][:count]))
                    elif k in league.symbols:
                        if r['target']>=0:list(pool.map(lambda i:send(i,r['target']),range(count)))
                    elif k in league.taps:
                        # Repeat the very same packet after a lost response.
                        for i in range(count):
                            seq[i]+=2;age=now[0]-r['start']
                            v=(r['i']+age//800)%6 if k=='stars' else 0
                            b=dict(i=r['i'],seq=seq[i],v=v,age=age,batch=[dict(seq=seq[i]-1,v=v,age=age-100),dict(seq=seq[i],v=v,age=age)])
                            x=call(i,'play',**b);y=call(i,'play',**b)
                            self.assertEqual(x['p'][i]['points'],y['p'][i]['points'])
                            self.assertEqual(x['p'][i]['seq'],y['p'][i]['seq']);rapid=True
                    # A disconnected client returns with original token and identical stage.
                    self.assertEqual(call(count-1)['i'],r['i'])
                    current=call(0);now[0]=current['end']+league.GRACE+10
                self.assertEqual(missions,set(range(9)))
                self.assertEqual(stages,{k for _,k,_ in league.P})
                self.assertTrue(rapid and grace)
                self.assertEqual(len(r['rank']),3);self.assertEqual(len(r['totals']),3)
                for p in r['p']:
                    self.assertEqual(len(p['stars']),4);self.assertEqual(len(p['scores']),8)
                self.assertEqual(r['rank'],sorted(r['rank'],key=lambda i:-r['totals'][i]))
                with self.assertRaises(ValueError):league.dispatch(path,{'op':'poll','code':room},'invalid')
                print(f'{count} humans: {len(league.P)} stages, 8 missions, all scoreboards and reconnect checks passed')
    def test_two_plus_ai(self):self.run_season(2)
    def test_three_humans(self):self.run_season(3)

if __name__=='__main__':unittest.main()
