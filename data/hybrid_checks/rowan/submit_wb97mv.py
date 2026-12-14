"""Submit wB97M-V/def2-TZVPPD/CPCM(water) single points on the r2SCAN-3c
reactant, TS and product to Rowan.

The API key is read only from the ROWAN_API_KEY environment variable and is
never written to disk.

Usage (from this folder, with the Rowan conda env's python):
    python submit_wb97mv.py check            # account + settings, submits nothing
    python submit_wb97mv.py submit TS        # submit one structure
    python submit_wb97mv.py submit reactant product
    python submit_wb97mv.py status           # poll submitted workflows
"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
LIB = Path(r"<rowan_env_dir>\fable_rowan_repair")
sys.path.insert(0, str(LIB))

import rowan  # noqa: E402
import stjames  # noqa: E402
from rowan_repair_lib import ensure_ca_bundle, payload_from_geometry, read_xyz  # noqa: E402

STRUCTURES = {
    "reactant": PROJECT / "dft_endpoint_restart" / "reactant_standard_opt.xyz",
    "TS": PROJECT / "dft_saddle_restart.xyz",
    "product": PROJECT / "dft_endpoint_restart" / "product_standard_opt.xyz",
}
CHARGE, MULT = 0, 2
SETTINGS = dict(
    method="wb97m_v",
    basis_set="def2-TZVPPD",
    mode="careful",
    solvent_settings={"solvent": "water", "model": "cpcm"},
)
MAX_CREDITS = 150          # hard cap per job (about $6)
LEDGER = HERE / "rowan_jobs.json"


def connect():
    key = os.environ.get("ROWAN_API_KEY")
    if not key:
        sys.exit("Set ROWAN_API_KEY in the environment first.")
    ensure_ca_bundle()
    rowan.api_key = key


def resolved_settings():
    s = stjames.Settings(tasks=["energy"], **SETTINGS)
    d = s.model_dump(mode="json")
    assert d["method"] == "wb97m_v", d["method"]
    assert d["basis_set"]["name"].lower() == "def2-tzvppd", d["basis_set"]
    assert d["solvent_settings"] == {"solvent": "water", "model": "cpcm"}, d["solvent_settings"]
    return s, d


def load_ledger():
    return json.loads(LEDGER.read_text()) if LEDGER.exists() else {}


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    connect()
    if cmd == "check":
        print("account:", rowan.whoami())
        _, d = resolved_settings()
        print("level of theory:", stjames.Settings(tasks=["energy"], **SETTINGS).level_of_theory)
        print("engine:", d["engine"], "| mode:", d["mode"], "| compute:", d["compute_settings"])
        for name, path in STRUCTURES.items():
            g = read_xyz(path)
            print(f"{name}: {len(g.elements)} atoms from {path.name}")
        return
    if cmd == "submit":
        ledger = load_ledger()
        for name in sys.argv[2:]:
            if name in ledger:
                print(f"{name}: already submitted as {ledger[name]['uuid']}, skipping")
                continue
            payload = payload_from_geometry(read_xyz(STRUCTURES[name]), CHARGE, MULT)
            wf = rowan.submit_basic_calculation_workflow(
                initial_molecule=payload,
                tasks=["energy"],
                method=SETTINGS["method"],
                basis_set=SETTINGS["basis_set"],
                mode=SETTINGS["mode"],
                solvent_settings=SETTINGS["solvent_settings"],
                name=f"CGA-DA-SQ {name} wB97M-V/def2-TZVPPD/CPCM(water) SP",
                max_credits=MAX_CREDITS,
            )
            ledger[name] = {"uuid": wf.uuid, "structure": STRUCTURES[name].name}
            LEDGER.write_text(json.dumps(ledger, indent=2))
            print(f"{name}: submitted {wf.uuid}")
            print("  stored settings:", json.dumps(getattr(wf, "data", None) or {}, default=str)[:600])
        return
    if cmd == "status":
        for name, rec in load_ledger().items():
            wf = rowan.retrieve_workflow(rec["uuid"])
            print(f"{name}: {wf.uuid} status={getattr(wf, 'status', '?')} credits={getattr(wf, 'credits_charged', '?')}")
        return
    sys.exit(f"unknown command {cmd}")


if __name__ == "__main__":
    main()
