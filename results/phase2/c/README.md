# Phase 2 C · Door instability and thermal mixing sensitivity

## Inlet diagnosis

The archived rerun in ../inlet_trace reproduced the first 2,097,152 bytes of ../inlet/room.csv exactly. It stopped on the same stability gate at step 3508, time 35.08 s. The last accepted state was 35.07 s. Cell 89 is the bottom cell at the lower-y jamb, centered at (3.5, 0.9, 0.1) m. Its outgoing Courant sum reached 1.00104 against a strict limit of 1. The maximum divergence residual was 1.85e-10 /s and density was positive. The adjacent door face had inward speed 20.0184 m/s. Its incoming Courant magnitude alone was 1.00092. The cell test uses the outgoing sum.

The trial reuses projected face velocity as the exterior donor normal velocity. Thus inward momentum magnitude scales as density times speed squared and incoming kinetic power scales with speed cubed. Across all inflowing faces this implied power rose from 4.38 W at 20.01 s to 428.26 W on the rejected step. At the strongest incoming face the last projection correction was +0.00013 m/s and the subsequent transport increment was −0.15979 m/s. This supports a feedback mechanism. It does not isolate a unique cause or establish that a smaller step would give a physical solution. Retain the zero donor velocity baseline. Before another inlet change, derive a consistent exterior pressure and kinetic energy balance or resolve the exterior region. Do not remove the stability check.

## Independent runs

The baseline and the mixing case both use the original inlet and 10 ms steps. The only parameter change is volume exchange at D = 0.01 m²/s across interior faces. Each step transfers D Δt / h² = 0.0025 times the neighbor difference in density, momentum and tracer partial densities. There is no diffusive boundary flux. This is a conservative sensitivity experiment, not a calibrated turbulence closure. Its exchange contribution is included in the stability test.

## Comparison and decision

The original 17 columns matched baseline A byte for byte across 12,001 samples. Both 120 s runs passed the original numerical checks. The room-mean RMSE increased from 16.345 to 18.547 °C against 5 cm FDS. At 2.2 m on the centerline, RMSE decreased from 78.335 to 30.802 °C. These are full-interval time-weighted errors. See changes.csv for all probes and grids.

| Quantity, 90–120 s | FDS 5 cm | Baseline | Mixing |
|---|---:|---:|---:|
| Mean room temperature °C |119.35|100.37|98.21|
| Center temperature at 2.2 m °C |164.88|235.36|163.43|
| Door u at 1 m, m/s |+0.307|−0.342|−0.313|
| Peak x in 1.0–1.2 m band, m |1.275|1.70|1.50|
| Mean profile peak °C |184.79|399.41|261.00|
| Inflow kg/s |unavailable|0.729|0.863|
| Export of sensible energy kW |unavailable|99.977|99.968|

The peak is the maximum of the mean horizontal profile from 31 nominally one-second samples. The nearest cell-centered slice to y=1.2 differs slightly among grids, and these maxima have cell-scale spatial uncertainty. Other means use interval integration. The increased exchange carries nearly the same heat out with more mass. A better upper centerline mean coexists with excessive ventilation relative to baseline and a worse room temperature. There is no integrated FDS doorway reference to identify which mass flow is closer. Retain the original baseline. The next comparison needs independent doorway fluxes and a physically motivated exterior treatment.

## Passive exchange check

tests/room_tracers.cpp prescribes a U-shaped 1 m/s throughflow with equal inflow and outflow area, 0.16 m² each, for 240 steps of 0.05 s. Uniform density 1.204 kg/m³, initial interior soot fraction 0.001 and exterior CO fraction 0.002. Both D settings preserved boundedness and density. The maximum absolute tracer inventory residual was below 6.2e−16 kg. This is a manufactured transport test only.

## Reproduction

Run from the root after resource checks in separate persistent sessions, one at a time. Use bash scripts/phase2_run.sh NEW_NAME for baseline or append mix for the mixing experiment. Each result directory contains the exact compiled source. The failed inlet_trace case used inlet and is retained for diagnosis. Compile tests/room_tracers.cpp with g++ -O3 -std=c++17. For archived results, copy slices.csv to a new folder under results/phase2 and pass that folder name to python3 -B scripts/phase2_table.py. Run python3 -B scripts/phase2_changes.py for per-device errors.
