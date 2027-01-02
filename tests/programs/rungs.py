# who comes down a path by folders that others have gone through gets the answer that is right for him: with his own rights, through what is mounted there now, and after every rename
import ctypes, errno, os, random, shutil, sys
c = ctypes.CDLL(None, use_errno=True); buf = ctypes.create_string_buffer(256)
B = '/tmp/rungs'; os.makedirs(B); os.chmod(B, 0o755); os.chdir(B); r = random.Random(7)
def E(f, *a):
    try: return f(*a)
    except OSError as e: return errno.errorcode[e.errno]
def rd(p):
    h = E(os.open, p, 0)
    if isinstance(h, str): return h
    try: return E(os.read, h, 60)
    finally: os.close(h)
def st(f, p):
    s = E(f, p)
    return s if isinstance(s, str) else (oct(s.st_mode), s.st_nlink, s.st_size if s.st_mode & 0o100000 == 0o100000 else '-', s.st_uid)
def sx(p): return 'ok' if c.syscall(332, -100, p.encode(), 0, 0x7ff, buf) == 0 else errno.errorcode[ctypes.get_errno()]
def ask(p): return [st(os.stat, p), st(os.lstat, p), E(os.access, p, 0), E(os.access, p, 4), rd(p), sx(p)]
def put(p, t):
    with open(p, 'w') as f: f.write(t)
def say(f, *a): print('   ', ' '.join(str(x) for x in a), 'ok' if f == 0 else errno.errorcode[ctypes.get_errno()])
def mount(a, b, fl=4096, fs=None): return c.mount(a.encode(), b.encode(), fs, ctypes.c_ulong(fl), None)
def umount(a): return c.umount2(a.encode(), 2)
# the same path with more slashes: nobody has asked for it like this, so its own folder has no answer yet; the one it starts at has
def new(p): return ''.join('/' * r.randrange(1, 12) if x == '/' else x for x in p)
# and with a dot in every place: that is looked up from the start each time
def slow(p): return './' * r.randrange(1, 9) + p.replace('/', '/./')
def start(): E(os.stat, 'none'); E(os.stat, B + '/none'); E(os.stat, '/none'); E(os.access, 'none', 0)
bad = 0
def one(p):
    global bad
    start(); v = ask(slow(p)); w = [ask(new(p)) for _ in range(3)] + [ask(new(B + '/' + p)), ask(p)]
    if any(x != v for x in w):
        bad += 1
        if bad < 4: print('WRONG', p, v, w, flush=True)
    return v
# somebody else who asks the same
go, went = os.pipe(); back, said = os.pipe(); sys.stdout.flush(); kid = os.fork()
if kid == 0:
    os.setgroups([]); os.setgid(1000); os.setuid(1000)
    h = os.fdopen(go); 
    for l in h:
        if l == 'end\n': break
        v = one(l[2:-1])
        if l[0] == 's': print('    user', l[2:-1], v, flush=True)
        os.write(said, bytes([min(bad, 200)]))
    os._exit(0)
def user(p, how='s'): os.write(went, (how + ' ' + p + '\n').encode()); return os.read(back, 1)[0]
def both(ps):
    for p in ps: print('    root', p, one(p), flush=True); user(p)
def step(what, do, ps):
    for _ in range(3):
        for p in ps: one(p); user(p, 'q')
    print(what, flush=True); do(); both(ps)
