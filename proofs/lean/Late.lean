/-!
# Page tables that are written late

A 2 MB page is one wide entry in the table above, and behind it stands a table of 512 small entries, which the kernel uses
when it has to change a single page. A fork used to copy that table for the child. Now it only marks it as `later`, and
whoever first asks for it writes it from the wide entry. The code is `wide_table` and `wide_fork` in `kernel/x86/huge.blood`.

Proved here, of a model: nobody can tell the difference. Whatever is done, in any order, both ways show the same entries.
-/
namespace Late

/-- What an entry says: which page, may it be written, and the other rights, which nothing here changes. -/
structure Entry where
  frame : Nat
  rw : Bool
  rights : Nat
deriving DecidableEq

def Entry.ro (e : Entry) : Entry := { e with rw := false }
def Entry.writable (e : Entry) : Entry := { e with rw := true }
/-- The small entry at place `i` that says what the wide entry says. -/
def Entry.small (e : Entry) (i : Fin 512) : Entry := { e with frame := e.frame + i }

inductive Table where
  | written (t : Fin 512 → Entry)
  | later

/-- One program's 2 MB: the wide entry and the table behind it. -/
structure Wide where
  entry : Entry
  table : Table

/-- `wide_table`: whoever asks for the table gets it written. -/
def Wide.ask (x : Wide) : Fin 512 → Entry :=
  match x.table with
  | .written t => t
  | .later => x.entry.small

/-- The parent's side of `wide_fork`: nobody may write any more. A table that is still to be written is left alone. -/
def Wide.freeze (x : Wide) : Wide :=
  ⟨x.entry.ro, match x.table with | .written t => .written fun i => (t i).ro | .later => .later⟩
/-- The child, as it was before: with a copy of the table. -/
def Wide.childNow (x : Wide) : Wide := ⟨x.entry.ro, .written x.freeze.ask⟩
/-- The child, as it is now. -/
def Wide.childLater (x : Wide) : Wide := ⟨x.entry.ro, .later⟩
/-- All 512 pages are one program's again: the table is asked for before the wide entry changes, as `wide_fault` does it. -/
def Wide.thaw (x : Wide) : Wide := ⟨x.entry.writable, .written fun i => (x.ask i).writable⟩

/-- The table, where there is one, says what the wide entry says. -/
def Wide.Agrees (x : Wide) : Prop := x.ask = x.entry.small

theorem Wide.Agrees.freeze {x : Wide} (h : x.Agrees) : x.freeze.Agrees := by
  unfold Wide.Agrees Wide.ask at *
  obtain ⟨e, t⟩ := x
  cases t with
  | later => rfl
  | written t => funext i; exact congrArg Entry.ro (congrFun h i)

theorem Wide.Agrees.thaw {x : Wide} (h : x.Agrees) : x.thaw.Agrees := funext fun i => congrArg Entry.writable (congrFun h i)
theorem Wide.Agrees.childLater (x : Wide) : x.childLater.Agrees := rfl

/-- **A child that writes its table late finds in it what a copy would have held.** -/
theorem late_is_now {x : Wide} (h : x.Agrees) : x.childLater.ask = x.childNow.ask := h.freeze.symm

inductive Op where
  | ask | freeze | thaw | child

/-- The two kernels side by side: `late` follows the new way, the other one copies. -/
def step (late : Bool) (x : Wide) : Op → Wide
  | .ask => ⟨x.entry, .written x.ask⟩
  | .freeze => x.freeze
  | .thaw => x.thaw
  | .child => if late then x.childLater else x.childNow

/-- **No sequence of forks, questions and changes tells them apart**: the wide entry and all 512 small ones stay the same.
`child` goes on as the child, `freeze` as the parent. -/
theorem same_forever (ops : List Op) (x y : Wide) (hx : x.Agrees) (hy : y.Agrees) (he : x.entry = y.entry) :
    (ops.foldl (step true) x).entry = (ops.foldl (step false) y).entry ∧
    (ops.foldl (step true) x).ask = (ops.foldl (step false) y).ask := by
  induction ops generalizing x y with
  | nil => exact ⟨he, hx.trans (he ▸ hy.symm)⟩
  | cons o ops ih =>
    refine ih _ _ ?_ ?_ ?_
    · cases o
      · exact hx
      · exact hx.freeze
      · exact hx.thaw
      · exact Wide.Agrees.childLater x
    · cases o
      · exact hy
      · exact hy.freeze
      · exact hy.thaw
      · exact hy.freeze
    · cases o <;> simp [step, Wide.freeze, Wide.thaw, Wide.childLater, Wide.childNow, he]

theorem Wide.Agrees.step {x : Wide} (h : x.Agrees) : ∀ o, (step true x o).Agrees
  | .ask => h
  | .freeze => h.freeze
  | .thaw => h.thaw
  | .child => Wide.Agrees.childLater x

/-- **Whatever was done before, small entry `i` shows the `i`th page of the 2 MB**, with the wide entry's rights. -/
theorem always_the_right_page (ops : List Op) (x : Wide) (h : x.Agrees) (i : Fin 512) :
    let y := ops.foldl (step true) x
    (y.ask i).frame = x.entry.frame + i ∧ (y.ask i).rw = y.entry.rw ∧ (y.ask i).rights = x.entry.rights := by
  induction ops generalizing x with
  | nil => simp only [List.foldl_nil]; rw [h]; exact ⟨rfl, rfl, rfl⟩
  | cons o ops ih =>
    have := ih (step true x o) (h.step o)
    cases o <;> exact this

/-- **In the child of a fork no small entry may be written**, however late its table comes. -/
theorem child_is_read_only (x : Wide) (i : Fin 512) : (x.childLater.ask i).rw = false := rfl

end Late
