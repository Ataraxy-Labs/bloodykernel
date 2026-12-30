# one side changes names, rights, owners and lengths, the others look and open at the same time, as root and as others: every answer has to be one that was true while it was asked for
import ctypes, mmap, os, random, sys, tempfile, time
L = ctypes.CDLL(None, use_errno=True); room = ctypes.create_string_buffer(4096)
SEC = float(sys.argv[1]) if len(sys.argv) > 1 else 6 # with a number the counts are printed too
random.seed(7)
# who asks: real user, acting user, group, other groups
WHO = [(0, 0, 0, ()), (1000, 1000, 1000, ()), (2000, 2000, 2000, ()), (2000, 2000, 2000, (50,)), (0, 1000, 1000, ()), (1000, 0, 0, ())]
# what is so before any change: what d/f is, rights, owner, group and length of the files a and b, rights of the folder d, whether d and e are the other way round
first = dict(f='a', ma=0o644, ua=0, ga=50, na=10, mb=0o640, ub=1000, gb=50, nb=20, md=0o755, x=0)
def change(s):
    n = dict(s); k = random.randrange(12)
    if k < 3: n['f'] = random.choice([z for z in ('a', 'b', '') if z != s['f']])
    elif k < 5: q = random.choice('ab'); n['m' + q] = random.choice([m for m in (0o644, 0o640, 0o600, 0o000, 0o604) if m != s['m' + q]])
    elif k < 7: q = random.choice('ab'); n['u' + q] = random.choice([m for m in (0, 1000, 2000) if m != s['u' + q]])
    elif k < 8: q = random.choice('ab'); n['g' + q] = random.choice([m for m in (0, 50) if m != s['g' + q]])
    elif k < 9: q = random.choice('ab'); n['n' + q] = random.choice([m for m in (10, 20, 5000) if m != s['n' + q]])
    elif k < 11: n['md'] = random.choice([m for m in (0o755, 0o700, 0o711, 0o744) if m != s['md']])
    else: n['x'] = 1 - s['x']
    return n
states = [first]
for _ in range(20000): states.append(change(states[-1]))
def do(a, b):
    "one call that makes state b of state a. While d and e are exchanged the folder that changes is called e"
    d = 'e' if a['x'] else 'd'
    if a['x'] != b['x']: assert L.syscall(316, -100, b'd', -100, b'e', 2) == 0
    elif a['f'] != b['f']:
        if b['f']: os.link('s/' + b['f'], 's/t'); os.rename('s/t', d + '/f')
        else: os.unlink(d + '/f')
    elif a['md'] != b['md']: os.chmod(d, b['md'])
    for q in 'ab':
        if a['m' + q] != b['m' + q]: os.chmod('s/' + q, b['m' + q])
        if a['u' + q] != b['u' + q]: os.chown('s/' + q, b['u' + q], -1)
        if a['g' + q] != b['g' + q]: os.chown('s/' + q, -1, b['g' + q])
        if a['n' + q] != b['n' + q]: os.truncate('s/' + q, b['n' + q])
def lets(u, g, gs, mode, uid, gid, want):
    if u == 0: return True
    return (mode >> 6 if u == uid else mode >> 3 if g == gid or gid in gs else mode) & want == want
def truth(s, who, op, path):
    ru, eu, g, gs = who; u = ru if op in ('there', 'may read') else eu
    top, name = path.split('/')
    if top == 'l': name = 'f'
    if (top == 'e') == (s['x'] == 1): # the folder that changes
        if not lets(u, g, gs, s['md'], 0, 0, 1): return 13
        q = s['f'] if name == 'f' else ''
        if not q: return 2
        m, uid, gid, n = s['m' + q], s['u' + q], s['g' + q], s['n' + q]
    else:
        if name != 'f': return 2
        q, m, uid, gid, n = 'c', 0o644, 0, 0, 30
    if op == 'stat': return (m, uid, gid, n)
    if op == 'there': return 0
    if not lets(u, g, gs, m, uid, gid, 4): return 13
    return 0 if op == 'may read' else q
