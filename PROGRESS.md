# Phase 1 research log — 2026-12-18

## Reference status

The supplied FDS 6.11.2 smoke run completed 73 steps to 3 s on one MPI rank with one requested thread. Runner time was 4.634 s, FDS elapsed time 4.333 s. No warning found. The room, door, floor patch and open outer faces in the input match the generator. Smokeview inspection is pending.

The floor device settles at −625 kW/m² over 0.16 m². Q_COND reaches +100 kW and combustion HRR stays zero. Trapezoidal Q_COND input was 250.000003 kJ against 250 kJ for the one-second linear ramp. Maximum departure from the ramp was 0.0098% of full power. The room warms from 20 to 32.113 °C. The 0.3 m center probe peaks at 535.1 °C, warranting a resolution study. Source integration alone cannot establish domain energy closure. Point velocities cannot establish doorway mass balance.

The 16 logical CPU Haswell VM had eight Python workers at 186–197% CPU each. Repeated snapshots found only 3–5% idle, 38 GiB available RAM and 35 GiB free disk. No sustained reference job was started or queued. All 120 s grids (9,600 / 76,800 / 614,400 cells) remain pending. Only brief low-priority serial checks ran. Original hashes verified. No Git metadata available.

## Model in scripts/room.cpp

Use 18 × 12 × 12 interior cubes of side 0.2 m, adiabatic impermeable walls and a zero perturbation pressure outlet at the door with ambient inflow. No exterior buffer. Set ambient density R = 1.204 kg/m³, T₀ = 293.15 K and cp = 1005 J/(kg K). At constant thermodynamic pressure ρT = R T₀. Deposit the ramped 100 kW equally in four bottom cells as volumetric q. No radiation, molecular diffusion, turbulence closure, reactions or particle dynamics.

* Low Mach expansion requires div u = S = q/(R cp T₀). Add Δt g(R/ρf − 1) to vertical face speed using arithmetic face density. Solve −div[(Δt/ρf) grad p] = S − div u* by conjugate gradients with half-cell door distance. Correct u = u* − (Δt/ρf) grad p.
* Update ρ and ρY by subtracting Δt times the finite-volume divergence of upwind face fluxes uρ and uρY. Soot and CO are passive labels. Sensible energy density cp T₀(R − ρ) follows from the same fluxes and expansion. Its budget is algebraically linked to mass and divergence.
* Reconstruct cell velocity from opposite projected faces. Transport cell momentum with the same mass flux times donor velocity. Add the interpolated change in cell velocity to projected faces before the next step. This split approximation has no demonstrated momentum convergence.
* Abort for outgoing CFL ≥ 1, nonphysical states, divergence error above 1e−7/s, inventory residual above 1e−10 kg or sensible energy residual above 0.001 J including net door export. These are numerical diagnostics. The heat audit checks a 0.5% full-scale ramp tolerance and 1% integrated tolerance for the supplied heat-only cases.

## Evidence

Four Python tests passed. Periodic scalar L1 errors on 8³, 16³ and 32³ were 0.03093, 0.01904 and 0.01060 with observed orders 0.70 and 0.84 and zero reported relative mass error. See results/scalar.json.

Initial repeated face averaging caused strong timestep sensitivity (results/v1 and v2). Halving Δt from 10 to 5 ms changed maximum ceiling speed from 0.825 to 0.404 m/s and room RMSE from 5.65 to 11.36 °C. The v2 source is archived. With the velocity increment correction (v3), the following short checks passed.

| Test | Observation | Wall s |
|---|---|---:|
| Rest, 1 s | Zero drift | 0.061 |
| 80 K pocket, 1 s | Soot centroid 0.600 → 0.910 m, initial soot and CO fractions 0.001 and 0.002 | 0.363 |
| Plume, 1 s | Peak vertical speed 2.813 m/s | 0.370 |
| Jet, 3 s | Peak x speed at (2.4,1.1,2.3) m of 1.761 m/s | 1.171 |
| Jet, 5 ms steps | Peak x speed 1.754 m/s | 2.266 |

