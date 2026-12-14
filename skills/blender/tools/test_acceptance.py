"""Synthetic regression cases. Run with python3 -B test_acceptance.py."""
from pathlib import Path
import tempfile
import unittest

from acceptance import assess, decide
from coverage import issues
from toolkit import digest, write
from visibility import profile


class GateTests(unittest.TestCase):
    def setUp(self):
        self.plan=dict(step=90, views={'0':'primary','90':'side'}, inventory=['detail'],
                       features={'detail':dict(parts=['piece'],expect={'0':'hidden','90':'partial'})},
                       reviews=['verify recess'],frame=dict(size=[160,140],anchor=[80,70],pixels_per_unit=20),
                       binding=dict(collection='Example',origin=[0,0,0]),
                       thresholds=dict(hidden=0,partial=3,visible=10,jump=.5))
        self.frames={a:dict(parts={'piece':dict(px=50,visible_px=5 if a==90 else 0,contacts=[])},
                            checks=[]) for a in range(0,360,90)}
        self.review={'verify recess':dict(verdict='pass',evidence='section A')}

    def gate(self):
        return decide(self.plan,self.frames,self.review)

    def test_requires_visual_evidence(self):
        self.assertEqual(decide(self.plan,self.frames)['status'],'review')
        self.assertEqual(self.gate()['status'],'pass')
        self.review['verify recess']['verdict']='fail'
        self.assertEqual(self.gate()['status'],'fail')

    def test_always_hidden_still_fails(self):
        self.frames[90]['parts']['piece']['visible_px']=0
        self.assertEqual(self.gate()['status'],'fail')
        self.assertEqual(self.gate()['status'],'fail')

    def test_sliver_and_unwanted_exposure(self):
        self.frames[90]['parts']['piece']['visible_px']=2
        self.frames[0]['parts']['piece']['visible_px']=5
        self.assertEqual(len(self.gate()['failures']),2)

    def test_missing_negative_feature(self):
        del self.frames[0]['parts']['piece']
        self.assertEqual(self.gate()['status'],'incomplete')

    def test_missing_angle(self):
        del self.frames[270]
        self.assertEqual(self.gate()['status'],'incomplete')

    def test_missing_rule(self):
        del self.plan['features']['detail']['expect']['90']
        self.assertTrue(issues(self.plan))

    def test_missing_feature(self):
        self.plan['inventory'].append('unbuilt')
        self.assertTrue(issues(self.plan))

    def test_mirror_requires_review(self):
        self.plan['advisory']=[90]
        self.frames[90]['parts']['piece']['visible_px']=0
        self.assertEqual(self.gate()['status'],'review')

    def test_wraparound(self):
        self.frames[270]['parts']['piece']['visible_px']=50
        self.assertIn('Check abrupt visibility change detail at 0°',self.gate()['pending'])

    def test_unsafe_geometry(self):
        self.plan['avoid']=[['piece','shell']]
        self.frames[0]['parts']['shell']=dict(contacts=['piece'])
        self.frames[0]['parts']['piece']['contacts']=['shell']
        self.assertEqual(self.gate()['status'],'fail')

    def test_wrong_hash(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d)
            write(d/'plan',self.plan)
            write(d/'model',{})
            write(d/'lock',dict(plan=digest(d/'plan')))
            write(d/'run.json',dict(plan=digest(d/'plan'),model=digest(d/'model')))
            for a,m in self.frames.items():
                view=d/str(a)
                view.mkdir()
                write(view/'profile.json',profile(self.plan,a))
                write(view/'metrics.json',dict(**m,source_sha256=digest(d/'model'),azimuth=a,
                       projection='orbit',version='candidate',frame=[160,140,80,70,20]))
            def check():
                return assess(d/'plan',d/'lock',d/'model',d)
            self.assertEqual(check()['status'],'review')
            (d/'model').write_text('changed')
            with self.assertRaises(ValueError):
                check()


if __name__=='__main__':
    unittest.main()
