# Phase 12 · Spatial tracer checks

Verify plume and layer tracer histories at fixed physical locations, then test sensitivity to time step and numerical diffusion. Keep prescribed transport distinct from combustion yields. Physical validation and the FDS energy discrepancy remain open.

# Phase 11 · Passive release verification passed

See results/phase11/README.md for zero, paired and staggered source histories.

# Phase 11 · Soot and species transport verification

Extend the existing pocket tracer checks to a prescribed time-dependent release into the buoyant plume. Specify how tracer mass is accounted for in the carrier gas. Test zero source, known injected mass, nonnegative bounded mass fractions, independent species ratios, storage and doorway export. Separate passive tracer verification from combustion yields and chemical predictions. Retain the heat-only regression.

# Phase 10 · Ceiling redistribution balances passed

See results/phase10/README.md. The uppermost cell carries 88.7% of the outward heat in the top 40 cm during 2–3 s at the wider perimeter. Spatial resolution remains a separate question.

# Phase 10 · Ceiling jet verification

Use the archived Phase 9 columns to quantify lateral heat and mass redistribution in the top slabs. Check the annulus between the two square columns, its transient storage and time-step sensitivity. Keep probe position and averaging windows fixed. Revisit spatial sensitivity separately before interpreting entrainment or claiming convergence. No automatic refinement.

# Phase 9 · Prototype plume balances passed

See results/phase9/README.md for the two fixed column widths and time steps. Retain the original solver settings.

# Review point · Passage diagnostic limit

Timing and reference sensitivity checks are complete. Avoid repeating the unchanged instrumented run. Recommended next step is independent prototype plume verification using mass, energy and grid sensitivity checks. Treat FDS device heat export as descriptive. Keep calibration blocked. If exact FDS closure is essential, scope a separate diagnostic build recording discrete passage update terms before launching any further case.

# Phase 8 · Design and manufactured tests complete

Use the Phase 7 audit to specify disjoint room, passage and exterior inventories and matched fluxes. Verify control volumes tile the fluid mesh without overlap. Check reference enthalpy and conduction conventions and distinguish gross vertical exchange from net transport. Test the analysis on manufactured balances before any new FDS run. Keep calibration and refinement on hold pending physical closure.

# Phase 7 · Archive audit complete, physical closure unresolved

1. Audit archived FDS heater integration, room boundaries, flux definitions, time sampling and stored energy against the full-domain balance. Quantify each contribution to the 401.35 kJ residual before calibration.
2. Check whether archived planes support separate upward and downward flux comparisons. Keep gross entrainment unresolved where only net flux is available. Check grid sensitivity before attributing the doorway pattern.

# Phase 6 · Horizontal exchange completed

Keep baseline defaults. Lateral exchange improved late profiles while worsening full-history room temperature and door velocity errors. See results/phase6/README.md.

# Phase 5 · Directional transport tests

1. Face relaxation and vertical exchange completed independently. See results/phase5. Retain the original defaults.
2. Measure lateral plume spreading and vertical recirculation separately. Reconcile the FDS heat budget before calibration. Verify grid sensitivity before attributing the doorway pattern to a single mechanism.

# Phase 4 · Stratification and transport

1. Layer inventory and matched doorway profiles complete. See results/phase4/README.md.
2. Reconcile FDS room energy terms before calibration. Check alternating doorway strip flow against cell-to-face reconstruction and grid sensitivity.
3. Test lower-layer recirculation and plume entrainment independently. Require improvements in both vertical temperature and flow profiles before changing defaults.

# Phase 3 · Ventilation

1. Completed coarse instrumentation and pressure sensitivity. See results/phase3/README.md. Retain the original prototype defaults.
2. Compare signed doorway strips on matched planes and vertical layer temperatures. Separate plume displacement, layer storage and vent export before selecting a closure.
3. Evaluate finer-grid sensitivity before treating coarse doorway fluxes as reference data. Preserve separate pilot and thermal histories.

# Phase 2 · Thermal comparison

1. Baseline A completed. See results/phase2/a/README.md. Hold predictive use pending diagnosis of the temperature distribution and door flow mismatch.
2. Phase 2 C isolated a CFL failure in the alternative inlet. Retain baseline. Uniform mixing displaced the plume toward FDS but worsened room error. See results/phase2/c/README.md.
3. Next derive a pressure and energy consistent exterior treatment. Obtain signed integrated doorway fluxes before fitting any closure. Review the experimental plan before expensive runs.
4. Periodic and room passive tracer checks passed. Emissions, chemical sources and experimental acceptance criteria remain open.

# Phase 1 gates

1. The corrected 3 s smoke audit fails continuous energy by +2.562% despite agreement with the discrete ramp. Retain as a diagnostic. Check reduced startup step size in a separate short case before using smoke for quantitative comparisons. Input geometry reviewed. Smokeview inspection remains open.
2. Completed short scalar, projection, pocket, plume and ceiling flow checks. Smooth variable-density pressure refinement passed at orders 2.013 and 2.003. Periodic momentum advection passed in six signed directions at orders 0.945 and 0.971 with decreasing kinetic energy loss. A one-step partial-door projection and bidirectional advective budget passed. Next check tracer convergence, then include pressure and buoyancy impulses in the momentum budget and assess coupled spatial refinement.
3. **All three 120 s thermal references passed the source audit.** See informes/fase1_120s. Preserve original runs and corrected audits. Compare window sensitivity and quantify uncertainty before selecting reference quantities. CPU scheduling changed during the two finer runs. No new jobs queued.
4. Compare matching time histories and steady-window statistics. Add signed doorway mass and enthalpy flux measurements and volume inventories in separate instrumented cases. Test exterior buffer sensitivity. Quantify device averaging and grid uncertainty before setting acceptance criteria.
5. Establish physically supported species sources and soot yields before combustion comparisons. The supplied roof burner changes ventilation too. Hold geometry fixed for source comparisons. Seek scientific review before choosing validation tolerances or claiming predictive performance.

## Reference procedure

From the repository root, after the above checks, use a unique session and run directory per attempt. Example for the first benchmark only.

```bash
tmux new -s iso200
source ~/FDS/FDS-6.11.2_SMV-6.11.3/bin/FDS6VARS.sh
export OMP_NUM_THREADS=1
set -eo pipefail
case_dir=runs/iso_heat_100kw_200mm_door
mkdir -p runs
mkdir "$case_dir"
cp examples/iso_heat_100kw_200mm_door/{case.json,*.fds} "$case_dir/"
bash scripts/check.sh | tee "$case_dir/resources.log"
# Inspect the snapshot and host jobs before continuing.
python3 scripts/run_case.py "$case_dir" --threads 1 --timeout 3600 | tee "$case_dir/runner.log"
python3 scripts/summarize.py "$case_dir"
python3 scripts/analyze.py "$case_dir" | tee "$case_dir/audit.json"
```

For later pairs use `python3 scripts/analyze.py FINE_DIR COARSE_DIR` with equivalent configurations. The analyzer uses the first argument's sample times and requires coverage. Review the starter timeout ceilings using actual costs.
