import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from layer_analysis import fds_values,read_model,root,model_values,heater


class LayerTests(unittest.TestCase):
    def test_enthalpy_reference_moves_with_mass(self):
        d={'Time':[0,1,2], 'layer_energy_11':[-10,-5,-3],
           'layer_mass_11':[2,1,1], 'layer_temp_11':[20,20,22]}
        self.assertEqual(fds_values(d,11,0,1)[-1],0)
        self.assertEqual(fds_values(d,11,1,2),(22,0,0,0,2,2))

    def test_face_partition(self):
        d={'Time':[0,1,3], 'layer_energy_0':[0,2,4],
           'layer_mass_0':[1,1,1], 'layer_temp_0':[20,22,24],
           'layer_up_0':[0,1,5]}
        for k in range(4):
            d[f'm_0_{k}']=[0,-1,2]
            d[f'h_0_{k}']=[0,-3,6]
        self.assertEqual(fds_values(d,0,0,2),(23,2,6,3,1.5,3))

    def test_one_second_balance(self):
        path=root/'baseline/layers.csv'
        if not path.exists():
            self.skipTest('Archived prototype unavailable')
        layers=read_model(path)
        peak=0
        for a in range(120):
            below=heater(a+1)-heater(a)
            for row in layers:
                _,_,door,up,store,_=model_values(row,a,a+1)
                peak=max(peak,abs(below-up-door-store))
                below=up
        self.assertLess(peak,1e-6)
