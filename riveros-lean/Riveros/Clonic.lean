import Riveros.SATEquation

/-!
# Computación clónica: masas exactas, moneda y ronda darwiniana

Formaliza la parte finitaria exacta de «Computación Clónica — Teoría,
verificación e implementación»: la codificación de una distribución por sus
masas enteras (`condición de precisión`: `ν(x) = c_x / D`), el selector
binario, la ronda darwiniana, la mayoría de tres y la iteración de la ronda.

Todo se enuncia sin denominadores: si `w : Assignment n → Nat` son las masas,
la probabilidad de un evento `A` es `massW w A / totW w`, y los teoremas dan
identidades enteras exactas entre los recuentos. Las enumeraciones
`allAssignments` y sus lemas (`mem_allAssignments`, `nodup_allAssignments`,
`length_allAssignments`) se reutilizan de `Riveros.SATEquation`.
-/

namespace Riveros.Clonic

open Riveros.SAT

/-! ## 1. Masas enteras sobre listas de datos ponderados -/

/-- Masa total de una lista de datos ponderados. -/
def totList {α : Type} (w : α → Nat) : List α → Nat
  | [] => 0
  | x :: xs => w x + totList w xs

/-- Masa de un evento `A` en una lista de datos ponderados. -/
def massList {α : Type} (w : α → Nat) (A : α → Bool) : List α → Nat
  | [] => 0
  | x :: xs => (if A x then w x else 0) + massList w A xs

theorem totList_cons {α : Type} (w : α → Nat) (x : α) (xs : List α) :
    totList w (x :: xs) = w x + totList w xs := rfl

theorem massList_cons {α : Type} (w : α → Nat) (A : α → Bool) (x : α) (xs : List α) :
    massList w A (x :: xs) = (if A x then w x else 0) + massList w A xs := rfl

/-- La masa de un evento no excede la masa total (probabilidad `≤ 1`). -/
theorem massList_le_totList {α : Type} (w : α → Nat) :
    (l : List α) → (A : α → Bool) → massList w A l ≤ totList w l
  | [], _ => Nat.le_refl 0
  | x :: xs, A => by
    rw [totList_cons, massList_cons]
    have ih := massList_le_totList w xs A
    cases h : A x <;> simp_all <;> omega

/-- La masa del evento universal es la masa total. -/
theorem massList_true {α : Type} (w : α → Nat) :
    (l : List α) → massList w (fun _ => true) l = totList w l
  | [] => rfl
  | x :: xs => by
    rw [totList_cons, massList_cons]
    have ih := massList_true w xs
    simp_all

/-- Un evento y su complementario reparten la masa total. -/
theorem massList_compl {α : Type} (w : α → Nat) (A : α → Bool) :
    (l : List α) → massList w A l + massList w (fun x => !A x) l = totList w l
  | [] => rfl
  | x :: xs => by
    rw [totList_cons, massList_cons w A x xs, massList_cons w (fun x => !A x) x xs]
    have ih := massList_compl w A xs
    cases h : A x <;> simp_all <;> omega

/-- Con pesos todos iguales a `1`, la masa total es la longitud. -/
theorem totList_one {α : Type} (l : List α) :
    totList (fun _ : α => (1 : Nat)) l = l.length := by
  induction l with
  | nil => rfl
  | cons x xs ih => rw [totList_cons, ih, List.length_cons]; omega

/-- Con pesos todos iguales a `1`, la masa de un evento es su recuento. -/
theorem massList_one {α : Type} (A : α → Bool) :
    (l : List α) → massList (fun _ : α => (1 : Nat)) A l = l.countP A
  | [] => rfl
  | x :: xs => by
    rw [massList_cons, massList_one A xs, List.countP_cons]
    cases h : A x <;> simp_all <;> omega

/-! ## 2. Recuentos exactos de la moneda clónica -/

/-- *Selector binario* (documento, «Selector binario»): con `a` masa en el
suceso y `d` fuera, la ronda vale 1 en `a·(a+d)` pares por la primera copia y
en `d·a` por la segunda; el total es `2ad + a²`, o sea `2p - p²`. -/
theorem selector_count (a d : Nat) :
    a * (a + d) + d * a = 2 * (a * d) + a * a := by
  rw [Nat.mul_add, Nat.mul_comm d a]
  omega

/-- *Ronda darwiniana* (documento, «Iteración y eventos raros»): éxito y
fracaso reparten los `(a+d)²` pares ordenados. -/
theorem darwin_total (a d : Nat) :
    (2 * (a * d) + a * a) + d * d = (a + d) * (a + d) := by
  rw [Nat.add_mul, Nat.mul_add, Nat.mul_add, Nat.mul_comm d a]
  omega

/-- La ronda multiplica el éxito por `2d + a`: la probabilidad va de `a/(a+d)`
a `2p - p² = a(2d+a)/(a+d)²`. -/
theorem darwin_success_mul (a d : Nat) :
    2 * (a * d) + a * a = a * (2 * d + a) := by
  rw [Nat.mul_add, Nat.mul_comm a (2 * d), Nat.mul_assoc, Nat.mul_comm d a]

