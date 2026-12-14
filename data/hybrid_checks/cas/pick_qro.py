import json, sys
import numpy as np
NF = {"s": 1, "p": 3, "d": 5, "f": 7}
for name in sys.argv[1:]:
    d = json.load(open(f"{name}_qro.json"))["Molecule"]
    owner = []
    for i, a in enumerate(d["Atoms"]):
        for sh in a["Basis"]:
            owner += [i] * NF[sh["Shell"]]
    owner = np.array(owner)
    mos = d["MolecularOrbitals"]["MOs"]
    print("==", name)
    for i in range(116, 137):
        c = np.array(mos[i]["MOCoefficients"]) ** 2
        pop = np.array([c[owner == k].sum() for k in range(64)]); pop /= pop.sum()
        top = np.argsort(-pop)[:4]
        print(f"{i:4d} e {mos[i]['OrbitalEnergy']:8.4f} occ {mos[i]['Occupancy']:.1f} CGA {pop[:42].sum()-pop[38]:.2f} DA {pop[42:].sum():.2f} | "
              + ", ".join(f"{k+1}:{pop[k]:.2f}" for k in top))