The 10 ms jet reached CFL 0.2595, maximum divergence residual 1.48e−10/s or less, final mass residual 4.05e−13 kg and energy residual −4.61e−7 J. Final mean temperatures were 34.595 and 34.589 °C. For 13 FDS timestamps, linearly interpolated instantaneous prototype minus recorded FDS mean gave sample-weighted bias and MAE +1.553 °C and RMSE 1.719 °C (5 ms RMSE 1.714 °C). The final warm bias was 2.48 °C. Device time averaging and unequal domains limit interpretation. Timings include different work and output costs. No speedup or validation claim. The JSON passed flag concerns the FDS input audit only.

## Reproduction

Use Python 3 and g++ (tested with 15.2.0) from project root. Retain the output directory. scripts/verify.sh logs resource snapshots before each short case, compiler errors, diagnostics and timings.

```bash
sha256sum -c results/reference.sha256
python3 scripts/analyze.py examples/smoke_test
bash scripts/check.sh && nice -n 19 python3 -B -m unittest discover -s tests -v
bash scripts/check.sh && nice -n 19 python3 scripts/scalar_verify.py --out results/scalar-repeat.json
nice -n 19 bash scripts/verify.sh results/repeat
```

## Follow-up — manufactured pressure verification, 18 December

Host inspection found five tmux sessions and eight Python workers at 185–197% CPU each. Three consecutive one-second host samples showed 3%, 2%, 3% idle on 16 logical CPUs. Available memory was 38 GiB and disk space 35 GiB. Less than one logical CPU was idle in aggregate. The 120 s 200 mm run remains unqueued. All reference checksums passed.

Extracted the production pressure operator and face coefficient into scripts/pressure.hpp. tests/pressure.cpp solves −div[(1+x) grad p] = f on the unit cube with density 1/(1+x), unit timestep, zero pressure at x=1 and homogeneous Neumann conditions elsewhere. For p = cos(πx/2) cos(πy) cos(πz), the independent continuous forcing is (1+x)(9π²/4)p − ∂p/∂x. The boundary uses the exact exterior density at x=1. The test requires observed RMS order ≥1.8 on each refinement.

| Cells | Cell-center pressure RMS error | Order |
|---|---:|---:|
| 6³ | 0.00767710 | — |
| 12³ | 0.00190267 | 2.013 |
| 24³ | 0.000474701 | 2.003 |

The smooth pressure case passed. The full outlet face differs from the room's partial doorway, and the test does not determine coupled momentum accuracy. The 3 s jet CSV matched results/v3/jet.csv byte for byte after extraction. Evidence and pre-extraction source are in results/pressure01. Reproduce in a fresh directory after host checks.

```bash
set -eo pipefail
d=results/pressure-repeat
mkdir "$d"
nice -n 19 g++ -O3 -std=c++17 -Wall -Wextra tests/pressure.cpp -o "$d/pressure"
bash scripts/check.sh > "$d/resources.log"
nice -n 19 "$d/pressure" | tee "$d/errors.csv"
nice -n 19 g++ -O3 -std=c++17 -Wall -Wextra scripts/room.cpp -o "$d/room"
bash scripts/check.sh >> "$d/resources.log"
nice -n 19 "$d/room" jet > "$d/jet.csv" 2> "$d/jet.log"
cmp "$d/jet.csv" results/v3/jet.csv
```

## 18 December — manufactured momentum transport

The next host check showed five tmux sessions, eight Python workers at 185–197% CPU each and 3%, 3%, 2% idle in consecutive one-second samples on 16 logical CPUs. RAM available was 38 GiB and disk free was 35 GiB. CPU capacity remained below one spare logical CPU. No FDS benchmark was started or queued.

Extracted the donor flux, cell momentum update and face velocity increments into scripts/transport.hpp for use by both the room and tests/momentum.cpp. The periodic unit-length shear wave translates at U = ±0.5 m/s. With θ = 2π(x − Ut), density is 1 + 0.25 sin θ and velocity is (U, 0.2 cos θ, 0.1 sin θ) in cyclic axis order. The transverse derivatives vanish, so mass and all three momentum components satisfy exact unforced translation at constant pressure. Each test advances 0.5 s using Δt = 0.5 Δx, axial Courant number 0.25 and three cells along each homogeneous direction.

