"""Summarize matched errors for all 12 devices, keeping units separate."""
import csv
from pathlib import Path
import sys
root=Path('results/phase2')

def load(name):
    folder=root/name
    if not (folder/'run.log').read_text().endswith('completed\n'):
        raise ValueError(f'Incomplete {name}')
    with (folder/'errors.csv').open() as f:
        errors={(row['grid_cm'],row['probe'],row['unit']):float(row['rmse'])
                for row in csv.DictReader(f)}
    if len(errors)!=36:
        raise ValueError(f'Missing devices in {name}')
    return errors


def main():
    before,after=load('probe'),load('mix')
    if before.keys()!=after.keys():
        raise ValueError('Device mismatch')
    w=csv.writer(sys.stdout)
    w.writerow(['grid_cm','probe','unit','baseline_rmse','mix_rmse','change_rmse'])
    for key,x in before.items():
        w.writerow([*key,x,after[key],after[key]-x])


if __name__=='__main__':
    main()
