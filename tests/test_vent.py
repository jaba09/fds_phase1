import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from vent_windows import summarize,at
from door_budget import budget

class VentTests(unittest.TestCase):
    def test_interpolate(self):
        self.assertEqual(at([0,2,6],[1,2,8],4),5)
        with self.assertRaises(ValueError):
            at([0,1],[9,9],2)

    def test_bidirectional(self):
        t=[0,5,15,120]
        d={'Time':t,'T_room_mean':[20]*4,'U_door_z1':[0]*4,
           'room_mass':[30,29.5,28.5,18],'m_net':[.1]*4,'h_net':[2]*4}
        for z in range(10):
            for y in range(4):
                d[f'm_{z}_{y}']=[0]*4
        d['m_0_0']=[0,-.2,.3,.3]
        d['m_9_0']=[0,.3,-.2,-.2]
        for row in summarize('test',d,True):
            self.assertAlmostEqual(row[3],.2)
            self.assertAlmostEqual(row[4],.3)
            self.assertAlmostEqual(row[7],0)

    def test_archived_pilots(self):
        root=Path(__file__).resolve().parents[1]/'results/phase3'
        if not (root/'strict/budget.json').is_file():
            self.skipTest('Pilot data unavailable')
        a,b=[budget(root/n) for n in ('boxes','strict')]
        self.assertTrue(a['face_sums_pass'] and b['face_sums_pass'])
        self.assertLess(abs(b['mass_residual_kg']),.01)
        self.assertGreater(abs(a['mass_residual_kg']),.2)