| Axial cells | RMS vector momentum error (kg/m²/s) | Order | Mean kinetic energy loss (J/m³) |
|---:|---:|---:|---:|
| 32 | 0.0211210 | — | 0.002574 |
| 64 | 0.0109697 | 0.945 | 0.001363 |
| 128 | 0.0055963 | 0.971 | 0.000702 |

All six signed axis choices gave the same errors at reported precision. The RMS uses the cell mean of squared vector norms against exact center samples. Across 18 cases the maximum absolute drift of any mean density or momentum component was 6.78e−15 or less, and axial face speed stayed exact. The numerical gates require order ≥0.85, drift ≤1e−11, axial error ≤1e−12 and no stepwise kinetic energy growth above 1e−12 J/m³. Dissipation decreased with refinement, consistent with first-order upwinding. This isolates advection with joint space and time refinement. Coupled buoyancy, pressure, multidirectional gradients and open-boundary momentum still need testing.

The 3 s room jet CSV matched v3 byte for byte (1.199 s wall). All original reference hashes passed. Evidence is in results/momentum01/run/errors.csv and log. The original room source is in results/momentum01/before.cpp. After host checks, reproduce with `bash scripts/verify_momentum.sh results/momentum-repeat` using a fresh destination.

## 18 December — low-CPU partial-door check

Host inspection found five tmux sessions, eight busy Python workers, 4% CPU idle on 16 logical CPUs, 38 GiB available RAM and 35 GiB free disk. No FDS job launched. The single low-priority test took 0.043 s wall and 0.038 s CPU excluding compilation. See results/door01 for resources, timing, CSV and original room source.

Moved the 20 cm room face construction unchanged into scripts/room_grid.hpp. The room driver passed a compiler syntax check. tests/door.cpp used the shared geometry, pressure solver and momentum update for one synthetic 0.01 s step. All 40 distinct exterior faces were inside the specified doorway, giving 1.6 m². Density was 1.10 − 0.02 k kg/m³ for vertical index k = 0…11, with ambient density 1.204 kg/m³. The buoyancy predictor was projected to zero divergence with grounded exterior pressure and no heat input.

* Peak absolute divergence was 3.07e−11 /s (limit 1e−8). Inflow and outflow were both 0.01938409 m³/s, differing by about 6e−13 m³/s (limit 1e−10).
* Inflow was 0.02333844 kg/s and outflow 0.01808847 kg/s. The denser incoming air produced a net gain of 5.25e−5 kg over the step. Mass closure residual was 1.96e−18 kg.
* The maximum absolute component residual for advected momentum was 6.66e−20 kg m/s or less. Both budget tolerances were 1e−12 in SI units. The budget starts after projection and assumes zero ambient donor velocity on inflow. It excludes pressure and buoyancy impulses. Physical accuracy of this inlet condition remains open.

Reproduce after host checks with a fresh destination.

```bash
set -eo pipefail
d=results/door-repeat
mkdir "$d"
nice -n 19 g++ -std=c++17 -O1 -Wall -Wextra tests/door.cpp -o "$d/door"
nice -n 19 g++ -std=c++17 -Wall -Wextra -fsyntax-only scripts/room.cpp
bash scripts/check.sh > "$d/resources.log"
{ time nice -n 19 "$d/door" > "$d/check.csv"; } 2>"$d/timing.log"
```

## 18 December, 14:21 Madrid — capped 200 mm reference launched

The existing eight Python workers were already at nice 19 under normal scheduling. Host samples showed 2% idle, 38 GiB available RAM and 35 GiB free disk. After explicit launch approval, started only the 120 s 200 mm case in tmux iso200-idle via scripts/idle_reference.sh. The input differs from smoke only in identifier and duration. Original SHA-256 checks passed.

Verified FDS PID 3564967 at startup, one thread, class IDL and advancing time. The user scope iso200-idle.scope has idle CPU weight and cpu.max of 20000 100000 (20% of one logical CPU averaged over quota periods, 1.25% of 16 CPUs). The launcher requests idle I/O priority. This limits CPU time but does not guarantee zero interference. The four-hour wall timeout allows for throttling. Wall time under contention is unsuitable for direct speed comparisons.

See runs/idle01/session.log and runs/idle01/iso_heat_100kw_200mm_door/ for console, inputs and outputs. The launcher writes run_status.json through the runner, then summary.json and audit.json on success. Completion and scientific review remain pending. No refinements queued.
