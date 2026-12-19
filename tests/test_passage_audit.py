import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from passage_audit import audit


class PassageTests(unittest.TestCase):
    def test_irregular_intervals_and_reference(self):
        t=[0.,.2,2.,4.,10.]
        q=[0.,3.,1.,2.,4.]
        m=[10+x for x in t]
        energy=[0.]
        for a,b,v in zip(t,t[1:],q[1:]):
            energy.append(energy[-1]+(b-a)*v)
        for href in [-5.,0.,3.]:
            d=dict(Time=t,cv_mpassage=m,cv_hpassage=[e+href*x for e,x in zip(energy,m)],
                   h_net=q,cv_hexit=[0]*5,m_net=[1]*5,cv_mexit=[0]*5)
            for row in audit(d):
                for key in ('mass_residual_kg','residual_kJ','raw_residual_kJ'):
                    self.assertAlmostEqual(row[key],0.)
            self.assertNotEqual(row['linear_kJ'],0.)
