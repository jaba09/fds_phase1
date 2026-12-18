# Phase 1 gates

1. Completed smoke history and heat input audit. Input geometry reviewed. Smokeview inspection remains open.
2. Completed short scalar, projection, pocket, plume and ceiling flow checks. Smooth variable-density pressure refinement passed at orders 2.013 and 2.003. Periodic momentum advection passed in six signed directions at orders 0.945 and 0.971 with decreasing kinetic energy loss. A one-step partial-door projection and bidirectional advective budget passed. Next check tracer convergence, then include pressure and buoyancy impulses in the momentum budget and assess coupled spatial refinement.
3. **200 mm launched in tmux iso200-idle on 18 December.** Check runs/idle01/session.log and the case run_status.json before further launches. The approved idle-class run has a 20% single-CPU quota. Avoid duplicate runs. Check runtime, stability, source and temperature histories. Review cost and obtain approval for expensive refinements before 100 mm and then 50 mm. The cell count grows eightfold per level and step count may also increase. No automatic progression.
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
