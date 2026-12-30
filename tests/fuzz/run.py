#!/usr/bin/env python3
"""run.py [options] COMMAND ...   random system calls in small machines, on this kernel and on a Linux

  seq   [AREA...]          sequences by one process: the same answers on both? Differences are sorted by kind, one of each is cut down
  storm [AREA...]          many processes and threads at once: does the machine live, and does it give its memory back?
  pairs                    programs that work together (pipes, futexes, files, pages taken away): does each come to its end?
  cut   AREA SEED          cuts one sequence down again
  show  AREA SEED [KEEP]   what both say to one sequence; KEEP is the hexadecimal number `cut` prints

Areas: files memory pipes sockets events signals processes all. Everything a run does follows from --seed, which is printed first.
Needs QEMU, mkfs.ext4 and a C compiler that makes static x86-64 programs. --linux is a kernel for a PC; one whose disk driver is a module needs --module virtio_blk.ko."""
import argparse, bisect, collections, concurrent.futures, os, re, select, shutil, socket, subprocess, sys, tempfile, time
H = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(os.path.dirname(H))
AREAS = 'files memory pipes sockets events signals processes all'.split()
a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument('--kernel', default=TOP + '/out/bloodykernel'); a.add_argument('--linux'); a.add_argument('--module'); a.add_argument('--out', default=TOP + '/out/fuzz')
a.add_argument('--seed', type=int, default=int(time.time()) % 10**8); a.add_argument('--machines', type=int, default=1, help='for each area'); a.add_argument('--each', type=int, default=150, help='sequences in one machine')
a.add_argument('--calls', type=int, default=40, help='in a sequence'); a.add_argument('--at-once', type=int, default=2, help='machines'); a.add_argument('--cpus', type=int, default=4, help='of a machine with a storm or pairs')
a.add_argument('--rounds', type=int, default=8); a.add_argument('--ms', type=int, default=3000, help='a round of a storm'); a.add_argument('--silence', type=int, default=60, help='seconds without a word after which a machine counts as frozen'); a.add_argument('--limit', type=int, default=400, help='seconds for a machine'); a.add_argument('--words', default='', help="more for this kernel's command line")
a.add_argument('--no-cut', action='store_true'); a.add_argument('--known', default=H + '/known.txt', help='kinds of differences that are not looked at again'); a.add_argument('command'); a.add_argument('rest', nargs='*'); o = a.parse_args()
os.makedirs(o.out, exist_ok=True); FUZZ, DISK, RAM = (f'{o.out}/{x}' for x in ('fuzz', 'disk.ext4', 'ram.cpio')); tally = collections.Counter()
KNOWN = [l.strip() for l in open(o.known) if l.strip() and l[0] != '#'] if os.path.exists(o.known) else []

def cpio(files):
    "the image in memory that a Linux starts from"
    b = b''
    for i, (name, mode, data) in enumerate(files + [('TRAILER!!!', 0, b'')]):
        n = name.encode() + b'\0'; h = ('070701' + ''.join('%08x' % x for x in (i + 1, mode, 0, 0, 1, 0, len(data), 0, 0, 5 if mode >> 12 == 2 else 0, 1 if mode >> 12 == 2 else 0, len(n), 0))).encode() + n
        b += h + bytes(-len(h) % 4) + data + bytes(-len(data) % 4)
    return b

def prepare():
    cc = os.environ.get('CC') or next(c for c in ('x86_64-linux-gnu-gcc', 'musl-gcc', 'gcc') if shutil.which(c))
    subprocess.run([cc, '-O1', '-static', '-w', '-o', FUZZ, H + '/fuzz.c', '-lpthread'], check=True)
    with tempfile.TemporaryDirectory() as t:
        for d in 'dev proc sys run tmp disk'.split(): os.mkdir(f'{t}/{d}')
        shutil.copy(FUZZ, t + '/fuzz')
        if os.path.exists(DISK): os.remove(DISK)
        subprocess.run(['mkfs.ext4', '-q', '-F', '-b', '4096', '-d', t, DISK, '200M'], check=True, stderr=subprocess.DEVNULL)
    if o.linux: open(RAM, 'wb').write(cpio([('dev', 0o40755, b''), ('dev/console', 0o20600, b''), ('fuzz', 0o100755, open(FUZZ, 'rb').read())] + ([('vb.ko', 0o100644, open(o.module, 'rb').read())] if o.module else [])))

