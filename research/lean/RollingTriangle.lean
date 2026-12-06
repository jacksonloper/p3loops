/-!
# Translation versus path length for non-crossing p3 loops: the rolling-triangle bound

STATUS: compiles with Lean 4.12.0, no Mathlib, no `sorry`.

## What is modelled

A cut "tripod" from a base point to one rotation centre of each kind is described by
* the three end centres, as points of the triangular lattice of all rotation centres
  (coordinates `(a, b)` meaning `a + b·ζ`, `ζ = e^{iπ/3}`, in units of the nearest-centre
  spacing), and
* a pair of positive integers `(u, v)`: the lattice direction of two of its legs on the
  flat pillowcase. `u + v` is, up to a constant factor, the number of times the legs cross
  a fixed reference domain, i.e. the path length.

Moving to a neighbouring tripod (one Stern–Brocot step, `L` or `R`) does two things:
* `(u, v) ↦ (u, u + v)` or `(u + v, v)`;
* the triangle of end centres is flipped over one of its edges: `(x, y, w) ↦ (x, w, x + w - y)`
  or `(w, y, y + w - x)`.

Inside a run of equal moves the triangle rolls around one fixed vertex, so it stays within
one lattice step of that vertex. The pivot only moves when the move changes, and the number
of such changes is at most logarithmic in `u + v` (Fibonacci growth).

## What is proved here

`translation_vs_length`: if after a word of moves some end centre is more than `d` lattice
steps from where the first one started, then `fib (d + 2) ≤ u + v`.

## What is NOT proved here

That non-crossing loops on the p3 orbifold are described by this model: the correspondence
with lattice directions, the flip rule for the end centres, and the comparison between
`u + v` and the number of chords. The flip rule was checked numerically (126 words) against
an explicit conformal map; the other two are standard facts about arcs on a four-times
punctured sphere and were not checked.
-/

namespace Rolling

/-! ### Fibonacci numbers -/

def fib : Nat → Nat
  | 0 => 0
  | 1 => 1
  | (n + 2) => fib n + fib (n + 1)

theorem fib_add_two (n : Nat) : fib (n + 2) = fib n + fib (n + 1) := rfl

theorem fib_le_succ : ∀ n : Nat, fib n ≤ fib (n + 1)
  | 0 => Nat.zero_le _
  | n + 1 => by
    show fib (n + 1) ≤ fib n + fib (n + 1)
    exact Nat.le_add_left _ _

theorem fib_mono {a b : Nat} (h : a ≤ b) : fib a ≤ fib b := by
  induction h with
  | refl => exact Nat.le_refl _
  | step _ ih => exact Nat.le_trans ih (fib_le_succ _)

/-! ### Moves and words -/

inductive Move where
  | L
  | R

/-- Number of times the move changes along `last :: W`. -/
def changes : Move → List Move → Nat
  | _, [] => 0
  | .L, .L :: t => changes .L t
  | .R, .R :: t => changes .R t
  | .L, .R :: t => changes .R t + 1
  | .R, .L :: t => changes .L t + 1

/-- Number of maximal runs of equal moves. -/
def blocks : List Move → Nat
  | [] => 0
  | m :: t => changes m t + 1

/-! ### The triangle of end centres -/

/-- Three lattice points `x`, `y`, `w`, each with two integer coordinates. -/
structure Tri where
  x1 : Int
  x2 : Int
  y1 : Int
  y2 : Int
  w1 : Int
  w2 : Int

/-- Flip the triangle over an edge. `L` keeps `x`, `R` keeps `y`. -/
def stepT : Move → Tri → Tri
  | .L, ⟨x1, x2, y1, y2, w1, w2⟩ => ⟨x1, x2, w1, w2, x1 + w1 - y1, x2 + w2 - y2⟩
  | .R, ⟨x1, x2, y1, y2, w1, w2⟩ => ⟨w1, w2, y1, y2, y1 + w1 - x1, y2 + w2 - x2⟩

def runT : List Move → Tri → Tri
  | [], T => T
  | m :: t, T => runT t (stepT m T)

/-- `(a1, a2)` is within `k` steps of `(b1, b2)` in the triangular lattice. -/
def near (k : Nat) (a1 a2 b1 b2 : Int) : Prop :=
  -(k : Int) ≤ a1 - b1 ∧ a1 - b1 ≤ k ∧
  -(k : Int) ≤ a2 - b2 ∧ a2 - b2 ≤ k ∧
  -(k : Int) ≤ (a1 - b1) + (a2 - b2) ∧ (a1 - b1) + (a2 - b2) ≤ k

