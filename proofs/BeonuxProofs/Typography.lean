/-
  SPDX-FileCopyrightText: 2026 Sebastien Rousseau
  SPDX-License-Identifier: MIT OR Apache-2.0
-/
namespace BeonuxProofs.Typography

/-- The side is within half a unit of em × (√5 − 1) / 2.
    Moving em inside the two half-unit bounds permits exact integer squaring. -/
def nearestGoldenMinor (em side : Nat) : Bool :=
  decide (0 < side ∧ side < em ∧
    (em + 2 * side - 1)^2 < 5 * em^2 ∧ 5 * em^2 < (em + 2 * side + 1)^2)

/-- Two different integral script sizes cannot both satisfy the rounding interval. -/
theorem rounded_unique {em a b : Nat}
    (ha : nearestGoldenMinor em a = true) (hb : nearestGoldenMinor em b = true) : a = b := by
  simp [nearestGoldenMinor] at ha hb
  have exclude (x y : Nat) (hxy : x < y)
      (h₁ : 5 * em^2 < (em + 2*x + 1)^2)
      (h₂ : (em + 2*y - 1)^2 < 5 * em^2) : False := by
    have h : em + 2*x + 1 ≤ em + 2*y - 1 := by omega
    have hh := Nat.pow_le_pow_left h 2
    omega
  rcases Nat.lt_trichotomy a b with h | h | h
  · exact False.elim (exclude a b h ha.2.2.2 hb.2.2.1)
  · exact h
  · exact False.elim (exclude b a h hb.2.2.2 ha.2.2.1)

/-- Millionth bounds for the positive root of t² + t = 1. -/
theorem inverse_phi_bracket :
    618033^2 + 618033 * 1000000 < (1000000 : Nat)^2 ∧
    (1000000 : Nat)^2 < 618034^2 + 618034 * 1000000 := by decide

/-- Coefficients of t^n in the basis (1,t), reduced by t² = 1 − t. -/
def minorPower : Nat → Int × Int
  | 0 => (1, 0)
  | n + 1 =>
    let (a, b) := minorPower n
    (b, a - b)

theorem crossing_powers : minorPower 5 = (-3, 5) ∧ minorPower 6 = (5, -8) := by decide

/-- Evaluate a reduced power at one end of the millionth bracket. -/
def scaledMinorPower (n : Nat) (endpoint : Int) : Nat :=
  let (a, b) := minorPower n
  (a * 1000000 + b * endpoint).toNat

/-- Twice rounding outline coordinates to the grid allows two units of horizontal error.
    With t = 1/φ, t⁵ = 5t − 3 and t⁶ = 5 − 8t. The interval uses the
    inner bracket endpoints, so its error bound holds for every t in the bracket. -/
def goldenCut (small : Bool) (height numerator : Nat) : Bool :=
  let n := if small then 5 else 6
  let a := scaledMinorPower n 618033
  let b := scaledMinorPower n 618034
  let lower := min a b
  let upper := max a b
  decide (0 < height ∧ 0 < numerator ∧
    upper * height^2 ≤ 1000000 * (numerator + 2*height) ∧
    1000000 * numerator ≤ lower * height^2 + 2000000 * height)

/-- Every basic Latin letter has a distinct mapped glyph, positive outline extents and advance. -/
def latinCaseMetrics (distinct minWidth minHeight minAdvance : Nat) : Bool :=
  decide (distinct = 52 ∧ 0 < minWidth ∧ 0 < minHeight ∧ 0 < minAdvance)

end BeonuxProofs.Typography
