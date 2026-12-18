import importlib.util, unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from generate_cases import make_case
from scalar_verify import run
class Tests(unittest.TestCase):
    def test_case(self):
        for d in (.025,.05,.1,.2):
            for roof in (False,True):
                for combustion in (False,True):
                    chid,body,meta=make_case(d,100,120,roof,combustion)
                    self.assertIn('&TAIL /',body)
                    self.assertEqual(meta['room_cells'],round(3.6/d)*round(2.4/d)**2)
                    self.assertEqual(meta['cells'],round(6/d)*round(4/d)*round(3.2/d))
                    self.assertEqual('SOOT_YIELD' in body,combustion)
    def test_scalar(self):
        coarse,fine=run(8),run(16)
        self.assertLess(fine['l1_error'],coarse['l1_error'])
        self.assertLess(fine['mass_relative_error'],1e-12)
if __name__=='__main__':unittest.main()
