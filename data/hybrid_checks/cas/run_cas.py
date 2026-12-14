"""Run the SA-CASSCF(3,2)/QD-NEVPT2 jobs after the main queue finishes."""
import os, subprocess, time
from datetime import datetime
from pathlib import Path
HERE = Path(__file__).resolve().parent
ORCA = r"<orca_dir>\orca.exe"
ENV = dict(os.environ, PATH=r"C:\Program Files\Microsoft MPI\Bin;" + str(Path(ORCA).parent) + ";" + os.environ["PATH"])
LOG = HERE.parent / "run_local.log"
def log(msg):
    with LOG.open("a") as f:
        f.write(f"{datetime.now():%Y-%m-%dT%H:%M:%S} {msg}\n")
while "queue finished" not in LOG.read_text():
    time.sleep(60)
for name in ["cas32_ts", "cas32_re"]:
    log(f"start cas/{name}")
    with open(HERE / f"{name}.out", "w", encoding="utf-8") as out:
        rc = subprocess.call([ORCA, f"{name}.inp"], cwd=HERE, stdout=out, stderr=subprocess.STDOUT, env=ENV)
    log(f"end cas/{name} exit {rc}")
log("cas finished")
