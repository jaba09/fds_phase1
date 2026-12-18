> For current research status, verification and execution gates see [PROGRESS.md](PROGRESS.md) and [ROADMAP.md](ROADMAP.md). The starter notes below describe the original package. Preserve examples and run copies only.

# FDS acceleration research — Phase 1 starter v0.1

This package implements the first scaffold for Tasks 1–4: reference-case
generation, bounded sequential FDS execution, device CSV reduction and an
independent three-dimensional scalar-advection verification example. It does
not yet implement the variable-density pressure, buoyancy or plume solver.
No FDS cases have been executed or syntax-validated by FDS. The Python tests
passed; the scalar benchmark is an actual numerical verification test with
prescribed velocity, not an FDS result. Do not use the cases for fire-safety
design.

## Recommended VM

Use a remote **x86_64 / amd64 Ubuntu 24.04 LTS** VM (not ARM64 unless you
separately obtain a supported ARM build). Start with **4 vCPUs, 16 GB RAM,
80 GB SSD**, and SSH access. This is a practical starting configuration, not
a measured requirement or guarantee of performance. Use 1 OpenMP thread
for comparable reference timings until the scaling test. Do not start the
25 mm case initially; the exterior domain makes it substantially larger.

## 1. Install FDS

On the VM:

```bash
uname -m
sudo apt update
sudo apt install -y python3 python3-venv unzip curl ca-certificates tmux
cd ~
curl -fL -O https://github.com/firemodels/fds/releases/download/FDS-6.11.2/FDS-6.11.2_SMV-6.11.3_lnx.sh
echo '54f11881997efc7f59c2c4f057e620a09c363b9e861411c48eb010c200744e63  FDS-6.11.2_SMV-6.11.3_lnx.sh' | sha256sum -c -
bash FDS-6.11.2_SMV-6.11.3_lnx.sh
```

Follow installer prompts; install in your home directory if offered. Use
the variable setup script at its actual installed path (example shown):

```bash
find "$HOME" /opt -name FDS6VARS.sh 2>/dev/null
# Replace this with the actual location printed by find:
source "$HOME/FDS/FDS6/bin/FDS6VARS.sh"
command -v fds
```

Official installation and release resources:
- https://pages.nist.gov/fds/downloads.html
- https://github.com/firemodels/fds/releases/tag/FDS-6.11.2
- https://pages.nist.gov/fds/manuals.html

The release installer and checksum were checked against the GitHub release
listing, but not installed or tested on a VM in this session.

## 2. Transfer and extract

From your own computer, after downloading the ZIP, use your provider's
file upload mechanism or SCP:

```bash
scp FDS_phase1_starter.zip YOUR_VM_USER@YOUR_VM_HOST:~/
```

On the VM:

```bash
cd ~
unzip FDS_phase1_starter.zip
cd fds_phase1
python3 -m unittest discover -s tests -v
python3 scripts/scalar_verify.py --out scalar_results.json
```

All Python scripts use only Python's standard library. The scalar test uses
periodic boundary conditions, constant density and a prescribed velocity.
It checks conservation, boundedness and numerical convergence for first-order
upwind advection of a smooth three-dimensional scalar distribution.

## 3. Run a small FDS smoke test

```bash
python3 scripts/run_case.py examples/smoke_test --threads 1 --timeout 120
python3 scripts/summarize.py examples/smoke_test
cat examples/smoke_test/run_status.json
```

The smoke test advances 3 s of physical time on 9,600 total mesh cells.
The 120 s wall-clock limit is a protection, not a runtime prediction.
The runner requires an FDS success marker in addition to a zero exit
status. Inspect fds_console.log and smoke_test.out if it fails.
It never overwrites a previously attempted run. Create a fresh case with
`python3 scripts/generate_cases.py --smoke-test --out retry_cases` if needed.

A successful process is not sufficient validation. Check that the modeled
heat flux agrees with the prescribed ramp and temperatures are plausible;
inspect the geometry/vents visually in Smokeview. Correct any FDS warnings
or syntax problems before running longer benchmarks.

