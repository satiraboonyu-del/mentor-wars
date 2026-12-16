import test_runway as r
class TV(r.Tests):
    def test_film(self):
        self.create()
        s=r.m.read(self.code);s['campaign']=3;r.m.training(s);r.m.bump(s)
        for i in range(3):self.act(i,'classdone')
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
        go();go()
        for j in range(3):
            s=self.advance(33000)
            for i in range(3):submit('film',dict(points=[16-i,10,6,4],help=0,ms=30000),i)
            self.assertEqual(self.get()['film']['phase'],'board')
            go()
        for i in range(3):submit('sendFilm',1,i)
        self.advance(6100);self.advance(8100);go()
        self.assertEqual(self.get()['film']['phase'],'throne')
        self.advance(5100)
        f=self.get()['film']
        with self.assertRaises(ValueError):submit('cutFilm',[f['safe'][1]])
        with self.assertRaises(ValueError):submit('cutFilm',f['eligible'][:2],1)
        submit('cutFilm',f['eligible'][:2])
        self.assertEqual(self.get()['film']['phase'],'door')
        self.assertEqual(self.advance(5100)['film']['phase'],'final')
        self.assertEqual(len(self.get()['film']['out']),2)
