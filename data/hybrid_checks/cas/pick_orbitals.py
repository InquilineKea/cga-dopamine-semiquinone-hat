"""List frontier natural orbitals with their atom populations (c^2, CGA vs DA)."""
import json, sys
import numpy as np
NF = {"s": 1, "p": 3, "d": 5, "f": 7}

def load(name):
    d = json.load(open(f"{name}_uno.json"))["Molecule"]
    owner = []
    for i, a in enumerate(d["Atoms"]):
        for sh in a["Basis"]:
            owner += [i] * NF[sh["Shell"]]
    owner = np.array(owner)
    mos = d["MolecularOrbitals"]["MOs"]
    C = np.array([m["MOCoefficients"] for m in mos])
    occ = np.array([m["Occupancy"] for m in mos])
    pop = np.zeros((len(mos), 64))
    for k in range(64):
        pop[:, k] = (C[:, owner == k] ** 2).sum(1)
    pop /= pop.sum(1, keepdims=True)
    return occ, pop

ref = {}
for name in sys.argv[1:]:
    occ, pop = load(name)
    ref[name] = (occ, pop)
    print(f"== {name}")
    for i in range(122, 138):
        top = np.argsort(-pop[i])[:4]
        print(f"{i:4d} occ {occ[i]:.4f} CGA {pop[i,:42].sum()-pop[i,38]:.2f} H39 {pop[i,38]:.2f} DA {pop[i,42:].sum():.2f} | "
              + ", ".join(f"{k+1}:{pop[i,k]:.2f}" for k in top))
# similarity of solution-B SOMO population to solution-A orbitals
if "ts_pmodel" in ref and "ts_from_r2ts" in ref:
    oa, pa = ref["ts_pmodel"]; ob, pb = ref["ts_from_r2ts"]
    somo = pb[133] / np.linalg.norm(pb[133])
    sim = pa[100:134] @ somo / np.linalg.norm(pa[100:134], axis=1)
    best = np.argsort(-sim)[:5] + 100
    print("ts_pmodel orbitals most like ts_from_r2ts SOMO:", [(int(i), round(float(sim[i-100]), 3)) for i in best])
if "ts_pmodel" in ref and "re_pmodel" in ref:
    oa, pa = ref["ts_pmodel"]; orr, pr = ref["re_pmodel"]
    somo = pa[133] / np.linalg.norm(pa[133])
    sim = pr[90:134] @ somo / np.linalg.norm(pr[90:134], axis=1)
    best = np.argsort(-sim)[:5] + 90
    print("re_pmodel orbitals most like ts_pmodel SOMO (CGA pi):", [(int(i), round(float(sim[i-90]), 3)) for i in best])
    for i in best[:2]:
        top = np.argsort(-pr[i])[:5]; print(i, ", ".join(f"{k+1}:{pr[i,k]:.2f}" for k in top))
    i = 110; top = np.argsort(-pa[i])[:5]; print("ts 110", ", ".join(f"{k+1}:{pa[i,k]:.2f}" for k in top))
