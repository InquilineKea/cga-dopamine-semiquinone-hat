"""Recompute ORCA thermochemistry at another temperature from existing Hessians.

Reproduces ORCA 6.1.1's own treatment (as printed in its frequency outputs):
ideal gas at 1 atm, symmetry number 1, doublet spin degeneracy, harmonic
vibrational energy, and Grimme's quasi-RRHO vibrational entropy with a
100 cm^-1 reference frequency and 1 cm^-1 cut-off.

Usage:
    python thermo_at_T.py 310.15            # reactant, TS, product
    python thermo_at_T.py 298.15 310.15     # several temperatures

At 298.15 K every term is checked against ORCA's printed values.
Pure Python; no numpy needed.
"""
import math
import re
import sys

# CODATA constants (SI)
H = 6.62607015e-34
KB = 1.380649e-23
C = 2.99792458e10          # cm/s
NA = 6.02214076e23
AMU = 1.66053906660e-27
BOHR = 0.529177210903e-10
EH_J = 4.3597447222071e-18  # hartree in J
R_EH = KB / EH_J            # hartree per K (per molecule)
KCAL = 627.509474
P = 101325.0
OMEGA0 = 100.0              # Grimme QRRHO reference frequency, cm^-1
ALPHA = 4
BAV = 1.0e-44               # kg m^2, Grimme's average moment of inertia
CUTOFF = 1.0                # cm^-1
MULT = 2                    # doublet

SYSTEMS = [
    ("reactant", "dft_endpoint_restart/reactant_freq"),
    ("TS", "dft_saddle_final_freq"),
    ("product", "dft_endpoint_restart/product_freq"),
]


def read_hess(path):
    lines = open(path).read().split("\n")

    def idx(key):
        return next(k for k, line in enumerate(lines) if line.strip() == key)

    i = idx("$vibrational_frequencies")
    n = int(lines[i + 1])
    freqs = [float(lines[i + 2 + k].split()[1]) for k in range(n)]
    i = idx("$atoms")
    na = int(lines[i + 1])
    atoms = []
    for k in range(na):
        t = lines[i + 2 + k].split()
        atoms.append((float(t[1]), [float(v) * BOHR for v in t[2:5]]))
    return freqs, atoms


def moments(atoms):
    m_tot = sum(m for m, _ in atoms)
    cm = [sum(m * x[j] for m, x in atoms) / m_tot for j in range(3)]
    inertia = [[0.0] * 3 for _ in range(3)]
    for m, x in atoms:
        r = [x[j] - cm[j] for j in range(3)]
        r2 = sum(v * v for v in r)
        for a in range(3):
            for b in range(3):
                inertia[a][b] += m * AMU * ((r2 if a == b else 0.0) - r[a] * r[b])
    i = inertia
    det = (i[0][0] * (i[1][1] * i[2][2] - i[1][2] * i[2][1])
           - i[0][1] * (i[1][0] * i[2][2] - i[1][2] * i[2][0])
           + i[0][2] * (i[1][0] * i[2][1] - i[1][1] * i[2][0]))
    return m_tot, det


def read_out(path):
    text = open(path, errors="ignore").read()

    def last(pattern):
        return float(re.findall(pattern, text)[-1])

    return {
        "E_el": last(r"Electronic energy\s+\.\.\.\s+(-?[\d.]+) Eh"),
        "ZPE": last(r"Zero point energy\s+\.\.\.\s+(-?[\d.]+) Eh"),
        "E_vib": last(r"Thermal vibrational correction\s+\.\.\.\s+(-?[\d.]+) Eh"),
        "E_rot": last(r"Thermal rotational correction\s+\.\.\.\s+(-?[\d.]+) Eh"),
        "E_trans": last(r"Thermal translational correction\s+\.\.\.\s+(-?[\d.]+) Eh"),
        "TS_el": last(r"Electronic entropy\s+\.\.\.\s+(-?[\d.]+) Eh"),
        "TS_vib": last(r"Vibrational entropy\s+\.\.\.\s+(-?[\d.]+) Eh"),
        "TS_rot": last(r"Rotational entropy\s+\.\.\.\s+(-?[\d.]+) Eh"),
        "TS_trans": last(r"Translational entropy\s+\.\.\.\s+(-?[\d.]+) Eh"),
        "H": last(r"Total Enthalpy\s+\.\.\.\s+(-?[\d.]+) Eh"),
        "G": last(r"Final Gibbs free energy\s+\.\.\.\s+(-?[\d.]+) Eh"),
    }