def where(sock):
    "where the processors of a frozen machine stand, three times: with the names of functions when the kernel's .sym file is next to it"
    names = []; out = []
    if os.path.exists(o.kernel + '.sym') and shutil.which('nm'): names = sorted((int(x[0], 16), x[2]) for x in (l.split(' ', 2) for l in subprocess.run(['nm', '-C', o.kernel + '.sym'], capture_output=True, text=True).stdout.split('\n')) if len(x) > 2 and x[0] and x[1] in 'tT')
    def name(a): k = bisect.bisect(names, (a, '~')) - 1; return f'{names[k][1]}+{a - names[k][0]:x}' if names and k >= 0 and a >> 63 else hex(a)
    for _ in range(3):
        try:
            c = socket.socket(socket.AF_UNIX); c.connect(sock); c.settimeout(3); c.sendall(b'info registers -a\n'); t = b''
            try:
                while x := c.recv(1 << 16): t += x
            except TimeoutError: pass
            c.close(); t = t.decode(errors='replace'); out.append(' | '.join(name(int(x, 16)) for x in re.findall(r'RIP=(\w+)', t)))
        except OSError as e: out.append(str(e))
        time.sleep(1)
    return '\n'.join('AT ' + x for x in out) + '\n'

def machine(args, linux=False, cpus=1, limit=None):
    "what one machine printed, and how it ended: done, died (it stopped by itself, too early) or silent (it had to be stopped)"
    kvm = ['-accel', 'kvm', '-cpu', 'host'] if os.access('/dev/kvm', os.W_OK) else ['-accel', 'tcg,thread=multi', '-cpu', 'max,la57=off,pku=off']; args = [str(x) for x in args]
    c = ['qemu-system-x86_64', *kvm, '-smp', str(cpus), '-m', '1024', '-nographic', '-nodefaults', '-no-user-config', '-no-reboot', '-serial', 'stdio', '-drive', f'id=r,file={DISK},format=raw,if=none,snapshot=on']
    if linux: c += ['-M', 'q35', '-device', 'virtio-blk-pci,drive=r', '-kernel', o.linux, '-initrd', RAM, '-append', ' '.join(['console=ttyS0 quiet panic=-1 oops=panic rdinit=/fuzz --', *args])]
    else: c += ['-M', 'microvm,rtc=on,isa-serial=on,acpi=off', '-global', 'virtio-mmio.force-legacy=false', '-device', 'virtio-blk-device,drive=r', '-kernel', o.kernel, '-append', ' '.join(['console=ttyS0 reboot=k panic=1 quiet', o.words, 'root=/dev/vda rw init=/fuzz --', *args])]
    mon = tempfile.mktemp(prefix='fuzz.'); c += ['-monitor', f'unix:{mon},server,nowait']
    t = time.time(); p = subprocess.Popen(c, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT); end = 'died'; b = b''; heard = t; os.set_blocking(p.stdout.fileno(), False)
    while p.poll() is None or select.select([p.stdout], [], [], 0)[0]: # the watchdog: a storm says every second that the machine still answers
        if select.select([p.stdout], [], [], 1)[0]:
            x = p.stdout.read(1 << 16) or b''; b += x; heard = time.time()
            if not x: break
        if time.time() - heard > o.silence or time.time() - t > (limit or o.limit): end = 'silent'; at = where(mon) if not linux else ''; b += p.stdout.read() or b''; b += at.encode(); p.kill(); break
    p.wait(); p.stdout.close()
    if os.path.exists(mon): os.remove(mon)
    s = b.decode(errors='replace').replace('\r', '')
    if 'FUZZ-DONE' in s: end = 'done'
    tally['machines'] += 1; tally['seconds'] += time.time() - t; return s, end