def truths(seen, who, op, path):
    "all that may be said while the states `seen` go by. A folder stays the one that was opened, but its names and rights may be later ones"
    if op != 'names': return [truth(s, who, op, path) for s in seen]
    l = []
    for i, s in enumerate(seen):
        ours = (path == 'e') == (s['x'] == 1)
        if ours and not lets(who[1], who[2], who[3], s['md'], 0, 0, 4): l.append(13)
        else: l += [(b, c) for b in ([z['md'] for z in seen[i:]] if ours else [0o755]) for c in ([z['f'] and 'f' for z in seen[i:]] if ours else ['f'])]
    return l
def ask(op, path):
    try:
        if op == 'names':
            h = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
            try: m = os.fstat(h).st_mode & 0o7777; k = L.syscall(217, h, room, 4096); b = room.raw[:max(k, 0)]; end = L.syscall(217, h, room, 4096); return (m, '*' if k < 0 or end else 'f' if b'f\0' in b[48:] else '')
            finally: os.close(h)
        if op == 'stat': s = os.stat(path); return (s.st_mode & 0o7777, s.st_uid, s.st_gid, s.st_size)
        if op == 'there' or op == 'may read':
            ctypes.set_errno(0); return 0 if L.access(path.encode(), 0 if op == 'there' else 4) == 0 else ctypes.get_errno()
        h = os.open(path, os.O_RDONLY); b = os.read(h, 1).decode(); os.close(h); return b
    except OSError as e: return e.errno
def become(who, now):
    if who == now: return
    os.setresuid(0, 0, 0); os.setgroups(who[3]); os.setresgid(who[2], who[2], 0); os.setresuid(who[0], who[1], 0)
