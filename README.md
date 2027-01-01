# One Hydrogen Jump

**Chlorogenic acid → dopamine semiquinone hydrogen transfer (ORCA 6.1.1)**

Computational data for one elementary reaction: 5-O-caffeoylquinic acid (chlorogenic acid, carboxylate form) transferring a catechol hydrogen to a protonated (ammonium) dopamine o-semiquinone, in implicit water. Geometries, frequencies and the reaction path are r²SCAN-3c. The barrier was then re-checked with hybrid DFT, density-corrected DFT and multireference (CASSCF/NEVPT2) single points: see [Barrier re-check](#barrier-re-check-december-14).

**These are computational model results, not measurements.** Read the [caveats](#caveats) before using the numbers.

- **Interactive 3D explorer** of the methods, basis sets, jobs and assumptions: [`index.html`](index.html), served by GitHub Pages.
- **[Four IRC trajectories in 3D](https://inquilinekea.github.io/cga-dopamine-semiquinone-hat/irc-comparisons/):** 200 archived frames across aqueous DFT/xTB and two gas-model paths; includes failed microstate and independent-curvature checks.
- **[3D Hessian and IRC explorer](https://inquilinekea.github.io/cga-dopamine-semiquinone-hat/irc-hessian/):** actual TS Hessian, frequency spectrum, mode displacement, local two-mode quadratic surface, and both saved reaction-path branches. The surface is a local approximation, not additional QM calculations.
- **Interactive workflow page:** the H moving along the IRC, the TS vibration, the barrier re-check and the workflow stages: [`workflow/`](workflow/) ([live](https://inquilinekea.github.io/cga-dopamine-semiquinone-hat/workflow/)).
- **Vitrify fixed-coordinate crosscheck and failed gas continuation (Dec 31):** [Report and exact archived scientific data](https://inquilinekea.github.io/cga-dopamine-semiquinone-hat/vitrify-crosscheck/). The fixed gas rise is about 15 kcal/mol; a separate gas search fails the intended endpoint connectivity check.
- **Leukoaminochrome redox report:** [Interactive report and data](https://inquilinekea.github.io/cga-dopamine-semiquinone-hat/leukoaminochrome/).
- **Write-ups:** [Update 01](https://nqo1.wordpress.com/2026/12/13/dopamine-detoxome-chlorogenic-acid-transition-state-melatonin-metabolites/) and [Update 02](https://nqo1.wordpress.com/2026/12/13/dopamine-detoxome-update-02-chlorogenic-acid-validated-hessians-restart-kit/) on the NQO1 Research Notebook.

## Barrier re-check (December 14)

**Short version: r²SCAN-3c's +6.8 kcal/mol electronic barrier is too low. A provisional working electronic barrier is about +15 kcal/mol, with a method-based working range of +10 to +16; applying the original approximate thermal correction suggests a free-energy barrier about +8 to +13.5 kcal/mol at 37 °C. This is not a calibrated uncertainty interval.** In a pre-formed complex that is still a fast step: roughly 0.5 ms to tens of ns. The reaction energy (+1.3 to +2.0 kcal/mol) hardly changes with method.

All energies below are electronic, kcal/mol, single points on the r²SCAN-3c geometries in CPCM water unless noted. Inputs, outputs and analysis scripts are in [`data/hybrid_checks/`](data/hybrid_checks/); the full table is [`analysis_final.txt`](data/hybrid_checks/analysis_final.txt).

| Method | Barrier | Reaction energy | Notes |
|---|---|---|---|
| r²SCAN-3c (original) | +6.8 | +1.5 | Geometry level |
| ωB97M-V/def2-TZVPPD (ORCA) | **+15.6** | — | TS wavefunction stable at this basis; ΔG‡ ≈ +13.5 with r²SCAN-3c thermal terms |
| ωB97M-V/def2-SVP (ORCA) | +15.7 | +2.0 | Basis barely matters (15.7 vs 15.6) |
| ωB97M-V/def2-SVP, SMD water (ORCA) | +15.0 | +1.6 | Second solvent model; see [SMD check](data/hybrid_checks/smd/SMD_RESULTS.md) |
| r²SCAN on the ROHF density | +14.7 | +1.7 | Density-corrected DFT |
| r²SCAN on the ωB97M-V density | +12.4 | +1.8 | Density-corrected DFT |
| SA-CASSCF(3,2)/QD-NEVPT2/def2-SVP | +9.9 | — | Minimal active space: a diagnostic, not a benchmark |
| ωB97M-V/def2-TZVPPD (Rowan) | +21.6 | +1.4 | Suspected solvent-treatment outlier (below) |

**Exact-exchange ladder** (def2-SVP; TS spin shown as chlorogenic acid / dopamine):

| Functional | Exact exchange | Barrier | TS spin |
|---|---|---|---|
| r²SCAN | 0% | +6.4 | 0.48 / 0.52 |
| r²SCANh / TPSSh | 10% | +9.1 / +8.9 | 0.48 / 0.52 |
| r²SCAN0 / PBE0 | 25% | +13.1 / +11.7 | 0.58 / 0.42, 0.48 / 0.52 |
| r²SCAN50 / M06-2X | 50–54% | +15.7 / +14.3 | 0.97 / 0.03, 0.95 / 0.05 |
| ωB97M-V | range-separated | +15.7 | 0.97 / 0.03 |

What the checks show:

- **The low r²SCAN-3c barrier is mostly a density error.** Evaluating the *same* r²SCAN functional on a better-localized density (ROHF or ωB97M-V) raises the barrier from 6.4 to 12.4–14.7. In density-corrected-DFT terms, this reaction is density-sensitive. (r²SCAN on the UHF density gives 9.2, but UHF is badly spin-contaminated here, ⟨S²⟩ ≈ 2, and gives the wrong sign for the reaction energy, so it is not used.)
- **The transition state shows evidence of mixing between two electronic configurations.** One has the unpaired electron on chlorogenic acid, the other on dopamine. ωB97M-V finds both as separate stable solutions 0.3 kcal/mol apart in CPCM; in SMD water the order flips and they are 0.08 kcal/mol apart (53 : 47 at 37 °C), so at the DFT level the two are effectively tied. CASSCF puts them 0.31 eV apart with a 53 : 47 mixed ground state, and QD-NEVPT2 puts them 5.7 kcal/mol apart. So r²SCAN's shared spin at the TS is qualitatively right. Hybrids localize the spin on one ring, and that broken-symmetry picture misses the mixing energy, which tends to push their barriers too high. **Spin localization with more exact exchange is therefore not evidence of a better answer here.**
- **No hysteresis.** Sweeping exact exchange up and down, each step starting from the last one's orbitals, gives the same solution at every rung. The spin moves onto chlorogenic acid gradually between 25% and 50% exact exchange.
- **The charge shared between the two molecules is real.** At contact, about 0.3 e (Mulliken) to 0.5 e (Hirshfeld) is shared; moving dopamine 2 or 5 Å away restores exactly −1.00 on chlorogenic acid. r²SCAN and ωB97M-V agree to 0.01 e, so this is not a delocalization artifact.
- **Solvent treatment is the leading suspect in the Rowan–ORCA discrepancy.** At def2-SVP the gas-phase barriers are 14.80 (Rowan) and 14.81 (ORCA); ORCA CPCM water gives 15.72 (+0.91 relative to gas) and SMD water 14.97 (+0.16). All four SMD SCFs converged and passed stability analysis. SMD's non-electrostatic terms change the barrier by only −0.05 kcal/mol relative to CPCM, so the SMD–CPCM difference is predominantly electrostatic ([SMD check](data/hybrid_checks/smd/SMD_RESULTS.md)). At def2-TZVPPD the aqueous Rowan–ORCA difference is approximately 6.0 kcal/mol (21.6 vs 15.6). This favors the ORCA-scale continuum result for the tested structures but does not establish which solvent implementation is physically correct: both continuum models can share errors, and matched cavity/radii, energy terms and electronic solutions still need auditing. Explicit hydration is untested.
- **Other checks:** quartet states are 60–68 kcal/mol higher, and every TS starting guess tried (fresh, r²SCAN-3c reactant, TS and product orbitals) converged to one of the two solutions above.

**For screening other polyphenols and quinones:** r²SCAN-3c is fine for geometries and frequencies, but its barriers for these radical hydrogen transfers can be 6–9 kcal/mol too low. A cheap safeguard is to rescore hits with r²SCAN on an ROHF density (one extra single-iteration job per structure) or with ωB97M-V single points. A pathway can be chemically legitimate but kinetically uncompetitive, so compare rates with competing semiquinone reactions before drawing conclusions.

## Barrier adjudication and validation plan (December 31)

The working estimate of about +15 kcal/mol is favored over the Rowan aqueous +21.6 result by the closely agreeing ORCA solvent treatments, alternative density calculations and the multireference diagnostic. The original +6.8 is likely too low, but localized hybrid solutions may also miss stabilization from electronic-state mixing. The range +10 to +16 is a provisional method-based synthesis for one pre-associated conformer, not a statistical interval or a guaranteed bound. The gas/water comparisons have different basis-set contexts; do not subtract the SVP gas result from the TZVPPD Rowan result as a matched solvent correction. The exact Rowan solvent discrepancy remains unresolved.

Priorities (proposed, not completed):

1. **Explicit hydration:** sample multiple arrangements of 2–4 waters near O22, O52 and charged groups, reoptimize representative reactant/TS/product pathways at matched water counts and reference states within cluster–continuum water, and test sensitivity as hydration increases. Determine whether local hydrogen bonds and solvent rearrangement change the barrier instead of assuming either continuum result is correct.
2. **Larger active-space multireference benchmark:** include transferring O–H σ/σ* and donor/acceptor radical orbitals, track both electronic roots and natural occupations along the path, and include dynamic correlation (e.g. NEVPT2).
3. **Conditional DLPNO-CCSD(T):** test appropriate open-shell references, PNO/basis convergence and single-reference diagnostics, and compare with multireference results before assigning benchmark status.
4. **Hybrid geometry validation:** reoptimize minima and saddle, check the imaginary mode and both IRC branches; sample other bound conformers and compare matching solvent/reference settings. Separate geometry effects from fixed-geometry single-point corrections.

The 37 °C free-energy estimate assumes the original thermal terms transfer to the higher-level energies. A 6 kcal/mol *free-energy* difference would imply about 17,000-fold different transition-state-theory rates at 310 K if other factors were identical; the reported Rowan–ORCA discrepancy is an electronic-energy difference, not a measured kinetic effect. Association, conformational populations, competing channels and protonation states must be considered before extrapolating to solution or biology.

See the [project page assessment](https://inquilinekea.github.io/cga-dopamine-semiquinone-hat/#barrier-adjudication).

## Model

| | |
|---|---|
| Program | ORCA 6.1.1 (Windows, MS-MPI) |
| Method | UKS r²SCAN-3c (r²SCAN + def2-mTZVPP + D4 + gCP), CPCM(Water), TightSCF |
| System | 64-atom pre-associated complex, charge 0, doublet |
| Atoms (1-based) | 5-CQA = 1–42, dopamine semiquinone = 43–64; donor O22, transferring H39, acceptor O52 |
| Atoms (ORCA 0-based) | O21, H38, O51; `TS_Mode { B 38 51 }`, `TS_Active_Atoms { 21 38 51 }` |

## r²SCAN-3c results

The original geometry-level numbers, relative to the reactant complex, kcal/mol. The barrier is superseded by the [re-check](#barrier-re-check-december-14); the path, Hessians and isotope-effect analysis still stand.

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
- **Functional.** Checked: see [Barrier re-check](#barrier-re-check-december-14). r²SCAN-3c's barrier is about 4–9 kcal/mol too low, mostly from density-driven delocalization error. The best estimate still spans about 6 kcal/mol, because hybrids and the minimal-active-space NEVPT2 bracket it from opposite sides.
- **Solvent model.** The large-basis Rowan–ORCA water-model barrier differs by about 6 kcal/mol; ORCA's SMD and CPCM agree within 0.8 kcal/mol at SVP. Rowan looks like an outlier, but shared continuum-model errors and unmatched solvent settings cannot be excluded.
- **Sign of ΔG.** +1.8 kcal/mol is small enough that a better method, explicit water or another conformer could flip it.
- **Implicit solvent.** CPCM has no explicit hydrogen bonds to O22 or O52.
- **One conformer, pre-associated complex.** The barrier is measured within the complex. It says nothing about encounter rates, concentrations or standard-state corrections.
- **Protonation states** were chosen for about pH 7.4; other microstates were not computed.
- **Tunneling.** Only a Wigner estimate was made (about 2.7× at 37 °C). Eckart or small-curvature corrections are usually larger for a mode this size.
- **Thermochemistry.** Rigid-rotor / quasi-RRHO for a floppy complex: a few tenths of a kcal/mol.
- **Convergence.** The final TS search and the end-point optimizations used ORCA's standard (not TightOpt) criteria.
- **Biology.** One feasible barrier does not show neuroprotection. Concentrations, competing reductants and the fate of the new radical decide that. Nothing here is a supplementation recommendation.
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
- `data/`: all ORCA inputs, outputs, geometries, trajectories and Hessians (about 75 MB).
  - `data/hybrid_checks/`: the December 14 barrier re-check. `full/` holds the def2-TZVPPD runs; `ladder/`, `screen/`, `dc/`, `sep/`, `cas/` and `smd/` hold the def2-SVP exchange ladder, solution screen, density-corrected and Hartree–Fock jobs, separation tests, CASSCF/NEVPT2 and the SMD water check; `rowan/` holds the Rowan job records and results. `make_queue.py` writes every input and `analyze_solutions.py` produces `analysis_final.txt`. This covers the GFN2-xTB path stage (`data/xtb_path/`), the DFT optimizations, the TS search and restart, frequencies, IRCs and end points.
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