os.makedirs('a/b/c/d'); put('a/b/c/d/f', 'deep'); put('a/b/c/f', 'three'); put('a/b/f', 'two'); os.makedirs('o/c/d'); put('o/c/d/f', 'other deep'); put('o/f', 'other'); os.symlink('b', 'a/l'); os.makedirs('v')
P = ['a/b/c/d/f', 'a/b/c/d', 'a/b/c/f', 'a/b/f', 'a/b/c/d/no', 'a/b/no/f', 'a/l/c/d/f', 'a/b/f/x']
step('as it is', lambda: None, P)
step('a folder shut to others', lambda: os.chmod('a/b', 0o700), P)
step('only to pass', lambda: os.chmod('a/b', 0o711), P)
step('one further down shut', lambda: (os.chmod('a/b', 0o755), os.chmod('a/b/c', 0o700)), P)
step('his own, shut to others', lambda: os.chown('a/b/c', 1000, 1000), P)
step('the first one shut', lambda: os.chmod('a', 0o700), P)
step('all open', lambda: (os.chmod('a', 0o755), os.chown('a/b/c', 0, 0), os.chmod('a/b/c', 0o755)), P)
step('a folder in the middle renamed', lambda: os.rename('a/b', 'a/w'), P + ['a/w/c/d/f'])
step('another in its place', lambda: os.rename('o', 'a/b'), P + ['a/w/c/d/f'])
step('as before', lambda: (os.rename('a/b', 'o'), os.rename('a/w', 'a/b')), P)
step('one further down gone', lambda: os.rename('a/b/c', 'v/c'), P + ['v/c/d/f'])
step('and back', lambda: os.rename('v/c', 'a/b/c'), P)
step('another mounted over it', lambda: say(mount('o', 'a/b'), 'mount'), P)
step('and one over that', lambda: say(mount('v', 'a/b/c'), 'mount'), P)
step('off', lambda: say(umount('a/b/c'), 'umount'), P)
step('off', lambda: say(umount('a/b'), 'umount'), P)
step('the same seen in two places', lambda: say(mount('a', 'v'), 'mount'), P + ['v/b/c/d/f', 'v/b/c', 'v/b'])
step('mounted over in one', lambda: say(mount('o', 'v/b'), 'mount'), P + ['v/b/c/d/f', 'v/b/c', 'v/b/f'])
step('renamed under it', lambda: print(E(os.rename, 'o/c', 'o/k')), ['v/b/c/d/f', 'v/b/k/d/f', 'o/k/d/f', 'a/b/c/d/f'])
step('all off', lambda: (say(umount('v/b'), 'umount'), say(umount('v'), 'umount'), os.rename('o/k', 'o/c')), P + ['v/b/c', 'o/c/d/f'])
step('a folder in memory there', lambda: (say(mount('none', 'a/b/c', 0, b'tmpfs'), 'mount'), os.makedirs('a/b/c/d'), put('a/b/c/d/f', 'in memory')), P)
step('read only', lambda: say(mount('none', 'a/b/c', 32 | 1), 'mount'), P)
step('off', lambda: say(umount('a/b/c'), 'umount'), P)
step('a folder becomes a link', lambda: (os.rename('a/b', 'a/z'), os.symlink('z', 'a/b')), P)
step('and a file', lambda: (os.unlink('a/b'), put('a/b', 'x')), P)
step('and a folder', lambda: (os.unlink('a/b'), os.rename('a/z', 'a/b')), P)
# another top: what lies above it is not reached, what is below is asked anew
sys.stdout.flush(); k = os.fork()
if k == 0:
    for p in P: one(p)
    os.chroot('a'); os.chdir('/')
    for p in ('b/c/d/f', '/b/c/d/f', '/a/b/c/d/f', '/../b/f', '/l/f', '/tmp/rungs/a/b/f'): print('    top', p, ask(new(p)), ask(p), ask(new(p)), flush=True)
    os._exit(0)
os.waitpid(k, 0)
for p in P: one(p)
# at random
D = ['t/%d/%d/%d' % (i, j, k) for i in range(2) for j in range(3) for k in range(2)]; on = []; ubad = 0
for d in D: os.makedirs(d); put(d + '/f', d)
for n in range(1200):
    x = r.choice(D); y = r.choice(D); up = lambda p: p.rsplit('/', 1)[0]; k = r.randrange(9)
    if k == 0: E(os.rename, up(x), up(y) + 'q'); E(os.rename, up(y), up(x)); E(os.rename, up(y) + 'q', up(y))
    elif k == 1: E(os.chmod, r.choice([x, up(x), 't/0', 't/1']), r.choice([0o755, 0o755, 0o711, 0o700]))
    elif k == 2: E(put, x + '/f', str(n))
    elif k == 3: E(os.unlink, x + '/f')
    elif k == 4: E(os.rename, x, y)
    elif k == 5: E(os.makedirs, x)
    elif k == 6 and len(on) < 4 and mount(up(x), up(y)) == 0: on.append(1)
    elif k == 7 and on: [on.pop() for _ in on[:] if umount(up(x)) == 0]
    elif k == 8: E(os.chown, up(x), r.choice([0, 1000]), 0)
    for p in [r.choice(D) + r.choice(['', '/f', '/no']) for _ in range(3)] + [up(y)]: one(p); ubad = user(p, 'q')
os.write(went, b'end\n'); os.waitpid(kid, 0)
print('at random', bad, ubad); print('done')