## 4. Run initial 120 s benchmarks

After the smoke test is successful and its results are checked, use a
persistent terminal (tmux or your VM job scheduler). The following are
sequential commands. Run the first, inspect it, and only then proceed:

```bash
python3 scripts/run_case.py examples/iso_heat_100kw_200mm_door --threads 1 --timeout 3600
python3 scripts/summarize.py examples/iso_heat_100kw_200mm_door
python3 scripts/run_case.py examples/iso_heat_100kw_100mm_door --threads 1 --timeout 7200
python3 scripts/summarize.py examples/iso_heat_100kw_100mm_door
# 50 mm benchmark: gated on prior success and measured cost; raise timeout if needed.
python3 scripts/run_case.py examples/iso_heat_100kw_50mm_door --threads 1 --timeout 14400
python3 scripts/summarize.py examples/iso_heat_100kw_50mm_door
```

The requested thread-hours estimate is wall time x requested threads, not
measured process CPU time. Record VM type, CPU model, FDS version and
thread settings; compare different meshes under identical configurations.
Timeouts are ceilings, not predicted timings.

## 5. Generate further cases

```bash
python3 scripts/generate_cases.py --dx .2 .1 --kw 50 200 --duration 120 --out additional
python3 scripts/generate_cases.py --dx .2 --roof --kw 100 --duration 120 --out additional
python3 scripts/generate_cases.py --dx .2 --combustion --kw 100 --out additional
```

The default model uses an imposed convective surface heat flux, with
adiabatic walls and radiation disabled. It has no soot source yet. The
optional propane-burner mode uses FDS combustion with prescribed nominal
HRRPUA and illustrative soot and CO yields; it is a separate benchmark,
not physically equivalent to the heat-only case. Achieved HRR must be
checked. These source choices and yields are illustrative, not validated
fuel data. The optional 0.4 x 0.4 m roof opening is a research assumption.

All meshes share a 6 x 4 x 3.2 m exterior computational domain containing
the 3.6 x 2.4 x 2.4 m room, 20 cm wall thickness and an ambient exterior
buffer. The door is centred at x=3.6 m, y=0.8–1.6 m, z=0–2 m. The floor
source occupies x=1.6–2.0 m, y=1.0–1.4 m. Inspect sensitivity to exterior
buffer dimensions before treating fine-grid results as references.

Mesh size | Interior cells | Total mesh cells
--- | ---: | ---:
20 cm | 2,592 | 9,600
10 cm | 20,736 | 76,800
5 cm | 165,888 | 614,400
2.5 cm | 1,327,104 | 4,915,200

## 6. Return results

Keep original FDS inputs and output, particularly *.out, *_devc.csv,
*_hrr.csv (if generated), console logs, slice files, case.json,
run_status.json and summary.json. To return compact diagnostics:

```bash
find examples -type f \( -name '*.fds' -o -name '*.out' -o -name '*_devc.csv' -o -name '*_hrr.csv' -o -name '*.json' -o -name '*console.log' \) -print0 | tar -czf phase1_diagnostics.tar.gz --null -T -
```

Send that archive to your research collaborator for review before doing
larger runs. Retain slice binaries and other output separately; this
version captures device CSV data but does not yet parse 3D fields,
calculate integrated signed vent fluxes or build conservative filtered
FDS datasets. Those are follow-up tasks.

## Local verification performed during package development

- Python unit tests for mesh/case generation and scalar convergence passed.
- A low-cost prescribed-velocity scalar test was executed; its results are
  included in examples/scalar_results.json. No FDS simulation was run.
- FDS-dependent input syntax and the VM installation procedure have not
  been executed in this session. Treat the first VM smoke test as a gate.

FDS example for prescribed convective source:
https://github.com/firemodels/fds/blob/master/Verification/Heat_Transfer/adiabatic_con_flux.fds
