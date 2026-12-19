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

## 18 December, 14:42 Madrid — 200 mm finished, audit held

FDS reached 120 s in 3,282 steps with exit code zero and no warning found. Capped runner wall time was 1,267.04 s. Final volume mean was 132.54066 °C (481 device samples). The original runs/idle01 audit failed the 0.5% pointwise ramp gate. At 0.99937212 s Q_COND was 95.866667 kW versus 99.937212 kW instantaneous target. Trapezoidal Q_COND was 11,909.42 kJ versus 11,950 kJ (−0.340%, within 1%). Every source device sample after 2 s was −625 kW/m². Verify time averaging and domain contributions to Q_COND before interpreting this as a source error. Retain the failed audit. No finer grids launched.

## Corrected audit, 18 December — supersedes earlier energy estimates

No simulations rerun. Original smoke and idle01 files, including the failed audit, passed checksum verification. See results/audit01/{room,smoke,diagnostic}.json and tests.log. All four post-processing tests passed. Reproduce with `python3 -B scripts/analyze.py runs/idle01/iso_heat_100kw_200mm_door` and `python3 -B scripts/analyze.py examples/smoke_test` (expected exit 1). The old analyzer is archived as results/audit01/before.py.

[FDS 6.11.2 dump.f90](https://github.com/firemodels/fds/blob/FDS-6.11.2/Source/dump.f90#L9889-L10045) accumulates boundary rates over solid and open faces and weights HRR records by solver step duration. Treat each output as the average over the preceding reporting interval. Sum rate times interval length. For startup compare against the duration-weighted mean of min(t_step,1) evaluated at step ends. The 20 cm step log provides steps 1–10. Step 11 is inferred from the next HRR timestamp at 0.99937212 s and checked against the prior step length. The matching smoke history independently reproduces all 24 overlapping HRR intervals within 0.000005 kW. Other grids require resolved startup times. The current reconstruction stops if it cannot identify this pattern.

The 120 s source audit passed with unchanged thresholds. At 0.99937212 s the 95.866667 kW measurement is consistent with the three-step average. The peak startup discrepancy is 0.009% of full power. Estimated heater energy from the single floor probe assuming uniform flux over 0.16 m² is 11,956.404 kJ. The discrete ramp predicts 11,956.403 kJ and continuous integration predicts 11,950 kJ (+0.0536% measured). This corrects the former trapezoidal estimate.

Domain Q_COND integrates to 11,916.465 kJ, 39.939 kJ below estimated heater input. Other boundary contributions are included but cannot be partitioned from these files. Q_CONV integrates to −9,748.084 kJ. Q_TOTAL minus Q_ENTH is 2,168.380 − 2,146.929 = 21.452 kJ, 0.179% of estimated input. This is a reported-term residual, without independent field storage verification or an assigned validation threshold.

The 3 s smoke case fails the original 1% continuous energy criterion. The same 6.404 kJ startup excess is 2.562% of 250 kJ. The discrete target agrees within 0.002 kJ. Retain the failed gate. The solver verification script explicitly requests diagnostic comparisons (exit 2 for energy screens only), preserving passed=false. Smoke comparisons are unsuitable for quantitative validation. No fine runs authorized by this audit.

## 18 December, 17:42 Madrid — 100 mm launched

User approved only the 120 s, 76,800-cell 100 mm case. Host preflight found eight active Python workers, 38 GiB available memory and 35 GiB free disk. Startup snapshot showed 4% idle. Verified tmux iso100-idle, PID 3577760, one thread, IDL class and cpu.max 20000 100000. The 12-hour wall timeout is a ceiling. Three to six hours is a rough scaling estimate from the capped 200 mm run.

The prepared copy in runs/idle02 changes only DT_HRR to 0.001 s to request dense heat-rate output. The analyzer checks HRR row numbers against solver step checkpoints through startup and rejects incomplete histories. All five preflight analysis tests passed. See runs/idle02/session.log and the case directory for logs and automatic end-of-run reduction. Pending completion and audit. No 50 mm run queued.

## 18 December — 50 mm queued by explicit request

Verified persistent tmux iso50-queue alongside iso100-idle. The 614,400-cell 120 s input in runs/idle03 preserves the original 50 mm geometry and requests DT_HRR=0.001 s. No concurrent FDS launch. scripts/queue_50.sh waits for predecessor session exit, requires successful matching audits, checks deck geometry and logs measured runtime. Added a precautionary review hold if the absolute domain residual exceeds 1% of estimated input. This is an operational screen, not a validation criterion. Resource retries every five minutes require no active FDS, 8 GiB available memory and 5 GiB free disk. scripts/idle_50.sh requests one idle thread, idle I/O, 20% of one CPU and a seven-day timeout. Track runs/idle03/state and queue.log. Failed gates stop the queue for review.

## 18 December, 21:22:36 Madrid — user requested quota removal

Removed the live 100 mm scope quota after 102.25 simulated seconds. Confirmed cpu.max reported max 100000, same PID 3577760, class IDL and one thread. Wall timing now spans two scheduling regimes. Updated the pending 50 mm launcher to omit the quota and require cpu.max=max before starting. Its original waiting shell may print the old capped-scope label. The launcher logs the actual setting. Both runs retain idle scheduling, idle I/O, one computational thread and their original wall timeouts. No audit or resource gates changed.

## 18 December, 23:13 Madrid — 100 mm complete, 50 mm active

The 100 mm run completed 120 s at 21:27 after 8,651 steps and 13,491 wall seconds. All audit checks passed. Estimated source error +0.0221%, domain residual 11.82 kJ (0.099% of input), final room mean 124.108 °C. See runs/idle02/iso_heat_100kw_100mm_door/audit.json.

The 50 mm run started at 21:27:40 and reached 14.41 s. Verified one IDL thread and cpu.max=max despite the stale queue label. Host CPU idle fell to 2–4%, limiting progress. No warning observed. Completion estimate uncertain.

## 18 December, 23:15:55 Madrid — 50 mm priority change

At 14.429799 s simulated time, switched the verified live FDS process 3588178 from SCHED_IDLE to SCHED_OTHER at nice 19 with user approval. Restored its dedicated iso50-idle.scope to normal CPU weight 100. Confirmed cpu.idle=0, cpu.max=max, one thread and unchanged PID. No restart, input change or change to other jobs. The scope name and startup log reflect the initial policy. Account for both scheduling periods when reporting elapsed time.

## 19 December, 07:04 Madrid — Spanish interim report

See informes/fase1/Informe_Fase_1.pdf and Informe.md. At the report cutoff, the fine-grid device history reached 90.75 s. Time-weighted room means over 60–90 s were 131.66, 124.00 and 119.80 °C in coarse-to-fine order. Upper door velocity was nonmonotone. Fine data are interim. Reproduce the common-window analysis with python3 informes/fase1/datos.py and the PDF with python3 informes/fase1/publicar.py.

## 19 December, 10:29:46 Madrid — all three 120 s references complete

The 50 mm run passed all audit checks after 24,867 steps, 46,924.58 wall seconds and about 46,126 CPU seconds. Heater input was 11,951.08 kJ (+0.0090%), domain residual 4.53 kJ (0.0379%) and final room mean 118.78 °C. See runs/idle03/iso_heat_100kw_50mm_door/audit.json. Updated Spanish report and 481 common timestamps in informes/fase1_120s. The 90–120 s mean room temperatures were 132.07, 124.01 and 119.36 °C. Upper door speeds 1.464, 0.916 and 1.189 m/s were nonmonotone. No global convergence claim.

## 19 December — Phase 2 thermal baseline A

The 10 s pilot and 120 s prototype run passed solver checks. All three archived FDS cases passed re-audit. The interval-weighted 120 s room RMSE against 5 cm was 16.35 °C. In the last 30 s the prototype underpredicted the room mean by 18.99 °C, overpredicted the 2.2 m center by 70.48 °C and reversed the mean door velocity sign at 1 m relative to every grid. See results/phase2/a/README.md for methods, costs, results and reproduction. Three averaging tests passed. No calibration or validation claim.

## 19 December — Phase 2 sensitivity B, stopped at inlet bounds failure

The 5 ms room run finished all 24,000 steps (80.56 s wall, 78.84 CPU s). Room RMSE against 5 cm FDS was 16.346 °C versus 16.345 at 10 ms. Over 90–120 s the room means differed by under 0.001 °C and upper center means by 0.022 °C. At x=3.5 m, model u at 0.9 and 1.1 m averaged −0.379 and −0.314 m/s. At the actual opening x=3.6 m the projected face values were −0.673 and +0.102 m/s. Sampling depth matters, but the specified probe still has the wrong sign. At 2.1 and 2.3 m the center temperatures averaged 209.49 and 261.28 °C. Inflow and outflow averaged 0.72944 and 0.72951 kg/s. Of 100 kW supplied, 99.978 kW was exported as sensible enthalpy and 0.022 kW stored. No separate heat loss mechanism in this model.

The archived FDS cell-centered temperature slices (31 frames per grid, 90–120 s, 1.0–1.2 m vertical band, nearest slice to y=1.2) show mean maxima at x=1.10, 1.25, 1.275 m for 20, 10 and 5 cm. All are displaced from heater center x=1.8 toward the rear. These are slice maxima, not 3D plume centroids. See results/phase2/b/slices.csv and plume.svg. Comparable model slice run is pending.

Twelve periodic manufactured tracer tests passed. The two independent partial-density waves and bulk density translate at ±0.5 m/s with diffusion factor exp(−4π²Dt) for 0.5 s. D was 0 or 0.01 m²/s, an illustrative equal diffusivity for volume exchange. At 32/64/128 cells the L1 fraction errors decreased with orders 0.97–0.99 for pure advection and 0.83–0.88 with diffusion. Maximum inventory drift was 1.12e−15 or less. See tests/tracers.cpp and results/phase2/b/tracers.csv. This does not verify fire emissions. Original 10 s pilot columns reproduced exactly after refactoring.

**Failed gate.** Inlet option uses face normal velocity for incoming momentum in place of the baseline zero donor velocity. The run terminated on bounds near 35 s. Last complete CSV row 35.01 s, truncated next row. Lower door velocity reached −4.56 m/s at 34 s. The original combined check cannot identify which bound failed. Preserve results/phase2/inlet and its archived code. Ignore the time utility's exit field because it reports signal 6 and lacks the runner completion marker. Added detailed failure logging and syntax-checked the driver without changing limits. Neither the room mixing experiment nor the baseline slice repeat ran. No further simulations queued.

Reproduction from root after host checks uses bash scripts/phase2_run.sh NEW_NAME half in dedicated tmux. Omit half for baseline. Use inlet only for an explicitly reviewed diagnostic rerun. Compile tests/tracers.cpp with g++ -O3 -std=c++17. Scripts plume_profile.py and phase2_table.py write exclusive outputs under results/phase2/b and require fresh output paths for repeats.

## 19 December — Phase 2 C

Inlet failure reproduced at 35.08 s. The outgoing CFL reached 1.00104 at the lower door jamb, cell 89. Local inflow reached 20.0184 m/s. Do not adopt this option. Independent baseline repeat and uniform mixing runs completed 120 s and passed numerical checks. Mixing reduced upper centerline RMSE against 5 cm FDS from 78.33 to 30.80 °C but increased room RMSE from 16.35 to 18.55 °C and retained the wrong sign at the 1 m door probe. Both manufactured room tracer exchange checks passed. See results/phase2/c/README.md and associated tables. No default physics change, no further runs queued.

## 19 December — Phase 3 ventilation

Six 10 s FDS instrumentation pilots, the 120 s reservoir prototype and the 120 s instrumented FDS 20 cm case completed sequentially on one thread. See results/phase3/README.md for pressure sensitivity, caveats, reproduction and control volumes. Three analysis tests passed. The extended doorway residual was 0.01046 kg in magnitude (0.16% of room mass change). Over 90–120 s baseline inflow was 2.7% below instrumented FDS while mean temperature was 31.95 °C lower. The reservoir option was stable but worsened room error and retained the incorrect sign at the 1 m velocity probe. No change to default physics. No runs queued.

## 19 December — Phase 4 layer comparison

Both 120 s baseline repeats passed regression checks. At 90–120 s the lower-half temperature was 37.88 °C versus 106.62 °C in instrumented 20 cm FDS. At 120 s the lower half accounted for 96.4% of the sensible storage difference. The uppermost doorway strip carried 67.4% of net heat in the prototype versus 24.7% in FDS. The FDS room-scale heat diagnostic left 3.78 kW unaccounted for in the final window. No closure selected or tuned. See results/phase4/README.md and results/phase4/analysis. No runs queued.

## 19 December — Phase 5 transport sensitivity

Two independent 120 s runs completed. Vertical-only exchange reduced layer profile RMSE from 59.30 to 48.95 °C against the 20 cm instrumented case. The filter reduced strip heat RMSE from 15.49 to 12.46 kW. Both reduced doorway sign changes from three to one, yet neither reduced room mean history RMSE against the 5 cm reference. No new defaults adopted. See results/phase5/README.md, summary.csv and layers.svg. Original checksums passed.

## Phase 6 · Horizontal exchange and recirculation

Two sequential single-thread 120 s prototypes completed in 44.82 and 42.91 s. Reference checksums, control reproduction, directional transport and conservation checks passed. See [measurements and methods](results/phase6/README.md) and [profiles](results/phase6/layers.svg).

Horizontal exchange at 0.01 m²/s broadened the 1.1 m thermal profile from 0.317 to 0.464 m. Gross upward and downward heat increased by roughly 7 kW each at 1.2 m. Late layer RMSE against instrumented 20 cm FDS fell from 59.30 to 45.51 K. Full-duration room mean RMSE against 5 cm FDS rose from 16.35 to 20.28 K. Retain the baseline. The unresolved 401.35 kJ room energy residual under nominal input prevents attribution of the 642.99 kJ storage gap to door export alone. No experimental validation.

## Phase 7 · Archived energy audit

[Audit](results/phase7/README.md) and [window balances](results/phase7/bridge.csv) reproduce the 401.354 kJ room residual. The final 30 s contribute 113.265 kJ with 104.005 kJ from the domain versus doorway export difference. Startup and quadrature cannot explain the observed scale under the tested conventions. Full-domain residual is 16.889 kJ. Window sums, face sums, Phase 4 regression and reference checksums passed. No simulation launched. Physical attribution remains blocked by missing exterior inventories and matched flux diagnostics. Keep calibration on hold.

## Phase 8 · Pilot ready, capacity blocked

[Design and checks](results/phase8/README.md) cover all 8,604 gas cells, including a 12-cell exterior strip missed by the first partition. Four new tests and all 20 Python tests passed. Reference checksums passed. Generated a 10 s pilot with 462 additional devices. No FDS execution or queue. Host checks showed eight busy Python jobs on 16 CPUs, 3–4% idle, 38 GiB available memory and 35 GiB free disk. CPU capacity limits the pilot. The 401.35 kJ physical discrepancy remains open.

## Phase 8 · Pilot completed under shared CPU load

Single-thread tmux run completed in 26.91 s with no warnings. [Results](results/phase8/README.md) include a corrected density-profile check, 20 passing tests and exact agreement across 163 shared devices through 9.9988438 s. Passage and exterior stored 62.589 kJ. Raw versus ambient enthalpy explains the 15.736 kJ whole-storage comparison offset. Passage energy residual −4.343 kJ remains despite mass closure within 0.000003 kg. Physical gate open. No extension queued. Reference checksums passed.

## Phase 8 · Passage audit and review point

[Timing and reference audit](results/phase8/README.md) ruled out the tested convention changes as material explanations. The −4.343 kJ residual shifts by at most 0.037 kJ across timing variants. FDS mass and enthalpy devices use distinct calculations. Attribution requires internal terms absent from the archive. All 21 tests and reference checksums passed. No new run. Paused for scientific review before repeating this diagnostic.

## Phase 9 · Independent plume verification

[Two 3 s runs](results/phase9/README.md) completed sequentially on one low-priority thread. Both reproduced the archived v3 histories exactly. Local mass and heat balances passed across 21,600 slab steps. All 22 Python tests and reference checksums passed. At 1.2 m in seconds 2–3, halving the step changed net upward mass by less than 0.4% for both widths. Widening the column from 0.8 to 1.2 m raised measured flow by 24% at 10 ms. These are transient fixed-volume measurements. Spatial sensitivity remains open. FDS calibration remains on hold.

## Phase 10 · Ceiling jet redistribution

[Ceiling audit](results/phase10/README.md) reuses both Phase 9 histories. All 1,800 ring balances and 24 Python tests passed. During 2–3 s the upper 20 cm exported 119.145 kW through the sides of the 1.2 m square at 10 ms and 118.874 kW at 5 ms. The outer heat rate differed by 4.25% in the lower-signal 1–2 s window. Jet thickness remains unresolved on this grid. Reference checksums passed. No new simulation or calibration.

## Phase 11 · Passive transport

[Three 10 s prototype runs](results/phase11/README.md) passed zero, paired and staggered release checks. Peak balance error below 1.5e−17 kg. All thermal histories reproduced the Phase 2 reference. Prescribed labels replace carrier mass. No chemical reaction or emission prediction was tested. Added the three completed FDS benchmark datasets to version control for reproducibility.
