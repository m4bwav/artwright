## [2026-11-28] add | aw.py sheet --order similar (0.11.0)

harvestwright: qm-rasterfairy https://github.com/Quasimondo/RasterFairy tier - 2026-11-28

- Neighbour distance (mean feature distance of right and down neighbours) on the evaluator's sets: 36 root PNGs seed 1
  3.78 -> 2.82 (-25%), seed 2 4.44 -> 2.77 (-38%), 49 subfolder PNGs seed 3 4.54 -> 3.35 (-26%), 16 root seed 9
  4.58 -> 3.81 (-17%). Held-out 25 subfolder PNGs seed 41: 4.73 -> 3.42 (-28%).
- Equal-variance data gives a degenerate projection: numpy and power iteration then pick different rotations.
  Sign is fixed by "later inputs lean positive"; on non-degenerate data both routes agree to 1e-9.
- Dead end: power iteration started from a ramp vector (1 + 0.01 i) on the 4x4 swatch test converged inside the
  degenerate plane and left a zero second component, so the stdlib-only CI run sorted worse than input order. Fix:
  seeded random start per component and re-orthogonalising against found components each step.
