# how many links a folder says it has: its name, its `.` and the `..` of each folder in it. `find` goes by that. On tmpfs, in an overlay, in a control group, and with "nlinks.py DISK" on an ext4 disk whose files may go
import ctypes, os, random, sys
c = ctypes.CDLL(None, use_errno=True); DISK = sys.argv[1] if len(sys.argv) > 1 else ''; b = ctypes.create_string_buffer(256)
def mount(what, d, kind, how=''): os.makedirs(d, exist_ok=True); return c.mount(what.encode(), d.encode(), kind.encode(), 0, how.encode())
def x(d): assert c.syscall(ctypes.c_long(332 if os.uname().machine == 'x86_64' else 291), -100, d.encode(), 0, 0xfff, b) == 0; return int.from_bytes(b.raw[16:20], 'little')
def held(d): h = os.open(d, os.O_RDONLY | os.O_DIRECTORY); r = [os.fstat(h).st_nlink for _ in range(3)]; os.close(h); return r
def n(d):
    "the same whoever is asked, and however often"
    r = {os.stat(d).st_nlink, os.lstat(d).st_nlink, x(d), os.stat(d).st_nlink, x(d), *held(d), os.stat(d).st_nlink}
    return r.pop() if len(r) == 1 else sorted(r)
def swap(p, q): assert c.syscall(ctypes.c_long(316 if os.uname().machine == 'x86_64' else 276), -100, p.encode(), -100, q.encode(), 2) == 0
def by(f):
    p = os.fork()
    if p == 0:
        try: f(); os._exit(0)
        except BaseException as e: os.write(1, ('WRONG %r\n' % e)[:300].encode()); os._exit(1)
    return p
def done(l): return 'right' if not sum(os.waitpid(p, 0)[1] for p in l) else 'WRONG'
def all_(t):
    os.chdir(t); say = lambda what, *l: print(NAME, what + ':', *l, flush=True)
    os.mkdir('a'); os.mkdir('b'); say('new', n('a'), 'above', n('.') - T0[0])
    os.mkdir('a/x'); os.mkdir('a/y'); say('two in it', n('a'), n('a/x'), n('a/x/..'))
    open('a/f', 'w').close(); os.symlink('x', 'a/l'); os.mkfifo('a/p'); os.link('a/f', 'a/g'); say('files, links, pipes', n('a'), os.stat('a/f').st_nlink, n('a/l/.'))
    os.unlink('a/g'); os.unlink('a/p'); say('less of them', n('a')); os.rmdir('a/y'); say('one gone', n('a'))
    os.rename('a/x', 'a/z'); say('another name', n('a')); os.rename('a/z', 'b/z'); say('moved', n('a'), n('b'), n('b/z'))
    os.mkdir('a/z'); os.rename('b/z', 'a/z'); say('over an empty one', n('a'), n('b')); os.mkdir('a/w'); os.rename('a/w', 'a/z'); say('and in the same', n('a'))
    os.rename('a/f', 'b/f'); say('a file moved', n('a'), n('b')); swap('a/z', 'b/f'); say('a folder for a file', n('a'), n('b')); swap('a/z', 'b/f'); say('and back', n('a'), n('b'))
    os.mkdir('b/q'); os.mkdir('b/q/r'); swap('a/z', 'b/q'); say('a folder for a folder', n('a'), n('b'), n('a/z'), n('b/q')); os.rmdir('a/z/r')
    h = os.open('a/z', os.O_RDONLY); g = os.open('b/q', os.O_RDONLY); os.rmdir('a/z'); os.rename('a', 'b/q'); say('gone but open', os.fstat(h).st_nlink, os.fstat(g).st_nlink, 'above', n('b')); os.close(h); os.close(g); os.rename('b/q', 'a')
    h = os.open('a', os.O_RDONLY); r = []
    for f in (lambda: os.mkdir('a/1'), lambda: os.makedirs('a/2/3'), lambda: os.rename('a/2/3', 'a/3'), lambda: os.rmdir('a/1'), lambda: os.rename('a/3', 'b/3'), lambda: open('a/4', 'w').close()): os.waitpid(by(f), 0); r.append(os.fstat(h).st_nlink)
    say('open, others change it', r); os.close(h); os.rmdir('b/3'); os.rmdir('a/2'); os.unlink('a/4')
    # one asks, the other changes, over and over: every answer is the newest
    def turns(ask):
        r, w = os.pipe(); u, v = os.pipe(); bad = 0
        def go():
            for i in range(300):
                os.read(u, 1); k = i % 6
                if k < 3: os.mkdir('a/%d' % k)
                else: os.rename('a/%d' % (k - 3), 'b/t'); os.rmdir('b/t')
                os.write(w, b'.')
        p = by(go)
        for i in range(300):
            for _ in range(3): ask()
            os.write(v, b'.'); os.read(r, 1); bad += ask() != 2 + (i % 6 + 1 if i % 6 < 3 else 5 - i % 6)
        for z in (r, w, u, v): os.close(z)
        return done([p]), bad
    h = os.open('a', os.O_RDONLY); say('by turns', *turns(lambda: os.stat('a').st_nlink), *turns(lambda: x('a')), *turns(lambda: os.fstat(h).st_nlink)); os.close(h)
    # four programs make, move, exchange and remove folders in four others
    for d in 'cdef': os.mkdir(d)
    def many(j):
        z = random.Random(j); q = lambda: '%s/%d' % (z.choice('cdef'), z.randrange(6))
        for _ in range(1500):
            f = z.choice((os.mkdir, os.mkdir, os.rmdir, os.rename, os.rename, swap, lambda p: os.close(os.open(p, os.O_CREAT | os.O_EXCL)), os.unlink))
            try: f(q(), q()) if f in (os.rename, swap) else f(q())
            except (OSError, AssertionError): pass
            if os.stat(z.choice('cdef')).st_nlink not in range(2, 9): raise ValueError('links')
    l = [by(lambda: many(j)) for j in range(4)]; say('four at once', done(l), all(n(d) == 2 + sum(e.is_dir() for e in os.scandir(d)) for d in 'cdef'))
    os.chdir('/')
