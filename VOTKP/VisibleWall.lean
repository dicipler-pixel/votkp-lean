import Mathlib

/-!
A complex optical index n + i k. This is one interface at normal incidence
from unit index. No assertion about the classification of real elements.
-/
set_option autoImplicit false

namespace VOTKP.VisibleWall

noncomputable def intensity (n k : ℝ) : ℝ :=
  ((n - 1)^2 + k^2) / ((n + 1)^2 + k^2)

theorem denominator {n : ℝ} (hn : 0 < n) (k : ℝ) : 0 < (n + 1)^2 + k^2 := by
  positivity

/-- A circle in the (n,k) plane. -/
theorem above_half {n : ℝ} (hn : 0 < n) (k : ℝ) :
    1 / 2 < intensity n k ↔ 8 < (n - 3)^2 + k^2 := by
  unfold intensity
  rw [lt_div_iff₀ (denominator hn k)]
  constructor <;> intro h <;> nlinarith

/-- Only the real-axis specialization has this one-variable polynomial. -/
theorem real_axis {n : ℝ} (hn : 0 < n) :
    1 / 2 < intensity n 0 ↔ 0 < n^2 - 6*n + 1 := by
  rw [above_half hn]
  constructor <;> intro h <;> nlinarith

/-- A strictly larger squared extinction coefficient increases this reading at fixed n. -/
theorem larger_extinction {n u v : ℝ} (hn : 0 < n) (h : u^2 < v^2) :
    intensity n u < intensity n v := by
  unfold intensity
  rw [div_lt_div_iff₀ (denominator hn u) (denominator hn v)]
  nlinarith only [mul_pos hn (sub_pos.mpr h)]

/-- Intensity alone does not determine a positive real index. -/
theorem reciprocal_example :
    intensity 2 0 = intensity (1/2) 0 ∧ (2 : ℝ) ≠ 1/2 := by
  norm_num [intensity]

end VOTKP.VisibleWall
