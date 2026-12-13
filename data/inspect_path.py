"""Summarize the mapped H-transfer coordinate in ORCA XYZ and Hessian files."""
import argparse
import math
from pathlib import Path

DONOR, HYDROGEN, ACCEPTOR = 21, 38, 51


def frames(path):
    lines = path.read_text().splitlines()
    start = 0
    while start < len(lines):
        if not lines[start].strip():
            start += 1
            continue
        count = int(lines[start])
        if count != 64 or start + count + 2 > len(lines):
            break
        yield [
            tuple(map(float, line.split()[1:4]))
            for line in lines[start + 2 : start + count + 2]
        ]
        start += count + 2


def distances(coords):
    return tuple(
        math.dist(coords[left], coords[right])
        for left, right in ((DONOR, HYDROGEN), (HYDROGEN, ACCEPTOR), (DONOR, ACCEPTOR))
    )


def inspect_hessian(path, coords):
    sections = path.read_text().split("$")
    frequencies = next(s.splitlines()[2:] for s in sections if s.startswith("vibrational_frequencies"))
    modes = next(s.splitlines()[2:] for s in sections if s.startswith("normal_modes"))
    imaginary = [(int(row.split()[0]), float(row.split()[1])) for row in frequencies if row.strip() and float(row.split()[1]) < -5]
    print("Imaginary modes < -5 cm^-1:", imaginary)
    for index, _ in imaginary:
        column = None
        vector = []
        for line in modes:
            tokens = line.split()
            if not tokens:
                continue
            if all(token.isdigit() for token in tokens):
                columns = [int(token) for token in tokens]
                if index in columns:
                    column = columns.index(index) + 1
                elif column is not None:
                    break
            elif column is not None:
                vector.append(float(tokens[column]))
        if len(vector) != 3 * len(coords):
            continue
        distortions = []
        for direction in (-1, 1):
            displaced = [
                tuple(value + direction * 0.1 * vector[3 * atom + axis] for axis, value in enumerate(point))
                for atom, point in enumerate(coords)
            ]
            distortions.append(distances(displaced))
        print(f"Mode {index}, displaced D-H / H-A / D-A (angstrom): {distortions}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("xyz", type=Path)
    parser.add_argument("--hess", type=Path)
    parser.add_argument("--reference", type=Path)
    args = parser.parse_args()
    geometries = list(frames(args.xyz))
    for index, geometry in enumerate(geometries):
        print(index, " ".join(f"{d:.5f}" for d in distances(geometry)))
    if args.hess:
        inspect_hessian(args.hess, geometries[-1])

    if args.reference:
        reference = list(frames(args.reference))[-1]
        geometry = geometries[-1]
        differences = [
            math.dist(geometry[i], geometry[j]) - math.dist(reference[i], reference[j])
            for i in range(len(geometry))
            for j in range(i)
        ]
        rms = math.sqrt(sum(delta**2 for delta in differences) / len(differences))
        print(f"All-atom pairwise distance RMS difference: {rms:.6f} angstrom")
        print(f"Largest pairwise distance deviation: {max(map(abs, differences)):.6f} angstrom")
