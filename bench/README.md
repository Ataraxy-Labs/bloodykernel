# The benchmark

Things everybody does in a shell, timed on Linux and on Bloody Kernel: starting Python and Node, git, grep, copying and unpacking a project, SQLite, Postgres. The project is a copy of Python's own library, so there is nothing to download but the tools.

You need an x86-64 Linux server with `/dev/kvm`, Firecracker, Python 3, Docker (or `sudo tools/disk.sh bench out/bench.ext4` once, without it), and the kernel from `kernel/build.sh`. For the other side you need a Linux kernel made for Firecracker (`vmlinux`). The Firecracker project has one ready:

```sh
curl -fsSo vmlinux https://s3.amazonaws.com/spec.ccfc.min/firecracker-ci/v1.15/x86_64/vmlinux-6.1.155
```

Then:

```sh
python3 bench/run.py --linux vmlinux
```

Any `vmlinux` that Firecracker can start will do. Linux protects itself against attacks through the processor (Spectre and others), and that costs it time. Bloody Kernel mostly does not. `--mitigations off` starts Linux without these protections, and `--mitigations both` measures it both ways.

Both get the same machine, the same disk and the same Firecracker, and they take turns. Linux is started with the words that Firecracker recommends. At the end there is one table, and a line that says whether both gave the same answers.

Use a server that has nothing else to do. The numbers in the main README come from an earlier form of this script on one cloud server, so yours will differ.
