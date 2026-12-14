"""Run with python3 -B test_anatomy.py. No Blender installation needed."""
import unittest

from anatomy import inspect_hand, section, validate


def box(y, z):
    return [(y-1,z-1), (y+1,z-1), (y+1,z+1), (y-1,z+1)]


def fixture(y=4, z=0, split=5):
    hand = dict(mesh='piece', origin=[0,0,0], axes=[[1,0,0],[0,1,0],[0,0,1]],
                order=['thumb','index'], samples=40, min_free=[.25], gap=0,
                digits={'thumb': [[x,0,0] for x in (0,5,10)],
                        'index': [[x,y,z] for x in (0,5,10)]})

    def cut(x):
        if x < split:
            return [[(-1,-1),(y+1,-1),(y+1,z+1),(-1,z+1)]]
        return [box(0,0), box(y,z)]
    return hand, cut


class HandTests(unittest.TestCase):
    def test_section_graph(self):
        vertices = [(x,y,z) for x in (0,10) for y,z in box(0,0)]
        faces = []
        for i in range(4):
            j = (i+1)%4
            faces.extend([(i,j,i+4),(j,j+4,i+4)])
        self.assertEqual([len(p) for p in section(vertices,faces,5)], [8])
        self.assertFalse(section(vertices,faces[:-1],5))

    def test_healthy_and_overlapping_projection(self):
        for hand, cut in (fixture(), fixture(0,4)):
            validate({'hand':hand})
            result = inspect_hand(hand,cut)
            self.assertFalse(result['failures'] + result['errors'])
            self.assertEqual(result['pairs'][0]['free_fraction'], .5)

    def test_tiny_split_and_rejoined_tip(self):
        hand, cut = fixture(split=9.75)
        result = inspect_hand(hand,cut)
        self.assertEqual(result['pairs'][0]['free_fraction'], 1/40)
        self.assertIn('thumb/index', result['failures'][0])
        _, good = fixture()
        result = inspect_hand(hand,lambda x: good(x) if x<9 else cut(0))
        self.assertEqual(result['pairs'][0]['status'],'fail')

    def test_unresolved_seed(self):
        hand, cut = fixture()
        result = inspect_hand(hand,lambda x: cut(x)[:1])
        self.assertEqual(result['pairs'][0]['status'],'incomplete')
        self.assertTrue(any('joint' in s for s in result['errors']))

    def test_minimum_gap_and_proportion(self):
        hand, cut = fixture()
        hand.update(gap=2.1, limits={'thumb':{'length':[2,7]}})
        self.assertEqual(len(inspect_hand(hand,cut)['failures']),2)

    def test_missing_pair_limit(self):
        hand,_ = fixture()
        hand['min_free'] = []
        with self.assertRaises(ValueError):
            validate({'hand':hand})

    def test_gate_with_clean_visibility(self):
        from test_acceptance import GateTests
        from acceptance import decide
        gate = GateTests()
        gate.setUp()
        hand, cut = fixture(split=9.75)
        gate.plan['hands'] = {'detail':hand}
        args = (gate.plan,gate.frames,gate.review)
        self.assertEqual(decide(*args)['status'],'incomplete')
        report = {'hands':{'detail':inspect_hand(hand,cut)}}
        self.assertEqual(decide(*args,report)['status'],'fail')
        report['hands']['detail'] = inspect_hand(*fixture())
        self.assertEqual(decide(*args,report)['status'],'review')
        gate.review['Inspect webbing, thumb placement and joints on detail'] = dict(
            verdict='pass', evidence='palm and end views')
        self.assertEqual(decide(*args,report)['status'],'pass')


if __name__ == '__main__':
    unittest.main()
