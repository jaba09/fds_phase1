# Phase 9 · Transient plume control volumes

Two 3 s prototype runs used the existing jet case on the same 20 cm grid. The centered 0.4 m square floor source ramps linearly from zero to 100 kW over 1 s and supplies 250 kJ total. The room remains open at the door. No FDS data or calibrated coefficients enter this test.

Each centered column is divided into twelve 0.2 m slabs. At every step the optional observer accumulates separate lateral mass inflow and outflow, signed lateral heat input and signed upward top fluxes from the projected velocities and donor states. Heat transported across a face equals cp T₀ (ρ₀ ΔV − Δm). Local stored heat is cp T₀ (ρ₀ V − m). The Python audit uses the exact ramp integral and checks each change in inventory against lateral input plus bottom transport minus top transport, adding source heat only in the lowest slab. These identities share the solver equation of state and face transport. They check implementation consistency.

| Time step | Wall s | Max CFL | Peak w (m/s) | Max slab mass error (kg) | Max slab heat error (J) |
|---|---:|---:|---:|---:|---:|
| 10 ms | 1.275 | 0.2595 | 5.025 | 2.95e−15 | 1.04e−8 |
| 5 ms | 2.523 | 0.1292 | 5.008 | 2.53e−15 | 5.47e−9 |

Both histories reproduce results/v3 byte for byte. All 21,600 slab steps passed limits of 1e−10 kg and 1e−4 J. All 22 Python tests passed, including injected faults in each inventory and flux column.

## Averages from 2 to 3 s at 1.2 m

| Width | Step | Net lateral input below plane (kg/s) | Net upward mass (kg/s) | Net upward heat (kW) |
|---|---:|---:|---:|---:|
| 0.8 m | 10 ms | 0.8170 | 0.8010 | 106.85 |
| 0.8 m | 5 ms | 0.8203 | 0.8041 | 106.96 |
| 1.2 m | 10 ms | 1.0200 | 0.9936 | 108.33 |
| 1.2 m | 5 ms | 1.0240 | 0.9971 | 108.46 |

For the narrow column at 10 ms, 100 kW of heating plus 2.142 kW of net lateral input and 4.712 kW released from storage explain 106.854 kW crossing the plane. Net upward mass increases from 0.137 kg/s at 0.2 m to 1.249 kg/s at 2 m and drops to zero at the ceiling. At 1.2 m the wider column captures 24% more upward mass. Fixed columns can include ambient circulation. Their measured lateral inflow is insufficient to identify a unique plume entrainment coefficient. Two time steps on one spatial grid cannot establish convergence or experimental validity.

## Reproduction

In a fresh results/phase9 directory compile with `g++ -Wall -Wextra -O3 -std=c++17 scripts/room.cpp -o results/phase9/room`. Run `bash scripts/column_run.sh base` in host tmux and inspect its log. Run `python3 -B scripts/column_audit.py results/phase9/base .01`. After review repeat with `bash scripts/column_run.sh half half` and `python3 -B scripts/column_audit.py results/phase9/half .005`. The output profiles use one-second differences and z_m denotes the top face. The raw r field is half-width in cells. Reproduce tests with `python3 -B -m unittest discover -s tests -v`.