def both(args): # Linux twice: what differs between its own two runs is nobody's fault
    with concurrent.futures.ThreadPoolExecutor(min(3, o.at_once)) as x:
        r = list(x.map(lambda l: machine(args, l), (False, True, True))); return r

def trouble(s, end, what):
    bad = [l for l in s.split('\n') if re.search(r'kern: (HALT|STOPPED)|panic|WRONG|CANNOT|NOT ALIVE|SOME CANNOT|NO FORK|HUNG|^AT ', l)]
    if end != 'done' or bad:
        n = f'{o.out}/bad-{what}.txt'; open(n, 'w').write(s); print(f'BAD {what}: {end}', *bad[:6], f'({n})', sep='\n    ', flush=True); tally['bad machines'] += 1; return True

def texts(s): # what each sequence said
    return {int(m[1]): m[2] for m in re.finditer(r'^SEQ (\d+) \w+ \d+[^\n]*\n(.*?)^SEQEND$', s, re.M | re.S)}

def plain(l): return re.sub(r'\b\d+(-\d+)*\b|0x[0-9a-f]+', '#', l)
def kind(l, g):
    "of what sort a difference is: the call, and what each says when numbers are left out"
    def tail(x): m = re.search(r'\) = (\S+)(.*)', x); return ('E' + m[1][1:] if m[1][0] == 'E' else 'ok') if m else plain(x)[:40]
    if l[:3] == 'END': return re.sub(r'(?<![:\w])\d+(?=:)', 'n', f'{l} here {g[4:]}') if 'open' in l[:9] else plain(f'{l} here {g[4:]}')
    n = re.match(r'(?:\d+ )?(?:.*? )??(\w+)[( ]', l) ; n = re.search(r'(\w+)\(', l) or n; n = n[1] if n else l[:10]
    x, y = tail(l), tail(g); return f'{n} linux {x} here {y}' + (' other data' if x == y else '')

def differences(want, again, got):
    "the lines where the kernels differ and Linux agrees with itself. Two different errors change nothing, so the search goes on behind them; otherwise it ends there, for what follows only follows from it"
    w, z, g = want.split('\n'), again.split('\n'), got.split('\n'); out = []
    for i in range(max(len(w), len(g))):
        x, y, a = ((q[i] if i < len(q) else '(nothing)') for q in (w, g, z))
        if a != x: break
        if x == y: continue
        if x[:3] == 'END' == y[:3]: out += [(f'END {p} {q}', f'END {p} {r}') for p, q, r in parts(x, y)]; continue
        out.append((x, y))
        if not mild(kind(x, y)): break
    return out

def parts(x, y): # the end is told in one line each for files, descriptors and memory
    def split(l): m = re.match(r'END (\w+) ?(.*)', l); return m[1], dict((t.split(' ', 1)[0].split(':')[0], t) for t in (re.findall(r'\S+ <[^>]*>(?: [0-9a-f]{8})?', m[2]) if m[1] == 'files' else m[2].split()))
    (n, a), (_, b) = split(x), split(y); return [(n, a.get(k, 'gone'), b.get(k, 'gone')) for k in sorted(a | b) if a.get(k) != b.get(k)]

def mild(k): m = re.search(r' linux E(\d+) here E(\d+)$', k); return bool(m) or any(re.search(q, k) for q in KNOWN)

def number(l): m = re.match(r'(\d+) ', l); return int(m[1]) if m else -1

