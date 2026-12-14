"""Write every input for the delocalization study and the ordered queue file.

All small-basis jobs: def2-SVP, CPCM(water), fixed r2SCAN-3c geometries,
6 cores each (two run at once), stability analysis with automatic restart,
UNO occupations and Hirshfeld charges. Order = priority.
"""
import shutil
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
GEOS = {"re": "reactant", "ts": "ts", "pr": "product"}
COMMON = "def2-SVP def2/J RIJCOSX CPCM(Water) TightSCF DefGrid3 UNO Hirshfeld"
SCF = "%scf\n  MaxIter 300\n  STABPerform true\n  STABRestartUHFifUnstable true\n{extra}end\n"
queue = []


def write(folder, name, method, geo, mult=2, moinp=None, scf_extra="", common=COMMON):
    d = HERE / folder
    d.mkdir(exist_ok=True)
    for g in GEOS.values():
        if not (d / f"{g}.xyz").exists():
            shutil.copy(HERE / f"{g}.xyz", d / f"{g}.xyz")
    kw = f"! UKS {method} {common}" if method != "HF" else f"! UHF {common.replace(' DefGrid3', '')}"
    extra = scf_extra
    head = ""
    if moinp:
        kw += " MOREAD"
        head = f'%moinp "{moinp}"\n'
        extra = "  GuessMode CMatrix\n" + extra
    txt = f"{kw}\n%pal nprocs 6 end\n%maxcore 2500\n{head}" + SCF.format(extra=extra) + f"* xyzfile 0 {mult} {geo}.xyz\n"
    (d / f"{name}.inp").write_text(txt, newline="\n")
    queue.append(f"{folder}/{name}")


def separated(dist):
    """Product with dopamine (atoms 43-64) plus H39 moved `dist` angstrom further away."""
    lines = (HERE / "product.xyz").read_text().splitlines()
    n = int(lines[0])
    el = [l.split()[0] for l in lines[2:2 + n]]
    x = np.array([[float(v) for v in l.split()[1:4]] for l in lines[2:2 + n]])
    da = list(range(42, 64)) + [38]
    cga = [i for i in range(42) if i != 38]
    u = x[da].mean(0) - x[cga].mean(0)
    u /= np.linalg.norm(u)
    y = x.copy()
    y[da] += dist * u
    name = f"product_sep{dist}.xyz"
    body = "\n".join(f"{e} {a:.8f} {b:.8f} {c:.8f}" for e, (a, b, c) in zip(el, y))
    (HERE / "sep").mkdir(exist_ok=True)
    (HERE / "sep" / name).write_text(f"{n}\nproduct, dopamine+H39 shifted {dist} A\n{body}\n")
    return name[:-4]


# A. within-family r2SCAN exchange ladder: 0, 10, 25, 50 % HF exchange
for fk, fkw in [("r2scan", "r2SCAN"), ("r2scanh", "r2SCANh"), ("r2scan0", "r2SCAN0"), ("r2scan50", "r2SCAN50")]:
    for gk, g in GEOS.items():
        write("ladder", f"{fk}_{gk}", fkw, g)
# B. wB97M-V at all three geometries (fresh guess)
write("screen", "re_pmodel", "wB97M-V", "reactant")
write("screen", "ts_pmodel", "wB97M-V", "ts")
write("ladder", "wb97mv_pr", "wB97M-V", "product")
# C. UHF orbitals for density-corrected r2SCAN
for gk, g in GEOS.items():
    write("dc", f"uhf_{gk}", "HF", g)
# D. wB97M-V solution search at the TS / reactant: localized vs delocalized starts
for gbw, src in [("r2_ts.gbw", PROJ / "dft_saddle_restart.gbw"),
                 ("r2_reactant.gbw", PROJ / "dft_endpoint_restart" / "reactant_standard_opt.gbw"),
                 ("r2_product.gbw", PROJ / "dft_endpoint_restart" / "product_standard_opt.gbw")]:
    shutil.copy(src, HERE / "screen" / gbw)
write("screen", "ts_from_r2ts", "wB97M-V", "ts", moinp="r2_ts.gbw")        # delocalized r2SCAN branch
write("screen", "ts_from_r2react", "wB97M-V", "ts", moinp="r2_reactant.gbw")  # radical on dopamine
write("screen", "ts_from_r2prod", "wB97M-V", "ts", moinp="r2_product.gbw")    # radical on CGA
write("screen", "re_from_r2prod", "wB97M-V", "reactant", moinp="r2_product.gbw")
write("screen", "ts_quartet", "wB97M-V", "ts", mult=4)
write("screen", "re_quartet", "wB97M-V", "reactant", mult=4)
# E. gas-phase controls matching the Rowan def2-SVP runs
for gk, g in [("ts", "ts"), ("re", "reactant")]:
    write("screen", f"{gk}_gas_pmodel", "wB97M-V", g, common=COMMON.replace(" CPCM(Water)", ""))
# F. between-family controls
for fk, fkw in [("pbe0", "PBE0"), ("m062x", "M062X"), ("tpssh", "TPSSh")]:
    for gk, g in GEOS.items():
        write("ladder", f"{fk}_{gk}", fkw, g)
# G. does product charge transfer persist as the fragments separate?
for dist in (2, 5):
    geo = separated(dist)
    write("sep", f"r2scan_sep{dist}", "r2SCAN", geo)
    write("sep", f"wb97mv_sep{dist}", "wB97M-V", geo)
# H. density-corrected r2SCAN: one iteration on HF or wB97M-V orbitals
#    (the iteration-1 energy is r2SCAN evaluated on that density; ORCA then stops "not converged")
DC = "  MaxIter 1\n  ConvForced false\n"
for gk, g in GEOS.items():
    for tag, src in [("hf", f"uhf_{gk}.gbw"),
                     ("wb", {"re": "../screen/re_pmodel.gbw", "ts": "../screen/ts_pmodel.gbw",
                             "pr": "../ladder/wb97mv_pr.gbw"}[gk])]:
        name = f"dc_{tag}_{gk}"
        d = HERE / "dc"
        txt = (f"! UKS r2SCAN def2-SVP def2/J RIJCOSX CPCM(Water) DefGrid3 MOREAD\n%pal nprocs 6 end\n%maxcore 2500\n"
               f'%moinp "{src}"\n%scf\n{DC}end\n* xyzfile 0 2 {g}.xyz\n')
        (d / f"{name}.inp").write_text(txt, newline="\n")
        queue.append(f"dc/{name}")
# I. full-basis (def2-TZVPPD) checks, run alone at the end
queue += ["FULL:ts_restart_wb97mv", "FULL:reactant_restart_wb97mv"]
(HERE / "queue.txt").write_text("\n".join(queue) + "\n")
print(len(queue), "jobs:", ", ".join(queue))
