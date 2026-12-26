import Std
set_option autoImplicit false
namespace A006624

-- Supports from the matrix supplied with the Claude review, round 1.
def fifteen : List (List Nat) := [
  [1, 2, 3, 4, 5, 6, 11, 15],
  [5, 6, 8, 10, 11, 14, 18],
  [4, 7, 10, 11, 12, 13, 14, 15],
  [4, 5, 6, 8, 9, 12, 13],
  [1, 3, 5, 10, 12, 14, 17],
  [1, 4, 6, 7, 8, 10, 16, 17],
  [3, 6, 7, 9, 11, 12, 17],
  [3, 4, 5, 7, 9, 14, 16, 18],
  [2, 5, 7, 8, 12, 15, 17, 18],
  [2, 3, 4, 8, 13, 14, 17],
  [5, 9, 10, 11, 13, 16, 17],
  [1, 3, 7, 8, 11, 13, 18],
  [2, 3, 6, 10, 12, 13, 16, 18],
  [1, 6, 9, 13, 14, 15, 17, 18],
  [1, 2, 8, 9, 11, 12, 14, 16]]

def good18 : List (List Nat) → Bool
  | [] => true
  | r :: rs =>
    r.all (fun j => 1 ≤ j && j ≤ 18) && r.eraseDups.length == r.length &&
    rs.all (fun s => (r.filter (fun j => s.contains j)).length ≤ 3) && good18 rs

set_option maxRecDepth 8000 in
set_option maxHeartbeats 3000000 in
theorem witness113 : fifteen.length = 15 ∧ (fifteen.map List.length).sum = 113 ∧
    (fifteen.map List.length).count 7 = 7 ∧
    (fifteen.map List.length).count 8 = 8 ∧ good18 fifteen = true := by decide +kernel

theorem cap18 (r s : Int) (meet : s ≤ 36)
    (cost : 6*(100-r)-3*s-6*r-21*(18-r) ≤ 198) : r ≤ 9 := by omega

-- k heavy rows, w incidences, p pair cost. At most nine rows by the ten-row test.
theorem heavy18 (k w p : Nat) (few : k ≤ 9) (excess : 7*k+9 ≤ w)
    (cap : w ≤ 9*k) (pairs : 2*p ≤ 3*k*(k-1))
    (two : 2*w ≤ p+54) (three : 3*w ≤ p+108) :
    k = 9 ∧ w = 72 ∧ p = 108 := by
  have cases : k = 5 ∨ k = 6 ∨ k = 7 ∨ k = 8 ∨ k = 9 := by omega
  rcases cases with h|h|h|h|h <;> subst k <;> omega

theorem deletion18 (u v : Nat) (first : 13*u ≤ 14*99) (next : 14*v ≤ 15*u) :
    u ≤ 106 ∧ v ≤ 113 := by omega

#print axioms witness113
#print axioms cap18
#print axioms heavy18
#print axioms deletion18
end A006624