def cut(area, seed, last, x, y, calls):
    "fewer and fewer calls, as long as the last one still gets the same two answers"
    keep = (1 << calls) - 1 if last < 0 else (1 << last + 1) - 1; rounds = 0
    while rounds < 12:
        rounds += 1; r = [re.findall(r'^CUT (\S+) (\w+) ?(.*)$', s, re.M) for s, e in both(['cut', area, seed, calls, last, f'{keep:x}'])]
        if not all(r) or r[0][0][2] == r[1][0][2] and last >= 0 and r[0][0][1] == r[1][0][1]: return keep, 'not again'
        def still(k): return all(k < len(q) for q in r) and kind(r[1][k][2], r[0][k][2]) == kind(x, y) and r[1][k][1] != r[0][k][1] and r[1][k][1] == r[2][k][1]
        good = [r[0][k][0] for k in range(1, len(r[0])) if still(k)]
        if not good: break
        good.sort(key=lambda g: -int(g.split('-')[1]) + int(g.split('-')[0])); g = good[0]; one = all(g.split('-')[0] == g.split('-')[1] for g in good)
        lo, hi = map(int, g.split('-')); before = keep
        for i in range(lo, hi + 1): keep &= ~(1 << i) if i != last else -1
        if one and len(good) > 1: # single ones: all that can go alone may go together
            k2 = before
            for g in good: k2 &= ~(1 << int(g.split('-')[0]))
            q = [re.findall(r'^CUT (\S+) (\w+) ?(.*)$', s, re.M) for s, e in both(['cut', area, seed, calls, last, f'{k2:x}'])]
            if all(q) and kind(q[1][0][2], q[0][0][2]) == kind(x, y) and q[1][0][1] != q[0][0][1]: keep = k2
    return keep, ''

def show(area, seed, keep, calls):
    r = [s.split('FUZZ-STARTS', 1)[-1].split('\n', 1)[-1].split('FUZZ-DONE')[0] for s, e in both(['one', area, seed, calls, f'{keep:x}'])]; g, w, z = (x.split('\n') for x in r)
    for i in range(max(len(w), len(g))):
        x, y = (w[i] if i < len(w) else ''), (g[i] if i < len(g) else '')
        print(f'        {x}' if x == y else f'  linux {x}\n  here  {y}')

def seq(areas):
    kinds = {}; differ = collections.Counter()
    jobs = [(x, o.seed + k * o.each) for k in range(o.machines) for x in areas]
    def job(j):
        area, s0 = j; w = ['seq', area, s0, o.each, o.calls]; r = [machine(w, l) for l in (False, True)]; trouble(*r[0], f'seq-{area}-{s0}')
        if r[1][1] != 'done': print('LINUX', area, s0, r[1][1], r[1][0][-300:])
        q = [dict(re.findall(r'^SEQ (\d+) (\w+)', s, re.M)) for s, e in r]; tally[f'{area} calls'] += len(q[0]) * o.calls; tally[f'{area} sequences'] += len(q[0])
        return area, s0, [int(k) for k in q[1] if k in q[0] and q[0][k] != q[1][k]]
    with concurrent.futures.ThreadPoolExecutor(o.at_once) as x:
        for area, s0, d in x.map(job, jobs):
            print(f'{area} {s0}: {len(d)} of {o.each} sequences differ', flush=True)
            if not d: continue
            r = list(x.map(lambda l: texts(machine(['seq', area, s0, o.each, o.calls, 'say'], l)[0]), (False, True, True)))
            for s in d:
                if not all(s in q for q in r): continue
                for f in differences(r[1][s], r[2][s], r[0][s]): k = area + ': ' + kind(*f); differ[k] += 1; kinds.setdefault(k, (area, s, number(f[0]), *f))
    print(f'{len(kinds)} kinds of differences')
    for k, n in sorted(differ.items(), key=lambda q: (mild(q[0]), -q[1])):
        area, s, last, x, y = kinds[k]; old = any(re.search(q, k) for q in KNOWN); print(f'\n== {n} x {k} (seed {s}{", known" if old else ""})\n  linux {x[:400]}\n  here  {y[:400]}', flush=True)
        if mild(k) or o.no_cut: continue
        if x == '(nothing)' or y == '(nothing)': continue
        keep, note = cut(area, s, last, x, y, o.calls); print(f'-- cut down: show {area} {s} {keep:x} {note}'); show(area, s, keep, o.calls); sys.stdout.flush()

