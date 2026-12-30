/-!
# Memory after a fork

How the kernel shares memory between programs: after a fork both programs show the same pages, nobody may write to them, and
whoever writes first gets a copy. Each page counts the places that show it. The kernel's code for this is in
`kernel/src/mm.blood` (`mm_fork`, `fault`, `zap`, `mm_drop`) and `kernel/src/ram.blood` (`hold`, `drop_frame`).

This is a model of those rules, written by hand. What is proved here is proved of the model, not of the kernel's code.
-/
namespace Fork

/-- One entry of a page table: program `prog` shows page `frame` at `addr`; with `rw` it may write there without asking. -/
structure Row where
  prog : Nat
  addr : Nat
  frame : Nat
  rw : Bool
deriving DecidableEq, Repr

/-- All entries of all programs, what lies in each page, and how many places show it, as the kernel counts along. -/
structure World where
  rows : List Row
  mem : Nat → Nat
  users : Nat → Nat

def start : World := ⟨[], fun _ => 0, fun _ => 0⟩

def Row.is (p a : Nat) (r : Row) : Bool := r.prog == p && r.addr == a
def Row.shows (f : Nat) (r : Row) : Bool := r.frame == f
def Row.ro (r : Row) : Row := { r with rw := false }
def put (m : Nat → Nat) (f v : Nat) : Nat → Nat := fun x => if x = f then v else m x

def World.at (w : World) (p a : Nat) : Option Row := w.rows.find? (Row.is p a)
/-- What program `p` reads at `a`; nothing where it has no page. -/
def World.sees (w : World) (p a : Nat) : Option Nat := (w.at p a).map fun r => w.mem r.frame
def World.without (w : World) (p a : Nat) : List Row := w.rows.filter fun r => !r.is p a

/-! ## What programs do -/

/-- `p` gets page `g`, which nobody uses, at `a`, where it had none. -/
def World.touch (w : World) (p a g v : Nat) : World :=
  if w.at p a = none ∧ w.users g = 0 then ⟨⟨p, a, g, true⟩ :: w.rows, put w.mem g v, put w.users g 1⟩ else w

/-- `p` changes its page at `a` by `h`. If the page may not be written, it is `p`'s again when nobody else shows it; else `p`
gets a copy in `g`, which nobody uses. -/
def World.write (w : World) (p a g : Nat) (h : Nat → Nat) : World :=
  match w.at p a with
  | none => w
  | some r =>
    if r.rw then { w with mem := put w.mem r.frame (h (w.mem r.frame)) }
    else if w.users r.frame = 1 then ⟨⟨p, a, r.frame, true⟩ :: w.without p a, put w.mem r.frame (h (w.mem r.frame)), w.users⟩
    else if w.users g = 0 then
      ⟨⟨p, a, g, true⟩ :: w.without p a, put w.mem g (h (w.mem r.frame)), put (put w.users r.frame (w.users r.frame - 1)) g 1⟩
    else w

/-- `p` gives up its page at `a`. -/
def World.unmap (w : World) (p a : Nat) : World :=
  match w.at p a with
  | none => w
  | some r => ⟨w.without p a, w.mem, put w.users r.frame (w.users r.frame - 1)⟩

/-- `p` ends. -/
def World.exit (w : World) (p : Nat) : World :=
  ⟨w.rows.filter fun r => !(r.prog == p), w.mem, fun f => w.users f - (w.rows.filter fun r => r.prog == p).countP (Row.shows f)⟩

/-- `c`, which has nothing yet, becomes a copy of `p`. No page is copied: both show the same ones, and neither may write. -/
def World.fork (w : World) (p c : Nat) : World :=
  if w.rows.any (fun r => r.prog == c) then w else
  ⟨(w.rows.filter fun r => r.prog == p).map (fun r => { r.ro with prog := c }) ++ w.rows.map (fun r => if r.prog == p then r.ro else r),
   w.mem, fun f => w.users f + (w.rows.filter fun r => r.prog == p).countP (Row.shows f)⟩

inductive Op where
  | touch (a g v : Nat)
  | write (a g : Nat) (h : Nat → Nat)
  | unmap (a : Nat)
  | exit
  | fork (c : Nat)

