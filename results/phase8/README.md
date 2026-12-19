# Phase 8 · Independent control volumes

Prepared a 10 s, 20 cm pilot from Phase 4 with the same mesh, pressure settings and heater. FDS has yet to parse or run it. The short run tests instrumentation during startup. It cannot resolve the 90–120 s result directly.

The mesh has 9,600 cells. Removing the union of solid cells leaves 8,604 gas cells. Room (2,592), passage (40) and exterior (5,972) tile the gas exactly. The exterior includes 12 gas cells above the front wall at x = 3.6–3.8 m, z = 2.4–2.6 m. The first tiling check exposed this missing strip. A regression test removes it deliberately. No obstruction changed.

The 462 added devices measure density and sensible enthalpy in eight disjoint boxes and the enclosing mesh, mass and enthalpy flux at the passage exit and five open boundaries, and both fluxes on each of 216 faces at z = 1.2 m. Check device support at open boundaries and exclusion of solid cells during the pilot. The whole mesh is a redundant inventory check.

## Balance definitions

Integrate the preceding time bins. Convert stored enthalpy to an ambient reference using initial room specific enthalpy times current mass. Use the existing ambient-referenced door flux convention including conduction. Set S to estimated heater input for energy or zero for mass. D and P are positive along x at 3.6 and 3.8 m respectively. O is the signed outward sum at all open boundaries. For each inventory change Δ, report the following residuals.

* Room S − D − ΔR
* Passage D − P − ΔP
* Exterior P − O − ΔE
* Whole mesh S − O − ΔW

The partition check is ΔR + ΔP + ΔE − ΔW. Passing this check does not imply that individual balances close. Compare O and ΔW separately with the global HRR diagnostics. Large opposing residuals in adjacent regions can indicate interface discrepancies. The horizontal plane reports positive and negative magnitudes separately by face and interval for each quantity. Heat includes conduction, so its sign can differ from mass flow. Within-bin reversals remain unresolved.

## Verification and reproduction

Run `python3 -B -m unittest discover -s tests -v`. The manufactured case uses unequal time bins, nonzero reference enthalpy, simultaneous counterflow and signed outer boundaries. A 2 kJ injected passage export error produces −2 and +2 kJ in adjacent balances. Faults in whole energy and horizontal sums are rejected. The 0.01 kJ, 0.0001 kg partition and 0.001 kJ plane tolerances screen reporting consistency only.

Generate into a fresh path with `python3 -B scripts/nested_energy.py generate PATH`. The existing pilot is ready for host resource checks and a single low-priority thread in tmux using scripts/run_case.py with a retained log. After successful completion run `python3 -B scripts/analyze.py PATH` then `python3 -B scripts/nested_energy.py audit PATH`. Inspect warnings, source audit, mass and heat residuals, runtime and boundary signs before any extension. Preserve all attempts.

## Completed pilot and interpretation

The preceding design describes the pre-run plan. The 10 s pilot has now completed in 26.91 wall seconds on one thread with 289 samples, no warnings and all standard source checks passed. All 163 original devices matched exactly at the 288 shared timestamps through 9.9988438 s. The last pilot step ends at 10 s.

The initial audit (initial_audit.py and pilot/run.log) incorrectly assumed uniform density. Layer masses decrease from 2.0653732 to 2.0648476 kg. The revised check infers a geometric vertical ratio from the first and last room layers, verifies the intermediate layers and extrapolates four more layers. All box masses match to within one part per million. The independent summed inventory change differs from the whole by less than 0.000001 kg and 0.000012 kJ. All 20 tests passed after correction. Use scripts/nested_run.sh on a fresh generated pilot, then python3 -B scripts/nested_compare.py. The authoritative comparison is reference_check.json. The initial comparison.json was empty after the first failed audit.

| Region | Stored change (kJ) | Energy residual (kJ) | Mass residual (kg) |
|---|---:|---:|---:|
| Room | 861.826 | 19.172 | 0.005951 |
| Passage | 9.473 | −4.343 | 0.000002 |
| Exterior | 53.116 | −1.344 | −0.006312 |
| Whole | 924.415 | 13.485 | −0.000360 |

Measured input was 956.401 kJ. Door, passage exit and outer exports were 75.403, 70.273 and 18.501 kJ. At 1.2 m gross upward and downward mass totaled 13.846 and 13.766 kg. Positive and negative heat magnitudes were 960.372 and 389.920 kJ. The signed sum passed the whole-plane check.

### Reference convention

Integrated Q_ENTH matches the raw whole-mesh change of 940.151 kJ within 0.000005 kJ. Ambient specific enthalpy is −5.0812 kJ/kg. Subtracting its product with the mass change gives 924.415 kJ, removing the apparent 15.736 kJ storage mismatch. Applying the analogous correction to outward export using measured net mass export gives 18.759 kJ versus 18.501 kJ from boundary devices. The remaining 0.258 kJ difference warrants checking the flux definitions. This correction shifts storage and export in opposite directions and cannot explain the entire room residual.

Physical closure remains unresolved. The passage stores 9.473 kJ despite only 5.130 kJ net measured input. Before repeating or extending, inspect the discrete face enthalpy and conduction diagnostics and time alignment at both passage faces. Do not extrapolate startup residuals to 120 s.

## Passage timing and reference audit

Reproduce with `python3 -B scripts/passage_audit.py` in a fresh output copy containing pilot/vent_10_devc.csv. The script creates timing.csv exclusively. All 21 unit tests passed, including a manufactured irregular time grid with three enthalpy reference values. The one-second partitions reproduce the 10 s integral.

For net passage input F (door minus exit), the baseline residual is ∫F dt − Δ(H − h₀M). The raw convention adds h₀ times the net integrated mass flux to ∫F dt and subtracts ΔH. Their difference equals h₀ times the mass residual. Here h₀ is the initial passage specific enthalpy.

| Processing of the same pilot | Residual (kJ) |
|---|---:|
| Preceding interval, ambient reference | −4.343195 |
| Preceding interval, raw reference | −4.343206 |
| Linear interpolation of net heat rate | −4.361220 |
| Previous sample in each interval | −4.379245 |
| Next sample, hold final endpoint | −4.306467 |

The alternative timing rules are sensitivity tests. They do not reconstruct predictor and corrector stages. The first three seconds contribute only +0.00146 kJ. Every later one-second window has a negative residual, largest during 5–6 s at −1.31835 kJ.

### What the FDS devices measure

The pilot records FDS 6.11.2 revision 8e4c2c4. The [mass device](https://github.com/firemodels/fds/blob/FDS-6.11.2/Source/dump.f90#L8177-L8186) sums advective and diffusive flux arrays. The [enthalpy device](https://github.com/firemodels/fds/blob/FDS-6.11.2/Source/dump.f90#L7509-L7526) evaluates ambient-relative enthalpy at the mean neighboring temperature and composition, multiplies by averaged density and face velocity, then includes conduction. The [divergence calculation](https://github.com/firemodels/fds/blob/FDS-6.11.2/Source/divg.f90#L544-L558) conditionally calls an [advection routine](https://github.com/firemodels/fds/blob/FDS-6.11.2/Source/divg.f90#L735-L774) that reconstructs density times sensible enthalpy with a flux limiter. Device and internal expressions need not agree.

The archive cannot assign the 4.343 kJ to this difference or establish a solver conservation failure. A decisive test would record stage-weighted discrete terms for the same 40 passage cells, including conduction, pressure and source terms, alongside both devices. A longer unchanged run cannot supply those quantities. Recommend pausing FDS diagnostics and resuming independent prototype plume verification, keeping FDS heat export descriptive and calibration blocked.
