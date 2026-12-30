# Many requests wait in one ring, and only a few get their answer: each gets its own, once, whatever its file is, and however the others end
import ctypes, mmap, os, resource, select, socket as S, struct, threading, time, warnings
warnings.simplefilter("ignore")
os.path.exists('/bin/busybox') and os.system('/bin/busybox ifconfig lo 127.0.0.1 up')
resource.setrlimit(resource.RLIMIT_NOFILE, (4096, 4096))
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long; keep = []
def sqe(op, fd=-1, off=0, addr=0, n=0, how=0, data=0, fl=0, prio=0): return struct.pack('<BBHiQQIIQHHIQQ', op, fl, prio, fd, off, addr, n, how, data, 0, 0, 0, 0, 0)
def ts(sec): b = ctypes.create_string_buffer(struct.pack('qq', int(sec), int(sec % 1 * 1e9))); keep.append(b); return ctypes.addressof(b)
class Ring:
    def __init__(s, n=512):
        p = ctypes.create_string_buffer(120); s.fd = c.syscall(L(425), L(n), p); q = s.p = struct.unpack('30I', p.raw); s.n, s.c = q[0], q[1]
        s.m = mmap.mmap(s.fd, max(q[16]+s.n*4, q[25]+s.c*16), offset=0); s.e = mmap.mmap(s.fd, s.n*64, offset=0x10000000); s.t = 0
        for i in range(s.n): struct.pack_into('I', s.m, q[16]+i*4, i)
    def do(s, *q):
        for x in q: i = (s.t & (s.n-1))*64; s.e[i:i+64] = x; s.t += 1
        struct.pack_into('I', s.m, s.p[11], s.t); c.syscall(L(426), L(s.fd), L(len(q)), L(0), L(0), L(0), L(0))
    def got(s, n, wait=10.0):
        o = []; end = time.time() + wait
        while len(o) < n and time.time() < end:
            select.select([s.fd], [], [], 0.2); h, t = (struct.unpack_from('I', s.m, s.p[i])[0] for i in (20, 21))
            while h != t: o.append(struct.unpack_from('<QiI', s.m, s.p[25]+(h & (s.c-1))*16)[:2]); h += 1
            struct.pack_into('I', s.m, s.p[20], h)
        return sorted(o)
def tcp(): l = S.create_server(('127.0.0.1', 0)); a = S.create_connection(l.getsockname()); b, _ = l.accept(); l.close(); return a, b
def pipe(): r, w = os.pipe(); return r, w
kinds = {'pipe': (lambda: pipe(), lambda x, d: os.write(x[1], d), lambda x: x[0]), 'unix': (S.socketpair, lambda x, d: x[1].send(d), lambda x: x[0].fileno()),
         'letters': (lambda: S.socketpair(S.AF_UNIX, S.SOCK_DGRAM), lambda x, d: x[1].send(d), lambda x: x[0].fileno()), 'tcp': (tcp, lambda x, d: x[1].send(d), lambda x: x[0].fileno()),
         'counter': (lambda: (os.eventfd(0),), lambda x, d: os.eventfd_write(x[0], len(d)), lambda x: x[0])}
for name, (make, say, fd) in kinds.items():
    r = Ring(); xs = [make() for _ in range(100)]; bufs = [ctypes.create_string_buffer(16) for _ in xs]; op = 22
    r.do(*(sqe(op, fd(x), 0xffffffffffffffff if name in ('pipe', 'counter') else 0, ctypes.addressof(b), 8, data=i) for i, (x, b) in enumerate(zip(xs, bufs))))
    out = [r.got(1, 0.3)]
    for i in (99, 0, 50): say(xs[i], b'x' * (i % 7 + 1)); out.append(r.got(1))
    # somebody else speaks, from another thread and from another program
    x = threading.Thread(target=lambda: say(xs[7], b'th')); x.start(); out.append(r.got(1)); x.join()
    if os.fork() == 0: say(xs[8], b'pro'); os._exit(0)
    out.append(r.got(1)); os.wait()
    # many at once, more than the kernel can remember one by one
    for k in range(700): say(xs[20], b'a') if name == 'counter' else None
    for i in range(30, 45): say(xs[i], b'ok')
    n = 16 if name == 'counter' else 15; out.append(r.got(n)); print(name, out, 'and no more', r.got(1, 0.3), flush=True)
    r.do(sqe(14, addr=60, data=1000)); print('  one is taken back', r.got(2))
    say(xs[60], b'late'); print('  what comes for it waits for others', r.got(1, 0.3))
    r.do(sqe(6, fd(xs[61]), how=1, data=61000)); say(xs[61], b'two'); print('  two wait for one', r.got(2))
    if name in ('pipe', 'unix', 'tcp'): (os.close(xs[70][1]) if name == 'pipe' else xs[70][1].close()); print('  its other end closes', r.got(1))
    if name == 'tcp': xs[71][1].setsockopt(1, 13, struct.pack('ii', 1, 0)); xs[71][1].close(); xs[72][0].shutdown(0); print('  is reset, and is shut from here', r.got(2))
r = Ring(); ps = [os.pipe() for _ in range(80)]
r.do(*(q for i, p in enumerate(ps[:40]) for q in (sqe(6, p[0], how=1, data=i, fl=4), sqe(15, addr=ts(0.2 if i % 2 else 50), n=1, data=100 + i)))); os.write(ps[2][1], b'x')
print('with a time each', len(r.got(42, 5)), 'then', r.got(1, 0.3)); os.write(ps[4][1], b'x'); print('  one of the patient', r.got(2))
l = S.create_server(('127.0.0.1', 0)); r = Ring(); r.do(*(sqe(6, p[0], how=1, data=i) for i, p in enumerate(ps[40:]))); r.do(sqe(13, l.fileno(), data=500, prio=1)); cs = [S.create_connection(l.getsockname()) for _ in range(5)]
g = r.got(5); print('a listener among them', len(g), {x[0] for x in g}, all(x[1] > 0 for x in g))
r = Ring(); p = os.pipe(); r.do(*(sqe(6, q[0], how=1, data=i) for i, q in enumerate(ps[40:])), sqe(6, p[0], how=1, n=1, data=900)); o = []
for k in range(4): os.write(p[1], b'x'); o += r.got(1); os.read(p[0], 1)
print('told each time', o)
a, b = Ring(), Ring(); a.do(sqe(6, b.fd, how=1, data=1), *(sqe(6, q[0], how=1, data=2) for q in ps[40:])); b.do(sqe(0, data=5)); print('a ring that waits for a ring', a.got(1), b.got(1))
