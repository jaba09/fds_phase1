import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from phase2 import mean


class WindowTests(unittest.TestCase):
    def test_linear(self):
        self.assertAlmostEqual(mean([0,1,3],[2,4,8],.5,2,False),4.5)

    def test_bins(self):
        self.assertAlmostEqual(mean([0,1,3],[0,2,5],.5,2,True),4)
        self.assertEqual(mean([0,1,3],[0,2,5],1,3,True),5)

    def test_coverage(self):
        with self.assertRaises(ValueError):
            mean([0,1],[0,1],0,2,False)
