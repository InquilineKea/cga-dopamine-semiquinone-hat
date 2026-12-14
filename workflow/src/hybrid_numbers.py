"""Collect the hybrid-DFT single points from wb97mv_local/analysis_final.txt into hybrid.json.

All energies are single points on the r2SCAN-3c geometries (reactant/product
standard_opt minima and the dft_saddle_restart TS). Barriers and reaction
energies are in kcal/mol relative to each method's own reactant.

usage: python hybrid_numbers.py <wb97mv_local dir> <hybrid.json>
"""
import json
import math
import re
import sys

W, OUT = sys.argv[1], sys.argv[2]
HART = 627.5094740631
rows = {}
for line in open(W + "/analysis_final.txt", encoding="utf-8"):
    m = re.match(r"(\S+)\s+(-\d+\.\d+)\s+(\S+)\s+(\S+)\s+(\S+)", line)
    if m:
        sp = lambda v: None if v == "-" else float(v)
        rows[m.group(1)] = {"E": float(m.group(2)), "s2": sp(m.group(3)), "cga": sp(m.group(4)), "da": sp(m.group(5))}


def rel(a, b):
    return round((rows[a]["E"] - rows[b]["E"]) * HART, 2)


ladder = []
for key, name, hf in [("r2scan", "r²SCAN", "0%"), ("tpssh", "TPSSh", "10%"), ("r2scanh", "r²SCANh", "10%"),
                      ("pbe0", "PBE0", "25%"), ("r2scan0", "r²SCAN0", "25%"), ("m062x", "M06-2X", "54%"),
                      ("r2scan50", "r²SCAN50", "50%")]:
    ts = rows[f"ladder/{key}_ts"]
    ladder.append({"name": name, "hf": hf, "b": rel(f"ladder/{key}_ts", f"ladder/{key}_re"),
                   "r": rel(f"ladder/{key}_pr", f"ladder/{key}_re"), "cga": ts["cga"], "s2": ts["s2"]})
ts = rows["screen/ts_pmodel"]
ladder.append({"name": "ωB97M-V", "hf": "range-separated", "b": rel("screen/ts_pmodel", "screen/re_pmodel"),
               "r": rel("ladder/wb97mv_pr", "screen/re_pmodel"), "cga": ts["cga"], "s2": ts["s2"]})

dc = [{"name": f"r²SCAN on {lab} density", "b": rel(f"dc/dc_{k}_ts", f"dc/dc_{k}_re"), "r": rel(f"dc/dc_{k}_pr", f"dc/dc_{k}_re")}
      for k, lab in [("rohf", "ROHF"), ("wb", "ωB97M-V"), ("hf", "UHF")]]

big = {"b": rel("ts_final_wb97mv", "reactant_wb97mv"), "cga": rows["ts_final_wb97mv"]["cga"],
       "da": rows["ts_final_wb97mv"]["da"], "s2": rows["ts_final_wb97mv"]["s2"]}
alt = rows["screen/ts_from_r2ts"]
two = {"gap": rel("screen/ts_from_r2ts", "screen/ts_pmodel"), "alt_cga": alt["cga"], "alt_da": alt["da"]}
gas = rel("screen/ts_gas_pmodel", "screen/re_gas_pmodel")

# thermal corrections borrowed from r2SCAN-3c (README): G-E at 298 K and 310 K
dG_corr = {"298": round(4.55 - 6.77, 2), "310": round(4.59 - 6.77, 2)}
dGr_corr = round(1.78 - 1.52, 2)
svp = ladder[-1]
G298 = round(big["b"] + dG_corr["298"], 2)


def tst(g, T=298.15):
    kB, h, R = 1.380649e-23, 6.62607015e-34, 1.987204e-3
    return kB * T / h * math.exp(-g / (R * T))


out = {"big": big, "svp": svp, "gas": gas, "two": two, "ladder": ladder, "dc": dc,
       "dG298": G298, "dG310": round(big["b"] + dG_corr["310"], 2), "dGr": round(svp["r"] + dGr_corr, 2),
       "k_hyb": tst(G298), "k_r2": tst(4.55), "spinR": rows["screen/re_pmodel"]["cga"], "spinP": rows["ladder/wb97mv_pr"]["cga"]}
print(json.dumps(out, indent=1, ensure_ascii=False))
json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
