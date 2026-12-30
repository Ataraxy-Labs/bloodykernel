# Proofs

**The kernel as a whole is not formally proven.** Two of its memory rules are, as models written by hand in
[Lean](https://lean-lang.org). The proofs hold for the models. That the kernel's code does what the models say is checked by
reading and by tests, not by a proof.

## What is proved

[`lean/Fork.lean`](lean/Fork.lean): sharing memory after a fork. For any programs that map, write, unmap, fork and exit in any
order:

- What one program does never changes what another one reads (`programs_are_apart`).
- A child reads what its parent reads (`child_sees_parent`), and a writer reads what it wrote (`write_is_seen`).
- A page that may be written is shown in one place only, and the count of its users is right (`Reachable.good`).
- A page without users is shown nowhere, so handing it out again takes it from nobody (`free_is_free`).

[`lean/Late.lean`](lean/Late.lean): page tables for 2 MB pages that a child writes only when it needs them. For any sequence of
forks and changes:

- They show the same entries as tables copied at the fork (`same_forever`).
- Each small entry shows the right page (`always_the_right_page`), and none in a new child may be written
  (`child_is_read_only`).

## What is not

The models do one thing at a time. They leave out several processors and threads, the processor's cache of addresses (TLB),
memory shared on purpose, swap, and running out of memory. Files, the network, permissions and everything else in the kernel
have no proofs.

## Check them

Install [elan](https://github.com/leanprover/elan), then:

```sh
cd proofs/lean
lean Fork.lean && lean Late.lean
```

No output means that every proof holds. None uses `sorry` or an axiom beyond Lean's three usual ones.
