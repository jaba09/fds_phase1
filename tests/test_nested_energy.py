import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import unittest
from unittest.mock import patch
import nested_energy as ne


class Nested(unittest.TestCase):
    def test_partition(self):
        deck=ne.base.read_text()
        self.assertEqual(ne.verify(deck),sum(len(ne.cells(b)) for b in ne.boxes.values()))
        with patch.dict(ne.boxes):
            del ne.boxes['ledge']
            with self.assertRaises(ValueError):
                ne.verify(deck)
        with patch.dict(ne.boxes,duplicate=ne.boxes['room']):
            with self.assertRaises(ValueError):
                ne.verify(deck)

    def test_devices(self):
        lines=list(ne.devices())
        self.assertEqual(len(set(line.split("'")[1] for line in lines)),462)

    def history(self):
        d={'Time':[0,1,3],'source_flux':[0,-100,-100],'m_net':[0,1,1],
           'h_net':[0,8,8],'layer_up_5':[0,2,2]}
        for i in range(12):
            d[f"layer_mass_{i}"]=[216]*3
        for line in ne.devices():
            d[line.split("'")[1]]=[0.,0.,0.]
        for k,m,h in [('exit',.75,6),('X0',-.25,-1),('Z1',.25,2),
                      ('z0_0',2,5),('z1_0',-1,-3)]:
            d['cv_m'+k]=[0,m,m]
            d['cv_h'+k]=[0,h,h]
        for k,b in dict(ne.boxes,whole=ne.domain).items():
            mass=len(ne.cells(b)) if k!='whole' else ne.verify(ne.base.read_text())
            dm,dh=dict(room=(-3,24),passage=(.75,6),east=(.75,9),whole=(-1.5,39)).get(k,(0,0))
            d['cv_m'+k]=[mass,mass+dm/3,mass+dm]
            d['cv_h'+k]=[2*mass,2*mass+(dh+2*dm)/3,2*mass+dh+2*dm]
        return d

    def test_balances(self):
        rows,gross=ne.analyze(self.history())
        for row in rows:
            for k,v in row.items():
                if k.startswith('residual'):
                    self.assertAlmostEqual(v,0)
        self.assertEqual(gross,dict(up_kg=6,down_kg=3,positive_kJ=15,negative_magnitude_kJ=9))

    def test_faults(self):
        d=self.history()
        d['cv_hexit'][-1]+=1
        row=ne.analyze(d)[0][1]
        self.assertEqual((row['residual_passage'],row['residual_exterior']),(-2,2))
        d['cv_hwhole'][-1]+=1
        with self.assertRaises(ValueError):
            ne.analyze(d)
        d=self.history()
        d['layer_up_5'][-1]+=1
        with self.assertRaises(ValueError):
            ne.analyze(d)