def asker(clock, end, out, mine, seed, base):
    random.seed(seed); n = moved = 0; wrong = []; now = None
    while time.time() < end:
        who = random.choice(mine); become(who, now); now = who
        for _ in range(random.choice((1, 4, 16))):
            path = random.choice(('d/f', 'd/f', 'e/f', 'l/f', 'd/none', 'e/none')); op = random.choice(('stat', 'open', 'there', 'may read', 'names'))
            if op == 'names': path = path[0].replace('l', 'd')
            a = clock.value; got = ask(op, base + path); b = clock.value
            n += 1; moved += a != b
            # Linux goes along a path step by step, so what it says while several things change may never have been true all at once
            if b - a < 3 and got not in truths(states[a // 2:(b + 1) // 2 + 1], who, op, path) and len(wrong) < 3: wrong.append((op, path, who, got, truths(states[a // 2:a // 2 + 1], who, op, path), b - a))
    os.write(out, repr((n, moved, wrong)).encode().ljust(4000)); os._exit(0)
def round(base, how):
    os.makedirs(base); os.chmod(base, 0o755); os.chdir(base)
    for x in 'des': os.mkdir(x); os.chmod(x, 0o755)
    for q, n in (('s/a', 10), ('s/b', 20), ('e/f', 30)): open(q, 'w').write(('c' if q == 'e/f' else q[2]) * n)
    os.chown('s/a', 0, 50); os.chown('s/b', 1000, 50); os.chmod('s/b', 0o640); os.link('s/a', 'd/f'); os.symlink('d', 'l')
    clock = ctypes.c_uint64.from_buffer(mmap.mmap(-1, 4096)); r, w = os.pipe(); end = time.time() + SEC; ks = []
    for i, mine in enumerate(how):
        p = os.fork()
        if p == 0: asker(clock, end, w, mine, i, base + '/' if i % 2 else '')
        ks.append(p)
    k = 0
    while time.time() < end and k + 1 < len(states):
        clock.value = 2 * k + 1; do(states[k], states[k + 1]); k += 1; clock.value = 2 * k
        if k % 8 == 0: time.sleep(.0005 * random.randrange(4)) # some answers are to become old first
    for p in ks: os.waitpid(p, 0)
    all_ = [eval(os.read(r, 4000).decode()) for _ in ks]; os.chdir('/')
    if sys.argv[1:]: sys.stderr.write('%d changes, asked %s, of these while something changed %s\n' % (k, [x[0] for x in all_], [x[1] for x in all_]))
    return k > 100 and all(x[0] > 100 for x in all_), [y for x in all_ for y in x[2]][:4]
def reader(clock, end, out):
    n = 0; wrong = []
    while time.time() < end:
        a = clock.value
        try: h = os.open('f', os.O_RDONLY); s = os.fstat(h); d = os.read(h, 9000); os.close(h)
        except OSError as e: d = b''; wrong.append(e.strerror); continue
        b = clock.value; n += 1; k = int(d[:8] or b'0')
        if not a // 2 <= k <= (b + 1) // 2 or len(d) != s.st_size or d != b'%08d' % k * (len(d) // 8): wrong.append((a, b, len(d), s.st_size, d[:16]))
    os.write(out, repr((n, wrong[:2])).encode().ljust(4000)); os._exit(0)
def going(base):
    "each file is soon replaced by the next, and nobody but who has it open has it any more"
    os.makedirs(base); os.chdir(base); clock = ctypes.c_uint64.from_buffer(mmap.mmap(-1, 4096)); r, w = os.pipe(); end = time.time() + SEC; k = 0
    open('f', 'w').write('%08d' % 0)
    for _ in range(3):
        if os.fork() == 0: reader(clock, end, w)
    while time.time() < end:
        with open('t', 'w') as f: f.write('%08d' % (k + 1) * random.choice((1, 60, 600, 1100)))
        for _ in range(random.randrange(3)): os.stat('f'); os.close(os.open('f', 0))
        clock.value = 2 * k + 1; os.rename('t', 'f'); k += 1; clock.value = 2 * k
    for _ in range(3): os.wait()
    all_ = [eval(os.read(r, 4000).decode()) for _ in range(3)]; os.chdir('/')
    if sys.argv[1:]: sys.stderr.write('%d files, opened %s\n' % (k, [x[0] for x in all_]))
    return k > 100 and all(x[0] > 100 for x in all_), [y for x in all_ for y in x[1]][:4]
def growing(base):
    "a file gets 8 bytes at its end again and again by plain writes: no length or time that is over, and none that is not there yet"
    os.makedirs(base); os.chdir(base); clock = ctypes.c_uint64.from_buffer(mmap.mmap(-1, 4096)); r, w = os.pipe(); end = time.time() + SEC; k = 0; f = os.open('f', os.O_RDWR | os.O_CREAT)
    for j in range(3):
        if os.fork(): continue
        n = 0; wrong = []; h = os.open('f', 0); was = 0
        while time.time() < end:
            a = clock.value; g = os.open('f', 0); s = [os.stat('f'), os.fstat(h), os.fstat(g), os.stat('f')]; size = [x.st_size // 8 for x in s] + [os.lseek(g, 0, 2) // 8]; os.close(g); b = clock.value; n += 1
            t = [was] + [x.st_mtime_ns for x in s]; was = t[-1]
            if size != sorted(size) or size[0] < a // 2 or size[-1] > (b + 1) // 2 or t != sorted(t): wrong.append((a, b, size, [x - t[0] for x in t]))
        os.write(w, repr((n, wrong[:2])).encode().ljust(4000)); os._exit(0)
    while time.time() < end:
        clock.value = 2 * k + 1; os.write(f, b'%08d' % k); k += 1; clock.value = 2 * k
        if k % 64 == 0: time.sleep(.0005 * random.randrange(4))
    for _ in range(3): os.wait()
    all_ = [eval(os.read(r, 4000).decode()) for _ in range(3)]; os.close(f); os.chdir('/')
    if sys.argv[1:]: sys.stderr.write('%d writes, looked %s\n' % (k, [x[0] for x in all_]))
    return k > 100 and all(x[0] > 100 for x in all_), [y for x in all_ for y in x[1]][:4]
top = tempfile.mkdtemp(); os.chmod(top, 0o755)
print('each as one of its own', *round(top + '/one', [WHO[0:1], WHO[1:2], WHO[3:4]]), flush=True)
print('everybody as everybody', *round(top + '/all', [WHO, WHO, WHO]), flush=True)
print('files that are replaced', *going(top + '/going'), flush=True)
print('a file that grows', *growing(top + '/growing'), flush=True)
