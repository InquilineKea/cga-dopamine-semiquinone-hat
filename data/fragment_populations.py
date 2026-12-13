"""Group ORCA open-shell populations by fixed atom identity."""
import argparse
import re
from pathlib import Path

ATOM_COUNT = 64
HYDROGEN = 38
CQA_END = 42
ROW = re.compile(r"^\s*(\d+)\s+[A-Za-z]+\s*:\s*([\d.\-]+)\s+([\d.\-]+)\s*$", re.M)
GROUPS = (
    ("5-CQA excluding transferring H", tuple(i for i in range(CQA_END) if i != HYDROGEN)),
    ("dopamine-derived fragment", tuple(range(CQA_END, ATOM_COUNT))),
    ("transferring H", (HYDROGEN,)),
)


def summarize(path, step):
    output = path.read_bytes().decode("utf-8", errors="replace")
    print(path)
    for scheme in ("MULLIKEN", "LOEWDIN"):
        blocks = output.split(f"{scheme} ATOMIC CHARGES AND SPIN POPULATIONS")[1:]
        complete = []
        for block in blocks:
            atoms = ROW.findall(block)[:ATOM_COUNT]
            if [int(atom[0]) for atom in atoms] == list(range(ATOM_COUNT)):
                complete.append([(float(charge), float(spin)) for _, charge, spin in atoms])
        if complete:
            for label, indexes in GROUPS:
                charge = sum(complete[step][index][0] for index in indexes)
                spin = sum(complete[step][index][1] for index in indexes)
                print(f"  {scheme} / {label}: charge {charge:+.6f}, spin {spin:+.6f}")
    spin_squared = re.findall(r"Expectation value of <S\*\*2>\s*:\s*(\S+)", output)
    energy = re.findall(r"FINAL SINGLE POINT ENERGY\s+(\S+)", output)
    print(f"  S^2 {spin_squared[step] if spin_squared else 'pending'}")
    print(f"  Energy (Eh) {energy[step] if energy else 'pending'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("outputs", nargs="+", type=Path)
    parser.add_argument("--first", action="store_true")
    args = parser.parse_args()
    for path in args.outputs:
        summarize(path, 0 if args.first else -1)
