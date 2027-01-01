#!/usr/bin/env python3
"""run.py [--qemu] [--linux VMLINUX] [--at-once N] [NAME...]   runs the programs in tests/programs, each in a machine of its own, and compares what they print.

Without --linux: with tests/linux, where the answers of a real Linux 6.18 (Alpine's, x86-64) are kept.
With --linux: with that Linux, asked now in the same kind of machine. This kernel follows Linux 6.17, so an older one answers some questions differently.
What every program printed is in out/tests. The words of a differing line say more than the count: some lines tell how that Linux was built, or are never twice the same."""
import argparse, collections, concurrent.futures, difflib, hashlib, os, socket, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H) + '/tools'); import machine
a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument('--qemu', action='store_true'); a.add_argument('--linux'); a.add_argument('--kernel', default=machine.HERE + '/out/bloodykernel'); a.add_argument('--disk', default=machine.HERE + '/out/tests.ext4')
a.add_argument('--at-once', type=int, default=2); a.add_argument('--cpus', type=int, default=1); a.add_argument('--limit', type=int, default=300, help='seconds for one program'); a.add_argument('names', nargs='*'); o = a.parse_args()
names = o.names or sorted(f[:-3] for f in os.listdir(H + '/programs') if f != 'fewer.py')
none = [] if o.linux else [n for n in names if not os.path.exists(f'{H}/linux/{n}.txt')] # the recorded Linux was built without what these ask for
if none: print('no recorded answer, only with --linux:', *none); names = [n for n in names if n not in none]
if not o.qemu:
    far = [n for n in names if open(f'{H}/programs/{n}.py').readline().startswith('# with another machine')]
    if far: print('only with --qemu:', *far); names = [n for n in names if n not in far]
os.makedirs(machine.HERE + '/out/tests', exist_ok=True)

def wire():
    "two free ports: the ends of a wire between QEMU and peer.py"
    a, b = (socket.socket(socket.AF_INET, socket.SOCK_DGRAM) for _ in range(2))
    with a, b: a.bind(('127.0.0.1', 0)); b.bind(('127.0.0.1', 0)); return a.getsockname()[1], b.getsockname()[1]

def ask(name, kernel, linux):
    "what the program printed in a machine with this kernel, line by line, and how it ended"
    with tempfile.TemporaryDirectory() as t:
        first = open(f'{H}/programs/{name}.py').readline(); far = first.startswith('# with another machine')
        second = t + '/second' if first.startswith('# with a second disk') else None
        if second: open(second, 'wb').truncate(64 << 20)
        c = machine.command(['/p/guest.sh', name], kernel, o.disk, linux, o.cpus, 1024, o.qemu, t, 'ip=10.0.2.15::10.0.2.2:255.255.255.0::eth0:off' if far else '', second=second)
        if o.qemu and first.startswith('# twice in the same memory'): # Firecracker has no such start: there it runs once
            c[c.index('-M') + 1] += ',memory-backend=ram'; c += ['-object', f'memory-backend-file,id=ram,size=1024M,mem-path={t}/ram,share=on']
            try: subprocess.run(c, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=o.limit)
            except subprocess.TimeoutExpired: pass
        if far:
            p, q = wire(); peer = subprocess.Popen([sys.executable, H + '/peer.py', str(p), str(q)])
            c += ['-netdev', f'socket,id=n,udp=127.0.0.1:{p},localaddr=127.0.0.1:{q}', '-device', 'virtio-net-device,netdev=n,mac=02:00:00:00:09:02']
        try: b = subprocess.run(c, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=o.limit).stdout
        except subprocess.TimeoutExpired as e: b = e.stdout or b''
        if far: peer.kill(); peer.wait()
        outside = ['the disk ' + hashlib.md5(open(second, 'rb').read()).hexdigest()] if second else [] # where a write really went only shows from outside
    s = b.decode(errors='replace').replace('\r', ''); s = s.split('MACHINE-STARTS\n', 1)[-1]
    if 'MACHINE-ENDS' not in s: return s.split('\n'), 'did not end'
    s, e = s.rsplit('MACHINE-ENDS', 1); return s.rstrip('\n').split('\n') + outside, 'code ' + e.split('\n')[0].strip()

def one(name):
    got, end = ask(name, o.kernel, False)
    want = ask(name, o.linux, True)[0] if o.linux else open(f'{H}/linux/{name}.txt', errors='replace').read().rstrip('\n').split('\n')
    open(f'{machine.HERE}/out/tests/{name}.txt', 'w').write('\n'.join(got) + '\n')
    return name, end, len(want), sum((collections.Counter(want) & collections.Counter(got)).values()), [l for l in difflib.unified_diff(want, got, 'linux', 'here', lineterm='', n=0) if l[:2] not in ('--', '++', '@@')]

lines = same = 0; whole = []; other = []
with concurrent.futures.ThreadPoolExecutor(o.at_once) as x:
    for name, end, n, k, diff in x.map(one, names):
        lines += n; same += k; ok = n == k and end == 'code 0' and not diff; (whole if ok else other).append(name)
        print(f'{name:10} {k} of {n} lines the same, {end}', flush=True)
        for l in diff[:20]: print('    ' + l[:200])
print(f'{len(whole)} of {len(names)} programs print exactly what Linux prints; {same} of {lines} lines are the same')
sys.exit(1 if other else 0)
