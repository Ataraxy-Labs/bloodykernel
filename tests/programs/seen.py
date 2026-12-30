# What a ring's entry changes is seen at once by programs that asked the same thing a moment before: names, sizes, descriptors, memory, and who may do what
import ctypes, mmap, os, struct, sys, time, warnings
warnings.simplefilter("ignore")
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long; keep = []
LINK = 4; AT = -100
def sqe(op, fd=-1, off=0, addr=0, n=0, how=0, data=0, flags=0, who=0): return struct.pack('<BBHiQQIIQHHiQQ', op, flags, 0, fd, off, addr, n, how, data, 0, who, 0, 0, 0)
def text(s): b = ctypes.create_string_buffer(s.encode()); keep.append(b); del keep[:-400]; return ctypes.addressof(b)
class Ring:
    def __init__(s, n=16):
        p = ctypes.create_string_buffer(120); s.fd = c.syscall(L(425), L(n), p); q = s.p = struct.unpack('30I', p.raw); s.n, s.c = q[0], q[1]
        s.m = mmap.mmap(s.fd, max(q[16]+s.n*4, q[25]+s.c*16), offset=0); s.e = mmap.mmap(s.fd, s.n*64, offset=0x10000000); s.t = 0
        for i in range(s.n): struct.pack_into('I', s.m, q[16]+i*4, i)
    def do(s, *q, want=None):
        for x in q: i = (s.t & (s.n-1))*64; s.e[i:i+64] = x; s.t += 1
        want = len(q) if want is None else want; struct.pack_into('I', s.m, s.p[11], s.t)
        c.syscall(L(426), L(s.fd), L(len(q)), L(want), L(1 if want else 0), L(0), L(0)); return s.got()
    def wait(s, n): c.syscall(L(426), L(s.fd), L(0), L(n), L(1), L(0), L(0)); return s.got()
    def got(s):
        o = []; h, t = (struct.unpack_from('I', s.m, s.p[i])[0] for i in (20, 21))
        while h != t: o.append(struct.unpack_from('<Qi', s.m, s.p[25]+(h & (s.c-1))*16)[1]); h += 1
        struct.pack_into('I', s.m, s.p[20], h); return o
def size(p):
    try: return os.stat(p).st_size if not os.path.isdir(p) else -2
    except FileNotFoundError: return -1
    except PermissionError: return -13
M = mmap.mmap(-1, 4096) # what both programs see: a turn's number, the other's answer, and the number it is for
def put(i, v): struct.pack_into('q', M, i*8, v)
def get(i): return struct.unpack_from('q', M, i*8)[0]
def watcher(ask):
    "asks all the time, so that the answer is a remembered one, and once more when a turn is over"
    p = os.fork()
    if p: return p
    try:
        seen = 0
        while True:
            now = get(0)
            if now < 0: os._exit(0)
            v = ask()
            if now != seen: put(1, v); put(2, now); seen = now
            else: os.sched_yield()
    finally: os._exit(1)
def turns(name, ask, steps, n=150):
    "`steps`: what is done, and what the watcher and we ourselves have to see right after it"
    put(0, 0); put(2, 0); p = watcher(ask); time.sleep(0.02); k = 0; far = own = rc_ = 0
    for i in range(n):
        for do, right in steps:
            ask(); ask(); rc = do(i); k += 1; put(0, k); own += ask() != right
            rc_ += any(x < 0 for x in rc); end = time.monotonic() + 20
            while get(2) != k:
                os.sched_yield()
                if time.monotonic() > end: print(name, 'STUCK', flush=True); os.kill(p, 9); os._exit(1)
            far += get(1) != right
    put(0, -1); os.waitpid(p, 0); print(name, 'turns', k, 'failed', rc_, 'we saw old', own, 'the other saw old', far, flush=True)
