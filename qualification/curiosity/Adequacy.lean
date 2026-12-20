import Std

/- Exact planar offsets in one fixed frame, with the origin at the start.
   This file models decisions on samples, not transport or floating arithmetic. -/
namespace Curiosity

abbrev Point := Rat × Rat
def strip (p : Point) : Prop := -(5/2 : Rat) ≤ p.1 ∧ p.1 ≤ 5/2
def radius2 (p : Point) : Rat := p.1*p.1 + p.2*p.2
def disk (p : Point) : Prop := radius2 p ≤ 25/4
def Adequate {α β : Type} (obs : α → β) (decision : α → Prop) : Prop :=
  ∀ p q, obs p = obs q → (decision p ↔ decision q)

-- Even a perfect downstream classifier cannot separate an observation collision.
theorem factorization {α β : Type} (obs : α → β) (d : α → Prop) :
    Adequate obs d ↔ ∃ f : β → Prop, ∀ p, d p ↔ f (obs p) := by
  constructor
  · intro h
    refine ⟨fun b => ∃ q, obs q = b ∧ d q, fun p => ?_⟩
    exact ⟨fun hp => ⟨p, rfl, hp⟩, fun ⟨q, hq, hd⟩ => (h q p hq).mp hd⟩
  · rintro ⟨f, hf⟩ p q h
    rw [hf p, hf q, h]

theorem x_adequate_strip : Adequate Prod.fst strip := by
  intro p q h
  unfold strip
  rw [h]

theorem x_inadequate_disk : ¬ Adequate Prod.fst disk := by
  intro h
  exact (show ¬ disk (0, 3) by unfold disk; decide +kernel) ((h (0, 0) (0, 3) rfl).mp (by unfold disk; decide +kernel))

theorem no_x_classifier : ¬ ∃ f : Rat → Prop, ∀ p : Point, disk p ↔ f p.1 :=
  fun h => x_inadequate_disk ((factorization Prod.fst disk).mpr h)

theorem squared_distance_adequate : Adequate radius2 disk := by
  intro p q h
  unfold disk
  rw [h]

private theorem square_nonnegative (x : Rat) : 0 ≤ x*x := by
  rcases (Rat.le_total : 0 ≤ x ∨ x ≤ 0) with h | h
  · exact Rat.mul_nonneg h h
  · have hn : 0 ≤ -x := by grind
    have := Rat.mul_nonneg hn hn
    grind

theorem disk_implies_strip (p : Point) (h : disk p) : strip p := by
  have sq := square_nonnegative p.2
  have a := square_nonnegative (p.1 - 5/2)
  have b := square_nonnegative (p.1 + 5/2)
  unfold disk radius2 at h
  unfold strip
  grind

-- For the fixed threshold a single extra yes/no test suffices.
def residual (p : Point) : Prop := p.2*p.2 ≤ 25/4 - p.1*p.1
theorem repaired (p : Point) : disk p ↔ strip p ∧ residual p := by
  have h := disk_implies_strip p
  unfold residual
  unfold disk radius2 at *
  grind

theorem diagonal : strip (2, 2) ∧ ¬ disk (2, 2) := by unfold disk strip; decide +kernel
theorem inclusive : disk (5/2, 0) ∧ disk (-(5/2), 0) := by unfold disk; decide +kernel

#print axioms factorization
#print axioms x_adequate_strip
#print axioms x_inadequate_disk
#print axioms no_x_classifier
#print axioms squared_distance_adequate
#print axioms disk_implies_strip
#print axioms repaired
#print axioms diagonal
#print axioms inclusive
end Curiosity
