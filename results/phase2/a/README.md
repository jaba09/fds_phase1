# Phase 2 · Baseline A · 19 December 2026

The 10 s pilot passed before the full thermal case. No physics parameters were adjusted. The prototype uses 2,592 interior cells at 20 cm and a 10 ms step. The 120 s run completed 12,000 steps. The first 10 s of room.csv must reproduce pilot.csv within timestamp precision.

## Numerical checks and cost

See run.log for the host snapshot and GNU time output. One thread at nice 19 used 41.84 CPU seconds, 42.96 wall seconds and 8,240 KiB peak RSS. The maximum outgoing Courant number was 0.25945. Maximum divergence error was 2.05e-10 /s or less. Final residuals were 4.01e-13 kg and −1.02e-5 J. Cumulative doorway exchange was 77.382 kg inward and 81.865 kg outward. The energy budget follows the density constraint and does not independently verify the physics. FDS used an exterior buffer and different diagnostics, so the timings cannot establish a controlled speedup.

## Comparison

profiles.csv reports six windows for 12 probes. errors.csv reports time-weighted signed bias (model minus FDS), MAE and RMSE over 120 s. Each FDS device value is treated as the preceding interval average. We integrate piecewise linear model samples over those same intervals. For partially overlapping bins we assume a constant recorded mean. This differs slightly from the Spanish report's trapezoidal interpolation of device records. Model temperatures are interpolated from surrounding centers and velocities use post-advection cell momentum divided by density. FDS sampling locations and averaging can differ, especially on the plume axis.

| Quantity, 90–120 s | FDS 20 cm | FDS 10 cm | FDS 5 cm | Prototype |
|---|---:|---:|---:|---:|
| Room mean °C |132.09|124.01|119.35|100.37|
| Center at 2.2 m °C |164.72|162.53|164.88|235.36|
| Door at 0.3 m, m/s |−1.27|−1.25|−1.17|−0.67|
| Door at 1 m, m/s |0.64|0.29|0.31|−0.34|
| Door at 1.8 m, m/s |1.46|0.92|1.19|1.37|

Room-mean RMSE against the three FDS grids was 27.48, 20.22 and 16.35 °C, respectively. Against 5 cm the signed mean difference grows from −2.32 °C over 0–30 s to −18.99 °C over 90–120 s. The last difference exceeds the full FDS grid spread of 12.73 °C. The apparent order log2[(coarse−medium)/(medium−fine)] is reported only for shrinking monotone differences. For room means it varies from 1.03 to 0.79 over the last three 30 s windows. The first window and the upper door velocity in the last window are nonmonotone. Grid spread is a sensitivity measure, not a confidence interval. There is no experimental validation.

## Decision and reproduction

Hold predictive use. The cold room, hot center and reversed sign at 1 m warrant separate tests of plume entrainment, doorway boundary conditions, discretization and probe placement. Existing point data cannot resolve net FDS vent flow. Measure signed mass and enthalpy fluxes before selecting a closure or fitting coefficients.

After checking host jobs, tmux and resources, run from the project root in a fresh tmux session. Retain all attempts. Run the pilot and inspect it before the full case.

```bash
set -e
d=results/phase2/repeat
mkdir "$d"
g++ -O3 -Wall -Wextra -std=c++17 scripts/room.cpp -o "$d/room"
bash scripts/check.sh > "$d/pilot.log"
nice -n 19 "$d/room" pilot > "$d/pilot.csv" 2>> "$d/pilot.log"
# Inspect the pilot before continuing.
bash scripts/check.sh > "$d/run.log"
/usr/bin/time -v nice -n 19 "$d/room" room > "$d/room.csv" 2>> "$d/run.log"
echo completed >> "$d/run.log"
python3 -B scripts/phase2.py "$d"
python3 -B -m unittest discover -s tests -p test_phase2.py -v
```
