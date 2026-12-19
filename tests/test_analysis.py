import sys
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'scripts'))
from analyze import audit, compare, ramp_average, integral, read, ramp_steps


class Analysis(unittest.TestCase):
    def test_smoke(self):
        report, *_ = audit(root/'examples/smoke_test')
        self.assertFalse(report['passed'])
        self.assertFalse(report['checks']['continuous_energy'])
        self.assertTrue(report['checks']['discrete_energy'])
        self.assertTrue(report['checks']['source_history'])
        self.assertAlmostEqual(report['source_kJ'],256.404,places=3)

    def test_irregular_intervals(self):
        self.assertAlmostEqual(integral([0,.1,.4],[0,2,6]),2)
        self.assertAlmostEqual(ramp_average(0,.4,[.1,.4]),.325)
        self.assertAlmostEqual(ramp_average(.7,1.1,[.8,1.1]),.95)

    def test_room_and_smoke_overlap(self):
        case = root/'runs/idle01/iso_heat_100kw_200mm_door'
        if not case.exists():
            self.skipTest('Archived room case absent')
        report, *_ = audit(case)
        self.assertTrue(report['passed'])
        self.assertAlmostEqual(report['source_kJ'],11956.404,places=3)
        self.assertAlmostEqual(report['total_minus_storage_kJ'],21.452,places=3)
        room,_ = read(next(case.glob('*_hrr.csv')))
        smoke,_ = read(root/'examples/smoke_test/smoke_test_hrr.csv')
        count = 0
        for a,b,q in zip(room['Time'],room['Time'][1:],room['Q_COND'][1:]):
            if b>3:
                break
            i,j = smoke['Time'].index(a), smoke['Time'].index(b)
            predicted = integral(smoke['Time'][i:j+1],smoke['Q_COND'][i:j+1])/(b-a)
            self.assertAlmostEqual(q,predicted,places=5)
            count += 1
        self.assertEqual(count,24)

    def test_dense_startup(self):
        with TemporaryDirectory() as folder:
            case = Path(folder)
            (case/'x.fds').write_text('&DUMP DT_HRR=0.001, DT_DEVC=0.25 /')
            (case/'x_steps.csv').write_text('units\nheader\n1,,,0.4\n3,,,1.2\n')
            stamps = [0,.4,.8,1.2]
            self.assertEqual(ramp_steps(case,'x',stamps),stamps[1:])
            with self.assertRaises(ValueError):
                ramp_steps(case,'x',[0,.4,1.2])

    def test_interpolation(self):
        units = {'Time':'s','T':'C'}
        ref = ({'Time':[0,1,2],'T':[1,2,3]},units)
        other = ({'Time':[0,2],'T':[2,4]},units)
        self.assertEqual(compare(ref,other)['T']['rmse'],1)
        with self.assertRaises(ValueError):
            compare(ref,({'Time':[0,1],'T':[2,4]},units))