def works(T):
    r = Ring(); a, b = text(T + '/a'), text(T + '/b'); A, B = T + '/a', T + '/b'
    turns('folders', lambda: size(A), ((lambda i: r.do(sqe(37, AT, addr=a, n=0o755)), -2), (lambda i: r.do(sqe(36, AT, addr=a, how=0x200)), -1)))
    f = os.open(A, os.O_RDWR | os.O_CREAT); d = text('x' * 5000)
    turns('sizes', lambda: size(A), ((lambda i: r.do(sqe(23, f, addr=d, n=5000)), 5000), (lambda i: r.do(sqe(55, f, off=0)), 0)))
    turns('names', lambda: size(B), ((lambda i: r.do(sqe(35, AT, addr=a, off=b, n=AT & 0xffffffff)), 0), (lambda i: r.do(sqe(35, AT, addr=b, off=a, n=AT & 0xffffffff)), -1)))
    turns('gone', lambda: size(B), ((lambda i: r.do(sqe(39, AT, addr=a, off=b, n=AT & 0xffffffff)), 0), (lambda i: r.do(sqe(36, AT, addr=b)), -1)))
    # the entry waits behind another one, and is done in the turn of whoever ends that wait
    x, y = os.pipe(); u = text('123456789')
    def later(e):
        r.do(sqe(22, x, addr=u, n=1, flags=LINK), e, want=0); os.write(y, b'x'); return r.wait(2)
    turns('later', lambda: size(B), ((lambda i: later(sqe(37, AT, addr=b, n=0o755)), -2), (lambda i: later(sqe(36, AT, addr=b, how=0x200)), -1)))
    # descriptors: the lowest free one is what the next open gets
    old = own = 0
    for i in range(200):
        g = os.open(A, 0); os.close(g); o = r.do(sqe(18, AT, addr=a, how=0))[0]; own += o != g
        h = os.open(A, 0); old += h <= g; r.do(sqe(19, o)); z = os.open(A, 0); old += z != g; os.close(z); os.close(h)
    print('descriptors', own, old, flush=True)
    # memory given back reads as nothing, and an end that is closed is told of
    m = mmap.mmap(-1, 8192, flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS); at = ctypes.addressof(ctypes.c_char.from_buffer(m)); old = 0
    for i in range(200): m[:4] = b'full'; r.do(sqe(25, addr=at, n=8192, how=4)); old += m[:4] != b'\0\0\0\0'
    for i in range(200): p, q = os.pipe(); r.do(sqe(19, q)); old += os.read(p, 1) != b''; os.close(p)
    print('memory and ends', old, flush=True)
def rights(T):
    "a ring that was given root's name, used by a program that is not root any more"
    S = T + '/shut'; os.mkdir(S, 0o700); open(S + '/in', 'w').write('abc'); os.chmod(T, 0o755); os.chmod(S, 0o700)
    p = os.fork()
    if p == 0:
        r = Ring(); who = c.syscall(L(427), L(r.fd), L(9), L(0), L(0)); os.setresgid(1000, 1000, 1000); os.setresuid(1000, 1000, 1000)
        n = text(S + '/new'); i_ = text(S + '/in'); x, y = os.pipe(); u = text('123456789')
        def me(): return size(S + '/in') * 10000 + os.geteuid() + os.getegid()
        no = -130000 + 2000
        mk = lambda w: sqe(37, AT, addr=n, n=0o755, who=w); rm = lambda w: sqe(36, AT, addr=n, how=0x200, who=w)
        turns('root by name', me, ((lambda i: r.do(mk(who)), no), (lambda i: r.do(rm(who)), no)))
        def later(e): r.do(sqe(22, x, addr=u, n=1, flags=LINK), e, want=0); os.write(y, b'x'); return r.wait(2)
        turns('root by name, later', me, ((lambda i: later(mk(who)), no), (lambda i: later(rm(who)), no)))
        bad = 0
        for i in range(200):
            o = r.do(sqe(18, AT, addr=i_, how=0, who=who))[0]; bad += o < 0
            if o >= 0: os.close(o)
            bad += r.do(sqe(18, AT, addr=i_, how=0))[0] != -13; bad += me() != no
        print('with and without the name', bad, flush=True); os._exit(0)
    print('ended', os.waitpid(p, 0)[1], flush=True)
import tempfile
T = tempfile.mkdtemp(dir='/tmp'); works(T); rights(T)
