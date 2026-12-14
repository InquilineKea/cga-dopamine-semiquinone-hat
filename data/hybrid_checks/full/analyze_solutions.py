"""Tabulate every converged UKS solution in wb97mv_local and wb97mv_local/screen.

For each ORCA output: final energy, <S^2>, stability verdict, Mulliken spin
summed over the chlorogenic acid fragment (atoms 1-42) and the dopamine
fragment (atoms 43-64), the largest spin on single atoms, and the number of
fractionally occupied UHF natural orbitals (0.02 < n < 1.98).

Usage:  python analyze_solutions.py
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CGA = range(0, 42)    # ORCA 0-based
DA = range(42, 64)
HARTREE = 627.509474


def read(path):
    raw = path.read_bytes()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff") or raw[1:2] == b"\x00":
        return raw.decode("utf-16", errors="replace")
    return raw.decode("utf-8", errors="replace")


def last(pattern, text, cast=float):
    m = re.findall(pattern, text)
    return cast(m[-1]) if m else None


def uno_occupations(uno):
    """UHF natural-orbital occupations from ORCA's .uno file (via orca_2json, cached)."""
    import json, shutil, subprocess, tempfile
    if not uno.exists():
        return None
    cache = uno.with_suffix(".unoocc.json")
    if cache.exists() and cache.stat().st_mtime >= uno.stat().st_mtime:
        return json.loads(cache.read_text())
    with tempfile.TemporaryDirectory() as tmp:
        g = Path(tmp) / "u.gbw"
        shutil.copy(uno, g)
        subprocess.run([r"<orca_dir>\orca_2json.exe", str(g)],
                       cwd=tmp, capture_output=True)
        j = Path(tmp) / "u.json"
        if not j.exists():
            return None
        mos = json.loads(j.read_text())["Molecule"]["MolecularOrbitals"]["MOs"]
        occ = [m["Occupancy"] for m in mos]
    cache.write_text(json.dumps(occ))
    return occ


def parse(path):
    t = read(path)
    r = {"name": path.relative_to(HERE).as_posix().removesuffix(".out")}
    r["E"] = last(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)
    if r["E"] is None and "/dc_" in "/" + r["name"].split("/")[-1]:
        m = re.search(r"^\s+1\s+(-\d+\.\d+)\s", t, re.M)   # r2SCAN on the read density
        r["E"] = float(m.group(1)) if m else None
    r["S2"] = last(r"Expectation value of <S\*\*2>\s*:\s*(\d+\.\d+)", t)
    verdicts = re.findall(r"stability analysis shows that the wavefunction is (\w+)", t, re.I)
    eig = re.findall(r"E\(\s*0\)\s*=\s*(-?\d+\.\d+)\s*Eh", t)
    r["stab"] = (" > ".join(v.lower() for v in verdicts) or "-") + (f" (λmin {float(eig[-1]):+.3f})" if eig else "")
    blocks = t.split("MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS")
    spins = {}
    if len(blocks) > 1:
        for line in blocks[-1].splitlines()[2:]:
            m = re.match(r"\s*(\d+)\s+(\w+)\s*:\s*(-?\d+\.\d+)\s+(-?\d+\.\d+)", line)
            if not m:
                if spins:
                    break
                continue
            spins[int(m.group(1))] = (m.group(2), float(m.group(4)), float(m.group(3)))
    # H39 (index 38) belongs to CGA in the reactant and to dopamine in the product;
    # at the TS it is shared, so it is left out of both fragment sums.
    n = r["name"].split("/")[-1]
    h_side = "DA" if ("_pr" in n or "product" in n or "sep" in n) else "none" if n.startswith("ts") else "CGA"
    cga = [i for i in CGA if i != 38] + ([38] if h_side == "CGA" else [])
    da = list(DA) + ([38] if h_side == "DA" else [])
    r["spin_CGA"] = sum(spins[i][1] for i in cga if i in spins) if spins else None
    r["spin_DA"] = sum(spins[i][1] for i in da if i in spins) if spins else None
    r["q_CGA"] = sum(spins[i][2] for i in cga if i in spins) if spins else None
    r["hirsh_q_CGA"] = None
    hb = t.split("HIRSHFELD ANALYSIS")
    if len(hb) > 1:
        hq = {}
        for line in hb[-1].splitlines():
            m = re.match(r"\s*(\d+)\s+(\w+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s*$", line)
            if m:
                hq[int(m.group(1))] = float(m.group(3))
            elif hq and line.strip().startswith("TOTAL"):
                break
        if hq:
            r["hirsh_q_CGA"] = sum(hq[i] for i in cga if i in hq)
    r["spinvec"] = [spins.get(i, ("", 0.0, 0.0))[1] for i in range(64)] if spins else None
    top = sorted(spins.items(), key=lambda kv: -abs(kv[1][1]))[:4]
    r["top"] = ", ".join(f"{el}{i + 1} {s:+.2f}" for i, (el, s, _q) in top)
    occ = uno_occupations(path.with_suffix(".uno"))
    # fractional = clearly away from 0, 1 (the singly occupied orbital) and 2
    r["frac_NO"] = sum(1 for n in occ if 0.02 < n < 0.98 or 1.02 < n < 1.98) if occ else None
    r["max_weak_NO"] = max((n for n in occ if n < 0.98), default=None) if occ else None
    r["ok"] = "ORCA TERMINATED NORMALLY" in t
    return r


