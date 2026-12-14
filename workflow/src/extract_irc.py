import json, re, sys
import numpy as np
B = sys.argv[1]; OUT = sys.argv[2]
HART = 627.5094740631
def frames(path):
    L = open(path).read().splitlines(); i = 0; out = []
    while i < len(L):
        if not L[i].strip(): i += 1; continue
        n = int(L[i]); c = L[i+1]
        m = re.search(r"E\s+(-?\d+\.\d+)", c)
        at = [l.split() for l in L[i+2:i+2+n]]
        out.append((float(m.group(1)) if m else None, [a[0] for a in at], np.array([[float(x) for x in a[1:4]] for a in at])))
        i += 2 + n
    return out
F = frames(B + "/dft_irc_forward_IRC_F_trj.xyz")   # TS -> reactant side
Bk = frames(B + "/dft_irc_backward_IRC_B_trj.xyz") # TS -> product side
Fe = frames(B + "/dft_irc_forward_end_opt_trj.xyz")[-1]
Be = frames(B + "/dft_irc_backward_end_opt_trj.xyz")[-1]
T = frames(B + "/dft_saddle_restart.xyz")[0]; T = (-1813.417538726829, T[1], T[2])
path = [Fe] + F[::-1] + [T] + Bk + [Be]
# drop near-duplicate TS if forward/backward both start at TS
print("forward", len(F), "backward", len(Bk), "TS E", F[0][0], Bk[0][0])
ref = path[len(F)][2]  # TS
def kabsch(P, Q):
    Pc, Qc = P.mean(0), Q.mean(0); H = (P-Pc).T @ (Q-Qc)
    U, S, Vt = np.linalg.svd(H); d = np.sign(np.linalg.det(Vt.T @ U.T))
    D = np.diag([1, 1, d]); R = Vt.T @ D @ U.T
    return (R @ (P-Pc).T).T + Qc
cen = ref.mean(0)
els = path[0][1]
E0 = path[0][0]
fr = []
for E, el, X in path:
    Y = kabsch(X, ref) - cen
    d1 = float(np.linalg.norm(Y[21]-Y[38])); d2 = float(np.linalg.norm(Y[51]-Y[38]))
    fr.append({"e": round((E-E0)*HART, 3), "d1": round(d1, 3), "d2": round(d2, 3), "x": [round(v, 2) for v in Y.flatten().tolist()]})
its = max(range(len(fr)), key=lambda k: fr[k]["e"])
print("n frames", len(fr), "TS idx", its, "Emax", fr[its]["e"], "end", fr[-1]["e"])
print([f["e"] for f in fr])
def spin(path_out):
    t = open(path_out).read()
    blk = t.split("MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS")[-1].split("Sum of atomic")[0]
    s = [float(l.split()[-1]) for l in blk.splitlines() if re.match(r"\s*\d+\s+\w+\s*:", l)]
    s = np.array(s); return {"cqa": round(float(s[:42].sum()-s[38]), 3), "sq": round(float(s[42:].sum()), 3), "h": round(float(s[38]), 3)}
sp = {k: spin(v) for k, v in {"R": B+"/dft_endpoint_restart/reactant_freq.out", "TS": B+"/dft_saddle_final_freq.out", "P": B+"/dft_endpoint_restart/product_freq.out"}.items()}
print(sp)
json.dump({"el": els, "frames": fr, "ts": its, "spin": sp}, open(OUT, "w"), separators=(",", ":"))
