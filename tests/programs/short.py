# calls that are answered on a short road: everything such a call must not forget, each made to show
import ctypes, mmap, os, platform, select, signal, struct, sys, time
c = ctypes.CDLL(None, use_errno=True); X = platform.machine() == 'x86_64'; sc = c.syscall; sc.restype = ctypes.c_long
N = dict(ppid=110, munmap=11, madvise=28, uname=63, epwait=281, prctl=157, uid=102, yield_=24, unshare=272, brk=12) if X else dict(ppid=173, munmap=215, madvise=233, uname=160, epwait=22, prctl=167, uid=174, yield_=124, unshare=97, brk=214)
c.mmap.restype = ctypes.c_long; c.mmap.argtypes = [ctypes.c_long, ctypes.c_long, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_long]; L = ctypes.c_long
def warm(n=6): [sc(N['ppid']) for _ in range(n)]
def area(n=4096, how=0x22): return c.mmap(0, n, 3, how, -1, 0)
def b(a): return ctypes.c_ubyte.from_address(a)
def kid(f):
    sys.stdout.flush(); p = os.fork()
    if p == 0:
        try: r = f(); os._exit(r if isinstance(r, int) else 0)
        except BaseException as e: os._exit(99)
    s = os.waitpid(p, 0)[1]; return f'signal {s & 127}' if s & 127 else f'code {s >> 8}'
def T(name, f):
    try: print(name, f(), flush=True)
    except Exception as e: print(name, 'raised', type(e).__name__, e, flush=True)
# pages the program must no longer see
def gone():
    a = area(); b(a).value = 7; warm(); b(a).value; sc(N['munmap'], L(a), L(4096)); b(a).value; return 0
T('a page given back', lambda: [kid(gone) for _ in range(3)])
def thrown():
    bad = 0; a = area(8 * 4096); warm()
    for i in range(200):
        for k in range(8): b(a + k * 4096).value = 5
        sc(N['madvise'], L(a), L(8 * 4096), L(4)); bad += sum(b(a + k * 4096).value != 0 for k in range(8))
    return bad
T('thrown away and read again', thrown)
def brk():
    at = sc(N['brk'], L(0)); at = (at + 8191) & ~4095; bad = 0; warm()
    for i in range(100):
        sc(N['brk'], L(at + 8192)); b(at).value = 9; b(at + 4096).value = 9; sc(N['brk'], L(at)); sc(N['brk'], L(at + 8192)); bad += b(at).value + b(at + 4096).value; sc(N['brk'], L(at))
    return bad
T('the heap smaller and bigger', lambda: kid(brk))
# pages the kernel writes for the first time since they were shared: the program must see the new ones
def shared():
    bad = 0; a = area(64 * 4096)
    for i in range(64): b(a + i * 4096).value = 1
    p = os.fork()
    if p == 0: time.sleep(3); os._exit(0)
    warm()
    for i in range(64): b(a + i * 4096).value; sc(N['uname'], L(a + i * 4096)); bad += ctypes.string_at(a + i * 4096, 5) != b'Linux'
    os.kill(p, 9); os.waitpid(p, 0); return bad
T('written by the kernel while shared', shared)
# signals
hits = []; signal.signal(10, lambda *a: hits.append(10)); signal.signal(14, lambda *a: hits.append(14)); signal.signal(29, lambda *a: hits.append(29)); signal.signal(17, signal.SIG_DFL)
def masks():
    r, w = os.pipe(); e = select.epoll(); e.register(r, 1); o = []; ev = ctypes.create_string_buffer(64); none = struct.pack('Q', 0)
    signal.pthread_sigmask(0, [10]); os.kill(os.getpid(), 10)
    for ready in (1, 0):
        if ready: os.write(w, b'x')
        else: os.read(r, 1)
        hits.clear(); warm(); x = sc(N['epwait'], e.fileno(), ev, 4, 0, none, L(8)); y = ctypes.get_errno() if x < 0 else 0; k = len(hits); warm(); o.append((x, y, k, len(hits), 10 in signal.pthread_sigmask(0, [])))
    signal.pthread_sigmask(1, [10]); o.append(len(hits)); return o
T('a mask lent for a look', masks)
def lent():
    e = select.epoll(); ev = ctypes.create_string_buffer(64); none = struct.pack('Q', 0); signal.pthread_sigmask(0, [10]); o = []
    for i in range(3): warm(); hits.clear(); sc(N['epwait'], e.fileno(), ev, 4, 0, none, L(8)); o.append(10 in signal.pthread_sigmask(0, [])); sc(N['epwait'], e.fileno(), ev, 4, 0, none, L(8)); os.kill(os.getpid(), 10); warm(); o.append(len(hits)); signal.pthread_sigmask(1, [10]); o.append(len(hits)); signal.pthread_sigmask(0, [10])
    signal.pthread_sigmask(1, [10]); return o
