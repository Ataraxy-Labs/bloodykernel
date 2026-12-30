# Proofs in Rattle about small page table functions

**This does not prove the kernel.** The kernel is written in Blood, and no part of its own code is checked here. This folder holds copies, written by hand in [Rattle](https://github.com/anthropics/rattle), of a few of its small functions that work on 64-bit numbers, and proofs about these copies. That a copy says the same as the kernel's line is checked by nobody but the reader: the line of Blood stands above or beside each one in [src/main.rt](src/main.rt). If the kernel changes, these proofs do not notice.

The copies are of `is_ro`, `make_ro`, `make_rw`, `entry` (kernel/x86/x86.blood), `pkey_bits` (kernel/x86/wide.blood), `frame_of` (kernel/src/mm.blood), and `is_wide`, `wide_table`, `wide_fork` (kernel/x86/huge.blood), with the constants of the x86 version.

## What is proved

For all inputs in the stated range. The exact statements are the `requires` and `ensures` lines in [src/main.rt](src/main.rt), with the words of [specs/Lib.antt](specs/Lib.antt).

- **An entry gives its frame back.** `frame_of(entry(f, ..)) == f` for every `f` below 2^36 and every combination of rights. The bits for "present", "user", "may write", "never run", "shared" and the protection key say what was asked for.
- **`make_ro` changes only the write bit.** The result is read-only, and the frame number and all other bits stay. The same for `make_rw`, which sets it. `make_ro` twice is `make_ro` once.
- **The table of a 2 MB page that is written late** (`wide_table`). If the frame of `e` is a multiple of 512, then after the loop all 512 entries are there, entry `i` has the frame of `e` plus `i`, and the rights are those of `e`. If `e` is read-only, none of the 512 may be written through.
- **The mark `WIDE_LATER`** can be set on a frame number below 2^32 and taken off again, and the number is the same. The test sees it where it is set and not where it is not.
- **A fork of a 2 MB page** (`wide_fork`). Afterwards the parent's entry and the child's are the same and read-only, and the parent's table, if it was written, still says the same as the parent's entry. This assumes that the table said the same as the entry before. If the child then asks for its table, it gets 512 entries, all read-only.
- None of these functions overflows, divides by zero, reads past an array or runs forever.

## What is not proved

- Anything about the kernel's own code, or about the Blood compiler.
- That the kernel keeps the conditions: that the frame of a 2 MB page is a multiple of 512, that frame numbers are below 2^32, and that a table says the same as its 2 MB entry before a fork.
- Anything about memory as the kernel sees it. The kernel writes to addresses; the copies write to an array and to references that cannot overlap. Other processors, the order of writes, and what a processor still remembers of old entries (the TLB) do not occur here.
- What the processor does with an entry. The contracts say which bits are set, not what they mean.
- Bits 3 to 6 and 8 to 11 of what `entry` makes, and the unused bits above the frame number. The code sets some of them, and no contract speaks of them.
- `wide_fork` is shortened. What is left out stands above it.
- The ARM version.
- `main`, which only prints a few numbers.

## Checking it

    ./check.sh

It needs Docker and the network, downloads 300 MB, takes about 4 GB of disk while it runs, and writes nothing to this folder. The image stays with Docker afterwards. On an Apple M5 Pro with an emulated x86-64, four processors and a fast network two runs took 74 and 53 seconds, 17 and 12 of them for the proof. From the output of the second on 30 December 2026:

    /download/rattle.tar.xz: OK
    cargo-rattle 0.1.0-preview.4+9e57822798fe
          Proved `pagetable` (5 steps, 7.9s)
    13 proved, 0 proved up to assumptions, 0 unproved, 1 with no contract, 0 foreign

## Which Rattle, and what it trusts

Release `0.1.0-preview.4` of [rattle-foundation/rattle](https://github.com/rattle-foundation/rattle/releases/tag/v0.1.0-preview.4), commit `9e57822798fe1ee3dd8db771fc9cd88ac631c053`. This is a changed copy that volunteers maintain, not Anthropic's own repository, which has no binaries and takes four to six hours to build. `check.sh` holds the SHA-256 of the download. Both projects call their work a preview that nobody has audited.

No axiom is used and no function is left unproved. According to Rattle's [threat model](https://github.com/rattle-foundation/rattle/blob/v0.1.0-preview.4/rattle/docs/THREAT_MODEL.md), a proof still trusts:

- AnTT, the proof checker (its kernel, elaborator and cache), which is not itself verified;
- the front end, which turns the source into the form that the proofs are about, and which has known bugs;
- the definitions: what that form means, the program logic, and the contracts of the standard library;
- the models of x86-64 and Linux, which are tested and not proved to match real ones;
- the program that drives all this, the `rattle` executable as it was built, and what it links.

Here also: the proofs of Rattle's standard library come checked with the release and are not checked again, and Docker may run it all on an emulated processor. A program with a proof may still run out of stack.

The threat model lists known holes. A proof is only as good as its contract, so read the contracts.
