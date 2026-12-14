"""Regression tests for the final release decision and component snapshots."""
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from baseline import initial, retain
from checkpoint import restore
from constraints import measure
from promotion import decide, run
from toolkit import digest, read, write


class PromotionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.d = d = Path(temp.name)
        (d/'sources').mkdir()
        (d/'sources'/'hand.py').write_text('# hand')
        self.spec = dict(scope='fixture', views=['front'], rules={
            'opening':dict(component='mouth',source=['pixels',90,'opening'],range=[5,80,100]),
            'rear':dict(component='hat',source=['pixels',180,'skin'],range=[0,0,0])})
        write(d/'lock',dict(spec=self.spec))
        self.base = initial(d/'lock')
        self.cp = dict(revision=0,parent=None,model='new', gate=dict(model='new',plan='p',status='pass'), errors=[],
                       sources={'hand.py':digest(d/'sources'/'hand.py')},
                       metrics=dict(opening=60,rear=0), contract=self.base['contract'],
                       views=dict(front=dict(lock='l',model='new',fingerprint='f',losses={'x':1},
                                             flags=[],regressions=[],compared=[])))
        self.approval = dict(approved=dict(opening='side view',rear='back view'),
                             views=dict(front='checked overlay'),checkpoint='c')
        self.base = retain(self.spec,self.base,self.cp,self.approval,'c')

    def gate(self, history=()):
        return decide(self.spec,self.base,self.cp,history,self.approval)

    def test_collapse_above_visibility_floor(self):
        self.cp['metrics']['opening'] = 18
        self.assertTrue(any('regressed' in x for x in self.gate()))

    def test_unrelated_gain_cannot_offset_failure(self):
        self.cp['metrics'].update(opening=80,rear=1)
        self.assertTrue(self.gate())

    def test_no_drift_and_no_automatic_promotion(self):
        self.cp['metrics']['opening'] = 55
        kept = retain(self.spec,self.base,self.cp,self.approval,'c')
        self.assertEqual(kept['records']['opening']['value'],60)
        self.assertIsNone(kept['accepted'])

    def test_unknown_or_failed_record(self):
        self.cp['metrics']['opening'] = None
        self.assertTrue(self.gate())
        with self.assertRaises(ValueError):
            retain(self.spec,self.base,self.cp,self.approval,'c')

    def test_missing_signoff(self):
        self.approval['approved'].pop('opening')
        self.assertTrue(self.gate())

    def test_unresolved_gate(self):
        for status in ['review','incomplete','fail']:
            self.cp['gate']['status'] = status
            self.assertTrue(self.gate())

    def test_local_and_dropped_history(self):
        old = deepcopy(self.cp)
        old['metrics']['opening'] = 75
        self.cp['views']['front']['compared'] = ['f']
        self.assertTrue(self.gate())
        self.assertTrue(any('within build' in x for x in self.gate([old])))
        self.cp['metrics']['opening'] = 75
        self.assertFalse(self.gate([old]))

    def test_contour_regression_blocks(self):
        self.cp['views']['front']['regressions'].append('fold')
        self.assertTrue(self.gate())

    def test_restore_is_non_destructive(self):
        write(self.d/'checkpoint.json',self.cp)
        restore(self.d,'hand.py',self.d/'copy')
        self.assertEqual((self.d/'copy/hand.py').read_text(),'# hand')
        with self.assertRaises(FileExistsError):
            restore(self.d,'hand.py',self.d/'copy')
        (self.d/'sources/hand.py').write_text('different')
        with self.assertRaises(ValueError):
            restore(self.d,'hand.py',self.d/'other')

    def test_section_ambiguity(self):
        rule = dict(source=['free','h','a','b'],samples=16,gap=0)
        hand = dict(pairs=[dict(digits=['a','b'],samples=[dict(state='unknown')]*16)])
        with self.assertRaises(ValueError):
            measure(rule,{},dict(h=hand),dict(hands=dict(h=rule)))

    def release(self):
        d = self.d
        write(d/'cp',self.cp)
        write(d/'base',self.base)
        write(d/'review',dict(self.approval,checkpoint=digest(d/'cp'),baseline=digest(d/'base')))
        return [d/'lock',d/'base',d/'cp',d/'decision',[],d/'review',d/'next']

    def test_verified_release(self):
        self.assertEqual(run(*self.release()),0)
        self.assertEqual(read(self.d/'next')['accepted'],'new')

    def test_block_does_not_write_new_baseline(self):
        self.cp['metrics']['opening'] = 19
        self.assertEqual(run(*self.release()),1)
        self.assertFalse((self.d/'next').exists())

    def test_dropped_actual_checkpoint(self):
        self.cp.update(revision=1,parent='missing')
        with self.assertRaises(ValueError):
            run(*self.release())

    def test_private_evaluator_needs_matching_local_pass(self):
        (self.d/'lock').unlink()
        self.spec['evaluation'] = True
        write(self.d/'lock',dict(spec=self.spec))
        self.cp['contract'] = self.base['contract'] = digest(self.d/'lock')
        args = self.release()
        self.assertEqual(run(*args),1)
        args[3] = self.d/'second'
        write(self.d/'local',dict(evaluation=False,checks={'front':'f'},model='new',
                                  status='pass',failures=[]))
        self.assertEqual(run(*args,local=self.d/'local'),0)

    def test_stale_review(self):
        args = self.release()
        with args[2].open('a') as stream:
            stream.write(' ')
        with self.assertRaises(ValueError):
            run(*args)


if __name__ == '__main__':
    unittest.main()