/-- *Mayoría de tres* (documento, «Mayoría impar»): el recuento de éxito sobre
el cubo de pesos `(a,d)` es `a³ + 3a²d`, y `3a²(a+d) = (a³ + 3a²d) + 2a³`,
es decir `M₃(p) = 3p² - 2p³`. -/
theorem maj3_count (a d : Nat) :
    3 * (a * a * (a + d)) = (a * a * a + 3 * (a * a * d)) + 2 * (a * a * a) := by
  have h1 : a * a * (a + d) = a * a * a + a * a * d := Nat.mul_add (a * a) a d
  have h2 : 3 * (a * a * a + a * a * d) = 3 * (a * a * a) + 3 * (a * a * d) :=
    Nat.mul_add 3 (a * a * a) (a * a * d)
  rw [h1, h2]
  omega

/-! ## 3. Iteración de la ronda darwiniana -/

/-- Recuento de fracaso tras `t` rondas darwinianas: cada ronda lo eleva al
cuadrado. -/
def failIter (d : Nat) : Nat → Nat
  | 0 => d
  | t + 1 => failIter d t * failIter d t

/-- *Iteración exacta* (documento, «Iteración y eventos raros»): el fracaso se
eleva a `2^t`, `d_t = d₀^(2^t)`. -/
theorem failIter_eq (d : Nat) : (t : Nat) → failIter d t = d ^ (2 ^ t)
  | 0 => by
    show d = d ^ (2 ^ 0)
    simp
  | t + 1 => by
    show failIter d t * failIter d t = d ^ (2 ^ (t + 1))
    rw [failIter_eq d t]
    have h2 : 2 ^ (t + 1) = 2 ^ t + 2 ^ t := by
      rw [Nat.pow_succ, Nat.mul_comm, Nat.two_mul]
    rw [h2, Nat.pow_add]

/-- Monotonía de la potenciación en la base. -/
theorem pow_le_pow_of_le (a b : Nat) (h : a ≤ b) : (n : Nat) → a ^ n ≤ b ^ n
  | 0 => Nat.le_refl 1
  | n + 1 => by
    rw [Nat.pow_succ, Nat.pow_succ]
    exact Nat.mul_le_mul (pow_le_pow_of_le a b h n) h

/-- Recuento de éxito tras `t` rondas sobre el total `(a+d)^(2^t)`. -/
def succIter (a d : Nat) (t : Nat) : Nat := (a + d) ^ (2 ^ t) - failIter d t

/-- El éxito y el fracaso tras `t` rondas reparten `(a+d)^(2^t)`: la
probabilidad es `1 - (d/(a+d))^(2^t)`. -/
theorem succIter_add (a d t : Nat) :
    succIter a d t + failIter d t = (a + d) ^ (2 ^ t) := by
  show (a + d) ^ (2 ^ t) - failIter d t + failIter d t = (a + d) ^ (2 ^ t)
  rw [failIter_eq d t]
  exact Nat.sub_add_cancel (pow_le_pow_of_le d (a + d) (Nat.le_add_left d a) (2 ^ t))

/-! ## 4. Distribuciones sobre `Assignment n` -/

/-- Masa total de una distribución sobre `Assignment n`. -/
def totW {n : Nat} (w : Assignment n → Nat) : Nat := totList w (allAssignments n)

/-- Masa de un evento `A` sobre `Assignment n`. -/
def massW {n : Nat} (w : Assignment n → Nat) (A : Assignment n → Bool) : Nat :=
  massList w A (allAssignments n)

/-- Probabilidad `≤ 1` en forma de recuentos. -/
theorem massW_le_totW {n : Nat} (w : Assignment n → Nat) (A : Assignment n → Bool) :
    massW w A ≤ totW w :=
  massList_le_totList w (allAssignments n) A

/-- El evento universal tiene masa total. -/
theorem massW_true {n : Nat} (w : Assignment n → Nat) :
    massW w (fun _ => true) = totW w :=
  massList_true w (allAssignments n)

/-- Un evento y su complementario reparten la masa total. -/
theorem massW_compl {n : Nat} (w : Assignment n → Nat) (A : Assignment n → Bool) :
    massW w A + massW w (fun x => !A x) = totW w :=
  massList_compl w A (allAssignments n)

/-- La ley uniforme sobre `Assignment n` tiene masa total `2^n`. -/
theorem totW_one (n : Nat) : totW (n := n) (fun _ => 1) = 2 ^ n := by
  show totList (fun _ : Assignment n => (1 : Nat)) (allAssignments n) = 2 ^ n
  rw [totList_one, length_allAssignments]

/-- Con la ley uniforme, la masa de un evento es el recuento `satCount`. -/
theorem massW_one {n : Nat} (A : Assignment n → Bool) :
    massW (n := n) (fun _ => 1) A = satCount n A := by
  show massList (fun _ : Assignment n => (1 : Nat)) A (allAssignments n) = satCount n A
  rw [massList_one A (allAssignments n), satCount, List.countP_eq_length_filter]

end Riveros.Clonic
