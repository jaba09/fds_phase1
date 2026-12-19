import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from ceiling_audit import balance


class CeilingTests(unittest.TestCase):
    def test_ring_signs(self):
        # Core receives 9 from below, loses 3 above and 5 sideways.
        # Ring receives 4 below and 5 sideways, loses 2 above and 6 outside.
        self.assertEqual(balance((9,3,5,1),(13,5,6,2)),(4,2,5,6,1,0))

    def test_reverse_flow_and_fault(self):
        core=(1,0,-2,3)
        self.assertEqual(balance(core,(2,0,-4,6))[-1],0)
        self.assertEqual(balance(core,(2,0,-4,7))[-1],-1)
