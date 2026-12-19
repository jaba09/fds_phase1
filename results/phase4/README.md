# Phase 4 · Thermal stratification and doorway profiles

## Protocol

Keep the Phase 2 baseline unchanged and add observations at 12 horizontal slabs of thickness 0.2 m and volume 1.728 m³. Record prototype state and cumulative fluxes each simulated second. The launcher compares its original outputs byte for byte with results/phase2/probe/room.csv. Reuse the Phase 3 extended 20 cm FDS deck and append only layer devices. Cross-check all shared columns against the archived run. The finer FDS grids have only vertical slices and point devices, not these slab inventories.

At each height use positive outward mass and energy flux over the full doorway width at x = 3.6 m. Use positive upward energy transport at the top face of each slab. Temperature is a volume mean, with equal weighting of cells. FDS reports interval means, integrated over time-bin intersections. Prototype slab temperatures use trapezoids over one-second samples. The last 30 s are a comparison window without an assumption of stationarity. Gross exchange and signed strip means differ because opposing flows can cancel.

## Accounting and checks

Stored energy is relative to ambient. For each FDS layer at time t subtract its current mass times its initial specific sensible enthalpy from its reported extensive sensible enthalpy. This matters because the room loses mass. FDS doorway and vertical enthalpy rates include conduction. The prototype transports sensible energy by advection only. For each slab the diagnostic residual in kW equals applied heat plus net upward transport through its bottom minus transport through its top, net outward door flow of heat and storage rate. The bottom slab receives the prescribed ramp. This is a consistency check with the prescribed heater power. FDS diagnostic fluxes, pressure work and wall terms need not exactly reconstruct the solver update. The prototype identity follows from its state equation, continuity and divergence target.

The three unit tests exercise ambient-reference subtraction in an open system, temporal weighting and face summation, and 1,440 individual prototype slab balances. The prototype budget tolerance is 1e−6 kW per one-second sample. The thermal model and measurement sites were unchanged. The reported strip sign crossings are linear interpolations of time-averaged signed strip rates. Multiple zeroes preclude treating these as a unique neutral plane.

## Spatial sampling

center_slice.csv averages 31 snapshots per run from 90 to 120 s. Each 20 cm block in the nominal center plane averages the finer cells it covers before identifying a maximum. Adjacent slices are not available to remove lateral cell-centering differences. These are two-dimensional diagnostics, separate from the complete volume averages. At 1.0–1.2 m height the prototype peak was 399.41 °C at x=1.70 m. The original 20, 10 and 5 cm FDS runs gave 179.74, 169.70 and 178.70 °C at x=1.10, 1.10 and 1.30 m. The extended 20 cm pressure case gave 185.83 °C at x=1.10 m. The peak remains much hotter and nearer to the heater in the prototype after matching spatial resolution.

## 19 December 2026 results

Both 120 s runs completed. The prototype history matched byte for byte. All 117 shared FDS columns matched all 3,308 timestamps and the source audit passed. Layer means reconstructed the FDS room mean within 0.000007 °C and layer masses reconstructed room inventory within 0.0000008 kg.

| Quantity | FDS 20 cm extended | Prototype |
|---|---:|---:|
| Lower 1.2 m, 90–120 s mean °C |106.62|37.88|
| Upper 1.2 m, 90–120 s mean °C |158.02|162.86|
| Upper minus lower, K |51.40|124.98|
| Lower half sensible inventory at 120 s, kJ |772.68|152.99|
| Upper half sensible inventory at 120 s, kJ |1191.11|1167.82|
| 1.8–2 m strip share of net door heat, 90–120 s |24.72%|67.39%|
| Net upward heat at 1.2 m, kW |92.24|99.85|
| Net door heat, kW |96.18|99.98|

The lower half accounts for 619.69 of the 642.99 kJ storage gap (96.4%). The prototype is much more stratified. Similar upper-half averages mask differences within the upper layers. The FDS 20 cm signed strip means change sign once, near 0.96 m. The prototype changes sign three times between 1.09 and 1.35 m, including a weak outward strip at 1.1 m between inward strips. This warrants a check of the cell-to-face momentum update and spatial resolution before tuning mixing.

In the last 30 s, prescribed power minus FDS doorway export and storage change leaves 3.776 kW at room scale. Individual diagnostic layer residuals reach 7.112 kW. Do not equate this room residual with the earlier whole-domain energy check or interpret the 7.61 kW vertical flux difference as a measured mixing deficit. Resolve the FDS diagnostic balance before calibrating. These are simulation comparisons with no experimental validation.

## Reproduction

After host resource checks run bash scripts/layers_run.sh NEW_NAME and bash scripts/layers_fds.sh NEW_NAME sequentially in separate persistent tmux sessions. The archived names used by scripts/layer_analysis.py are baseline and fds20. From repository root run python3 -B scripts/layer_analysis.py NEW_REPORT and then scripts/layer_differences.py and scripts/layer_figure.py with results/phase4/NEW_REPORT as their argument. scripts/layer_slices.py writes center_slice.csv once. Unit tests use python3 -B -m unittest discover -s tests -p test_layers.py -v. Raw runs, checks and all tables are retained here.
