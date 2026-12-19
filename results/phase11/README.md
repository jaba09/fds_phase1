# Phase 11 · Passive soot and CO transport

Three 10 s, 20 cm prototype pilots use the 100 kW heat ramp and 10 ms time step. The four heated cells receive equal shares of prescribed mass labels after advection. Each label replaces an equal mass of unlabelled carrier. Density, momentum, heat capacity and heating remain unchanged. The solver transports each partial density using the same projected face velocities and upwind donor as total mass. Incoming ambient air carries neither tracer. There is no reaction, deposition, settling, optical model or prediction of emission yields.

The amount added is the rate times the overlap of the step with the release interval. Soot receives 0.1 g/s from 0.505 to 4.505 s. Paired CO receives twice that rate during the same interval. Staggered CO receives 0.2 g/s from 2.255 to 5.255 s. The zero control disables both. These synthetic values test transport only.

| Case | Soot injected / stored / exported (g) | CO injected / stored / exported (g) | Wall s |
|---|---|---|---:|
| zero | 0 / 0 / 0 | 0 / 0 / 0 | 4.037 |
| paired | 0.400 / 0.312978 / 0.087022 | 0.800 / 0.625956 / 0.174044 | 4.289 |
| pulse | 0.400 / 0.312978 / 0.087022 | 0.600 / 0.473667 / 0.126333 | 4.333 |

All histories matched the archived Phase 2 heat-only probe through 10 s byte for byte. Peak inventory error was below 1.5e−17 kg across all samples. The maximum combined mass fraction was 0.004122 rounded. The paired run preserved the 2 to 1 ratio in every cell. Changing CO timing left the reported soot inventory and export unchanged. The staggered run is expected to depart from that ratio. These tests establish numerical consistency for prescribed passive labels only.

Compile with `g++ -Wall -Wextra -O3 -std=c++17 scripts/room.cpp -o results/phase11/room` using fresh output directories. For each of zero, paired and pulse separately, use host tmux to run `bash scripts/tracer_run.sh MODE`, inspect run.log and run `python3 -B scripts/tracer_audit.py MODE`. Review the audit before advancing. tracer.csv uses seconds, kg and dimensionless fractions. Source and export columns are cumulative.
