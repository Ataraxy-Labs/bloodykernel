# A request waits in a ring while other threads and programs are busy: with small calls, or only with themselves. It gets its answer in time, and nobody hangs
import ctypes, mmap, os, select, socket as S, struct, sys, threading, time, warnings
warnings.simplefilter('ignore'); sys.setswitchinterval(0.0005)
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long; keep = []
def sqe(op, fd=-1, off=0, addr=0, n=0, how=0, data=0, prio=0): return struct.pack('<BBHiQQIIQHHIQQ', op, 0, prio, fd, off, addr, n, how, data, 0, 0, 0, 0, 0)
def ts(sec): b = ctypes.create_string_buffer(struct.pack('qq', int(sec), int(sec % 1 * 1e9))); keep.append(b); return ctypes.addressof(b)
class Ring:
    def __init__(s, n=64):
        p = ctypes.create_string_buffer(120); s.fd = c.syscall(L(425), L(n), p); q = s.p = struct.unpack('30I', p.raw); s.n, s.c = q[0], q[1]
        s.m = mmap.mmap(s.fd, max(q[16]+s.n*4, q[25]+s.c*16), offset=0); s.e = mmap.mmap(s.fd, s.n*64, offset=0x10000000); s.t = 0
        for i in range(s.n): struct.pack_into('I', s.m, q[16]+i*4, i)
    def do(s, *q, want=0):
        for x in q: i = (s.t & (s.n-1))*64; s.e[i:i+64] = x; s.t += 1
        struct.pack_into('I', s.m, s.p[11], s.t); return c.syscall(L(426), L(s.fd), L(len(q)), L(want), L(1 if want else 0), L(0), L(0))
    def got(s):
        o = []; h, t = (struct.unpack_from('I', s.m, s.p[i])[0] for i in (20, 21))
        while h != t: o.append(struct.unpack_from('<Qi', s.m, s.p[25]+(h & (s.c-1))*16)); h += 1
        struct.pack_into('I', s.m, s.p[20], h); return o
def sums():
    x = 0
    while True: x += 1
def calls():
    a, b = S.socketpair(); d = b'x'
    while True: a.send(d); b.recv(1)
def pids():
    f = os.open('/proc/self/stat', 0); r, w = os.pipe()
    while True: os.getppid(); os.write(w, b'x'); os.read(r, 1); os.pread(f, 8, 0)
def naps():
    while True: time.sleep(0.002)
def beside(work, n):
    k = []
    for _ in range(n):
        p = os.fork()
        if p == 0: work()
        k.append(p)
    return k
buf = ctypes.create_string_buffer(8)
for name, work in (('nobody', None), ('sums', sums), ('calls', calls), ('pids', pids), ('naps', naps)):
    k = beside(work, 5) if work else []
    late = wrong = 0; r = Ring()
    for i in range(40): # a time that comes while the others are busy
        t = time.monotonic(); r.do(sqe(11, addr=ts(0.005), n=1, data=i), want=1); d = time.monotonic() - t; wrong += r.got() != [(i, -62)]; late += not 0.004 < d < 0.3
    print(name, 'times', wrong, late, flush=True)
    late = wrong = 0; a, b = S.socketpair(); x, y = os.pipe(); back = Ring()
    def other(): # answers through its own ring
        for i in range(200):
            back.do(sqe(27, b.fileno(), addr=ctypes.addressof(buf), n=1, data=7), want=1); back.got(); os.write(y, b'y')
    h = threading.Thread(target=other, daemon=True); h.start(); r.do(sqe(11, addr=ts(900), n=1, data=99))
    for i in range(200):
        a.send(b'x'); g = select.select([x], [], [], 5)[0]
        if not g: wrong += 1; break
        os.read(x, 1)
    h.join(5); print(name, 'answers', wrong, h.is_alive(), flush=True)
    # only looks, without ever asking the kernel for its ring
    r2 = Ring(); wrong = 0
    for i in range(20):
        r2.do(sqe(27, a.fileno(), addr=ctypes.addressof(buf), n=1, data=i)); b.send(b'z'); end = time.monotonic() + 5; g = []
        while not g and time.monotonic() < end: os.getppid(); g = r2.got()
        wrong += g != [(i, 1)]
    r2.do(sqe(11, addr=ts(0.01), n=1, data=5)); end = time.monotonic() + 5; g = []
    while not g and time.monotonic() < end: g = r2.got()
    print(name, 'seen in the ring', wrong, g, flush=True)
    for p in k: os.kill(p, 9)
    for p in k: os.waitpid(p, 0)
