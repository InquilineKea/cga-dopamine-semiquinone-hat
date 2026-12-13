# Chlorogenic acid → dopamine semiquinone hydrogen transfer (r²SCAN-3c, ORCA 6.1.1)

Computational data for one elementary reaction: 5-O-caffeoylquinic acid (chlorogenic acid, carboxylate form) transferring a catechol hydrogen to a protonated (ammonium) dopamine o-semiquinone, in implicit water. All validation jobs are complete: transition-state search, frequencies, both IRC directions and end-point re-optimizations.

**These are computational model results, not measurements.** Read the [caveats](#caveats) before using the numbers.

- **Interactive 3D explorer** of the methods, basis sets, jobs and assumptions: [`index.html`](index.html), served by GitHub Pages.
- **Write-ups:** [Update 01](https://nqo1.wordpress.com/2026/12/13/dopamine-detoxome-chlorogenic-acid-transition-state-melatonin-metabolites/) and [Update 02](https://nqo1.wordpress.com/2026/12/13/dopamine-detoxome-update-02-chlorogenic-acid-validated-hessians-restart-kit/) on the NQO1 Research Notebook.

## Model

| | |
|---|---|
| Program | ORCA 6.1.1 (Windows, MS-MPI) |
| Method | UKS r²SCAN-3c (r²SCAN + def2-mTZVPP + D4 + gCP), CPCM(Water), TightSCF |
| System | 64-atom pre-associated complex, charge 0, doublet |
| Atoms (1-based) | 5-CQA = 1–42, dopamine semiquinone = 43–64; donor O22, transferring H39, acceptor O52 |
| Atoms (ORCA 0-based) | O21, H38, O51; `TS_Mode { B 38 51 }`, `TS_Active_Atoms { 21 38 51 }` |

## Results

Relative to the reactant complex, kcal/mol:

| Quantity | 25 °C (298.15 K) | 37 °C (310.15 K) |
|---|---|---|
| Electronic barrier ΔE‡ | +6.77 | +6.77 |
| Enthalpy barrier ΔH‡ | +3.41 | +3.39 |
| **Free-energy barrier ΔG‡** | **+4.55** | **+4.59** |
| Electronic reaction energy ΔE | +1.52 | +1.52 |
| **Reaction free energy ΔG** | **+1.78** | **+1.79** |
| Reverse free-energy barrier | +2.77 | +2.80 |

- **TS:** exactly one imaginary mode, −1391 cm⁻¹; O22–H39 1.226 Å, H39–O52 1.172 Å, O22–O52 2.398 Å.
- **⟨S²⟩** (ideal 0.75): reactant 0.769, TS 0.761, product 0.785.
- **Validation:** the forward IRC ends with H39 on O22 (reactant side) and the backward IRC with H39 on O52 (product side). Re-optimizing both end points reproduces the independently optimized reactant and product complexes to within 0.01 and 0.03 kcal/mol.
- **The 37 °C values** come from [`data/thermo_at_T.py`](data/thermo_at_T.py), which reuses the existing Hessians with ORCA's own settings. It reproduces every term of ORCA's 25 °C output to within 0.004 kcal/mol ([`data/thermo_310K_results.txt`](data/thermo_310K_results.txt)).

### What the Hessians show

| Barrier breakdown (25 °C) | kcal/mol |
|---|---|
| Electronic barrier | +6.8 |
| Zero-point energy lost (the 3321 cm⁻¹ O22–H39 stretch becomes the transfer mode) | −2.8 |
| Thermal vibrational energy | −0.5 |
| Enthalpy barrier ΔH‡ | +3.4 |
| Entropy cost (O···O tightens from 2.75 to 2.40 Å; ΔS‡ ≈ −3.8 cal mol⁻¹ K⁻¹) | +1.1 |
| Free-energy barrier ΔG‡ | +4.6 |

- The reactant O–H stretch is 400–500 cm⁻¹ below the free O–H stretches in the same molecule, so there is a fairly strong O22–H···O52 hydrogen bond.
- About 77% of the imaginary mode's kinetic energy is in H39 itself.
- 13 modes lie below 100 cm⁻¹: loose intermolecular motions, treated by ORCA with Grimme's quasi-RRHO.
- **Predicted primary H/D kinetic isotope effect at 37 °C:** about 4.4 from transition-state theory and about 6.0 with a Wigner tunneling correction. It comes from re-diagonalizing the Hessians with H39 given deuterium's mass. The imaginary mode shifts from −1391 to −1068 cm⁻¹.

## Caveats

- **Temperature.** ORCA's default is 25 °C; brain temperature is about 37–38 °C. Recomputed at 310–311 K, the numbers move by at most 0.05 kcal/mol, so temperature is a negligible error source here.
- **Functional.** r²SCAN-3c has no exact exchange. Self-interaction error tends to make barriers for stretched, half-transferred hydrogens too low, plausibly by several kcal/mol. Hybrid (ωB97M-V) and DLPNO-CCSD(T) single points on these geometries are the key next check.
- **Sign of ΔG.** +1.8 kcal/mol is small enough that a better method, explicit water or another conformer could flip it.
- **Implicit solvent.** CPCM has no explicit hydrogen bonds to O22 or O52.
- **One conformer, pre-associated complex.** The barrier is measured within the complex. It says nothing about encounter rates, concentrations or standard-state corrections.
- **Protonation states** were chosen for about pH 7.4; other microstates were not computed.
- **Tunneling.** Only a Wigner estimate was made (about 2.7× at 37 °C). Eckart or small-curvature corrections are usually larger for a mode this size.
- **Thermochemistry.** Rigid-rotor / quasi-RRHO for a floppy complex: a few tenths of a kcal/mol.
- **Convergence.** The final TS search and the end-point optimizations used ORCA's standard (not TightOpt) criteria.
- **Biology.** One low barrier does not show neuroprotection. Concentrations, competing reductants and the fate of the new radical decide that. Nothing here is a supplementation recommendation.
- Analysis was prepared with AI assistance from the ORCA outputs and has not been peer-reviewed.

## Restart kit

All paths are under `data/`.

| File | What it is | Reuse it for |
|---|---|---|
| `dft_saddle_restart.xyz` | Converged TS geometry | High-level single points; starting TS for related donors or acceptors |
| `dft_endpoint_restart/reactant_standard_opt.xyz`, `product_standard_opt.xyz` | Converged minima | Single points; reference minima |
| `dft_saddle_final_freq.hess` | Exact TS Hessian | `InHess read` for TS searches on analogues; tunneling; isotope effects (`orca_vib`) |
| `dft_endpoint_restart/reactant_freq.hess`, `product_freq.hess` | Exact minimum Hessians | Thermochemistry at any temperature; isotope effects |
| `thermo_at_T.py` | Pure-Python thermochemistry at any temperature, self-checked against ORCA at 25 °C | `python thermo_at_T.py 310.15` (run inside `data/`) |
| `dft_irc_forward_IRC_F_trj.xyz`, `dft_irc_backward_IRC_B_trj.xyz` | IRC trajectories | Single points along the path; Eckart barrier shape |
| `*.inp`, `follow_dft_validation.ps1` | Exact inputs and the job-chain watcher | Re-running the chain (set the ORCA path first) |
| `*.out` | Full ORCA logs | Audit trail |

**Lesson for the next system:** start TS searches from an exact DFT Hessian, not an xTB one. The first search (`08_dft_opt_ts`, xTB Hessian) ran 70 cycles in about 6 hours without converging. The restart from a DFT Hessian converged in 24 cycles (about 70 minutes).

## Contents

- `index.html`: the 3D explorer. It loads Three.js r128 from jsDelivr, so it needs an internet connection.
- `data/`: all ORCA inputs, outputs, geometries, trajectories and Hessians (about 59 MB). This covers the GFN2-xTB path stage (`data/xtb_path/`), the DFT optimizations, the TS search and restart, frequencies, IRCs and end points.
  - `data/README.md` and `data/RESULTS.md` are the original working notes from the xTB stage, including the r²SCAN-3c spin-population analysis. They predate the finished DFT validation.
- **Not included:**
  - wavefunctions (`*.gbw`, about 14 MB each);
  - regenerable densities and ORCA scratch files;
  - local machine logs;
  - the ORCA program itself (download it from [FACCTs](https://www.faccts.de/orca/) under its own licence).
- **Placeholders.** Machine-specific paths and host names in the outputs were replaced with `<project>`, `<orca_dir>`, `<home>` and `<host>`. Nothing else in the outputs was changed.

## Licence

- Data, figures and text: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Code (`*.py`, `*.ps1`, `index.html` scripts): MIT, see [`LICENSE`](LICENSE).
