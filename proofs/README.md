# Proofs

**The kernel as a whole is not formally proven.** Two of its memory rules and one about sleeping are, as models written by hand
in [Lean](https://lean-lang.org), and nine small page table functions are, as copies written by hand in
[Rattle](https://github.com/rattle-foundation/rattle). The proofs hold for the models and the copies. That the kernel's code
does the same is checked by reading and by tests, not by a proof.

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

[`lean/Near.lean`](lean/Near.lean): who is looked at when a processor is free. The kernel keeps a list of the programs worth a
look, and another of when the sleepers' times come. For programs that sleep, wake each other and hand each other a processor in
any order:

- Whoever runs or can run is on the list, and the time of everybody else is written down (`Reachable.good`).
- When a sleeper's time has come, he is found (`found_in_time`).
- Without one line in `seat_hands` a sleeper is lost for ever (`forgotten`). The kernel lacked that line for some hours.

[`rattle/`](rattle/README.md): the arithmetic of page table entries. An entry gives its page number and rights back, taking the
right to write away changes nothing else, and a table written late says what its 2 MB entry says, in all 512 places. The table
is written by a loop, as in the kernel. Its README says what is assumed and what Rattle itself trusts.

## What is not

The models do one thing at a time. They leave out several processors and threads, the processor's cache of addresses (TLB),
memory shared on purpose, swap, and running out of memory. `Near.lean` leaves out bells, signals, and the making of the whole list
anew. Files, the network, permissions and everything else in the kernel
have no proofs.

## Check them

Install [elan](https://github.com/leanprover/elan), then:

```sh
cd proofs/lean
lean Fork.lean && lean Late.lean && lean Near.lean
```

No output means that every proof holds. None uses `sorry` or an axiom beyond Lean's three usual ones.

For Rattle, with Docker and the network: `proofs/rattle/check.sh`.
