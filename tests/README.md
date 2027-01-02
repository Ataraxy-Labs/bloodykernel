# The tests

`programs/` has small Python programs that ask the kernel odd questions and print the answers. `linux/` has what a real Linux 6.18 printed (6.12 for `told`, `copies`, `segments`, `found`, `halves`, `bounds`, `writes`, `cuts`, `loops`, `devs`, `room`, `plates`, `folders`, `owncopy`, `wire`, `names`, `nlinks`, `forget`, `pivots`, `wants`, `doors`, `begins`, `sooner`, `shuts`, `lends`, `waits`, `filters`, `turned`, `heard`, `beside`, `ownstat`, `timed`, `mates`, `seen`, `quick`, `apart`, `takes`, `enters`, `spent`, `typed`, `handed`, `ferries`, `passes`, `ways`, `gives`, `shares`, `rows`, `dozes`, `leftover`, `refused`, `bundles`, `urges`, `evenly`, `behind`, `reopens`, `afar`, `strewn`, `nought`, `mingled`, `brims`, `holes`, `hears`, `glances`, `senders`, `steers`, `deeps`, `husks`, `oneself`, `listed`, `passing`, `rising`, `joins`, `partings`, `numbers`, `dues`, `parted`, `vacant`, `waited`, `ticked`, `placed`, `firsts` and `floors`). `run.py` starts each program in a machine of its own and compares the two.

```sh
tools/disk.sh tests out/tests.ext4
python3 tests/run.py                       # all of them; --qemu without /dev/kvm
python3 tests/run.py nets overlay          # only these
```

`writes.py` can also take an empty ext4 disk, whose files may go: `python3 writes.py /dev/vda` inside a machine writes them there, too, and looks at every byte again after the disk was mounted anew. It says more with several processors (`--cpus 4`).

A program whose first line begins with `# twice in the same memory` is started twice in QEMU, the second time in the memory the first run left, as after a reset. Firecracker has no such start.

A program whose first line begins with `# with another machine` gets a network card, with `peer.py` at the other end of its wire. It runs only with `--qemu`.

`names.py` and `nlinks.py` can also take an empty ext4 disk, whose files may go: `python3 names.py /dev/vda` inside a machine makes the names there, too, and looks at them again after the disk was mounted anew. It says more with several processors (`--cpus 4`).

Not every line that differs is a fault. Some tell how that Linux was built or how fast the machine is, and in a few places Linux 6.17, which this kernel follows, answers differently from 6.18. `python3 tests/run.py --linux path/to/vmlinux` asks a Linux of your own.
