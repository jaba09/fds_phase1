import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from column_audit import audit


class ColumnTest(unittest.TestCase):
    def test_closed_heated_column_and_faults(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'column.csv'
            lines=['t,r,k,mass,energy,inward,outward,sideJ,top,topJ']
            for t,heat in enumerate([0,50000,150000,250000]):
                for r in (2,3):
                    for k in range(12):
                        lines.append(f'{t},{r},{k},{.009632*(2*r)**2},{heat if k==0 else 0},0,0,0,0,0')
            p.write_text('\n'.join(lines))
            self.assertEqual(len(audit(p.parent,1)),72)
            for index in (3,4,5,6,7,8,9):
                damaged=lines.copy()
                fields=damaged[33].split(',')
                fields[index]=str(float(fields[index])+.001)
                damaged[33]=','.join(fields)
                p.write_text('\n'.join(damaged))
                with self.assertRaisesRegex(ValueError,'local conservation'):
                    audit(p.parent,1)