/-- The three vertices are pairwise within one step (an elementary triangle). -/
def Elem (T : Tri) : Prop :=
  near 1 T.x1 T.x2 T.y1 T.y2 ∧ near 1 T.y1 T.y2 T.w1 T.w2 ∧ near 1 T.x1 T.x2 T.w1 T.w2

/-- All three vertices are within `k` steps of `(o1, o2)`. -/
def AllNear (k : Nat) (T : Tri) (o1 o2 : Int) : Prop :=
  near k T.x1 T.x2 o1 o2 ∧ near k T.y1 T.y2 o1 o2 ∧ near k T.w1 T.w2 o1 o2

/-- The vertex kept fixed by the last move is within `c` steps of `(o1, o2)`. -/
def PivNear (last : Move) (c : Nat) (T : Tri) (o1 o2 : Int) : Prop :=
  match last with
  | .L => near c T.x1 T.x2 o1 o2
  | .R => near c T.y1 T.y2 o1 o2

theorem AllNear_mono {k k' : Nat} {T : Tri} {o1 o2 : Int} (h : k ≤ k')
    (hn : AllNear k T o1 o2) : AllNear k' T o1 o2 := by
  rcases T with ⟨x1, x2, y1, y2, w1, w2⟩
  simp only [AllNear, near] at *
  (repeat' apply And.intro) <;> omega

/-- Rolling keeps every vertex within (pivot distance + number of move changes + 1). -/
theorem run_near (W : List Move) :
    ∀ (last : Move) (T : Tri) (c k : Nat) (o1 o2 : Int),
      Elem T → PivNear last c T o1 o2 → c + changes last W + 1 ≤ k →
      AllNear k (runT W T) o1 o2 := by
  induction W with
  | nil =>
    intro last T c k o1 o2 hE hP hk
    rcases T with ⟨x1, x2, y1, y2, w1, w2⟩
    cases last <;> simp only [runT, changes, AllNear, near, Elem, PivNear] at * <;>
      (repeat' apply And.intro) <;> omega
  | cons m t ih =>
    intro last T c k o1 o2 hE hP hk
    rcases T with ⟨x1, x2, y1, y2, w1, w2⟩
    cases last <;> cases m <;> simp only [runT, stepT, changes] at hk ⊢
    · refine ih Move.L _ c k o1 o2 ?_ ?_ ?_ <;>
        ((try simp only [Elem, PivNear, near] at *) <;> (repeat' apply And.intro) <;> omega)
    · refine ih Move.R _ (c + 1) k o1 o2 ?_ ?_ ?_ <;>
        ((try simp only [Elem, PivNear, near] at *) <;> (repeat' apply And.intro) <;> omega)
    · refine ih Move.L _ (c + 1) k o1 o2 ?_ ?_ ?_ <;>
        ((try simp only [Elem, PivNear, near] at *) <;> (repeat' apply And.intro) <;> omega)
    · refine ih Move.R _ c k o1 o2 ?_ ?_ ?_ <;>
        ((try simp only [Elem, PivNear, near] at *) <;> (repeat' apply And.intro) <;> omega)

/-- After a non-empty word, every vertex is within `blocks + 1` steps of the starting `x`. -/
theorem vertices_near (m : Move) (t : List Move) (T : Tri) (hE : Elem T) :
    AllNear (blocks (m :: t) + 1) (runT (m :: t) T) T.x1 T.x2 := by
  rcases T with ⟨x1, x2, y1, y2, w1, w2⟩
  cases m <;> simp only [runT, stepT, blocks]
  · refine run_near t Move.L _ 0 _ x1 x2 ?_ ?_ ?_ <;>
      ((try simp only [Elem, PivNear, near] at *) <;> (repeat' apply And.intro) <;> omega)
  · refine run_near t Move.R _ 1 _ x1 x2 ?_ ?_ ?_ <;>
      ((try simp only [Elem, PivNear, near] at *) <;> (repeat' apply And.intro) <;> omega)

/-! ### The lattice direction -/

structure Vec where
  u : Nat
  v : Nat

def stepV : Move → Vec → Vec
  | .L, ⟨u, v⟩ => ⟨u, u + v⟩
  | .R, ⟨u, v⟩ => ⟨u + v, v⟩

def runV : List Move → Vec → Vec
  | [], V => V
  | m :: t, V => runV t (stepV m V)

/-- After a move `last`, the smaller entry is at least `fib (j+1)` and the larger `fib (j+2)`. -/
def Grown (last : Move) (j : Nat) (V : Vec) : Prop :=
  match last with
  | .L => fib (j + 1) ≤ V.u ∧ fib (j + 2) ≤ V.v
  | .R => fib (j + 1) ≤ V.v ∧ fib (j + 2) ≤ V.u

/-- Each change of move advances the Fibonacci index by one. -/
theorem run_grown (W : List Move) :
    ∀ (last : Move) (V : Vec) (j n : Nat),
      Grown last j V → n ≤ j + changes last W + 3 →
      fib n ≤ (runV W V).u + (runV W V).v := by
  induction W with
  | nil =>
    intro last V j n hG hn
    rcases V with ⟨u, v⟩
    have h3 : fib (j + 3) = fib (j + 1) + fib (j + 2) := rfl
    cases last
    · simp only [changes, Nat.add_zero] at hn
      have hm := fib_mono hn
      simp only [Grown, runV] at *
      omega
    · simp only [changes, Nat.add_zero] at hn
      have hm := fib_mono hn
      simp only [Grown, runV] at *
      omega
  | cons m t ih =>
    intro last V j n hG hn
    rcases V with ⟨u, v⟩
    have e1 : fib (j + 1 + 1) = fib (j + 2) := rfl
    have e2 : fib (j + 1 + 2) = fib (j + 1) + fib (j + 2) := rfl
    cases last <;> cases m <;> simp only [runV, stepV, changes] at hn ⊢
    · refine ih Move.L _ j n ?_ ?_ <;>
        ((try simp only [Grown] at hG ⊢) <;> (repeat' apply And.intro) <;> omega)
    · refine ih Move.R _ (j + 1) n ?_ ?_ <;>
        ((try simp only [Grown] at hG ⊢) <;> (repeat' apply And.intro) <;> omega)
    · refine ih Move.L _ (j + 1) n ?_ ?_ <;>
        ((try simp only [Grown] at hG ⊢) <;> (repeat' apply And.intro) <;> omega)
    · refine ih Move.R _ j n ?_ ?_ <;>
        ((try simp only [Grown] at hG ⊢) <;> (repeat' apply And.intro) <;> omega)

/-- Starting from `(1, 1)`, a word with `b` blocks gives `u + v ≥ fib (b + 3)`. -/
theorem size_ge (m : Move) (t : List Move) :
    fib (blocks (m :: t) + 3) ≤ (runV (m :: t) ⟨1, 1⟩).u + (runV (m :: t) ⟨1, 1⟩).v := by
  have a1 : fib (1 + 1) = 1 := rfl
  have a2 : fib (1 + 2) = 2 := rfl
  cases m <;> simp only [runV, stepV, blocks]
  · refine run_grown t Move.L _ 1 _ ?_ ?_ <;>
      ((try simp only [Grown]) <;> (repeat' apply And.intro) <;> omega)
  · refine run_grown t Move.R _ 1 _ ?_ ?_ <;>
      ((try simp only [Grown]) <;> (repeat' apply And.intro) <;> omega)

/-! ### The bound -/

/-- **Translation versus length.** Start from an elementary triangle of centres and the
direction `(1, 1)`, and apply any non-empty word of moves. If some end centre is then more
than `d` lattice steps from the starting vertex `x`, the direction satisfies
`fib (d + 2) ≤ u + v`: the path length grows exponentially with the translation. -/
theorem translation_vs_length (m : Move) (t : List Move) (T : Tri) (hE : Elem T) (d : Nat)
    (hfar : ¬ AllNear d (runT (m :: t) T) T.x1 T.x2) :
    fib (d + 2) ≤ (runV (m :: t) ⟨1, 1⟩).u + (runV (m :: t) ⟨1, 1⟩).v := by
  have h1 := vertices_near m t T hE
  have h2 := size_ge m t
  by_cases hd : blocks (m :: t) + 1 ≤ d
  · exact absurd (AllNear_mono hd h1) hfar
  · exact Nat.le_trans (fib_mono (by omega)) h2

end Rolling

#print axioms Rolling.translation_vs_length
