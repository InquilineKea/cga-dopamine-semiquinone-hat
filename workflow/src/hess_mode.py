"""Add the TS imaginary mode and the barrier-top curvature to irc_path.json.

Reads the r2SCAN-3c TS Hessian (ORCA .hess), mass-weights and diagonalizes it,
and computes the mass-weighted arc length s of every IRC frame from the raw
(full-precision) trajectories. Writes the fields "s", "mode", "nu", "k" into
irc_path.json, which extract_irc.py must have written first.

usage: python hess_mode.py <orca_ammonium_sqo dir> <irc_path.json>
"""
import json
import sys

import numpy as np

sys.argv += [] if len(sys.argv) > 2 else []
B, OUT = sys.argv[1], sys.argv[2]
HART = 627.5094740631
BOHR = 0.529177210903
AMU_ME = 1822.888486
AU_CM = 219474.6313
MASS = {"H": 1.008, "C": 12.011, "N": 14.007, "O": 15.999}


def read_hess(path):
    L = open(path).read().splitlines()
    i = L.index("$hessian") + 1
    n = int(L[i]); i += 1
    H = np.zeros((n, n))
    while i < len(L) and not L[i].startswith("$"):
        cols = [int(c) for c in L[i].split()]
        for r in range(n):
            v = L[i + 1 + r].split()
            H[int(v[0]), cols] = [float(x) for x in v[1:]]
        i += 1 + n
        while i < len(L) and not L[i].strip():
            i += 1
    j = L.index("$atoms") + 1
    na = int(L[j])
    at = [L[j + 1 + k].split() for k in range(na)]
    el = [a[0] for a in at]
    m = np.array([float(a[1]) for a in at])
    X = np.array([[float(x) for x in a[2:5]] for a in at]) * BOHR
    return H, el, m, X


def frames(path):
    L = open(path).read().splitlines(); i = 0; out = []
    while i < len(L):
        if not L[i].strip():
            i += 1; continue
        n = int(L[i])
        out.append(np.array([[float(x) for x in l.split()[1:4]] for l in L[i + 2:i + 2 + n]]))
        i += 2 + n
    return out


def kabsch_R(P, Q):
    """Rotation R with R @ (P - Pc) ~ (Q - Qc)."""
    Pc, Qc = P.mean(0), Q.mean(0)
    U, S, Vt = np.linalg.svd((P - Pc).T @ (Q - Qc))
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    return Vt.T @ np.diag([1, 1, d]) @ U.T


H, el, m, Xh = read_hess(B + "/dft_saddle_final_freq.hess")
n = len(m)
m3 = np.repeat(m, 3)
Hm = H / np.sqrt(np.outer(m3, m3))           # Eh / (Bohr^2 amu)
w, V = np.linalg.eigh(Hm)
lam = w[0]; L = V[:, 0]
nu = -np.sqrt(-lam / AMU_ME) * AU_CM
print("lowest eigenvalues (cm-1):", [round(float(np.sign(x) * np.sqrt(abs(x) / AMU_ME) * AU_CM), 1) for x in w[:8]])

# same path as extract_irc.py
F = frames(B + "/dft_irc_forward_IRC_F_trj.xyz")
Bk = frames(B + "/dft_irc_backward_IRC_B_trj.xyz")
Fe = frames(B + "/dft_irc_forward_end_opt_trj.xyz")[-1]
Be = frames(B + "/dft_irc_backward_end_opt_trj.xyz")[-1]
T = frames(B + "/dft_saddle_restart.xyz")[0]
path = [Fe] + F[::-1] + [T] + Bk + [Be]
its = len(F) + 1

# Hessian geometry vs the TS frame used on the page
R = kabsch_R(Xh, T)
Xr = (R @ (Xh - Xh.mean(0)).T).T + T.mean(0)
print("RMSD hess geometry vs TS frame (A):", round(float(np.sqrt(((Xr - T) ** 2).sum(1).mean())), 4))

# Cartesian displacement of the mode, rotated into the page frame (TS frame centered, unrotated)
d = (L.reshape(n, 3) / np.sqrt(m)[:, None]) @ R.T
d /= np.abs(np.linalg.norm(d, axis=1)).max()  # largest atom displacement = 1
# sign: + means H moves toward the acceptor O52 (product side)
if np.dot(d[38], T[51] - T[21]) < 0:
    d = -d
part = (L.reshape(n, 3) ** 2).sum(1)
top = np.argsort(-part)[:6]
print("mass-weighted participation:", [(f"{el[i]}{i+1}", round(float(part[i]) * 100, 1)) for i in top])

# mass-weighted arc length along the path (amu^1/2 A), 0 at the TS, + toward product
mm = np.array([MASS[e] for e in el])
ref = T
al = []
for X in path:
    al.append((kabsch_R(X, ref) @ (X - X.mean(0)).T).T)
s = [0.0]
for a, b in zip(al, al[1:]):
    s.append(s[-1] + float(np.sqrt((mm[:, None] * (b - a) ** 2).sum())))
s = np.array(s) - s[its]

k = lam / BOHR ** 2 * HART                    # kcal/mol per (amu A^2)
D = json.load(open(OUT))
assert len(D["frames"]) == len(path) and D["ts"] == its, "irc_path.json does not match this path"
e = np.array([f["e"] for f in D["frames"]])
par = e[its] + 0.5 * k * s ** 2
print("nu", round(nu, 1), "k", round(k, 2), "kcal/mol/(amu A^2)")
for i in range(max(0, its - 8), min(len(s), its + 9)):
    print(i, round(s[i], 3), "irc", e[i], "parabola", round(par[i], 2))

D["s"] = [round(float(x), 4) for x in s]
D["nu"] = round(float(nu), 1)
D["k"] = round(float(k), 4)
D["mode"] = [round(float(x), 3) for x in d.flatten()]
D["modePart"] = [[f"{el[i]}{i+1}", round(float(part[i]) * 100, 1)] for i in top]
json.dump(D, open(OUT, "w"), separators=(",", ":"))
print("wrote", OUT)
