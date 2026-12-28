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

/-! ## 5. Pushforward: reparto por fibras -/

theorem sum_map_add {α : Type} (l : List α) (a b : α → Nat) :
    (l.map (fun x => a x + b x)).sum = (l.map a).sum + (l.map b).sum := by
  induction l with
  | nil => rfl
  | cons x xs ih => simp [ih]; omega

theorem sum_map_zero {α : Type} (l : List α) (f : α → Nat) (h : ∀ x ∈ l, f x = 0) :
    (l.map f).sum = 0 := by
  induction l with
  | nil => rfl
  | cons x xs ih =>
    rw [List.map_cons, List.sum_cons, h x (by simp), Nat.zero_add]
    exact ih (fun y hy => h y (List.mem_cons_of_mem x hy))

theorem sum_map_one {α : Type} (l : List α) :
    (l.map (fun _ : α => (1 : Nat))).sum = l.length := by
  induction l with
  | nil => rfl
  | cons x xs ih => rw [List.map_cons, List.sum_cons, ih, List.length_cons]; omega

/-- Sumar `1` sobre los elementos que cumplen `p` es contar. -/
theorem sum_ite_countP {α : Type} (p : α → Bool) (l : List α) :
    (l.map (fun x => if p x then 1 else 0)).sum = l.countP p := by
  induction l with
  | nil => rfl
  | cons x xs ih =>
    rw [List.map_cons, List.sum_cons, ih, List.countP_cons]
    cases h : p x <;> simp <;> omega

/-- En una lista sin repeticiones, si `x` es el único elemento con `p`
verdadero, el recuento es `1`. -/
theorem countP_eq_one_of_nodup {α : Type} {p : α → Bool} :
    (l : List α) → {x : α} → l.Nodup → x ∈ l → p x = true →
    (∀ y, y ∈ l → p y = true → y = x) → l.countP p = 1 := by
  intro l
  induction l with
  | nil => intro x _ hx; exact absurd hx (List.not_mem_nil)
  | cons a as ih =>
    intro x hnd hx hp huniq
    have hnd' : as.Nodup := (List.nodup_cons.mp hnd).2
    have hb : a ∉ as := (List.nodup_cons.mp hnd).1
    cases hpa : p a
    · have hxa : x ≠ a := by
        intro h; rw [h] at hp; rw [hpa] at hp; exact Bool.noConfusion hp
      have hxas : x ∈ as := by
        rcases List.mem_cons.mp hx with h | h
        · exact absurd h hxa
        · exact h
      rw [List.countP_cons, hpa]
      exact ih hnd' hxas hp (fun y hy hpy => huniq y (List.mem_cons_of_mem a hy) hpy)
    · have hax : a = x := huniq a (by simp) hpa
      have hz : as.countP p = 0 := by
        rw [List.countP_eq_zero]
        intro y hy
        cases hpy : p y
        · simp
        · have hyx : y = x := huniq y (List.mem_cons_of_mem a hy) hpy
          have hya : y = a := by rw [hyx, ← hax]
          rw [hya] at hy
          exact absurd hy hb
      rw [List.countP_cons, hpa, hz]
      rfl

/-! ### Fibras y pushforward -/

/-- Masa de la fibra de la etiqueta `f` sobre `t`. La etiqueta es numérica
(`Nat`), de modo que la igualdad de etiquetas es decidible sin `DecidableEq`
en el tipo de los datos. -/
def fiberList {α : Type} (w : α → Nat) (f : α → Nat) (t : Nat) (l : List α) : Nat :=
  massList w (fun x => decide (f x = t)) l