T('and given back at once', lent)
def rings():
    hits.clear(); signal.setitimer(signal.ITIMER_REAL, .05); end = time.monotonic() + 3; n = 0
    while not hits and time.monotonic() < end: warm(50)
    return hits
T('a clock that rings among them', rings)
def told():
    import fcntl
    r, w = os.pipe(); warm(); fcntl.fcntl(r, 8, os.getpid()); fcntl.fcntl(r, 4, fcntl.fcntl(r, 3) | 0x2000); hits.clear(); warm(); os.close(w); warm(); return hits
T('SIGIO when the other end is closed', told)
# others who want a turn
def turns():
    m = mmap.mmap(-1, 4096); p = os.fork()
    if p == 0:
        for i in range(200):
            while m[0] != 1: sc(N['yield_'])
            m[0] = 0
        os._exit(0)
    t = time.monotonic()
    for i in range(200):
        while m[0] != 0: sc(N['yield_'])
        m[0] = 1
    while m[0]: sc(N['yield_'])
    os.waitpid(p, 0); return time.monotonic() - t < 5
T('two that give way to each other', turns)
def waker():
    r, w = os.pipe(); m = mmap.mmap(-1, 4096); p = os.fork()
    if p == 0: os.read(r, 1); m[0] = 1; os._exit(0)
    time.sleep(.05); t = time.monotonic(); os.write(w, b'x')
    while not m[0] and time.monotonic() - t < 5: sc(N['yield_'])
    os.waitpid(p, 0); return time.monotonic() - t < 2
T('one that was woken gets its turn', waker)
# what changes the answers from one call to the next
def strict(): warm(); sc(N['prctl'], 22, 1, 0, 0, 0); warm(1); return 5
T('locked in', lambda: kid(strict))
def other(): warm(); a = sc(N['uid']); r = sc(N['unshare'], 0x10000000); return (a == 0) + 2 * (r == 0) + 4 * (sc(N['uid']) == 65534)
T('somebody else', lambda: kid(other))
def places():
    os.makedirs('/tmp/sh/m', exist_ok=True); os.makedirs('/tmp/sh/c', exist_ok=True); q = c.mount(b'none', b'/tmp/sh/m', b'tmpfs', 0, None); open('/tmp/sh/m/f', 'w').write('abc'); open('/tmp/sh/c/f', 'w').write('abcdefg'); os.chdir('/tmp/sh/c'); d = os.open('/tmp/sh/m', 0); warm()
    o = [(os.stat('f', dir_fd=d).st_size, os.stat('f').st_size, os.stat('../m/f').st_size, os.stat('..', dir_fd=d).st_ino == os.stat('/tmp/sh').st_ino, os.access('../c/f', 0, dir_fd=d)) for _ in range(3)]; os.close(d); os.chdir('/'); c.umount2(b'/tmp/sh/m', 2); return q, sorted(set(o)), os.path.exists('/tmp/sh/m/f')
T('folders of two mounts in turn', places)
def held():
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        os.close(w); 
        while True: warm(20)
    os.kill(p, 19); a = os.waitpid(p, 2)[1]; os.kill(p, 18); b_ = os.waitpid(p, 8)[1]; os.kill(p, 9); return hex(a), hex(b_), os.waitpid(p, 0)[1]
T('stopped, let go and ended from outside', held)
# whoever is woken gets a turn though the one who woke it only computes from then on: a loop in machine code, no call after the one that wakes
def alone(kind):
    m = mmap.mmap(-1, 8192, prot=7); at = ctypes.addressof(ctypes.c_char.from_buffer(m)); w = at + 4096
    # f(number, a, b, c, word): the call, then up to 2^32 rounds until the word is not 0; answers the word
    code = bytes.fromhex('4d89c24889f84889f74889d64889ca4d89d141514531d20f054159b900000080418b0185c07504ffc975f5c3' if X else 'e90304aae80300aae00301aae10302aae20303aa030080d2010000d40a00b052200140b9600000354a050071a1ffff54c0035fd6')
    m[:len(code)] = code; f = ctypes.CFUNCTYPE(ctypes.c_int, L, L, L, L, L)(at); r, wr = os.pipe(); m[4096:4104] = bytes(8)
    import threading
    fx = 202 if X else 98
    def sleeps():
        if kind == 'futex': sc(fx, L(w + 4), 128, 0, 0, 0, 0)
        else: os.read(r, 1)
        ctypes.c_int.from_address(w).value = 1
    t = threading.Thread(target=sleeps); t.start(); time.sleep(.1); warm(40)
    if kind == 'futex': g = f(fx, w + 4, 129, 1, w)
    elif kind == 'close': g = f(3 if X else 57, wr, 0, 0, w); wr = -1
    else: b_ = ctypes.create_string_buffer(b'x'); g = f(1 if X else 64, wr, ctypes.addressof(b_), 1, w)
    t.join(); os.close(r); wr < 0 or os.close(wr); return g
T('one that only computes after it woke somebody', lambda: [alone(k) for k in ('futex', 'close', 'pipe')])
