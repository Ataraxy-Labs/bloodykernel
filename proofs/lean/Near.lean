/-!
# Nobody who sleeps is forgotten

With hundreds of programs asleep, the kernel does not look at all of them whenever it seeks work. It keeps a list, `near`, of
those worth a look. Whoever lies down until a time comes, or until somebody wakes him, leaves the list, and his time is written
into another one, `times`. The code is `near_leave`, `near_join`, `near_due` and `woke_one` in `kernel/src/ears.blood`, and
`seat_hands` in `kernel/x86/x86.blood`.

Proved here, of a model: whatever programs do, in any order, each sleeper's time is found when it comes. That hangs on one rule
which the code never said: **whoever is up is on the list**. `seat_hands` once gave a processor to a sleeper whose time had come
and did not put him back. `forgotten` shows what followed: his next sleep never ended.

The model leaves out bells, signals, and the making of the whole list anew, which puts such a mistake right again.
-/
namespace Near

/-- `up`: runs, or was woken and waits for a processor. `till (some d)` sleeps until `d`, or until it is woken. -/
inductive Task where
  | up
  | till (d : Option Nat)

structure World where
  task : Nat → Task
  near : Nat → Bool
  times : Nat → Nat → Bool -- is there an entry for this time and this task

/-- Everybody is up, and on the list. -/
def start : World := ⟨fun _ => .up, fun _ => true, fun _ _ => false⟩

def put (f : Nat → α) (i : Nat) (v : α) : Nat → α := fun j => if j = i then v else f j

/-- Task `i`, which is up, lies down. `near_leave`: only who is found on the list leaves it and has his time written down. -/
def World.lie (w : World) (i : Nat) (d : Option Nat) : World :=
  ⟨put w.task i (.till d), if w.near i then put w.near i false else w.near,
   fun e j => w.times e j || (w.near i && decide (j = i) && decide (d = some e))⟩

/-- `woke_one`: somebody wakes `i`, which goes on the list. -/
def World.wake (w : World) (i : Nat) : World := { w with task := put w.task i .up, near := put w.near i true }

/-- `near_due`: it is `now`. Entries whose time has come go, and who still sleeps until then goes on the list. -/
def World.due (w : World) (now : Nat) : World :=
  { w with
    near := fun i => w.near i || (match w.task i with | .till (some d) => decide (d ≤ now) && w.times d i | _ => false)
    times := fun d i => w.times d i && !decide (d ≤ now) }

/-- `seat_hands`: a sleeper whose time has come gets the processor of the one that lies down. `back`: he is put on the list again. -/
def World.hand (back : Bool) (w : World) (i : Nat) : World :=
  { w with task := put w.task i .up, near := if back then put w.near i true else w.near }

inductive Op where
  | lie (i : Nat) (d : Option Nat) | wake (i : Nat) | due (now : Nat) | hand (i now : Nat)

/-- What may happen: only who is up lies down, and a processor is handed only to a sleeper whose time has come. -/
def World.may (w : World) : Op → Prop
  | .lie i _ => w.task i = .up
  | .hand i now => ∃ d, w.task i = .till (some d) ∧ d ≤ now
  | _ => True

def World.step (back : Bool) (w : World) : Op → World
  | .lie i d => w.lie i d
  | .wake i => w.wake i
  | .due now => w.due now
  | .hand i _ => w.hand back i

inductive Reachable (back : Bool) : World → Prop where
  | start : Reachable back start
  | step {w : World} (o : Op) : Reachable back w → w.may o → Reachable back (w.step back o)

/-- Whoever is up is on the list, and every other sleeper's time is written down. -/
structure Good (w : World) : Prop where
  up : ∀ i, w.task i = .up → w.near i = true
  time : ∀ i d, w.task i = .till (some d) → w.near i = true ∨ w.times d i = true

theorem Good.start : Good start := ⟨fun _ _ => rfl, fun _ _ h => by simp [Near.start] at h⟩

theorem Good.lie {w : World} (g : Good w) (i : Nat) (d : Option Nat) (h : w.task i = .up) : Good (w.lie i d) := by
  have hn := g.up i h
  constructor
  · intro j hj
    by_cases e : j = i
    · simp [World.lie, put, e] at hj
    · simp only [World.lie, put, e, ite_false] at hj
      simpa [World.lie, put, e, hn] using g.up j hj
  · intro j t hj
    by_cases e : j = i
    · simp only [World.lie, put, e, ite_true, Task.till.injEq] at hj
      right; simp [World.lie, e, hn, hj]
    · simp only [World.lie, put, e, ite_false] at hj
      rcases g.time j t hj with a | a
      · left; simpa [World.lie, put, e, hn] using a
      · right; simp [World.lie, a]

/-- Putting somebody up and on the list keeps the rule: a wake does it, and so does a processor that is handed over. -/
theorem Good.raise {w : World} (g : Good w) (i : Nat) : Good { w with task := put w.task i .up, near := put w.near i true } := by
  constructor
  · intro j hj
    by_cases e : j = i
    · simp [put, e]
    · simp only [put, e, ite_false] at hj ⊢; exact g.up j hj
  · intro j t hj
    by_cases e : j = i
    · simp [put, e] at hj
    · simp only [put, e, ite_false] at hj ⊢; exact g.time j t hj

theorem Good.due {w : World} (g : Good w) (now : Nat) : Good (w.due now) := by
  constructor
  · intro j hj
    have := g.up j hj
    simp [World.due, this]
  · intro j t hj
    have hj' : w.task j = .till (some t) := hj
    rcases g.time j t hj' with a | a
    · left; simp [World.due, a]
    · by_cases l : t ≤ now
      · left; simp [World.due, hj', l, a]
      · right; simp [World.due, a, l]

theorem Reachable.good {w : World} (h : Reachable true w) : Good w := by
  induction h with
  | start => exact Good.start
  | step o _ m g =>
    cases o with
    | lie i d => exact g.lie i d m
    | wake i => exact g.raise i
    | due now => exact g.due now
    | hand i now => exact g.raise i

/-- **Nobody is forgotten.** Once it is `now`, whoever sleeps until then or earlier is on the list, and is looked at. -/
theorem found_in_time {w : World} (h : Reachable true w) (now i d : Nat) (hs : w.task i = .till (some d)) (hd : d ≤ now) :
    (w.due now).near i = true := by
  rcases h.good.time i d hs with a | a
  · simp [World.due, a]
  · simp [World.due, hs, hd, a]

/-- How it went wrong: task 7 sleeps until 1, is handed a processor at 1 before anybody looked at the clock, and sleeps until 2. -/
def wrong : World := (((start.step false (.lie 7 (some 1))).step false (.hand 7 1)).step false (.lie 7 (some 2)))

/-- **Without putting him back, a sleeper is forgotten**: this can happen, and he is not found at any time, however late. -/
theorem forgotten : Reachable false wrong ∧ wrong.task 7 = .till (some 2) ∧ ∀ now, (wrong.due now).near 7 = false := by
  refine ⟨.step _ (.step _ (.step _ .start rfl) ⟨1, rfl, Nat.le_refl 1⟩) rfl, rfl, ?_⟩
  intro now
  simp [wrong, World.due, World.step, World.lie, World.hand, start, put]

end Near
