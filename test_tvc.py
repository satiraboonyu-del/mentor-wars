import test_runway as r
class TV(r.Tests):
    def test_film(self):
        self.create()
        s=r.m.read(self.code);s['campaign']=3;r.m.training(s);r.m.bump(s)
        for i in range(3):self.act(i,'classdone')
        for i in range(3):self.act(i,'traindone')
        def submit(a,v=None,i=0):
            f=self.get(i)['film'];return self.act(i,a,v,cue=f['phase']+str(f['round']))
        def go():
            for i in range(3):submit('filmReady',None,i)
        self.advance(20000)
        self.assertEqual(self.get()['film']['phase'],'intro')
        go()
        for phase in ['guests','hello','double','shield']:
            self.assertEqual(self.advance(4999)['film']['phase'],phase)
            self.advance(1)
        self.assertEqual(self.advance(60000)['film']['phase'],'script')
        go()
        with self.assertRaises(ValueError):submit('plan35',[[0,1],[0,2],[0,3]])
        with self.assertRaises(ValueError):submit('plan35',[[0,0],[1,2],[2,3]])
        for i in range(3):submit('plan35',[[0,1],[1,2],[2,3]],i)
        go()
        for j in range(3):
            s=self.advance(43000)
            for i in range(3):
                taps=123
                pts=[36-i,30]
                for k in range(2):pts[k]+=61+int(k==(j+1)%2)
                submit('film',dict(points=[0]*j+pts+[0]*(2-j),help=0,ms=40000,taps=taps),i)
            self.assertEqual(self.get()['film']['records'][0][-1]['total'],189)
            self.assertEqual(self.get()['film']['phase'],'board')
            go()
        for i in range(3):submit('sendFilm',1,i)
        self.advance(6100);self.advance(8100);go()
        f=self.get()['film']
        self.assertEqual(f['phase'],'nominate')
        with self.assertRaises(ValueError):submit('nom35',f['safe'][1],1)
        for i in [1,2]:submit('nom35',self.get()['teams'][i]['members'][2]['id'],i)
        self.assertEqual(len(self.get()['film']['eligible']),2)
        self.assertEqual(self.get()['film']['phase'],'walk')
        self.advance(4100)
        self.advance(5100)
        self.advance(4100)
        self.advance(5100)
        f=self.get()['film']
        with self.assertRaises(ValueError):submit('cutFilm',[f['safe'][1]])
        with self.assertRaises(ValueError):submit('cutFilm',f['eligible'][:2],1)
        submit('cutFilm',f['eligible'][:2])
        self.assertEqual(self.get()['film']['phase'],'door')
        self.assertEqual(self.advance(5100)['film']['phase'],'reveal39')
        self.assertEqual(self.advance(5100)['film']['phase'],'final')
        self.assertEqual(len(self.get()['film']['out']),2)