T0 = [0]
for NAME, t, how in (('memory', '/tmp/nl/m', None), ('disk', '/tmp/nl/k', None)):
    if NAME == 'disk' and (not DISK or mount(DISK, t, 'ext4')): continue
    if NAME == 'memory': assert mount('tmpfs', t, 'tmpfs') == 0
    T0[0] = n(t); all_(t)
    if NAME == 'disk': was = {d: n(t + '/' + d) for d in 'abcdef'}; assert c.umount2(t.encode(), 0) == 0 and mount(DISK, t, 'ext4') == 0; print('disk mounted anew:', was == {d: n(t + '/' + d) for d in 'abcdef'})
o = '/tmp/nl/o'; os.makedirs(o); assert mount('tmpfs', o, 'tmpfs') == 0
for d in ('low/both/1', 'low/both/2', 'low/below/1', 'up/both/3', 'up/above/1', 'work', 'top'): os.makedirs(o + '/' + d)
assert mount('overlay', o + '/top', 'overlay', 'lowerdir=%s/low,upperdir=%s/up,workdir=%s/work' % (o, o, o)) == 0; os.chdir(o + '/top')
print('overlay:', *(n(d) for d in ('.', 'both', 'below', 'above')), end=' '); os.mkdir('above/2'); os.mkdir('both/4'); os.mkdir('below/2'); os.mkdir('new'); os.mkdir('new/1'); print('and more', *(n(d) for d in ('.', 'both', 'below', 'above', 'new')), 'on top', n(o + '/up'), n(o + '/up/above'), n(o + '/up/both')); os.chdir('/')
g = '/tmp/nl/g'; r = mount('cgroup2', g, 'cgroup2'); z = n(g)
if r == 0: os.mkdir(g + '/nl'); a = n(g + '/nl'); os.mkdir(g + '/nl/1'); os.mkdir(g + '/nl/2'); e = n(g + '/nl'); os.rmdir(g + '/nl/1'); print('groups:', n(g) - z, a, e, n(g + '/nl')); os.rmdir(g + '/nl/2'); os.rmdir(g + '/nl')
mount('devpts', '/tmp/nl/p', 'devpts'); mount('mqueue', '/tmp/nl/q', 'mqueue'); print('others:', n('/tmp/nl/p'), n('/tmp/nl/q'), n('/proc/sys/kernel/random'), n('/proc/self/fd') )