/-- Program `p` does `o`. -/
def World.step (w : World) (p : Nat) : Op → World
  | .touch a g v => w.touch p a g v
  | .write a g h => w.write p a g h
  | .unmap a => w.unmap p a
  | .exit => w.exit p
  | .fork c => w.fork p c

/-- Whatever can come about, by any programs doing anything in any order. -/
inductive Reachable : World → Prop where
  | start : Reachable start
  | step : Reachable w → Reachable (w.step p o)

/-! ## What always holds -/

structure Good (w : World) : Prop where
  /-- a program has at most one entry for an address -/
  once : w.rows.Pairwise fun r s => ¬(r.prog = s.prog ∧ r.addr = s.addr)
  /-- the count is right -/
  counted : ∀ f, w.users f = w.rows.countP (Row.shows f)
  /-- a page that somebody may write to is shown in one place only -/
  alone : ∀ r ∈ w.rows, r.rw = true → w.users r.frame = 1

theorem countP_split (q k : Row → Bool) (l : List Row) :
    l.countP q = (l.filter k).countP q + (l.filter fun r => !k r).countP q := by
  induction l with
  | nil => rfl
  | cons r l ih => cases hk : k r <;> simp [hk, List.countP_cons, ih] <;> omega

theorem only_one {l : List Row} (h : l.Pairwise fun r s => ¬(r.prog = s.prog ∧ r.addr = s.addr))
    (hr : l.find? (Row.is p a) = some r) : l.filter (Row.is p a) = [r] := by
  induction l with
  | nil => simp at hr
  | cons s l ih =>
    rw [List.pairwise_cons] at h
    cases hs : s.is p a with
    | false => simp only [List.find?_cons, hs] at hr; simp [hs, ih h.2 hr]
    | true =>
      simp only [List.find?_cons, hs, Option.some.injEq] at hr
      subst hr
      simp only [List.filter_cons, hs, ite_true, List.cons.injEq, true_and, List.filter_eq_nil_iff]
      intro t ht hta
      simp only [Row.is, Bool.and_eq_true, beq_iff_eq] at hs hta
      exact h.1 t ht ⟨by omega, by omega⟩

theorem at_is {w : World} (h : w.at p a = some r) : r ∈ w.rows ∧ r.prog = p ∧ r.addr = a := by
  have h1 := List.mem_of_find?_eq_some h
  have h2 := List.find?_some h
  simp only [Row.is, Bool.and_eq_true, beq_iff_eq] at h2
  exact ⟨h1, h2.1, h2.2⟩

theorem count_without {w : World} (g : Good w) (h : w.at p a = some r) (f : Nat) :
    w.users f = (if r.frame = f then 1 else 0) + (w.without p a).countP (Row.shows f) := by
  rw [g.counted f, countP_split (Row.shows f) (Row.is p a), only_one g.once h]
  simp [World.without, Row.shows, List.countP_cons]

theorem not_shown {l : List Row} (h : l.countP (Row.shows f) = 0) : ∀ r ∈ l, r.frame ≠ f := by
  intro r hr e
  have := List.countP_eq_zero.mp h r hr
  simp [Row.shows, e] at this

