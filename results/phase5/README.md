# Phase 5 · Isolating two transport mechanisms

Two separate 120 s runs use one thread each, a 0.2 m grid, a 0.01 s time step and the original door condition. The changes are opt-in. The baseline uses the archived Phase 4 fields. No fitted correction was applied to FDS. Its previously documented 3.78 kW room-scale residual remains unresolved. The heat-flux comparison is diagnostic.

* **filter** relaxes the projected interior face speed toward the average of adjacent reconstructed normal velocities before adding the usual transport increment. The relaxation weight is 4D Δt/h² = 0.01. In the interior this is a second difference along the face normal. It damps the alternating component that cell averaging removes. It is not a full viscosity model. No relaxation is applied directly at the opening. The next projection restores the divergence target.
* **vertical** exchanges a fraction D Δt/h² = 0.0025 of conservative state differences across horizontal faces only. This includes density, partial densities and momentum. The heat diagnostic includes the corresponding sensible energy exchange. This uses the same illustrative D = 0.01 m²/s as the previous uniform mixing trial, without lateral diffusion. It is a sensitivity test, not a turbulence closure.

For 90–120 s, compare the 12 layer means and 10 full-width doorway strips with the instrumented Phase 4 FDS run. Profile RMSE weights equal-height layers equally. Sign changes count adjacent strips of opposite signed time-mean mass flow. The top share divides net heat through the 1.8–2 m strip by whole-door net heat. Columns beginning rmse120 instead compare complete histories with the original 5 cm FDS device data. These diagnostics address different spatial and temporal scales.

## Results and decision

Both variants completed 12,000 steps. All 1,440 slab checks per run passed at 1e−6 kW tolerance. The largest observed absolute one-second slab residual across the variants was below 3e−9 kW. The independent two-cell checks for face relaxation, unchanged opening, directional momentum and conservation passed.

Vertical mixing raised lower-half mean temperature by 9.65 °C but reduced upper-half mean by 11.30 °C. Layer profile RMSE fell from 59.30 to 48.95 °C. The face filter reduced the strip heat-flow RMSE from 15.49 to 12.46 kW but lowered the lower-half temperature another 5.29 °C. Both reduced the number of strip sign changes from three to one. Neither improved full-run room mean RMSE against 5 cm FDS. Keep baseline defaults. The number of sign changes alone cannot identify the cause of the mismatch. Next isolate plume entrainment and lateral spreading using matched plane fluxes and verify energy accounting before any tuning.

## Reproduction

From the repository root check jobs, tmux and resources. Use separate persistent sessions sequentially. Run bash scripts/trial.sh filter and then bash scripts/trial.sh vertical in a fresh copy without the two existing trial directories. Exact source snapshots and logs reside under each trial. Compile tests/transport_modes.cpp with g++ -std=c++17. For the archived data use python3 -B scripts/trial_compare.py baseline filter vertical and python3 -B scripts/layer_figure.py results/phase5 in a fresh output copy. Existing tables and plots are protected by exclusive creation.
