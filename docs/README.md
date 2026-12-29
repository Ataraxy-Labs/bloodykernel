# How the source is laid out

The full documentation is at https://bloodykernel.useland.dev/docs/. This page is for people who want to read the code.

| Folder | What is in it |
|---|---|
| `kernel/src` | what does not depend on the processor: programs, files, sockets, containers, `/proc` |
| `kernel/x86` | the x86-64 machine: start, page faults, disks, network cards, ext4, TCP |
| `tools` | makes a disk, starts a machine |
| `tests`, `bench` | compare it with Linux |

## Where to begin

1. `kernel/x86/boot.S` is the first instruction, and the way into a program and back.
2. `kernel/x86/machine.c` has memory, processors, clocks and interrupts. It is the ground the Blood code stands on.
3. `kernel/x86/main.blood` sets everything up and starts the first program.
4. `kernel/src/world.blood` has the one large record that holds all state.
5. `kernel/src/sys.blood` is the list of system calls and the loop that runs programs.

Every file begins with a few lines that say what it is for.

## Words you will meet

- **World**: everything the kernel knows, in one record.
- **The one lock**, or **the gate**: only one processor at a time may change the World. "Without the one lock" marks the calls that need not wait for it.
- **Seat**: a processor, as the kernel sees it.
- **Card**: a short note about an open file or a range of memory, so that a call can be answered without the one lock.
- **The Mac**: an early version of this kernel ran as a program on a Mac. Some files in `kernel/src` still speak of it, and some code there is never reached on x86-64: `save.blood` and `copy.blood`, and parts of `net.blood` and `host.blood`.
- **Names on the command line** such as `cards=few` or `late=off` switch one part off, to measure it or to look for a fault. Those with `tease` break a rule on purpose, so that a test can prove it notices. Never use them otherwise.
