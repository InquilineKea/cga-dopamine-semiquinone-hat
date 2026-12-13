# Protonated dopamine semiquinone with 5-CQA carboxylate

ORCA 6.1.1 and Microsoft MPI ran on Windows. The aqueous GFN2-xTB/ALPB saddle, frequencies, two-way IRC and endpoint checks are complete. See [Results](RESULTS.md) for the energies, geometry comparison and DFT spin populations. The independent r2SCAN-3c/CPCM optimizations and queued validation have separate logs in this directory.

The complex is charge 0, multiplicity 2, 64 atoms. The seeds retain the archived ordering. Using 1-based indices, 5-CQA contributes atoms 1–42, including H39, and the ammonium semiquinone contributes atoms 43–64. The monitored distances are O22–H39 and O52–H39. ORCA atomic population output normally numbers atoms from zero. Track H39 individually and use fixed heavy-atom fragment groups when comparing reactant, TS, and product.

1. Check installation with a tiny unrestricted aqueous gradient and frequency job. Run endpoint optimizations and Hessians from the resulting geometries. Inspect geometry convergence, imaginary modes, both O–H distances, connectivity, SCF convergence, and spin before running the path.
2. Start NEB-TS from the distinct reoptimized minima. Identify and copy the actual optimized TS to `verified_ts.xyz`, and run its Hessian. Proceed if the TS converged and its single imaginary mode moves H39 between O22 and O52.
3. Run both IRC directions with the TS Hessian and the same method. Optimize the termini without constraints and compare their connectivity and conformations with the initial DFT minima. Track spin with same-level Mulliken and Löwdin single points on the endpoints, TS and representative IRC frames. Record ⟨S²⟩, examine convergence and compare alternate SCF guesses if localization is inconsistent. A move of net spin from dopamine to 5-CQA supports the proposed net transfer, subject to population scheme and model.
4. Report forward and reverse electronic barriers from the two validated bound minima. Keep any ZPE or approximate free-energy correction separate and give the reference state. Do not quote a barrier for the proposed reaction if the verified IRC connects other minima.

The DFT optimization inputs and the validated frequency and IRC sequence use the installed MPI runtime. See the [ORCA NEB-TS manual](https://www.faccts.de/docs/orca/6.1/manual/contents/structurereactivity/neb.html), [IRC manual](https://www.faccts.de/docs/orca/6.1/manual/contents/structurereactivity/irc.html), and [population analysis manual](https://www.faccts.de/docs/orca/6.1/manual/contents/spectroscopyproperties/population.html).

