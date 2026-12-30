# four programs make, rename, link, delete and list names in the same folders at once, and folders on the way to a name move, shut and go. In the end every name must be there that should be.
# "names.py DISK", as in "names.py /dev/vda", does the same on an ext4 disk whose files may go, and looks again after it was mounted anew. ROUNDS: how many steps each program takes
import ctypes, errno, hashlib, mmap, os, random, shutil, stat, struct, sys, time
c = ctypes.CDLL(None, use_errno=True); DISK = sys.argv[1] if len(sys.argv) > 1 else ''; ROUNDS = int(os.environ.get('ROUNDS', '1500')); os.umask(0)
for d in ('/tmp/mem', '/tmp/disk'): os.makedirs(d, exist_ok=True)
c.mount(b'tmpfs', b'/tmp/mem', b'tmpfs', 0, b'mode=777')
def m(): return c.mount(DISK.encode(), b'/tmp/disk', b'ext4', 0, None)
if DISK: assert m() == 0
def E(f, *a):
    try: r = f(*a); return 'ok' if r is None else r
    except OSError as e: return errno.errorcode[e.errno]
def mk(p):
    h = E(os.open, p, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    if isinstance(h, int): os.close(h); return 'ok'
    return h
def swap(a, b): return c.syscall(ctypes.c_long(316 if os.uname().machine == 'x86_64' else 276), -100, a.encode(), -100, b.encode(), 2)
def four(f):
    ks = []
    for j in range(4):
        k = os.fork()
        if k == 0:
            try: f(j); os._exit(0)
            except BaseException as e: os.write(1, ('WRONG program %d, line %s: %r\n' % (j, e.__traceback__.tb_next and e.__traceback__.tb_next.tb_lineno, e))[:400].encode()); os._exit(1)
        ks.append(k)
    return 'right' if not sum(os.waitpid(k, 0)[1] for k in ks) else 'WRONG'
# what lies in the folders; every file has as many links as names
def ends(S):
    out = []; seen = {}
    for d in S:
        l = os.listdir(d); assert len(l) == len(set(l))
        for n in sorted(l):
            s = os.lstat(d + '/' + n); seen.setdefault(s.st_ino, [s.st_nlink, 0])[1] += 1; out.append((d[-2:], n, s.st_mode, s.st_uid, s.st_nlink, open(d + '/' + n).read()))
    return '%d names %s' % (len(out), hashlib.md5(repr(out).encode()).hexdigest()[:8]) if all(x[0] == x[1] for x in seen.values()) else 'WRONG links'
# 1. each has names of its own in two folders all use: it knows what must be there at every step
def own(S):
    [os.mkdir(x) for x in S]
    def go(j):
        r = random.Random(100 + j); m = {}; ids = 0; was = [0, 0]
        for k in range(ROUNDS):
            q = r.random(); d = r.randrange(2); n = 'p%d_%d' % (j, r.randrange(60)); p = S[d] + '/' + n; have = sorted(m); a = r.choice(have) if have else None; f = a and S[a[0]] + '/' + a[1]
            if q < .35 or not have:
                h = E(os.open, p, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600); assert (h == 'EEXIST') == ((d, n) in m), (h, p)
                if h != 'EEXIST': ids += 1; os.write(h, b'%d' % ids); os.close(h); m[d, n] = [ids, 0o600, 0, 1]
            elif q < .55:
                u = m[a]; v = m.get((d, n)); os.rename(f, p)
                if v is not u:
                    if v: v[3] -= 1
                    del m[a]; m[d, n] = u
            elif q < .65:
                x = E(os.link, f, p); assert (x == 'EEXIST') == ((d, n) in m), x
                if x == 'ok': m[d, n] = m[a]; m[a][3] += 1
            elif q < .85: os.unlink(f); m.pop(a)[3] -= 1
            elif q < .95:
                o = r.randrange(512); m[a][1] = m[a][2] = o
                if o & 1: os.chmod(f, o); os.chown(f, o, -1)
                else: h = os.open(f, 0); os.fchmod(h, o); os.fchown(h, o, -1); os.close(h)
            else: s = os.stat(f); assert [stat.S_IMODE(s.st_mode), s.st_uid, s.st_nlink] == m[a][1:], (a, m[a], s)
            t = os.stat(S[d]).st_mtime_ns; assert t >= was[d], 'the folder grew younger'; was[d] = t
            if k % 50 == 0:
                for e in (0, 1): l = sorted(x for x in os.listdir(S[e]) if x.startswith('p%d_' % j)); assert l == sorted(x[1] for x in m if x[0] == e), ('list', e, k)
        for a in m: assert open(S[a[0]] + '/' + a[1]).read() == '%d' % m[a][0], a
    return four(go), ends(S)
# 2. all want the same few names. Who gets one is open, but it is one
def same(S):
    [os.mkdir(x) for x in S]; M = mmap.mmap(-1, 4096); Q = (ctypes.c_uint64 * 512).from_buffer(M); R, W = os.pipe(); c.fcntl(W, 1031, 1 << 20)
    def go(j):
        r = random.Random(200 + j)
        for k in range(ROUNDS):
            q = r.random(); p = S[r.randrange(2)] + '/n%d' % r.randrange(8); o = S[r.randrange(2)] + '/n%d' % r.randrange(8)
            x = mk(p) if q < .3 else E(os.rename, p, o) if q < .5 else E(os.link, p, o) if q < .6 else E(os.unlink, p) if q < .8 else swap(p, o) and 'ok' if q < .85 else E(os.chmod, p, r.randrange(512)) if q < .95 else E(lambda: len(set(os.listdir(S[k & 1]))) and None)
            assert x in ('ok', 'ENOENT', 'EEXIST', 0), (x, q)
        for i in range(ROUNDS // 5):
            Q[j] = i + 1; p = S[0] + '/one%d' % (i % 3)
            while min(Q[0:4]) < i + 1: os.sched_yield()
            if (mk(p) if i % 3 == 0 else E(os.rename, S[0] + '/one0', p) if i % 3 == 1 else E(os.unlink, S[0] + '/one1')) == 'ok': os.write(W, b'.')
    x = four(go); os.close(W); n = 0
    while True:
        b = os.read(R, 65536)
        if not b: break
        n += len(b)
    os.close(R); e = ends(S); return x, 'one of four each time' if n == ROUNDS // 5 else 'WRONG %d of %d' % (n, ROUNDS // 5), 'links right' if 'WRONG' not in e else e
# 3. two folders change places while names are made below one of them: whoever saw no change before and after finds the name on the side it was
def moves(b):
    for x in 'AB': os.makedirs('%s/%s/in/deep' % (b, x)); open('%s/%s/in/deep/id' % (b, x), 'w').write(x)
    M = mmap.mmap(-1, 4096); Q = (ctypes.c_uint64 * 512).from_buffer(M)
    def go(j):
        if j == 3:
            for k in range(ROUNDS // 2): Q[0] += 1; assert swap(b + '/A', b + '/B') == 0; Q[0] += 1; time.sleep(.001 * (k % 3 == 0))
            Q[1] = 1; return
        k = 0
        while not Q[1]:
            k += 1; e = Q[0]; n = 'm%d_%d' % (j, k); assert mk('%s/A/in/deep/%s' % (b, n)) == 'ok'; E(os.chmod, '%s/A/in/deep/%s' % (b, n), 0o600)
            if e % 2 == 0 and Q[0] == e:
                x = [E(os.stat, '%s/%s/in/deep/../deep/%s' % (b, q, n)) for q in 'AB'] # a path with .. is gone through name by name
                assert Q[0] != e or x[0] != 'ENOENT' and x[1] == 'ENOENT', 'a name went to the other folder'
            for q in 'ABAB': E(os.unlink, '%s/%s/in/deep/%s' % (b, q, n))
    return four(go), sorted(open('%s/%s/in/deep/id' % (b, x)).read() for x in 'AB')
# 4. one step after the other, by root and by somebody else who has been there before: everything that can happen to a folder on the way
def way(where, d):
    os.makedirs(d + '/x/y/z'); a1, a2 = os.pipe(); b1, b2 = os.pipe(); u = os.fork()
    if u == 0:
        os.close(a2); os.setgroups([]); os.setgid(1000); os.setuid(1000); F = {'mk': mk, 'cd': lambda p: E(os.chdir, p), 'mv': lambda p, q: E(os.rename, p, q), 'mkdir': lambda p: E(os.mkdir, p), 'mode': lambda p: [E(os.chmod, p, 0o600) for _ in range(3)][2]}; os.sched_setaffinity(0, {0})
        while True:
            w = os.read(a1, 300).decode().split()
            if not w: os._exit(0)
            os.write(b2, F[w[0]](*w[1:]).encode())
    def tell(*w): os.write(a2, ' '.join(w).encode().ljust(300)); return os.read(b1, 300).decode()
    n = [0]; mk(d + '/x/y/z/its'); os.chown(d + '/x/y/z/its', 1000, 1000) # to change that needs nothing but the way there
    def both(why):
        n[0] += 1; l = []
        for i, p in enumerate((d + '/x/y/z', d + '/x/./y//z/.', d + '/x/y/z/../z')): f = '/f%d_%d' % (n[0], i); l += [mk(p + f), tell('mk', p + f + 'u')]
        q = d + '/x/y/z'; print(where, why + ':', *l, tell('mode', q + '/its'), len([x for x in os.listdir(q) if x.startswith('f%d_' % n[0])]) if os.path.isdir(q) else '-', flush=True)
    M = lambda p, src=None, kind=b'tmpfs', flags=0: c.mount(src and src.encode(), (d + p).encode(), kind, flags, b'mode=777' if kind else None); U = lambda p: c.umount2((d + p).encode(), 0)
    P = lambda p, o: os.chmod(d + p, o); V = lambda p, q: os.rename(d + p, d + q)
    both('plain'); both('again'); V('/x/y', '/x/y2'); both('moved away'); both('again'); os.makedirs(d + '/x/y/z'); both('a new one'); mk(d + '/x/y/z/its'); os.chown(d + '/x/y/z/its', 1000, 1000); P('/x', 0o700); both('the first shut'); P('/x', 0o711); both('it may be passed')
    P('/x/y/z', 0o755); both('the last may only be read'); P('/x/y/z', 0o666); both('not entered'); P('/x/y/z', 0o733); both('not listed'); P('/x/y/z', 0o777); os.chown(d + '/x/y', 1000, 1000); P('/x/y', 0o700); both('theirs'); os.chown(d + '/x/y', 0, 0); both('no more'); P('/x/y', 0o755)
    swap(d + '/x/y', d + '/x/y2'); both('exchanged'); swap(d + '/x/y', d + '/x/y2'); both('and back'); V('/x/y/z', '/x/y/zz'); os.symlink('zz', d + '/x/y/z'); both('a link'); os.unlink(d + '/x/y/z'); os.symlink(d + '/x/y2/z', d + '/x/y/z'); both('a link elsewhere')
    os.unlink(d + '/x/y/z'); open(d + '/x/y/z', 'w').close(); both('a file'); os.unlink(d + '/x/y/z'); V('/x/y/zz', '/x/y/z'); both('a folder'); M('/x/y/z'); both('mounted over'); U('/x/y/z'); both('unmounted'); M('/x'); both('mounted higher up'); os.makedirs(d + '/x/y/z'); both('with folders'); U('/x'); both('unmounted')
    M('/x/y', d + '/x/y2', None, 4096); both('bound'); M('/x/y', None, None, 32 | 4096 | 1); both('only to read'); U('/x/y'); both('no more')
    print(where, 'from where it stands:', tell('cd', d + '/x/y'), tell('mk', 'z/r1'), tell('mk', 'z/r2'), end=' '); V('/x/y', '/x/q'); print(tell('mk', 'z/r3'), tell('mv', 'z/r3', 'z/r4'), end=' '); os.makedirs(d + '/x/y/z')
    print(tell('mk', 'z/r5'), tell('cd', d + '/x/y'), tell('mk', 'z/r6'), sorted(x for q in 'yq' for x in os.listdir('%s/x/%s/z' % (d, q)) if x[0] == 'r'), end=' '); shutil.rmtree(d + '/x/y'); print(tell('mk', 'z/r7'), tell('mkdir', 'k'), flush=True); os.makedirs(d + '/x/y/z'); both('made anew')
    for x in ('one', 'two'): os.makedirs('%s/%s/p/q' % (d, x))
    v = os.fork()
    if v == 0: os.chroot(d + '/one'); l = [mk('/p/q/a'), mk('/p/q/b')]; os.chroot('.'); l += [mk(d + '/two/p/q/a')]; os.chroot(d + '/two'); print(where, 'other tops:', *l, mk('/p/q/b'), mk('/p/q/c'), end=' ', flush=True); os._exit(0)
    os.waitpid(v, 0); print(*[sorted(os.listdir('%s/%s/p/q' % (d, x))) for x in ('one', 'two')], flush=True); v = os.fork()
    if v == 0: l = [mk(d + '/one/p/q/v')]; c.unshare(0x20000); c.mount(None, b'/', None, 16384 | 1 << 18, None); M('/one', d + '/two', None, 4096); print(where, 'another view:', *l, mk(d + '/one/p/q/v2'), mk(d + '/one/p/q/v3'), end=' ', flush=True); os._exit(0)
    os.waitpid(v, 0); mk(d + '/one/p/q/v4'); print(*[sorted(os.listdir('%s/%s/p/q' % (d, x))) for x in ('one', 'two')], flush=True); os.close(a2); os.waitpid(u, 0)
# 5. which times of two folders each call moves: changed and altered of the one, then of the other
def times(d):
    os.makedirs(d + '/1'); os.makedirs(d + '/2'); p = lambda x: d + '/' + x; T = lambda: [t for x in '12' for s in [os.stat(p(x))] for t in (s.st_mtime_ns, s.st_ctime_ns)]; l = []
    for f in (lambda: mk(p('1/a')), lambda: os.rename(p('1/a'), p('1/b')), lambda: os.rename(p('1/b'), p('2/b')), lambda: os.link(p('2/b'), p('1/c')), lambda: os.unlink(p('1/c')), lambda: os.mkdir(p('1/k')), lambda: os.rmdir(p('1/k')), lambda: os.symlink('x', p('1/s')), lambda: swap(p('1/s'), p('2/b')), lambda: os.chmod(p('1'), 0o700), lambda: os.chmod(p('1/s'), 0o700)):
        a = T(); time.sleep(.02); f(); l.append(''.join('01'[x != y] for x, y in zip(a, T())))
    return l
# 6. a new descriptor is always the lowest free one, whatever names are made, moved and removed in between
def numbers(d):
    os.mkdir(d); os.mkdir(d + '_'); [open('%s_/r%d' % (d, i), 'w').write(str(i)) for i in range(3)]; p = lambda x: d + '/' + x # what lies where nobody changes a name may be opened in another way
    def go(j):
        r = random.Random(300 + j); os.closerange(3, 99); low = 3; use = {}; new = 0
        for k in range(ROUNDS * 2):
            q = r.random(); i = low
            while i in use: i += 1
            if q < .3 and len(use) < 12: x = r.randrange(3); h = os.open('%s_/r%d' % (d, x), 0); assert h == i, ('open', h, i); use[h] = b'%d' % x; assert os.read(h, 9) == use[h]
            elif q < .5 and len(use) < 12: new += 1; t = b'%d.%d' % (j, new); h = os.open(p('n%d_%d' % (j, new)), os.O_CREAT | os.O_EXCL | os.O_RDWR); assert h == i, ('made', h, i); use[h] = t; os.write(h, t)
            elif q < .75 and use: h = r.choice(sorted(use)); os.close(h); del use[h]
            elif q < .85 and new: E(os.unlink, p('n%d_%d' % (j, r.randint(1, new))))
            elif q < .95 and new: E(os.rename, p('n%d_%d' % (j, r.randint(1, new))), p('n%d_%d' % (j, r.randint(1, new))))
            elif use: h = r.choice(sorted(use)); assert os.pread(h, 9, 0) == use[h], ('another file', h); os.fchmod(h, 0o644)
        for h in use: assert os.pread(h, 9, 0) == use[h], ('another file', h)
    return four(go)
for where, b in (('memory', '/tmp/mem/n'),) + ((('disk', '/tmp/disk/n'),) if DISK else ()):
    os.makedirs(b); S = [b + '/s0', b + '/s1']; print(where, 'own names:', *own(S), flush=True); print(where, 'the same names:', *same([b + '/c0', b + '/c1']), flush=True); print(where, 'folders that move:', *moves(b + '/m'), flush=True); way(where, b + '/w'); print(where, 'times:', *times(b + '/t'), flush=True); print(where, 'descriptors:', numbers(b + '/d'), flush=True)
    if where == 'disk': x = ends(S); assert c.umount2(b'/tmp/disk', 0) == 0 and m() == 0; print(where, 'mounted anew:', 'the same' if ends(S) == x else 'WRONG', flush=True)
