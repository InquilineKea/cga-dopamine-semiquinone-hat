"""Run the SMD solvent check one job at a time, gently.

Each ORCA job uses 4 MPI processes (%pal nprocs 4) and %maxcore 2500.
Every process is kept at BelowNormal priority, and the total memory of
the ORCA processes is logged every 30 s so the 20% RAM cap can be checked.
"""
import datetime
import os
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORCA = r"<orca_dir>\orca.exe"
ENV = dict(os.environ, PATH=r"C:\Program Files\Microsoft MPI\Bin;"
           + str(Path(ORCA).parent) + ";" + os.environ["PATH"])
JOBS = ["smd_re", "smd_tscga", "smd_tsda", "smd_pr"]
LOG = HERE / "run_smd.log"
BELOW_NORMAL = 0x00004000

WATCH = (
    "$p = Get-Process orca*, mpiexec, smpd -ErrorAction SilentlyContinue; "
    "foreach ($x in $p) { try { if ($x.PriorityClass -ne 'BelowNormal') "
    "{ $x.PriorityClass = 'BelowNormal' } } catch {} }; "
    "$o = $p | Where-Object { $_.Name -like 'orca*' }; "
    "'{0} {1:N2}' -f $o.Count, (($o | Measure-Object WorkingSet64 -Sum).Sum / 1GB)"
)


def log(msg):
    line = f"{datetime.datetime.now():%Y-%m-%dT%H:%M:%S} {msg}"
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def watch():
    r = subprocess.run(["powershell", "-NoProfile", "-Command", WATCH],
                       capture_output=True, text=True)
    return r.stdout.strip()


peak = 0.0
for job in JOBS:
    log(f"start {job}")
    with open(HERE / f"{job}.out", "w") as out:
        p = subprocess.Popen([ORCA, f"{job}.inp"], cwd=HERE, stdout=out,
                             stderr=subprocess.STDOUT, env=ENV,
                             creationflags=BELOW_NORMAL)
        while p.poll() is None:
            time.sleep(30)
            w = watch()
            try:
                n, gb = w.split()
                gb = float(gb)
                if gb > peak:
                    peak = gb
                    log(f"  {job}: {n} ORCA processes, new peak {gb:.2f} GB")
            except ValueError:
                pass
    log(f"end {job} exit {p.returncode}")
log(f"smd finished, peak ORCA memory {peak:.2f} GB")
