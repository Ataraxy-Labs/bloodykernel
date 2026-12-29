# a root that gave rights away: what is left of its power over files, one right at a time
import ctypes, os, errno, struct, stat, sys
L = ctypes.CDLL(None, use_errno=True)
def e(f):
    try: r = f(); return 'ok' if r is None else r
    except OSError as x: return errno.errorcode[x.errno]
def go(f):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        try: os.write(w, repr(f()).encode())
        except BaseException as x: os.write(w, repr(x).encode())
        os._exit(0)
    os.close(w); d = b''
    while x := os.read(r, 65536): d += x
    os.close(r); os.waitpid(p, 0); return d.decode()
def caps(lo, hi=0): return L.capset(ctypes.create_string_buffer(struct.pack('Ii', 0x20080522, 0), 8), ctypes.create_string_buffer(struct.pack('6I', lo, lo, 0, hi, hi, 0), 24))
D = '/tmp/x'
def fresh():
    os.system(f'rm -rf {D}'); os.umask(0); os.mkdir(D, 0o755); os.chown(D, 1000, 1000); os.mkdir(D + '/in', 0o700); open(D + '/in/f', 'w').write('in'); os.mkdir(D + '/sticky', 0o1777); open(D + '/sticky/f', 'w').close(); os.mkdir(D + '/list', 0o711); os.mkdir(D + '/pass', 0o744); open(D + '/pass/f', 'w').close()
    for n, m in (('f', 0o600), ('r', 0o644), ('x', 0o711), ('g', 0o2755), ('none', 0)): open(D + '/' + n, 'w').write('x'); os.chmod(D + '/' + n, m)
    for n in ('f', 'r', 'x', 'none', 'in', 'in/f', 'sticky', 'sticky/f', 'list', 'pass', 'pass/f'): os.chown(D + '/' + n, 1000, 1000)
    os.chown(D + '/g', 0, 1000); os.chmod(D + '/g', 0o2755); os.chmod(D + '/sticky', 0o1777)
def rw(n, how):
    f = os.open(D + '/' + n, how); os.close(f)
def acts():
    p = lambda n: D + '/' + n
    return dict(read=e(lambda: rw('f', 0)), write=e(lambda: rw('r', 1)), both=e(lambda: rw('f', 2)), none=e(lambda: rw('none', 0)), inside=e(lambda: rw('in/f', 0)), ls=e(lambda: len(os.listdir(p('list')))), through=e(lambda: rw('pass/f', 0)), access=[os.access(p('f'), m) for m in (4, 2, 1)], make=e(lambda: os.mkdir(p('new'))), sticky=e(lambda: os.unlink(p('sticky/f'))),
        utime=e(lambda: os.utime(p('r'), (5, 5))), now=e(lambda: os.utime(p('r'))), chmod=e(lambda: os.chmod(p('r'), 0o600)), mark=(e(lambda: os.chmod(p('g'), 0o2755)), oct(os.stat(p('g')).st_mode)), chown=e(lambda: os.chown(p('g'), 5, -1)), same=e(lambda: os.chown(p('x'), 1000, 1000)), run=e(lambda: os.access(p('x'), 1)), attr=e(lambda: os.setxattr(p('r'), 'security.capability', struct.pack('5I', 0x02000001, 1, 0, 0, 0))))
if len(sys.argv) > 1: print(acts()); sys.exit()
for name, c in (('none', 0), ('chown', 1), ('files', 2), ('reading', 4), ('owner', 8), ('marks', 16), ('setfcap', 1 << 31), ('all but files', 0xffffffff & ~6)):
    fresh(); print(name, go(lambda: (caps(c), acts())), flush=True)
def started(ids=None):
    # as a container without any right starts (docker run --cap-drop ALL): nothing in the bounding set, then a new program
    def f():
        for k in range(41): L.prctl(24, k, 0, 0, 0)
        L.capset(ctypes.create_string_buffer(struct.pack('Ii', 0x20080522, 0), 8), ctypes.create_string_buffer(struct.pack('6I', 0, 0, 0, 0, 0, 0), 24))
        import subprocess; return [x for x in open('/proc/self/status').read().split('\n') if x[:6] in ('CapPrm', 'CapEff', 'CapBnd')], subprocess.run([sys.executable, __file__, 'x'], capture_output=True, text=True).stdout
    return go(f)
fresh(); print('no rights from the start', started(), flush=True)
def space(uid):
    # root of its own user space, which knows only one number
    def f():
        if uid: os.setgroups([]); os.setresgid(uid, uid, uid); os.setresuid(uid, uid, uid)
        r = L.unshare(0x10000000); L.prctl(4, 1, 0, 0, 0)
        for n, t in (('setgroups', 'deny'), ('uid_map', f'0 {uid} 1'), ('gid_map', f'0 {uid} 1')): h = os.open('/proc/self/' + n, os.O_WRONLY); os.write(h, t.encode()); os.close(h)
        a = acts(); caps(0); return a, acts()
    return go(f)
for u in (0, 1000, 2000): fresh(); print('root of a space made by', u, space(u), flush=True)
def asked(r, x):
    fresh()
    def f(): os.setgroups([]); os.setresgid(r, x, x); os.setresuid(r, x, x); return [(os.access(D + '/' + n, m), os.access(D + '/' + n, m, effective_ids=True)) for n in ('f', 'r', 'in/f', 'none') for m in (0, 4, 2)]
    return go(f)
print('asked for another', [asked(r, x) for r, x in ((1000, 0), (0, 1000), (2000, 0), (0, 2000), (1000, 2000))], flush=True)
def other():
    # the calls that ask for one right each
    import socket
    o = []
    for c in (0, 1 << 6, 1 << 7, 1 << 21):
        def f():
            caps(c); a, b = socket.socketpair(); r = []
            for x in ((os.getpid(), 0, 0), (os.getpid(), 5, 0), (os.getpid(), 0, 5), (1, 0, 0)): r.append(e(lambda: a.sendmsg([b'x'], [(1, 2, struct.pack('3i', *x))])))
            return r, e(lambda: os.chroot('/')), e(lambda: os.setresuid(0, 5, 0)), e(lambda: os.setgroups([5]))
        o.append(go(f))
    return o
print('letters', other()); os.system(f'rm -rf {D}')