def thermo(freqs, atoms, e_el, temp):
    kt = KB * temp
    vib = [f for f in freqs if f > CUTOFF]
    zpe = sum(H * C * f / 2 for f in vib) / EH_J
    e_vib = 0.0
    s_vib = 0.0  # in units of k_B
    for f in vib:
        u = H * C * f / kt
        e_vib += H * C * f / math.expm1(u)
        s_harm = u / math.expm1(u) - math.log(-math.expm1(-u))
        mu = H / (8 * math.pi ** 2 * C * f)
        mu_eff = mu * BAV / (mu + BAV)
        s_rotor = 0.5 + math.log(math.sqrt(8 * math.pi ** 3 * mu_eff * kt / H ** 2))
        w = 1.0 / (1.0 + (OMEGA0 / f) ** ALPHA)
        s_vib += w * s_harm + (1 - w) * s_rotor
    e_vib /= EH_J
    m_tot, det_i = moments(atoms)
    e_rot = e_trans = 1.5 * R_EH * temp
    q_rot = math.sqrt(math.pi * det_i) * (8 * math.pi ** 2 * kt / H ** 2) ** 1.5
    s_rot = math.log(q_rot) + 1.5
    m = m_tot * AMU
    q_trans = (2 * math.pi * m * kt / H ** 2) ** 1.5 * kt / P
    s_trans = math.log(q_trans) + 2.5
    s_el = math.log(MULT)
    rt = R_EH * temp
    out = {
        "E_el": e_el, "ZPE": zpe, "E_vib": e_vib, "E_rot": e_rot, "E_trans": e_trans,
        "TS_el": rt * s_el, "TS_vib": rt * s_vib, "TS_rot": rt * s_rot, "TS_trans": rt * s_trans,
    }
    out["H"] = e_el + zpe + e_vib + e_rot + e_trans + rt
    out["G"] = out["H"] - (out["TS_el"] + out["TS_vib"] + out["TS_rot"] + out["TS_trans"])
    return out


def main():
    temps = [float(t) for t in sys.argv[1:]] or [310.15]
    if 298.15 not in temps:
        temps = [298.15] + temps
    data = {}
    for name, stem in SYSTEMS:
        freqs, atoms = read_hess(stem + ".hess")
        orca = read_out(stem + ".out")
        data[name] = (freqs, atoms, orca)

    print("Check against ORCA at 298.15 K (difference, kcal/mol):")
    worst = 0.0
    for name, (freqs, atoms, orca) in data.items():
        mine = thermo(freqs, atoms, orca["E_el"], 298.15)
        diffs = {k: (mine[k] - orca[k]) * KCAL for k in orca}
        worst = max(worst, max(abs(v) for v in diffs.values()))
        print(f"  {name:9s} " + "  ".join(f"{k} {v:+.3f}" for k, v in diffs.items() if k != "E_el"))
    print(f"  largest difference: {worst:.3f} kcal/mol")

    print("\nRelative to the reactant complex (kcal/mol):")
    print(f"  {'T (K)':>8} {'dH_TS':>7} {'dG_TS':>7} {'dH_P':>7} {'dG_P':>7} {'dG_rev':>7}")
    for temp in temps:
        res = {n: thermo(f, a, o["E_el"], temp) for n, (f, a, o) in data.items()}
        r, t, p = res["reactant"], res["TS"], res["product"]
        print(f"  {temp:8.2f} {(t['H'] - r['H']) * KCAL:7.2f} {(t['G'] - r['G']) * KCAL:7.2f} "
              f"{(p['H'] - r['H']) * KCAL:7.2f} {(p['G'] - r['G']) * KCAL:7.2f} {(t['G'] - p['G']) * KCAL:7.2f}")
        for n in ("reactant", "TS", "product"):
            print(f"           G({n}) = {res[n]['G']:.8f} Eh")


if __name__ == "__main__":
    main()
