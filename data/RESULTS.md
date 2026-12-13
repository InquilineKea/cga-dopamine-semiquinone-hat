# Aqueous hydrogen transfer in protonated 5-CQA–dopamine semiquinone pair

ORCA 6.1.1 with Microsoft MPI 10.1.3 ran locally on Windows. The model is a 64-atom bound complex of 5-CQA carboxylate and dopamine semiquinone with a protonated amine. Total charge is 0 and multiplicity is 2. Water is implicit. Atom labels below use one-based XYZ numbering.

## Transition state and intrinsic reaction coordinate

GFN2-xTB/ALPB(water) gives a first-order saddle, with sole imaginary frequency **−1420.98 cm⁻¹**. Displacing along this normal mode lengthens one O–H distance and shortens the other. The two O–H distances at the saddle are 1.2306 Å for O22–H39 and 1.2255 Å for O52–H39. The first attempted unconstrained search from the archived gas-phase scan peak reached the cycle limit. Relaxing the midpoint under an aqueous O52–H39 constraint, generating a Hessian, and releasing the constraint produced the converged saddle. An independent six-image NEB-TS calculation from the original aqueous endpoint seeds gave a saddle within 0.0033 kcal/mol, with an all-atom pairwise distance RMS difference of 0.0069 Å.

Both IRC legs converged. The forward leg returned hydrogen to O22 on 5-CQA. The backward leg put it on O52 on the dopamine-derived fragment. Unconstrained reoptimization of both endpoint geometries gave the entries below.

| State | O22–H39 (Å) | O52–H39 (Å) | Energy (Eh) |
| --- | ---: | ---: | ---: |
| Reactant-side IRC minimum | 0.98428 | 1.87251 | −113.375389271750 |
| Transition state | 1.23062 | 1.22549 | −113.366323816140 |
| Product-side IRC minimum | 1.76628 | 0.98679 | −113.374152438350 |

The forward barrier is **5.689 kcal/mol** and the reverse barrier is **4.913 kcal/mol**. The product is **0.776 kcal/mol above** the reactant. These are differences in the solvated GFN2-xTB model energies of the preassociated complex. Vibrational, conformational-population, and association free-energy terms are absent. The earlier Rowan constrained scan provided a starting geometry. The ORCA saddle, frequency and two IRC branches establish the local path at the xTB level.

## Comparison with the original minima

I independently reoptimized the original seeds and the IRC-derived structures with the same tighter xTB settings to compare their conformations. The four resulting endpoint Hessians each had 186 real vibrational modes. Their lowest frequencies were 13.10 and 14.15 cm⁻¹ for the original and IRC-derived reactant, and 15.00 and 15.75 cm⁻¹ for the corresponding products. All-atom pairwise distance RMS differences between each seed-derived and IRC-derived minimum were 0.067 Å for the reactant and 0.023 Å for the product. The energies within each comparison differed by 0.035 and 0.025 kcal/mol, respectively. Both IRC legs reach the expected hydrogen-bonding states and closely related minima. Exact conformer identity remains unresolved.

## DFT spin populations

The initial SCF evaluations used unrestricted r²SCAN-3c/CPCM(water) on the saved xTB endpoints and the aqueous midpoint used to start the saddle refinement. The midpoint differs from the converged xTB saddle by 0.011 Å in O22–H39 and 0.005 Å in O52–H39. The transferring H is tallied separately.

| Starting geometry | Scheme | 5-CQA | Dopamine-derived fragment | Transferring H | ⟨S²⟩ |
| --- | --- | ---: | ---: | ---: | ---: |
| Reactant | Mulliken | 0.00034 | 0.99931 | 0.00036 | 0.76875 |
| Reactant | Löwdin | 0.00441 | 0.99587 | −0.00028 | 0.76875 |
| Near saddle | Mulliken | 0.33612 | 0.67605 | −0.01217 | 0.75918 |
| Near saddle | Löwdin | 0.33219 | 0.66784 | −0.00004 | 0.75918 |
| Product | Mulliken | 0.99463 | 0.00535 | 0.00003 | 0.78279 |
| Product | Löwdin | 0.99019 | 0.00928 | 0.00053 | 0.78279 |

The radical character changes fragments as H changes its bonding partner, with the spin divided between fragments at the near-saddle geometry. The first fully converged DFT SCF gives a 7.17 kcal/mol energy difference between the original reactant seed and the near-saddle geometry. This fixed-geometry comparison is provisional. The DFT optimizations and conditional frequency and IRC jobs are still in progress. The validated barrier above uses GFN2-xTB/ALPB(water). This supports coupled proton and electron redistribution for the modeled pair. A population analysis samples a computed electronic state at a fixed geometry. It cannot establish time ordering, independently exclude a competing mechanism, or determine an experimental rate.

## Reproducibility

- [Converged xTB saddle optimization](xtb_path/07_midpoint_retry.out)
- [Independent NEB-TS](xtb_path/02_xtb_neb.out)
- [Saddle vibrational analysis](xtb_path/03b_xtb_external_freq.out)
- [Two-way IRC output](xtb_path/04b_xtb_irc.out) and [full XYZ trajectory](xtb_path/04b_xtb_irc_IRC_Full_trj.xyz)
- [Forward endpoint optimization](xtb_path/09_forward_reopt.out) and [backward endpoint optimization](xtb_path/10_backward_reopt.out)
- The four endpoint spectra are in `xtb_path/endpoint_comparison` under each geometry's `freq` directory.
- [Reactant DFT log](01_reactant_opt.out), [product DFT log](02_product_opt.out), and [DFT saddle refinement](08_dft_opt_ts.out)
- [DFT continuation script](continue_dft.ps1) queues frequency analysis and the IRC subject to convergence and mode checks.

