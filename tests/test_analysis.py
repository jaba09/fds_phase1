import sys
import unittest
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'scripts'))
from analyze import audit, compare


class Analysis(unittest.TestCase):
    def test_smoke(self):
        report, *_ = audit(root/'examples/smoke_test')
        self.assertTrue(report['passed'])
        self.assertAlmostEqual(report['source_kJ'],250,places=4)

    def test_interpolation(self):
        units = {'Time':'s','T':'C'}
        ref = ({'Time':[0,1,2],'T':[1,2,3]},units)
        other = ({'Time':[0,2],'T':[2,4]},units)
        self.assertEqual(compare(ref,other)['T']['rmse'],1)
        with self.assertRaises(ValueError):
            compare(ref,({'Time':[0,1],'T':[2,4]},units))
