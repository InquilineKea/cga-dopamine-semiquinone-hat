"""Score the r2SCAN-3c reactant, TS, product and IRC frames with OrbMol (gas phase).

Run with the OrbMol venv:
    C:/Users/User/.codex/tools/orbmol-venv/Scripts/python.exe orbmol_scores.py <orca_dir> <irc_path.json> <out.json>
"""
import json
import sys

import numpy as np
from ase import Atoms
from ase.io import read
from orb_models.forcefield import pretrained
from orb_models.forcefield.inference.calculator import ORBCalculator

EV = 23.060547830619  # kcal/mol per eV
orca, irc_json, out_path = sys.argv[1:4]
geoms = {
    "R": f"{orca}/dft_endpoint_restart/reactant_standard_opt.xyz",
    "TS": f"{orca}/dft_saddle_restart.xyz",
    "P": f"{orca}/dft_endpoint_restart/product_standard_opt.xyz",
}
irc = json.load(open(irc_json))

results = {}
for name, loader in [("conservative", pretrained.orb_v3_conservative_omol),
                     ("direct", pretrained.orb_v3_direct_omol)]:
    w = f"C:/Users/User/.codex/tools/orbmol-weights/orb-v3-{name}-omol-20250820.ckpt"
    model, adapter = loader(weights_path=w, device="cpu", precision="float64", compile=False)
    calc = ORBCalculator(model, adapter, device="cpu")

    def energy(atoms):
        atoms.info["charge"], atoms.info["spin"] = 0, 2  # neutral doublet, as in ORCA
        atoms.calc = calc
        e = atoms.get_potential_energy()
        f = atoms.get_forces()
        return e, float(np.abs(f).max())

    st = {k: energy(read(v)) for k, v in geoms.items()}
    e0 = st["R"][0]
    # IRC path relative to its own first frame (IRC end-point minimum)
    ep = []
    for fr in irc["frames"]:
        a = Atoms(irc["el"], positions=np.array(fr["x"]).reshape(-1, 3))
        ep.append(energy(a)[0])
    ep = np.array(ep)
    results[name] = {
        "dE_TS": round((st["TS"][0] - e0) * EV, 2),
        "dE_P": round((st["P"][0] - e0) * EV, 2),
        "max_force_eV_A": {k: round(v[1], 3) for k, v in st.items()},
        "irc_profile": [round(float(v), 3) for v in (ep - ep[0]) * EV],
        "irc_max_index": int(ep.argmax()),
    }
    print(name, {k: v for k, v in results[name].items() if k != "irc_profile"}, flush=True)

json.dump(results, open(out_path, "w"), indent=1)
