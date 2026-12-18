# ISO room research

Read PROGRESS.md and ROADMAP.md before running work. Preserve examples and all completed attempts. Use fresh output directories and verify the original files with `sha256sum -c results/reference.sha256`. Never reboot, interrupt unrelated jobs or change unrelated files.

Check host processes, tmux sessions, CPU, RAM and disk before simulations. Sandbox process lists may hide jobs. Use scripts/check.sh for local snapshots. Keep runs sequential and single threaded. Obtain explicit approval before expensive work or substantial resource increases. Use persistent tmux and retain logs for long runs. Never queue refinements automatically. Inspect completion, warnings, source, geometry, budgets and timing before advancing. Stop and record failed gates, scientific decisions and resource blocks.

Update PROGRESS.md with evidence and ROADMAP.md with next gates. Separate numerical checks, FDS comparisons and experimental validation. No safety design use.
