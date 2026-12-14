"""Matched wB97M-V/def2-SVP control single points on Rowan (gas phase and
CPCM water) for the reactant and TS, to compare with the ORCA def2-SVP screen.

Key from ROWAN_API_KEY only. Usage: python submit_controls.py [submit|status]
"""
import json
import os
import re
import sys
import time
from pathlib import Path

from submit_wb97mv import STRUCTURES, CHARGE, MULT, connect, payload_from_geometry, read_xyz  # noqa: E402
import rowan  # noqa: E402

HERE = Path(__file__).resolve().parent
LEDGER = HERE / "rowan_controls.json"
JOBS = {
    f"{geo}_svp_{phase}": (geo, None if phase == "gas" else {"solvent": "water", "model": "cpcm"})
    for geo in ("reactant", "TS") for phase in ("gas", "water")
}


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    connect()
    led = json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
    if cmd == "submit":
        for name, (geo, solv) in JOBS.items():
            if name in led:
                continue
            wf = rowan.submit_basic_calculation_workflow(
                initial_molecule=payload_from_geometry(read_xyz(STRUCTURES[geo]), CHARGE, MULT),
                tasks=["energy"], method="wb97m_v", basis_set="def2-SVP", mode="careful",
                solvent_settings=solv, name=f"CGA-DA-SQ {name} wB97M-V control", max_credits=30)
            led[name] = {"uuid": wf.uuid}
            LEDGER.write_text(json.dumps(led, indent=2))
            print(name, "submitted", wf.uuid)
    t0 = time.time()
    while True:
        wfs = {n: rowan.retrieve_workflow(r["uuid"]) for n, r in led.items()}
        if all(w.status not in (0, 1) for w in wfs.values()) or time.time() - t0 > 900:
            break
        time.sleep(30)
    for n, w in wfs.items():
        m = re.search(r"energy=(-?[\d.]+)", w.logfile or "")
        led[n].update(status=str(w.status), credits=w.credits_charged, elapsed_s=w.elapsed,
                      energy_Eh=float(m.group(1)) if m else None,
                      level=re.search(r"level of theory = (\S+)", w.logfile or "") and
                      re.search(r"level of theory = (\S+)", w.logfile).group(1))
        print(n, led[n])
    LEDGER.write_text(json.dumps(led, indent=2))
    K = 627.509474
    for phase in ("gas", "water"):
        a, b = led.get(f"TS_svp_{phase}", {}), led.get(f"reactant_svp_{phase}", {})
        if a.get("energy_Eh") and b.get("energy_Eh"):
            print(f"Rowan def2-SVP {phase}: barrier {(a['energy_Eh'] - b['energy_Eh']) * K:.2f} kcal/mol")


if __name__ == "__main__":
    main()
