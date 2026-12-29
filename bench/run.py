#!/usr/bin/env python3
"""run.py --linux VMLINUX [--mitigations on|off|both] [--rounds N]   everyday commands on Linux and on Bloody Kernel, in Firecracker, on this server.

Needs an x86-64 Linux server with /dev/kvm that this user may use, Firecracker (on the PATH, or FIRECRACKER=...), docker, and out/bloodykernel (kernel/build.sh).
VMLINUX is any Linux kernel that Firecracker can start; Firecracker's own guide says where to get one:
https://github.com/firecracker-microvm/firecracker/blob/main/docs/getting-started.md

Both kernels get the same machine (2 processors, 4 GB), the same disk and the same Firecracker, and take turns. Linux is started with the words Firecracker recommends.
Linux protects itself against attacks through the processor (Spectre and others), which costs time, and Bloody Kernel mostly does not. --mitigations off starts Linux
without these protections (mitigations=off), both measures it both ways.
First the start of a machine is measured (1 GB, 11 times each): from starting Firecracker until the first program runs, and the memory Firecracker holds by then.
Run it on a server that has nothing else to do."""
import argparse, os, subprocess, sys, tempfile, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H) + '/tools'); import machine
a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument('--linux', required=True); a.add_argument('--kernel', default=machine.HERE + '/out/bloodykernel'); a.add_argument('--disk', default=machine.HERE + '/out/bench.ext4')
a.add_argument('--mitigations', choices=('on', 'off', 'both'), default='on'); a.add_argument('--rounds', type=int, default=3); a.add_argument('--starts', type=int, default=11); a.add_argument('--cpus', type=int, default=2); a.add_argument('--mem', type=int, default=4096); o = a.parse_args()
KERNELS = [*([('Linux', o.linux, True, '')] if o.mitigations != 'off' else []), *([('Linux, mitigations=off', o.linux, True, 'mitigations=off')] if o.mitigations != 'on' else []), ('Bloody Kernel', o.kernel, False, '')]
if not os.path.exists(o.disk): print('making the disk with Python, git, Node and Postgres, once', flush=True); subprocess.run([machine.HERE + '/tools/disk.sh', 'bench', o.disk], check=True)
for f in (o.disk, o.linux, o.kernel): # so that the first machine does not wait for the server's own disk
    with open(f, 'rb') as x:
        while x.read(1 << 24): pass
middle = lambda v: sorted(v)[len(v) // 2]

def lines(program, kernel, linux, more, mem, limit):
    "starts a machine; gives its lines, each with the seconds since the start, and the monitor's process number"
    with tempfile.TemporaryDirectory() as t:
        c = machine.command(program, kernel, o.disk, linux, o.cpus, mem, False, t, more); b = time.monotonic()
        p = subprocess.Popen(['timeout', '--foreground', '-k', '5', str(limit), *c], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        try:
            for l in p.stdout: yield time.monotonic() - b, l.decode(errors='replace').strip(), p.pid
        finally:
            subprocess.run(['pkill', '-KILL', '-P', str(p.pid)]); p.kill(); p.wait()

def memory(timeout_pid):
    "the most memory Firecracker has held, in MB"
    for c in open(f'/proc/{timeout_pid}/task/{timeout_pid}/children').read().split():
        for l in open(f'/proc/{c}/status'):
            if l.startswith('VmHWM'): return int(l.split()[1]) / 1024
    return 0

start = {k: [] for k, *_ in KERNELS}; mem = {k: [] for k, *_ in KERNELS}; rows = {}; answers = {k: set() for k, *_ in KERNELS}; bad = 0
for i in range(o.starts + 1):
    for k, f, linux, more in KERNELS:
        for t, l, pid in lines(['true'], f, linux, more, 1024, 60):
            if 'MACHINE-STARTS' in l:
                if i: start[k].append(t * 1000); mem[k].append(memory(pid))
                break
        else: bad += 1; print(f'{k}: the machine did not start', flush=True)
for r in range(o.rounds):
    for k, f, linux, more in KERNELS:
        print(f'round {r + 1} of {o.rounds}: {k}', flush=True); end = False
        for t, l, pid in lines(['/bench/guest.sh'], f, linux, more, o.mem, 900):
            w = l.split(' ', 2)
            if l.startswith('KNOWN-BAD'): bad += 1; print('  ' + l, flush=True)
            elif l.startswith('KNOWN-ANSWERS'): answers[k].add(w[1])
            elif l.startswith('KNOWN ') and len(w) == 3: rows.setdefault(w[2], {}).setdefault(k, []).append(float(w[1]))
            elif l.startswith('MACHINE-ENDS'): end = l == 'MACHINE-ENDS 0'; break
        if not end: bad += 1; print(f'  {k}: did not come to its end', flush=True)

names = [k for k, *_ in KERNELS]
def show(name, v, unit, digits):
    if not all(v.get(k) for k in names): print(f'{name:36} no numbers for all of them'); return
    m = [middle(v[k]) for k in names]; print(f'{name:36}' + ''.join(f'{x:24.{digits}f}' for x in m) + f' {unit}  ' + ''.join(f'{x / m[-1]:8.2f}x' for x in m[:-1]))
print('\n' + ' ' * 36 + ''.join(f'{k:>24}' for k in names) + '      Linux / Bloody Kernel: above 1, Bloody Kernel needs less')
show('start a machine', start, 'ms', 0); show('memory of a machine just started', mem, 'MB', 0)
for n, v in rows.items(): show(n, v, 'ms', 2)
same = len(set().union(*answers.values())) == 1 and all(answers.values()); print('all gave the same answers' if same else f'THE ANSWERS DIFFER: {answers}'); sys.exit(0 if same and not bad else 1)
