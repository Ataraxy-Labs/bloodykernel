# The tests

`programs/` has small Python programs that ask the kernel odd questions and print the answers. `linux/` has what a real Linux 6.18 printed (6.12 for `told`, `copies`, `segments`, `found`, `halves` and `bounds`). `run.py` starts each program in a machine of its own and compares the two.

```sh
tools/disk.sh tests out/tests.ext4
python3 tests/run.py                       # all of them; --qemu without /dev/kvm
python3 tests/run.py nets overlay          # only these
```

Not every line that differs is a fault. Some tell how that Linux was built or how fast the machine is, and in a few places Linux 6.17, which this kernel follows, answers differently from 6.18. `python3 tests/run.py --linux path/to/vmlinux` asks a Linux of your own.
