# Interactive workflow page

[`index.html`](index.html) is a single self-contained page (served by GitHub Pages at `workflow/`):

- a rotatable 3D view of the 64-atom complex that follows the r²SCAN-3c IRC, with the TS imaginary mode animated from the r²SCAN-3c Hessian;
- the energy profile, with ωB97M-V single points at the reactant, TS and product, the best-estimate barrier range (about +10 to +16 kcal/mol) and a switch back to the original r²SCAN-3c curve and its barrier-top curvature;
- the exact-exchange ladder, density-corrected DFT, SMD and NEVPT2 checks, the TS spin picture, the free-energy breakdown, workflow stages and caveats.

All numbers are the ones in the main [README](../README.md) and [`data/hybrid_checks/analysis_final.txt`](../data/hybrid_checks/analysis_final.txt).

## Rebuilding

`src/` holds the template and the scripts that made its data. Paths are those of the original Windows machine; pass your own.

| File | What it does |
|---|---|
| `extract_irc.py <orca dir> irc_path.json` | Joins the IRC trajectories, end-point optimizations and TS into one aligned path with energies, O–H distances and fragment spins |
| `hess_mode.py <orca dir> irc_path.json` | Diagonalizes the mass-weighted TS Hessian; adds the imaginary mode, its curvature and the mass-weighted arc length to `irc_path.json` |
| `hybrid_numbers.py <hybrid_checks dir> hybrid.json` | Collects the ωB97M-V and functional-ladder single points from `analysis_final.txt` |
| `orbmol_scores.py` | Scores the r²SCAN-3c structures and IRC with the OrbMol machine-learning potential (gas phase); results in `orbmol_results.json` |

Then substitute the two data files into the template:

```python
t = open("src/page.src.html", encoding="utf-8").read()
t = t.replace("/*DATA*/", open("src/irc_path.json", encoding="utf-8").read())
t = t.replace("/*HYB*/", open("src/hybrid.json", encoding="utf-8").read())
open("index.html", "w", encoding="utf-8").write(t)
```