/-- En una lista sin repeticiones de etiquetas, cada etiqueta aporta `w` a lo
sumo una vez. -/
theorem sum_ite_eq_of_nodup (a : Nat) (w : Nat) :
    (ts : List Nat) → ts.Nodup →
    (ts.map (fun t => if a = t then w else 0)).sum = if a ∈ ts then w else 0 := by
  intro ts
  induction ts with
  | nil => intro _; simp
  | cons b bs ih =>
    intro hnd
    have hb : b ∉ bs := (List.nodup_cons.mp hnd).1
    have hnd' : bs.Nodup := (List.nodup_cons.mp hnd).2
    by_cases hab : a = b
    · subst hab
      have hz : (bs.map (fun t => if a = t then w else 0)).sum = 0 := by
        apply sum_map_zero
        intro t ht
        have hne : ¬ (a = t) := fun h => hb (h ▸ ht)
        simp [hne]
      rw [List.map_cons, List.sum_cons]
      simp [hz]
    · rw [List.map_cons, List.sum_cons]
      simp [hab, ih hnd']

/-- *Pushforward normalizado* (documento, «Pushforward y selección
condicionada»): si `ts` es una lista sin repeticiones de etiquetas que contiene
todas las imágenes `f x`, las masas de las fibras suman la masa total. -/
theorem sum_fiberList {α : Type} (w : α → Nat) (f : α → Nat) :
    (l : List α) → (ts : List Nat) → ts.Nodup → (∀ x ∈ l, f x ∈ ts) →
    (ts.map (fun t => fiberList w f t l)).sum = totList w l := by
  intro l
  induction l with
  | nil =>
    intro ts _ _
    apply sum_map_zero
    intro t _
    rfl
  | cons x xs ih =>
    intro ts hnd hcov
    have hcovx : f x ∈ ts := hcov x (by simp)
    have hstep : ∀ t ∈ ts, fiberList w f t (x :: xs)
        = (if f x = t then w x else 0) + fiberList w f t xs := by
      intro t _
      show (if decide (f x = t) then w x else 0) + fiberList w f t xs = _
      by_cases h : f x = t <;> simp [h]
    rw [List.map_congr_left hstep, sum_map_add,
      sum_ite_eq_of_nodup (f x) (w x) ts hnd,
      ih ts hnd (fun y hy => hcov y (List.mem_cons_of_mem x hy))]
    rw [totList_cons]
    simp [hcovx]

/-- La masa de una fibra no excede la masa total. -/
theorem fiberList_le {α : Type} (w : α → Nat) (f : α → Nat) (t : Nat) (l : List α) :
    fiberList w f t l ≤ totList w l :=
  massList_le_totList w l (fun x => decide (f x = t))

/-- Etiqueta numérica de una asignación: su posición binaria. -/
def tag {n : Nat} (a : Assignment n) : Nat := pos a

/-- Pushforward de una distribución sobre `Assignment n` a lo largo de `f`,
indexado por la etiqueta numérica del destino. -/
def pushW {n m : Nat} (w : Assignment n → Nat) (f : Assignment n → Assignment m)
    (t : Nat) : Nat :=
  fiberList w (fun x => tag (f x)) t (allAssignments n)

/-- Las etiquetas de `allAssignments m` son distintas. -/
theorem nodup_map_tag (m : Nat) : ((allAssignments m).map tag).Nodup :=
  List.Pairwise.map tag (fun a b hne heq => hne (pos_inj m a b heq))
    (nodup_allAssignments m)

/-- *Pushforward es una distribución* (documento, «Pushforward y selección
condicionada»): la suma de las masas del pushforward sobre las etiquetas de
`allAssignments m` es la masa total. -/
theorem sum_pushW {n m : Nat} (w : Assignment n → Nat)
    (f : Assignment n → Assignment m) :
    ((allAssignments m).map (fun u => pushW w f (tag u))).sum = totW w := by
  have hcov : ∀ x ∈ allAssignments n, tag (f x) ∈ (allAssignments m).map tag :=
    fun x _ => List.mem_map.mpr ⟨f x, mem_allAssignments m (f x), rfl⟩
  have h := sum_fiberList w (fun x => tag (f x)) (allAssignments n)
    ((allAssignments m).map tag) (nodup_map_tag m) hcov
  rw [List.map_map] at h
  exact h

/-- *Selección condicionada* (documento, «Pushforward y selección
condicionada»): restringir la ley a un evento `A` anula las masas fuera de `A`
y conserva la masa del evento. -/
def condW {n : Nat} (w : Assignment n → Nat) (A : Assignment n → Bool) :
    Assignment n → Nat :=
  fun x => if A x then w x else 0

theorem totList_cond {α : Type} (w : α → Nat) (A : α → Bool) :
    (l : List α) → totList (fun x => if A x then w x else 0) l = massList w A l
  | [] => rfl
  | x :: xs => by
    rw [totList_cons, massList_cons, totList_cond w A xs]

/-- La ley condicionada a `A` tiene por masa total la masa de `A`: al
normalizar por `massW w A` se obtiene una distribución sobre `A`. -/
theorem totW_condW {n : Nat} (w : Assignment n → Nat) (A : Assignment n → Bool) :
    totW (condW w A) = massW w A :=
  totList_cond w A (allAssignments n)

/-! ## 6. Emparejamiento de hermanos -/

/-- Cabeza (bit 0) de una asignación de `n+1` bits. -/
def head {n : Nat} (u : Assignment (n + 1)) : Bool := u 0

/-- Cola (bits 1 a `n`) de una asignación de `n+1` bits. -/
def tail {n : Nat} (u : Assignment (n + 1)) : Assignment n := fun i => u i.succ

theorem head_consAssign {n : Nat} (b : Bool) (v : Assignment n) :
    head (consAssign b v) = b := rfl

theorem tail_consAssign {n : Nat} (b : Bool) (v : Assignment n) :
    tail (consAssign b v) = v := rfl

/-- Toda asignación es su cabeza seguida de su cola. -/
theorem consAssign_head_tail {n : Nat} (u : Assignment (n + 1)) :
    consAssign (head u) (tail u) = u := consAssign_eta u

/-- Una asignación de `n+1` bits queda determinada por cabeza y cola. -/
theorem consAssign_inj {n : Nat} {b b' : Bool} {v v' : Assignment n}
    (h : consAssign b v = consAssign b' v') : b = b' ∧ v = v' := by
  refine ⟨?_, ?_⟩
  · exact congrFun h 0
  · funext i
    exact congrFun h i.succ

/-- La única asignación con cola `v` y cabeza distinta de `b` es
`consAssign (!b) v`. -/
theorem sib_unique {n : Nat} {v : Assignment n} {b : Bool} {y : Assignment (n + 1)}
    (h1 : tail y = v) (h2 : head y ≠ b) : y = consAssign (!b) v := by
  have hhy : head y = !b := by
    cases hb : b <;> cases hy : head y <;> simp_all
  rw [← consAssign_head_tail y, hhy, h1]

/-- Evento de hermanos de dos clones: misma cola y cabezas distintas. -/
def sib {n : Nat} (u1 u2 : Assignment (n + 1)) : Bool :=
  decide (pos (tail u1) = pos (tail u2)) && decide (head u1 ≠ head u2)

/-- Todas las parejas ordenadas de asignaciones de `n+1` bits, es decir
`{0,1}^{n+1} × {0,1}^{n+1}`. -/
def allPairs (n : Nat) : List (Assignment (n + 1) × Assignment (n + 1)) :=
  (allAssignments (n + 1)).flatMap
    (fun u1 => (allAssignments (n + 1)).map (fun u2 => (u1, u2)))

/-- Cada clon tiene exactamente una hermana: la de la misma cola y la cabeza
contraria. -/
theorem countP_sib_row {n : Nat} (u1 : Assignment (n + 1)) :
    (allAssignments (n + 1)).countP (fun u2 => sib u1 u2) = 1 := by
  refine countP_eq_one_of_nodup (p := fun u2 => sib u1 u2) (l := allAssignments (n + 1))
    (x := consAssign (!head u1) (tail u1)) (nodup_allAssignments (n + 1))
    (mem_allAssignments _ _) ?_ ?_
  · show decide (pos (tail u1) = pos (tail (consAssign (!head u1) (tail u1))))
        && decide (head u1 ≠ head (consAssign (!head u1) (tail u1))) = true
    rw [tail_consAssign, head_consAssign]
    cases head u1 <;> simp
  · intro y _ hp
    simp only [sib, Bool.and_eq_true, decide_eq_true_eq] at hp
    obtain ⟨h1, h2⟩ := hp
    exact sib_unique (pos_inj n _ _ h1).symm h2.symm

/-- Recuento por filas: pares con primer componente fijo. -/
def rowCount {n : Nat} (P : Assignment (n + 1) × Assignment (n + 1) → Bool)
    (u1 : Assignment (n + 1)) : Nat :=
  (allAssignments (n + 1)).countP (fun u2 => P (u1, u2))

/-- Contar en `allPairs` es sumar los recuentos por fila. -/
theorem countP_allPairs {n : Nat}
    (P : Assignment (n + 1) × Assignment (n + 1) → Bool) :
    (allPairs n).countP P = ((allAssignments (n + 1)).map (rowCount P)).sum := by
  rw [allPairs, List.countP_flatMap]
  apply congrArg List.sum
  apply List.map_congr_left
  intro u1 _
  show List.countP P (List.map (fun u2 => (u1, u2)) (allAssignments (n + 1))) = rowCount P u1
  rw [List.countP_map]
  rfl

/-- *Emparejamiento de hermanos* (documento, «Emparejamiento de hermanos»): en
`{0,1}^{n+1} × {0,1}^{n+1}` hay `2^{n+1}` parejas de hermanos, de modo que la
probabilidad uniforme del evento es `2^{n+1}/2^{2(n+1)} = 2^{-(n+1)}`. -/
theorem countP_sib_total (n : Nat) :
    (allPairs n).countP (fun p => sib p.1 p.2) = 2 ^ (n + 1) := by
  rw [countP_allPairs]
  have h : ∀ u1 ∈ allAssignments (n + 1),
      rowCount (fun p : Assignment (n + 1) × Assignment (n + 1) => sib p.1 p.2) u1 = 1 :=
    fun u1 _ => countP_sib_row u1
  rw [List.map_congr_left h, sum_map_one, length_allAssignments]

/-- Para cada cola `v` hay exactamente dos asignaciones con esa cola. -/
theorem countP_pos_tail (n : Nat) (v : Assignment n) :
    (allAssignments (n + 1)).countP (fun u => decide (pos (tail u) = pos v)) = 2 := by
  show (((allAssignments n).map (consAssign false))
        ++ ((allAssignments n).map (consAssign true))).countP _ = 2
  rw [List.countP_append, List.countP_map, List.countP_map]
  show (allAssignments n).countP (fun w => decide (pos (tail (consAssign false w)) = pos v))
     + (allAssignments n).countP (fun w => decide (pos (tail (consAssign true w)) = pos v)) = 2
  have hone : ∀ b : Bool,
      (allAssignments n).countP
        (fun w => decide (pos (tail (consAssign b w)) = pos v)) = 1 := by
    intro b
    refine countP_eq_one_of_nodup
      (p := fun w => decide (pos (tail (consAssign b w)) = pos v))
      (l := allAssignments n) (x := v) (nodup_allAssignments n)
      (mem_allAssignments n v) ?_ ?_
    · show decide (pos (tail (consAssign b v)) = pos v) = true
      rw [tail_consAssign]
      simp
    · intro y _ hy
      simp only [decide_eq_true_eq] at hy
      exact pos_inj n y v hy
  rw [hone false, hone true]

/-- *Uniformidad condicionada* (documento, «Emparejamiento de hermanos»): para
cada prefijo `v`, `Pr[V₁ = v | G] = 2/2^{n+1} = 2^{-n}`, la ley uniforme en
`{0,1}^n`. -/
theorem countP_sib_tail (n : Nat) (v : Assignment n) :
    (allPairs n).countP
      (fun p => sib p.1 p.2 && decide (pos (tail p.1) = pos v)) = 2 := by
  rw [countP_allPairs]
  have h : ∀ u1 ∈ allAssignments (n + 1),
      rowCount (fun p : Assignment (n + 1) × Assignment (n + 1) =>
        sib p.1 p.2 && decide (pos (tail p.1) = pos v)) u1
      = if decide (pos (tail u1) = pos v) then 1 else 0 := by
    intro u1 _
    show (allAssignments (n + 1)).countP
      (fun u2 => sib u1 u2 && decide (pos (tail u1) = pos v)) = _
    by_cases hq : pos (tail u1) = pos v
    · have hp : decide (pos (tail u1) = pos v) = true := decide_eq_true hq
      have hfun : (fun u2 => sib u1 u2 && decide (pos (tail u1) = pos v))
          = (fun u2 => sib u1 u2) := by
        funext u2
        rw [hp]
        simp
      rw [hfun, countP_sib_row u1, hp]
      simp
    · have hp : decide (pos (tail u1) = pos v) = false := decide_eq_false hq
      rw [hp]
      have hz : (allAssignments (n + 1)).countP
          (fun u2 => sib u1 u2 && false) = 0 := by
        rw [List.countP_eq_zero]
        intro u2 _
        simp
      rw [hz]
      simp
  rw [List.map_congr_left h,
    sum_ite_countP (fun u1 => decide (pos (tail u1) = pos v)) (allAssignments (n + 1)),
    countP_pos_tail n v]
