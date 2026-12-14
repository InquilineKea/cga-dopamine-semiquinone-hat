"""Run queue.txt after the running reactant job ends.

Small-basis jobs run two at a time (6 cores each); dc_* jobs wait for the
jobs whose orbitals they read; FULL: jobs run alone at the end.
Progress lines go to run_local.log.
"""
import os
import shutil
import subprocess
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORCA = r"<orca_dir>\orca.exe"
ENV = dict(os.environ, PATH=r"C:\Program Files\Microsoft MPI\Bin;" + str(Path(ORCA).parent) + ";" + os.environ["PATH"])
LOG = HERE / "run_local.log"


def log(msg):
    with LOG.open("a") as f:
        f.write(f"{datetime.now():%Y-%m-%dT%H:%M:%S} {msg}\n")


def start(job):
    folder, name = job.split("/")
    out = open(HERE / folder / f"{name}.out", "w", encoding="utf-8")
    log(f"start {job}")
    return subprocess.Popen([ORCA, f"{name}.inp"], cwd=HERE / folder, stdout=out, stderr=subprocess.STDOUT, env=ENV)


def deps_ready(job):
    if not job.startswith("dc/dc_"):
        return True
    txt = (HERE / f"{job}.inp").read_text()
    src = txt.split('%moinp "')[1].split('"')[0]
    return (HERE / "dc" / src).resolve().exists() and not any(
        j for j, _ in running if Path(src).stem == j.split("/")[1])


while "end reactant_wb97mv" not in LOG.read_text():
    time.sleep(60)
shutil.copy(HERE / "reactant_wb97mv.gbw", HERE / "reactant_guess.gbw")
shutil.copy(HERE / "ts_wb97mv.gbw", HERE / "ts_guess.gbw")

jobs = [j for j in (HERE / "queue.txt").read_text().split() if j]
small = [j for j in jobs if not j.startswith("FULL:")]
full = [j[5:] for j in jobs if j.startswith("FULL:")]
running = []
while small or running:
    for j, p in running[:]:
        if p.poll() is not None:
            log(f"end {j} exit {p.returncode}")
            running.remove((j, p))
    while len(running) < 2:
        ready = next((j for j in small if deps_ready(j)), None)
        if not ready:
            break
        small.remove(ready)
        running.append((ready, start(ready)))
    time.sleep(10)
for name in full:
    log(f"start {name}")
    with open(HERE / f"{name}.out", "w", encoding="utf-8") as out:
        rc = subprocess.call([ORCA, f"{name}.inp"], cwd=HERE, stdout=out, stderr=subprocess.STDOUT, env=ENV)
    log(f"end {name} exit {rc}")
log("queue finished")