theorem gone (w : World) (p a : Nat) : ∀ s ∈ w.without p a, s ∈ w.rows ∧ ¬(p = s.prog ∧ a = s.addr) := by
  intro s hs
  simp only [World.without, List.mem_filter, Row.is, Bool.not_eq_true', Bool.and_eq_false_iff, beq_eq_false_iff_ne] at hs
  exact ⟨hs.1, by omega⟩

/-! ## Every step keeps it -/

theorem Good.start : Good start := ⟨List.Pairwise.nil, fun _ => rfl, by simp [Fork.start]⟩

theorem once_without {w : World} (g : Good w) (p a : Nat) :
    (w.without p a).Pairwise fun r s => ¬(r.prog = s.prog ∧ r.addr = s.addr) := g.once.sublist List.filter_sublist

theorem Good.touch {w : World} (g : Good w) (p a n v : Nat) : Good (w.touch p a n v) := by
  unfold World.touch
  split
  case isFalse => exact g
  case isTrue h =>
    have hn := not_shown (g.counted n ▸ h.2)
    refine ⟨List.pairwise_cons.mpr ⟨fun s hs e => ?_, g.once⟩, fun f => ?_, fun r hr hw => ?_⟩
    · have := List.find?_eq_none.mp h.1 s hs
      simp only [Row.is, Bool.and_eq_true, beq_iff_eq] at this
      exact this ⟨e.1.symm, e.2.symm⟩
    · have h0 := g.counted f
      by_cases e : f = n
      · subst e; simp [put, Row.shows]; exact hn
      · simp [put, Row.shows, e, Ne.symm e] at h0 ⊢; exact h0
    · simp only [put]
      rcases List.mem_cons.mp hr with rfl | hr
      · simp
      · rw [ite_eq_right (hn r hr)]; exact g.alone r hr hw

theorem Good.unmap {w : World} (g : Good w) (p a : Nat) : Good (w.unmap p a) := by
  unfold World.unmap
  split
  · exact g
  · next r h =>
    have hc := count_without g h
    refine ⟨once_without g p a, fun f => ?_, fun s hs hw => ?_⟩
    · have := hc f; simp only [put]; split
      · next e => subst e; simp at this; omega
      · next e => rw [ite_eq_right (Ne.symm e)] at this; omega
    · have h1 := g.alone s (gone w p a s hs).1 hw
      have h2 := hc s.frame
      simp only [put]; split
      · next e =>
        rw [ite_eq_left e.symm] at h2
        exact absurd rfl (not_shown (by omega : (w.without p a).countP (Row.shows s.frame) = 0) s hs)
      · exact h1

theorem Good.exit {w : World} (g : Good w) (p : Nat) : Good (w.exit p) := by
  have hc := fun f => (g.counted f).trans (countP_split (Row.shows f) (fun r => r.prog == p) w.rows)
  refine ⟨g.once.sublist List.filter_sublist, fun f => ?_, fun s hs hw => ?_⟩
  · have := hc f; simp only [World.exit]; omega
  · simp only [World.exit] at hs ⊢
    have h1 := g.alone s (List.mem_filter.mp hs).1 hw
    have h2 := hc s.frame
    have h3 : 0 < (w.rows.filter fun r => !(r.prog == p)).countP (Row.shows s.frame) :=
      List.countP_pos_iff.mpr ⟨s, hs, by simp [Row.shows]⟩
    omega

theorem Good.write {w : World} (g : Good w) (p a n : Nat) (h : Nat → Nat) : Good (w.write p a n h) := by
  unfold World.write
  split
  · exact g
  · next r hr =>
    have hc := count_without g hr
    have new : ∀ x : Row, x.prog = p → x.addr = a →
        (x :: w.without p a).Pairwise fun r s => ¬(r.prog = s.prog ∧ r.addr = s.addr) := fun x hp ha =>
      List.pairwise_cons.mpr ⟨fun s hs e => (gone w p a s hs).2 (hp ▸ ha ▸ e), once_without g p a⟩
    split
    · exact ⟨g.once, g.counted, g.alone⟩
    split
    · next one =>
      refine ⟨new _ rfl rfl, fun f => ?_, fun s hs hw => ?_⟩
      · have := hc f; simp only [List.countP_cons, Row.shows, beq_iff_eq] at this ⊢; omega
      · rcases List.mem_cons.mp hs with rfl | hs
        · exact one
        · exact g.alone s (gone w p a s hs).1 hw
    split
    · next many free =>
      have hrn : r.frame ≠ n := by intro e; have := hc r.frame; rw [ite_eq_left rfl] at this; rw [e] at this; omega
      have hn : (w.without p a).countP (Row.shows n) = 0 := by have := hc n; omega
      refine ⟨new _ rfl rfl, fun f => ?_, fun s hs hw => ?_⟩
      · have := hc f
        simp only [List.countP_cons, put, Row.shows, beq_iff_eq] at this hn ⊢
        by_cases e1 : f = n
        · subst e1; simp [hn]
        · rw [ite_eq_right e1, ite_eq_right (Ne.symm e1)]
          by_cases e2 : f = r.frame
          · subst e2; simp at this ⊢; omega
          · rw [ite_eq_right e2]; rw [ite_eq_right (Ne.symm e2)] at this; omega
      · simp only [put]
        rcases List.mem_cons.mp hs with rfl | hs
        · simp
        · rw [ite_eq_right (not_shown hn s hs)]
          have h1 := g.alone s (gone w p a s hs).1 hw
          rw [ite_eq_right (fun e : s.frame = r.frame => many (e ▸ h1))]; exact h1
    · exact g

theorem count_ro (l : List Row) (k : Row → Bool) (f : Nat) :
    (l.map fun r => if k r then r.ro else r).countP (Row.shows f) = l.countP (Row.shows f) := by
  rw [List.countP_map]; congr 1; funext r; simp only [Function.comp]; split <;> rfl

theorem Good.fork {w : World} (g : Good w) (p c : Nat) : Good (w.fork p c) := by
  unfold World.fork
  split
  · exact g
  next hc =>
  have hc : ∀ r ∈ w.rows, r.prog ≠ c := by simpa using hc
  have same : ∀ r : Row, (if (r.prog == p) = true then r.ro else r).prog = r.prog ∧ (if (r.prog == p) = true then r.ro else r).addr = r.addr := by
    intro r; split <;> exact ⟨rfl, rfl⟩
  refine ⟨List.pairwise_append.mpr ⟨?_, ?_, ?_⟩, fun f => ?_, fun s hs hw => ?_⟩
  · rw [List.pairwise_map]
    refine List.Pairwise.imp_of_mem ?_ (g.once.sublist List.filter_sublist)
    intro r s hr hs h e
    have h1 := (List.mem_filter.mp hr).2; have h2 := (List.mem_filter.mp hs).2
    simp only [beq_iff_eq] at h1 h2
    exact h ⟨h1.trans h2.symm, e.2⟩
  · rw [List.pairwise_map]
    refine g.once.imp ?_
    intro r s h; rw [(same r).1, (same r).2, (same s).1, (same s).2]; exact h
  · intro r hr s hs e
    obtain ⟨r', _, rfl⟩ := List.mem_map.mp hr
    obtain ⟨s', hs', rfl⟩ := List.mem_map.mp hs
    exact hc s' hs' ((same s').1 ▸ e.1.symm)
  · rw [List.countP_append, count_ro, List.countP_map]
    have : (Row.shows f ∘ fun r : Row => { r.ro with prog := c }) = Row.shows f := rfl
    rw [this, ← g.counted f]; exact Nat.add_comm _ _
  · simp only at hs ⊢
    rcases List.mem_append.mp hs with hs | hs
    · obtain ⟨r, _, rfl⟩ := List.mem_map.mp hs; simp [Row.ro] at hw
    · obtain ⟨r, hr, rfl⟩ := List.mem_map.mp hs
      split at hw
      · simp [Row.ro] at hw
      · next hp =>
        rw [ite_eq_right hp]
        have h1 := g.alone r hr hw
        -- `p` shows this page nowhere: `r` already is the one place
        have h2 := (g.counted r.frame).trans (countP_split (Row.shows r.frame) (fun x => x.prog == p) w.rows)
        have h3 : 0 < (w.rows.filter fun x => !(x.prog == p)).countP (Row.shows r.frame) :=
          List.countP_pos_iff.mpr ⟨r, List.mem_filter.mpr ⟨hr, by simpa using hp⟩, by simp [Row.shows]⟩
        omega

theorem Good.step {w : World} (g : Good w) (p : Nat) : ∀ o, Good (w.step p o)
  | .touch a n v => g.touch p a n v
  | .write a n h => g.write p a n h
  | .unmap a => g.unmap p a
  | .exit => g.exit p
  | .fork c => g.fork p c

theorem Reachable.good {w : World} (h : Reachable w) : Good w := by
  induction h with
  | start => exact Good.start
  | step _ ih => exact ih.step _ _

/-! ## What programs can rely on -/

theorem find_ro (l : List Row) (k : Row → Bool) (q b : Nat) :
    (l.map fun r => if k r then r.ro else r).find? (Row.is q b) = (l.find? (Row.is q b)).map fun r => if k r then r.ro else r := by
  rw [List.find?_map]; congr 2; funext r; simp only [Function.comp]; split <;> rfl

theorem find_without (w : World) (h : ¬(q = p ∧ b = a)) : (w.without p a).find? (Row.is q b) = w.at q b := by
  unfold World.without World.at
  rw [List.find?_filter]; congr 1; funext r
  simp only [Row.is]
  by_cases h1 : r.prog = q <;> by_cases h2 : r.addr = b <;> simp [h1, h2]
  exact Decidable.not_and_iff_not_or_not.mp h

theorem find_cons (x : Row) (l : List Row) (h : ¬(q = x.prog ∧ b = x.addr)) : (x :: l).find? (Row.is q b) = l.find? (Row.is q b) := by
  rw [List.find?_cons_of_neg]; simp only [Row.is, Bool.and_eq_true, beq_iff_eq]; exact fun e => h ⟨e.1.symm, e.2.symm⟩

/-- **A page without users is shown nowhere.** So handing it out again takes it from nobody. -/
theorem free_is_free {w : World} (h : Reachable w) (f : Nat) (hf : w.users f = 0) : ∀ r ∈ w.rows, r.frame ≠ f :=
  not_shown (h.good.counted f ▸ hf)

/-- **Nobody else notices a write.** Neither another program, nor the same one at another address. -/
theorem write_is_private {w : World} (hw : Reachable w) (p a n : Nat) (h : Nat → Nat) (q b : Nat) (hq : ¬(q = p ∧ b = a)) :
    (w.write p a n h).sees q b = w.sees q b := by
  have g := hw.good
  unfold World.write
  split
  · rfl
  next r hr =>
  have ha := at_is hr
  -- a page of which `p`'s entry at `a` is the only one is not what `q` shows at `b`
  have other : w.users r.frame = 1 → ∀ s, w.at q b = some s → s.frame ≠ r.frame := fun one s hs => by
    have hc := count_without g hr r.frame
    rw [ite_eq_left rfl] at hc
    have hsm := at_is hs
    refine not_shown (by omega : (w.without p a).countP (Row.shows r.frame) = 0) s (List.mem_filter.mpr ⟨hsm.1, ?_⟩)
    simp only [Row.is, Bool.not_eq_true', Bool.and_eq_false_iff, beq_eq_false_iff_ne]
    have := hsm.2; omega
  split
  · next rw =>
    simp only [World.sees, World.at]
    change (w.at q b).map _ = (w.at q b).map _
    cases hs : w.at q b with
    | none => rfl
    | some s => simp [put, other (g.alone r ha.1 rw) s hs]
  split
  · next one =>
    have : (⟨p, a, r.frame, true⟩ :: w.without p a).find? (Row.is q b) = w.at q b := (find_cons _ _ hq).trans (find_without w hq)
    simp only [World.sees, World.at] at this ⊢
    rw [this]
    cases hs : w.rows.find? (Row.is q b) with
    | none => rfl
    | some s => simp [put, other one s hs]
  split
  · next free =>
    have : (⟨p, a, n, true⟩ :: w.without p a).find? (Row.is q b) = w.at q b := (find_cons _ _ hq).trans (find_without w hq)
    simp only [World.sees, World.at] at this ⊢
    rw [this]
    cases hs : w.rows.find? (Row.is q b) with
    | none => rfl
    | some s => simp [put, free_is_free hw n free s (List.mem_of_find?_eq_some hs)]
  · rfl

/-- **The writer reads what it wrote**, made from what it read before: the copy is a true copy. Unless no free page was at
hand (`w.users n ≠ 0`); then nothing changes, and the kernel looks for another one. -/
theorem write_is_seen (w : World) (p a n : Nat) (h : Nat → Nat) (hn : w.users n = 0) :
    (w.write p a n h).sees p a = (w.sees p a).map h := by
  unfold World.write
  split
  · next e => simp [World.sees, e]
  next r hr =>
  have here : ∀ (f : Nat), (⟨p, a, f, true⟩ :: w.without p a).find? (Row.is p a) = some ⟨p, a, f, true⟩ := fun f => by simp [Row.is]
  split
  · simp only [World.sees, World.at] at hr ⊢; simp [hr, put]
  split
  · simp only [World.sees, World.at] at hr ⊢; simp [here, hr, put]
  · simp only [World.sees, World.at] at hr ⊢; simp [here, hr, put]

/-- **After a fork the child reads what its parent reads**, at every address. -/
theorem child_sees_parent {w : World} (p c : Nat) (hc : ∀ r ∈ w.rows, r.prog ≠ c) (a : Nat) :
    (w.fork p c).sees c a = w.sees p a := by
  have none' : ¬(w.rows.any fun r => r.prog == c) = true := by simpa using hc
  unfold World.fork
  rw [ite_eq_right none']
  simp only [World.sees, World.at, List.find?_append, find_ro]
  have h1 : w.rows.find? (Row.is c a) = none := by
    rw [List.find?_eq_none]; intro r hr; simp [Row.is, hc r hr]
  have h2 : ((w.rows.filter fun r => r.prog == p).map fun r => { r.ro with prog := c }).find? (Row.is c a)
      = (w.rows.find? (Row.is p a)).map fun r => { r.ro with prog := c } := by
    rw [List.find?_map, List.find?_filter]; congr 2; funext r
    simp only [Function.comp, Row.is, Row.ro, beq_self_eq_true, Bool.true_and]; rw [Bool.eq_iff_iff]; simp
  rw [h1, h2]
  cases w.rows.find? (Row.is p a) <;> rfl

/-- **Nobody but the child notices a fork**, the parent neither. -/
theorem fork_is_private (w : World) (p c q : Nat) (hq : q ≠ c) (b : Nat) : (w.fork p c).sees q b = w.sees q b := by
  unfold World.fork
  split
  · rfl
  simp only [World.sees, World.at, List.find?_append, find_ro]
  have h1 : ((w.rows.filter fun r => r.prog == p).map fun r => { r.ro with prog := c }).find? (Row.is q b) = none := by
    rw [List.find?_eq_none]; intro r hr; obtain ⟨s, _, rfl⟩ := List.mem_map.mp hr; simp [Row.is, Ne.symm hq]
  rw [h1]
  cases w.rows.find? (Row.is q b) with
  | none => rfl
  | some r => simp only [Option.none_or, Option.map_some]; split <;> rfl

theorem touch_is_private {w : World} (hw : Reachable w) (p a n v q b : Nat) (hq : ¬(q = p ∧ b = a)) :
    (w.touch p a n v).sees q b = w.sees q b := by
  unfold World.touch
  split
  · next h =>
    simp only [World.sees, World.at]
    rw [find_cons _ _ hq]
    cases hs : w.rows.find? (Row.is q b) with
    | none => rfl
    | some s => simp [put, free_is_free hw n h.2 s (List.mem_of_find?_eq_some hs)]
  · rfl

theorem unmap_is_private (w : World) (p a q b : Nat) (hq : ¬(q = p ∧ b = a)) : (w.unmap p a).sees q b = w.sees q b := by
  unfold World.unmap
  split
  · rfl
  · have := find_without w hq; simp only [World.sees, World.at] at this ⊢; rw [this]

theorem exit_is_private (w : World) (p q b : Nat) (hq : q ≠ p) : (w.exit p).sees q b = w.sees q b := by
  simp only [World.sees, World.at, World.exit, List.find?_filter]
  congr 2; funext r; rw [Bool.eq_iff_iff]; simp only [Row.is]; simp
  intro h1 _; exact h1 ▸ hq

/-- **Whatever one program does, no other reads anything else afterwards.** Except for one that this very step makes: it had
no memory before. -/
theorem programs_are_apart {w : World} (hw : Reachable w) (p q : Nat) (hq : q ≠ p) (o : Op) (hc : ∀ c, o = .fork c → q ≠ c) (b : Nat) :
    (w.step p o).sees q b = w.sees q b := by
  cases o with
  | touch a n v => exact touch_is_private hw p a n v q b (fun e => hq e.1)
  | write a n h => exact write_is_private hw p a n h q b (fun e => hq e.1)
  | unmap a => exact unmap_is_private w p a q b (fun e => hq e.1)
  | exit => exact exit_is_private w p q b hq
  | fork c => exact fork_is_private w p c q (hc c rfl) b

end Fork
