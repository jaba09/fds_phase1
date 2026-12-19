# Phase 3 · Ventilation and the exterior pressure boundary

All results are thermal diagnostics. The original 20, 10 and 5 cm reference outputs remain unchanged. No combustion or exposure validation is implied.

## Measurement protocol

The instrumented 20 cm cases retain the room, exterior and ramp. DT_HRR and DT_DEVC are set to 0.001 s to record steps. Individual integrals cover all 40 faces at x = 3.6 m. The flow direction is determined by the sign of the mass integral at each face on each interval before summation. Positive denotes flow out. Enthalpy bins use the same direction. Whole-door integrals are checked separately. Compare the net mass export integrated in time with the negative change in the volume integral of density. A match between the 40-face sum and the whole-door device tests the partition, not conservation.

The pilot used MASS FLUX X, the product of velocity and arithmetic mean density. The total and planes runs use TOTAL MASS FLUX X, the sum of FDS transport fluxes. See [FDS 6.11.2 dump.f90](https://github.com/firemodels/fds/blob/FDS-6.11.2/Source/dump.f90#L7412-L7427) and [the transport diagnostic](https://github.com/firemodels/fds/blob/FDS-6.11.2/Source/dump.f90#L8177-L8188). The difference is material. Over 10 s the room lost 2.873803 kg. Integrated doorway export was 2.67469 kg in pilot and 2.63160 kg in total. The latter misses 8.43% of the mass change, despite agreement to 7.3e−9 kg/s between the face sum and whole-door readings. Until the budget is understood, do not use these data to fit inlet coefficients.

## Pressure hypothesis

With outward velocity positive, take the static perturbation pressure on inflow to be −ρ₀u²/2, imposing zero total pressure for ambient gas accelerated from rest. Keep zero static pressure on outflow. Use the previous face speed for the pressure estimate. Add the known boundary term to the predicted velocity before constructing the divergence right-hand side. Use the projected normal speed for incoming momentum. This is a lagged ideal reservoir model, with no fitted loss coefficient. It neglects exterior circulation, tangential inflow and time dependence of exterior pressure. The lagged estimate does not guarantee discrete kinetic-energy stability.

## Control volumes

The boxes run includes all six sides of a second box inset 0.2 m from the room walls. Its mass change of −1.759992 kg balances net export to within 1.82e−7 kg. This tests flux selection, orientation and time integration away from solids. Applying the same procedure to the entire room leaves −0.08423 kg. The x-positive full wall integral exceeds the geometric doorway integral by 0.02654 kg. The y-positive and z-positive planes contribute another 0.13143 kg together. The three negative faces report zero. Solid-cell filtering in the FDS area integral complicates interpreting these readings as physical wall leakage. The reported values are diagnostic only.

## 120 s model result

The opt-in reservoir option completed 12,000 steps in 44.06 s wall on one thread. Maximum outgoing CFL 0.25945, final mass residual 3.94e−13 kg and final energy residual −4.77e−6 J. No bounds failure occurred. The 90–120 s temperature profile maximum near 1.1 m moved from x=1.70 to 1.30 m and fell from 399.41 to 228.89 °C. For comparison the 5 cm FDS slice peaked at x=1.275 m and 184.79 °C. The apparent position match is limited by the prototype's 0.20 m grid.

Room temperature RMSE against 5 cm FDS increased from 16.35 to 22.34 °C. At 2.2 m the centerline RMSE decreased from 78.33 to 45.49 °C. The 1 m door velocity still has the wrong sign during the last 30 s. The reservoir option remains experimental. Full cases and metrics are in ../phase2/reservoir and the original baseline is unchanged.

## Pressure sensitivity and reporting

| Pilot | Velocity tolerance (m/s) | Iteration ceiling | Door residual, kg | Absolute residual / mass loss |
|---|---:|---:|---:|---:|
| boxes | 0.1 | 10 | −0.24220 | 8.43% |
| tight | 0.001 | 10 | −0.05803 | 2.01% |
| strict | 0.0001 | 100 | −0.00770 | 0.27% |

These are separate 10 s runs. The last two change settings of the FDS pressure solution, not just output frequency. Tight and strict hit the pressure iteration ceiling on some logged steps. The sensitivity is evidence that pressure convergence affects the budget, not proof of a physical leakage mechanism. No original benchmark was replaced.

The run named extended keeps the 0.0001 m/s velocity tolerance with a 300-iteration ceiling. FDS ENTHALPY FLUX X includes a conductive term and uses ambient-referenced sensible enthalpy, as implemented in [dump.f90 lines 7509–7526](https://github.com/firemodels/fds/blob/FDS-6.11.2/Source/dump.f90#L7509-L7526). The prototype reports its advective sensible flux only. No fitted heat or mass correction is applied. Gas inventory is measured at the two interval endpoints. The doorway-only residual is final minus initial mass plus integrated net export. For near-steady intervals, normalize by gross transport rather than the small difference of opposing flows. FDS heights denote 0.2 m strips centered on the listed heights. The u1 probe sits 0.1 m inside the doorway. It is not a doorway strip integral.

## Reproduction

From the repository root, after checking host processes, CPU, RAM, disk and tmux, run each case sequentially in a dedicated tmux session with a fresh name. The launcher limits FDS to a single thread at nice 19. For the six-face diagnostics use bash scripts/door_fds.sh NEW_NAME 10 with optional final argument tight or strict. For the 120 s case use bash scripts/door_fds.sh NEW_NAME 120 extended. Original early decks are retained in pilot, total and planes. Use bash scripts/phase2_run.sh NEW_NAME reservoir for the prototype. The device and prototype window analysis in scripts/vent_windows.py expects the archived names. Output files use exclusive creation. Use fresh output paths for analysis repeats. Unit checks use python3 -B -m unittest discover -s tests -p test_vent.py -v.

## 120 s instrumented result · 19 December

The 20 cm instrumented run completed 3,307 steps in 261.24 wall seconds at one thread. All source checks passed. Maximum face-sum discrepancies were 9.02e−9 kg/s and 5.08e−6 kW. The doorway-only mass residual was −0.01046 kg versus 6.5574 kg of inventory loss (0.1595%). The inset box residual was −2.94e−7 kg. The full-domain energy diagnostic residual was 0.141% of heater energy. The 300-iteration ceiling was above the maximum logged count of 237. These are diagnostics for the modified coarse case only.

| Mean from 90 to 120 s | In kg/s | Out kg/s | Net kW | Room °C | u at 1 m (m/s) |
|---|---:|---:|---:|---:|---:|
| FDS 20 cm extended |0.750|0.750|96.18|132.32|+0.767|
| Baseline |0.729|0.730|99.98|100.37|−0.342|
| Uniform mixing |0.863|0.863|99.97|98.21|−0.313|
| Reservoir |0.874|0.874|99.90|93.16|−0.383|

The baseline underestimates gross inflow by 2.7% yet is 31.95 °C colder. The FDS signed strip mass flow changes from −0.0305 kg/s at 0.9 m to +0.0756 kg/s at 1.1 m. All model variants predict inward flow at the nearby 1 m point. Matching only total ventilation cannot resolve the vertical distribution. Next compare profiles at the actual doorway plane and measure stratification and plume transport. Preserve the baseline and avoid fitting a scalar discharge coefficient to this single grid.

See windows.csv, height.csv and ventilation.svg. The full history and five-second figure data come from scripts/vent_windows.py and scripts/vent_figure.py respectively. The 10 s comparisons in compare.csv come from scripts/door_compare.py. Inputs and original results are retained per run.
