# Phase 6 · Horizontal transport and vertical recirculation

Two sequential prototype runs, one low-priority thread each. The control repeats Phase 4 with additional cumulative mass and heat transport through 11 horizontal planes. The lateral trial adds conservative exchange across x and y faces only. The coefficient 0.01 m²/s matches the earlier vertical and isotropic sensitivity runs. Each interior exchange fraction is 0.0025 per step. No source, pressure, opening, time step or mesh change. This is a mechanism test, not a calibrated closure.

The thermal width in spread.csv is the integral of the positive temperature excess above each horizontal profile's median divided by the peak excess. width_min_bg_m uses the minimum instead, as a sensitivity check. Both are equivalent widths of time-averaged temperature profiles, not direct entrainment coefficients or plume diameters. Use the same 18 horizontal blocks and 31 snapshots as Phase 4. A nearly uniform profile makes width unreliable. Profiles from the finer FDS grids are coarsened in the vertical center slice before finding the peak. The lateral position of the sampled plane depends on the mesh.

exchange.csv uses advective fluxes across the full horizontal plane, positive and negative directions accumulated separately on each step. For each interface the net flux is checked against mass change and door export below it. The net upward heat flux is checked against the slab energy diagnostic. FDS measured only the net vertical enthalpy flux, so neither gross direction has an independent FDS comparison here.

## Accounting for the heat gap

The Phase 4 full-duration averages give 10,629.19 kJ of prototype net door export versus 9,584.85 kJ of reported FDS export. The prototype exports 1,044.34 kJ more yet stores only 642.99 kJ less. At the common continuous input of 11,950 kJ the remaining 401.35 kJ equals the unresolved FDS room diagnostic residual. With the estimated actual heater input of 11,956.40 kJ the residual is 407.75 kJ. These are alternative reference conventions. Do not add them. The 401.35 kJ gap is equivalent to 62.4% of the observed storage difference and is too large to ignore when interpreting heat-transfer mechanisms. It does not remove the direct discrepancy between measured layer temperatures. This room budget does not have the same control surface as the full computational domain.

## Reproduction

Run bash scripts/spreading.sh control then bash scripts/spreading.sh lateral lateral in separate host tmux sessions, sequentially, with host checks. Use a fresh project output copy, since result directories are protected. Keep Phase 4 inputs for the regression and profile checks. Run python3 -B scripts/spreading_analysis.py and python3 -B scripts/layer_figure.py results/phase6. The direction checks use tests/transport_modes.cpp with g++ -O3 -std=c++17. summary.csv combines the final 30 s layer comparison against instrumented 20 cm FDS with full-history errors against 5 cm FDS (rmse120 columns).

## Results and decision

Both 120 s runs completed 12,000 steps. The control reproduced the original output byte for byte. Control and lateral wall times were 44.82 and 42.91 s respectively. One run each cannot establish a speed advantage. Both had peak CFL below 0.26, absolute mass residual below 5e-13 kg and absolute energy residual below 1.1e-5 J. The directional transport test passed.

| Quantity | Control | Lateral |
|---|---:|---:|
| Thermal width at 1.1 m (m) | 0.317 | 0.464 |
| Peak profile temperature there (°C) | 399.4 | 251.8 |
| Upward mass at 1.2 m (kg/s) | 0.877 | 1.044 |
| Downward mass magnitude (kg/s) | 0.219 | 0.225 |
| Upward heat (kW) | 110.77 | 118.01 |
| Downward heat magnitude (kW) | 10.91 | 18.08 |
| Lower / upper half temperature (°C) | 37.9 / 162.9 | 48.4 / 143.5 |
| Layer temperature RMSE (K) | 59.30 | 45.51 |
| Door heat profile RMSE (kW) | 15.49 | 12.09 |
| Door mass flow sign changes | 3 | 1 |
| Full 120 s center temperature RMSE at 2.2 m (K) | 78.33 | 33.37 |
| Full 120 s room mean RMSE (K) | 16.35 | 20.28 |
| Full 120 s door velocity RMSE at 1 m (m/s) | 0.643 | 0.658 |

At 1.1 m the 5 cm FDS slice gives 0.544 m and 178.7 °C. With minimum background the widths are 0.414, 0.868 and 1.279 m for control, lateral and 5 cm FDS. The ordering survives this choice. Increased upward and downward heat transport nearly cancel at 1.2 m. The lower half remains far cooler than the instrumented FDS value of 106.6 °C and the upper half now falls below 158.0 °C. Keep lateral exchange experimental because the full-duration room and velocity errors increased. These comparisons do not establish experimental validity.
