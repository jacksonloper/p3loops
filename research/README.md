# Notes: algebra and natural geometry of non-crossing p3 loops

Working files from an exploration of how far a non-crossing loop can travel in
the unfolded plane, and whether there is a drawing of each loop that does not
depend on the choice of rhombus. Nothing here is used by the app.

## What was found

- **Loops as group elements.** With a base point, loops on the p3 orbifold are
  elements of a free group on two generators; the voltage is the image in p3
  (a³ = b³ = c³ = 1). Many loops share a voltage.
- **Non-crossing criterion.** A based loop can be drawn without crossing exactly
  when its word is a conjugate of a, b or ab. In exit-side letters (n↔e and s↔w
  inverse) the cyclic reduction is one of n, e, s, w, ns, sn, we, ew. Each such
  word has one tight drawing, which may need hairpin chords around the base
  point (`fg.py`, `fg2.py`, `fg5.py`, `draw.py`).
- **A drawing that does not depend on the rhombus.** Orbifold plus base point is
  a sphere with four marked points, i.e. a flat pillowcase. Non-crossing loops
  are straight segments of rational slope u/v there. The map to the plane is
  z(u) = ∫ ℘′(u)^(−1/3) du for the hexagonal lattice (`nat2.py`, `viewer/gen.py`).
- **Rolling-triangle model.** Stern–Brocot moves on the direction,
  L: (u,v) → (u,u+v), R: (u,v) → (u+v,v), act on the triangle of the three
  reachable centres by a flip: (x,y,w) → (x,w,x+w−y) or (w,y,y+w−x). Checked
  numerically for all move words up to length 6 (`roll.py`).
- **Reach is logarithmic in length.** In the model, displacement > d lattice
  steps forces fib(d+2) ≤ u+v. Proved in `lean/RollingTriangle.lean`
  (Lean 4.12.0, no Mathlib, no sorry; axioms propext and Quot.sound).
- **Extremal family.** Directions (F(k+1), F(k)), i.e. strictly alternating
  L, R moves; every second one is the previous with the cat map [[2,1],[1,1]]
  (braid σ₁σ₂⁻¹) applied. Reach grows about half a centre spacing per step.
- **Check against this repo's enumerator.** All 1,752 loops up to 92 chords have
  holonomy 120° or 240°, and record reaches first occur at chord counts
  3, 5, 8, 13, 21, 34, 55, 89 (`enumerate.mjs`, then `reach.py`).

## Not done

- The bridge from actual loops to the rolling-triangle model is not formalised.
- The flip rule is only checked numerically.
- Chord count = u+v is empirical (to 89); labels 144, 233, 377 in the viewer
  extrapolate it.
- Free-group words for the Fibonacci family were not written out.
- No dictionary between enumerator itineraries and lattice directions.

## Files

- `lean/RollingTriangle.lean` — `lean RollingTriangle.lean` compiles it.
- `scripts/enumerate.mjs N` — writes `loops.json` (run from `scripts/`);
  `reach.py` reads it. `nat2.py` writes `rows.pkl`, which `fib.py` reads.
  `far.py`, `fib.py`, `roll.py` import `nat2.py`. `user.py` unfolds one
  29-chord loop; `twist.py` draws the three-twist family of smooth domains.
  Python needs numpy and Pillow.
- `viewer/` — animated viewer of the Fibonacci family, 3 to 377 chords.
  `gen.py` regenerates `data.json`; serve the folder and open `index.html`.
