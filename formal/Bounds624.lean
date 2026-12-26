import Std
set_option autoImplicit false
namespace A006624

-- a and b count nines and eights. d is the sum of shortfalls below seven.
def Caps (a b : Nat) : Prop :=
  a ≤ 2 ∧ (a ≥ 1 → a+b ≤ 4) ∧ a+b ≤ 6

theorem auxiliary (a b d : Nat) (c : Caps a b) (e : 2*a+b = 6+d) :
    d = 0 ∧ ((a = 2 ∧ b = 2) ∨ (a = 0 ∧ b = 6)) := by
  unfold Caps at c
  omega

theorem mainProfiles (a b : Nat) (e : 2*a+b = 5) :
    (a = 2 ∧ b = 1) ∨ (a = 1 ∧ b = 3) ∨ (a = 0 ∧ b = 5) := by
  omega

-- x0,...,x5 are multiplicities of heavy column sizes, d is total pair loss.
theorem five (x0 x1 x2 x3 x4 x5 d : Nat)
    (width : x0+x1+x2+x3+x4+x5 = 17)
    (mass : x1+2*x2+3*x3+4*x4+5*x5 = 40)
    (pairs : x2+3*x3+6*x4+10*x5+d = 30) :
    (x0,x1,x2,x3,x4,x5,d) = (0,0,12,4,1,0,0) ∨
    (x0,x1,x2,x3,x4,x5,d) = (0,0,11,6,0,0,1) ∨
    (x0,x1,x2,x3,x4,x5,d) = (0,1,9,7,0,0,0) := by
  simp only [Prod.mk.injEq]
  have slack : 3*x0+x1+x4+3*x5+d = 1 := by omega
  have alts : x1 = 1 ∨ x4 = 1 ∨ d = 1 := by omega
  rcases alts with h|h|h <;> omega

-- Two lower estimates for the pair cost of the ten light rows.
theorem tight (a s t : Nat) (singles : a ≤ 3) (saving : s ≥ 20+t)
    (first : 102+4*s ≤ 135+16*a+3*t)
    (second : 100+2*s ≤ 135+a+4*t) :
    a = 3 ∧ s = 21 ∧ t = 1 := by
  omega

-- The two row-size obstructions after summing the column inequalities.
theorem rowCap (m w r s : Int)
    (caseMW : (m = 13 ∧ w = 97) ∨ (m = 14 ∧ w = 103))
    (meet : s ≤ 3*(m-1))
    (cost : 2*(7*(w-r)-4*s-6*r-28*(17-r)) ≤ 3*(m-1)*(m-2)) :
    r ≤ 9 := by
  rcases caseMW with ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩ <;> omega

def rows : List (List Nat) := [
  [1, 2, 3, 4, 5, 6, 7, 8],
  [1, 2, 3, 9, 10, 11, 12, 13],
  [4, 5, 6, 9, 10, 11, 14, 15],
  [4, 7, 8, 9, 12, 13, 14, 16],
  [1, 5, 7, 10, 12, 15, 16, 17],
  [2, 3, 4, 11, 14, 16, 17],
  [3, 5, 6, 9, 13, 16, 17],
  [3, 4, 8, 10, 13, 15, 17],
  [2, 7, 8, 9, 11, 15, 17],
  [1, 5, 8, 11, 13, 14, 17],
  [2, 6, 8, 10, 12, 14, 17],
  [1, 2, 6, 13, 14, 15, 16],
  [3, 6, 8, 11, 12, 15, 16],
  [3, 9, 12, 14, 15, 17]]

def valid (l : List (List Nat)) : Bool :=
  match l with
  | [] => true
  | r :: rs =>
    r.all (fun j => 1 ≤ j && j ≤ 17) && r.eraseDups.length == r.length &&
    rs.all (fun s => (r.filter (fun j => s.contains j)).length ≤ 3) && valid rs

set_option maxRecDepth 8000 in
set_option maxHeartbeats 2000000 in
theorem witness : rows.length = 14 ∧ (rows.map List.length).sum = 102 ∧
    valid rows = true := by decide +kernel

#print axioms auxiliary
#print axioms mainProfiles
#print axioms five
#print axioms tight
#print axioms rowCap
#print axioms witness
end A006624