def fmt(v, f):
    return "-" if v is None else format(v, f)


def main():
    outs = sorted(list(HERE.glob("*.out")) + list((HERE / "screen").glob("*.out")) + list((HERE / "ladder").glob("*.out"))
                  + list((HERE / "dc").glob("*.out")) + list((HERE / "sep").glob("*.out")))
    rows = [parse(p) for p in outs]
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"{'job':28} {'E (Eh)':>16} {'<S2>':>6} {'spinCGA':>8} {'spinDA':>7} {'fracNO':>6} {'qCGA':>6} {'hqCGA':>6}  ok  stability | largest spins")
    for r in rows:
        print(f"{r['name']:28} {fmt(r['E'], '16.8f')} {fmt(r['S2'], '6.3f')} {fmt(r['spin_CGA'], '+8.2f')} "
              f"{fmt(r['spin_DA'], '+7.2f')} {fmt(r['frac_NO'], '6d')} {fmt(r['q_CGA'], '+6.2f')} {fmt(r['hirsh_q_CGA'], '+6.2f')}  {'y' if r['ok'] else 'n'}   {r['stab']} | {r['top']}")
    # lowest doublet per geometry and basis -> barriers
    best = {}
    for r in rows:
        if r["E"] is None or "quartet" in r["name"]:
            continue
        n = r["name"].split("/")[-1]
        geo = "ts" if n.startswith("ts") else "re" if n.startswith(("re", "reactant")) else None
        basis = "SVP" if r["name"].startswith("screen/") else "TZVPPD"
        if "gas" in n:
            basis += "-gas"
        if geo and (key := (geo, basis)) and (key not in best or r["E"] < best[key][0]):
            best[key] = (r["E"], r["name"])
    print()
    for basis in ("SVP-gas", "SVP", "TZVPPD"):
        if ("ts", basis) in best and ("re", basis) in best:
            (et, nt), (er, nr) = best[("ts", basis)], best[("re", basis)]
            print(f"{basis}: lowest-doublet barrier {(et - er) * HARTREE:.2f} kcal/mol  ({nt} vs {nr})")

    # exact-exchange ladder (def2-SVP, CPCM water, same r2SCAN-3c geometries)
    lad = {r["name"].split("/")[-1]: r for r in rows if r["name"].startswith("ladder/")}
    for r in rows:  # wB97M-V reactant/TS from the screen's fresh-guess runs
        if r["name"] in ("screen/re_pmodel", "screen/ts_pmodel"):
            lad["wb97mv_" + r["name"].split("/")[-1][:2]] = r
    hf = [("r2scan", "r²SCAN", "0"), ("r2scanh", "r²SCANh", "10"), ("r2scan0", "r²SCAN0", "25"),
          ("r2scan50", "r²SCAN50", "50"), ("tpssh", "TPSSh", "10"), ("pbe0", "PBE0", "25"),
          ("wb97mv", "ωB97M-V", "RS"), ("m062x", "M06-2X", "54")]
    dc = {r["name"].split("/")[-1]: r for r in rows if r["name"].startswith("dc/")}
    for tag, label in (("hf", "r²SCAN@UHF"), ("rohf", "r²SCAN@ROHF"), ("wb", "r²SCAN@ωB97M-V")):
        for g in ("re", "ts", "pr"):
            if f"dc_{tag}_{g}" in dc:
                lad[f"dc{tag}_{g}"] = dc[f"dc_{tag}_{g}"]
        hf.append((f"dc{tag}", label, "DC"))
    print("\nFixed r²SCAN-3c geometries, def2-SVP, CPCM water. Electronic energies only (no ZPE/thermal, no re-optimization).")
    print("functional       %HF  barrier   rxn  TS spin CGA/DA  TS <S2>  prod qCGA Mull/Hirsh  frac NO (TS)")
    for key, label, x in hf:
        re_, ts, pr = (lad.get(f"{key}_{g}") for g in ("re", "ts", "pr"))
        if not (re_ and ts and re_["E"] and ts["E"]):
            continue
        rxn = (pr["E"] - re_["E"]) * HARTREE if pr and pr["E"] else None
        print(f"{label:15} {x:>4} {(ts['E'] - re_['E']) * HARTREE:8.2f} {fmt(rxn, '5.2f')}   "
              f"{fmt(ts['spin_CGA'], '+.2f')}/{fmt(ts['spin_DA'], '+.2f')}     {fmt(ts['S2'], '.3f')}    "
              f"{fmt(pr and pr['q_CGA'], '+.2f')}/{fmt(pr and pr['hirsh_q_CGA'], '+.2f')}        {fmt(ts['frac_NO'], 'd')} (max weak {fmt(ts.get('max_weak_NO'), '.3f')})")

    # branch identity: cosine similarity of atomic spin vectors at the TS between consecutive rungs
    import math
    def cos(a, b):
        na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(x * x for x in b))
        return sum(x * y for x, y in zip(a, b)) / (na * nb) if na and nb else float("nan")
    chain = ["r2scan", "r2scanh", "r2scan0", "r2scan50"]
    vecs = [(k, lad.get(f"{k}_ts")) for k in chain]
    vecs = [(k, v["spinvec"]) for k, v in vecs if v and v.get("spinvec")]
    if len(vecs) > 1:
        print("\nTS spin-density similarity between consecutive r²SCAN-family rungs (1 = same branch):")
        for (k1, v1), (k2, v2) in zip(vecs, vecs[1:]):
            print(f"  {k1:8} -> {k2:8}  {cos(v1, v2):.3f}")
    # exchange hysteresis at the TS: fresh guess vs sweep up (from r2SCAN) vs sweep down (from r2SCAN50)
    hy = {r["name"].split("/")[-1]: r for r in rows if r["name"].split("/")[-1].startswith(("dc_up_", "dc_dn_"))}
    if hy:
        print("\nExchange hysteresis at the TS (E relative to fresh-guess solution, kcal/mol; TS spin CGA/DA):")
        for fk in ("r2scan", "r2scanh", "r2scan0", "r2scan50"):
            fresh = lad.get(f"{fk}_ts")
            cells = []
            for tag, r in (("fresh", fresh), ("up", hy.get(f"dc_up_{fk}_ts")), ("down", hy.get(f"dc_dn_{fk}_ts"))):
                if not (r and r["E"]):
                    cells.append(f"{tag:5} -")
                    continue
                dE = (r["E"] - fresh["E"]) * HARTREE if fresh and fresh["E"] else float("nan")
                cells.append(f"{tag:5} {dE:+6.2f} {fmt(r['spin_CGA'], '+.2f')}/{fmt(r['spin_DA'], '+.2f')} {r['stab'][:8]}")
            print(f"  {fk:9} " + " | ".join(cells))
    # charge transfer versus fragment separation
    sep = {r["name"].split("/")[-1]: r for r in rows if r["name"].startswith("sep/")}
    if sep:
        print("\nProduct CGA charge (Mulliken/Hirshfeld) vs extra separation (H39 counted with dopamine):")
        for fk, label in (("r2scan", "r²SCAN"), ("wb97mv", "ωB97M-V")):
            cells = [lad.get(f"{fk}_pr")] + [sep.get(f"{fk}_sep{d}") for d in (2, 5)]
            print(f"  {label:9} " + "   ".join(
                f"+{d}Å {fmt(c and c['q_CGA'], '+.2f')}/{fmt(c and c['hirsh_q_CGA'], '+.2f')}"
                for d, c in zip((0, 2, 5), cells)))


if __name__ == "__main__":
    main()
