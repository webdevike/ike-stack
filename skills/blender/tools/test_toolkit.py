import unittest
import tempfile
from pathlib import Path
import json
from array import array
from types import SimpleNamespace
from toolkit import lock,check,register,digest
from contours import measure
from regression import regressions,evaluate


class Checks(unittest.TestCase):
    def test_union_and_horizontal(self):
        curves={'a':[['A','B'],'bottom',1,[[0,1],[1,1],[2,2]]],
                'b':[['A'],'left',1,[[0,0],[1,1],[2,1]]]}
        rows=list(measure(curves,[3,3],['A','B'],array('h',[0,0,0,1,0,-1,-1,-1,1]).tobytes()))
        self.assertEqual([r[3] for r in rows],[1,1,2,0,1,None])

    def test_regression(self):
        changes=regressions({'point/a':3,'point/b':1},[{'point/a':1,'point/b':8,'lost':0},{'point/a':4}],{'point':1})
        self.assertEqual(len(changes),2)
        self.assertFalse(regressions({'curve/a':2},[{'curve/a':1}],{'curve':1}))

    def test_probe(self):
        _,flags=evaluate({'probe_parts':{'a':['B']}},{'checks':[],'probes':[{'label':'a','part':'A'}]},[])
        self.assertTrue(flags)

    def test_workflow(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            points=dict(top=0,floor=100,a=10,b=20,c=50)
            (d/'views').write_text(json.dumps(dict(views=dict(front=points,rear=points),tolerance=.01,
                spans=dict(front=dict(w=60),rear=dict(w=30)))))
            self.assertEqual(register(SimpleNamespace(views=d/'views',output=d/'registration')),1)
            cfg=dict(size=[3,2],anchor=[0,2],pixels_per_unit=1,curves={'a':[['A'],'bottom',0,[[0,1],[1,1],[2,1]]]})
            (d/'profile.json').write_text(json.dumps(cfg))
            (d/'image').write_bytes(b'fake')
            lock(SimpleNamespace(profile=d/'profile.json',image=d/'image',output=d/'lock'))
            (d/'model').write_bytes(b'test')
            m=dict(frame=[3,2,0,2,1],source_sha256=digest(d/'model'),parts={'A':{}},checks=[])
            (d/'metrics.json').write_text(json.dumps(m))
            args=SimpleNamespace(lock=d/'lock',audit=d,model=d/'model',previous=[],output=d/'first')
            (d/'owners.i16').write_bytes(bytes(12))
            self.assertEqual(check(args),0)
            args.previous=[args.output]
            args.output=d/'second'
            (d/'owners.i16').write_bytes(bytes(10)+b'\xff\xff')
            self.assertEqual(check(args),1)
            (d/'lock/reference').write_bytes(b'changed')
            with self.assertRaises(ValueError):
                check(args)


if __name__=='__main__':
    unittest.main()
