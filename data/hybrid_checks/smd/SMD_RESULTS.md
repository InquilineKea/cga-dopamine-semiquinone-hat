# SMD solvent check (wB97M-V/def2-SVP, SMD water) - 2026-12-14

Single points on the same geometries as the CPCM runs, each started from its CPCM orbitals.
All four SCFs converged, passed stability analysis, and stayed on the same electronic state
(fragment spin and charge within 0.02 e of CPCM).

| Species | SMD E (Eh) | CPCM E (Eh) | SMD - CPCM (kcal/mol) | <S2> (SMD) | spin CGA / DA | q(CGA) Hirshfeld |
|---|---|---|---|---|---|---|
| Reactant | -1811.773024165 | -1811.760345649 | -7.96 | 0.776 | 0.00 / 1.00 | -0.79 |
| TS, spin on CGA | -1811.749038010 | -1811.735294873 | -8.62 | 0.791 | 0.98 / 0.02 | -0.31 |
| TS, spin on DA | -1811.749165197 | -1811.734782995 | -9.02 | 0.768 | 0.01 / 0.99 | -1.17 |
| Product | -1811.770521316 | -1811.757176717 | -8.37 | 0.806 | 1.00 / 0.00 | -0.53 |

| kcal/mol | SMD | CPCM | gas |
|---|---|---|---|
| Barrier (lower TS) | 14.97 (DA-spin TS) | 15.72 (CGA-spin TS) | 14.81 |
| TS gap, DA-spin minus CGA-spin | -0.08 | +0.32 | - |
| DA-spin share of TS at 37 C | 53 % | 37 % | - |
| Reaction energy | +1.57 | +1.99 | - |

SMD CDS terms: 12.72 (re), 12.67 (both TS), 12.69 (pr) kcal/mol, so CDS moves the barrier by only -0.05;
the difference from CPCM is electrostatic (SMD radii).
Run: 4 cores, below-normal priority, 11:04-12:31 (87 min), peak ORCA memory 1.40 GB.
