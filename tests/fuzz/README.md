# A small fuzzer

`fuzz.c` makes random system calls from a seed; `run.py` runs them in short QEMU
machines on this kernel and on a real Linux 6.12, and judges the result. No code
from syzkaller or any other fuzzer; it is written for this repository.

```sh
# needs qemu-system-x86_64, mkfs.ext4 and a static x86-64 C compiler
python3 tests/fuzz/run.py --linux vmlinuz --module virtio_blk.ko seq        # one process, both kernels
python3 tests/fuzz/run.py storm                                             # many at once, this kernel only
python3 tests/fuzz/run.py pairs                                             # programs that work together
python3 tests/fuzz/run.py show files 1234 [KEEP]                            # what both say to one sequence
```

Everything a run does follows from `--seed`, which is printed first; the same
seed gives the same calls. Areas: `files memory pipes sockets events signals
processes all`, each starting where faults are likely for a running agent.

**What it covers.** `seq` makes sequences of mostly valid, partly odd calls
(bad pointers, huge lengths, closed or wrong descriptors, wrong flags) in one
process, in forks and in threads, and holds the answer (return value, errno,
bytes read) against Linux's, with what may differ between two machines
(addresses, pids, inode numbers, times) renamed by first appearance. A
difference is cut down (`cut`) to the few calls that still cause it. `storm`
runs four processors flat out and a watchdog checks each second that the machine
still answers (a file, a child, a pipe) and that free memory comes back. `pairs`
runs programs that must reach a known end — pipes and sockets in order, a
ping-pong where every wake-up counts, shared files, futex locks, appends,
renames, pages swapped under a reader — so a lost wake-up or wrong byte shows up
as a hang or a `WRONG` line.

**What it cannot see.** It compares against Linux 6.12, not 6.17, so a few lines
differ for that reason alone (`tests/README.md`); it judges only what a call
returns and what it writes, not timing, scheduling fairness, or the shape of
internal data. It drives the loopback only, no real network or disk hardware. It
finds a freeze or crash only if a short machine hits it; a leak only if it shows
in free memory or open-file counts within a round. Each processor may keep 2 MB
ready for its next large page, which counts as used, so up to 3 MB of loss in the
last rounds is not reported. `pairs` needs a correct run
to finish, so it cannot judge a program that never terminates on Linux either.
It does not prove absence of faults, only the ones a seed happens to reach.