def storm(areas):
    jobs = [(x, o.seed + 4 * k) for k in range(o.machines) for x in areas]
    def job(j):
        area, s = j; t, e = machine(['storm', area, s, o.rounds, o.ms], False, o.cpus); r = [tuple(map(int, m)) for m in re.findall(r'^ROUND (\d+) calls (\d+) free (-?\d+) slab (-?\d+) shmem (-?\d+) files (-?\d+)', t, re.M)]; tally[f'{area} storm calls'] += sum(q[1] for q in r); bad = trouble(t, e, f'storm-{area}-{s}'); return j, r, bad, t
    with concurrent.futures.ThreadPoolExecutor(max(1, min(o.at_once, 4 // o.cpus))) as x:
        for (area, s), r, bad, t in x.map(job, jobs):
            lost = r[len(r) // 2 - 1][2] - max(q[2] for q in r[-(len(r) + 3) // 4:]) if len(r) > 3 else 0; print(f'storm {area} {s}: {sum(q[1] for q in r)} calls, {len(r)} rounds, free memory {" ".join(str(q[2]) for q in r)} kB, open files {" ".join(str(q[5]) for q in r)}' + (f'  LOSES {lost} kB in the second half' if lost > 3000 else '') + (f'  KEEPS {r[-1][5] - r[0][5]} FILES OPEN that nobody has' if r and r[-1][5] > r[0][5] + 4 else ''), flush=True)
            if r and (lost > 3000 or r[-1][5] > r[0][5] + 4): open(f'{o.out}/bad-storm-{area}-{s}.txt', 'w').write(t)

def pairs():
    jobs = [o.seed + k * o.each for k in range(o.machines)]
    def job(s): t, e = machine(['pairs', s, o.each], False, o.cpus); tally['pairs'] += t.count('\nPAIR '); return s, trouble(t, e, f'pairs-{s}'), t
    with concurrent.futures.ThreadPoolExecutor(max(1, min(o.at_once, 4 // o.cpus))) as x:
        for s, bad, t in x.map(job, jobs): print(f'pairs {s}:', (re.findall(r'^PAIRS .*', t, re.M) or ['did not end'])[0], flush=True)

print('seed', o.seed, ' '.join(sys.argv[1:]), flush=True); prepare(); t0 = time.time(); w = o.rest
if o.command != 'pairs' and o.command != 'storm' and not o.linux: sys.exit('run.py: --linux is missing, and without it there is nothing to compare with')
if o.command == 'seq': seq(w or AREAS)
elif o.command == 'storm': storm(w or AREAS)
elif o.command == 'pairs': pairs()
elif o.command == 'show': show(w[0], int(w[1]), int(w[2], 16) if len(w) > 2 else (1 << o.calls) - 1, o.calls)
elif o.command == 'cut':
    r = [texts(machine(['seq', w[0], w[1], 1, o.calls, 'say'], l)[0])[int(w[1])] for l in (False, True, True)]; f = differences(r[1], r[2], r[0])
    if f: f = f[-1]; print(*f, sep='\n'); keep, note = cut(w[0], int(w[1]), number(f[0]), *f, o.calls); print(f'show {w[0]} {w[1]} {keep:x} {note}'); show(w[0], int(w[1]), keep, o.calls)
    else: print('no difference')
else: sys.exit(__doc__)
print(f'\n{time.time() - t0:.0f} s;', ', '.join(f'{k} {v:.0f}' for k, v in tally.items()))
