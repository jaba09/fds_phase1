# Phase 10 · Heat and mass turning beneath the ceiling

The prototype redirects most of the rising heat sideways within the uppermost grid cell. During 2–3 s, 119.145 kW crossed the sides of the 1.2 m square in the top 20 cm and 15.170 kW crossed in the next 20 cm down. The top share of this combined outward rate is 88.7%. A single cell carries most of that signal, so physical jet thickness remains unresolved.

## Method

The Phase 9 archives describe a transient 100 kW heater with a one-second linear ramp on a 20 cm grid. The square core is 0.8 m wide. A one-cell ring surrounds it out to a 1.2 m square. Both are centered over the heater. The upper slab spans 2.2–2.4 m and the lower slab spans 2.0–2.2 m. All values below are signed net rates integrated over entire faces. A positive side rate points away from the core.

Subtract the core from the full square to obtain ring inventory and vertical fluxes. For either mass or heat, the ring storage rate equals bottom input minus top output plus core side output minus outer side output. The ceiling has zero normal flow. These checks reuse the prototype fluxes and verify numerical consistency. They cannot establish the physical velocity profile or independently validate the model.

## Upper slab during 2–3 s

| Quantity | 10 ms | 5 ms |
|---|---:|---:|
| Heat entering full square from below (kW) | 130.008 | 129.941 |
| Heat crossing core sides (kW) | 116.152 | 116.010 |
| Heat crossing outer sides (kW) | 119.145 | 118.874 |
| Core heat storage rate (kW) | 2.032 | 2.217 |
| Ring heat storage rate (kW) | 8.830 | 8.850 |
| Mass crossing core sides (kg/s) | 0.9454 | 0.9445 |
| Mass crossing outer sides (kg/s) | 1.2965 | 1.2938 |
| Ring mass storage rate (kg/s) | −0.02997 | −0.03004 |

At 10 ms, the ring receives 116.152 kW from the core and 11.824 kW from below. It exports 119.145 kW and stores the remaining 8.830 kW, within rounding. The full square stores 10.862 kJ in this second. Heat transport above 100 kW is consistent with transient storage release and redistribution below the plane. Both upper layers share the same interface at 2.2 m.

Halving the step changes outer heat transport by 0.23% and mass transport by 0.21% during 2–3 s. In the previous second outer heat transport rises from 1.137 to 1.186 kW with the smaller step, a 4.25% difference on a small signal. No steady-state or spatial convergence inference follows.

## Checks and reproduction

Run `python3 -B scripts/ceiling_audit.py` from the project root using the two Phase 9 column files and a fresh results/phase10 directory. The script rechecks the original slab balances, then checks two ring slabs over 900 combined time steps. All 1,800 paired mass and heat balances passed. Peak absolute step errors were 2.78e−15 kg and 4.30e−9 J. Ceiling flux was exactly zero. In ceiling.csv the rate columns follow the unit field. The last column is an integrated step error in kg or J. Run `python3 -B -m unittest discover -s tests -v` for the regression suite. All 24 tests passed, including reverse flow and an injected storage error. No new simulation was run.
