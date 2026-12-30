# Twenty rings, more than there are bells: whoever sleeps in one hears the others' answers, too. Each still wakes for its own, with as many as it asked for, and not before
import ctypes, mmap, os, struct, threading, time
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long; keep = []
def sqe(op, fd=-1, off=0, addr=0, n=0, how=0, data=0): return struct.pack('<BBHiQQIIQHHIQQ', op, 0, 0, fd, off, addr, n, how, data, 0, 0, 0, 0, 0)
def ts(sec): b = ctypes.create_string_buffer(struct.pack('qq', int(sec), int(sec % 1 * 1e9))); keep.append(b); return ctypes.addressof(b)
class Ring:
    def __init__(s, n=64):
        p = ctypes.create_string_buffer(120); s.fd = c.syscall(L(425), L(n), p); q = s.p = struct.unpack('30I', p.raw); s.n, s.c = q[0], q[1]
        s.m = mmap.mmap(s.fd, max(q[16]+s.n*4, q[25]+s.c*16), offset=0); s.e = mmap.mmap(s.fd, s.n*64, offset=0x10000000); s.t = 0; s.lock = threading.Lock()
        for i in range(s.n): struct.pack_into('I', s.m, q[16]+i*4, i)
    def do(s, *q):
        with s.lock:
            for x in q: i = (s.t & (s.n-1))*64; s.e[i:i+64] = x; s.t += 1
            struct.pack_into('I', s.m, s.p[11], s.t); return c.syscall(L(426), L(s.fd), L(len(q)), L(0), L(0), L(0), L(0))
    def sleep(s, want, slot=None): return c.syscall(L(426), L(s.fd if slot is None else slot), L(0), L(want), L(1 if slot is None else 17), L(0), L(0))
    def have(s): h, t = (struct.unpack_from('I', s.m, s.p[i])[0] for i in (20, 21)); return t - h
    def empty(s): h, t = (struct.unpack_from('I', s.m, s.p[i])[0] for i in (20, 21)); struct.pack_into('I', s.m, s.p[20], t)
N = 20; R = [Ring() for _ in range(N)]; NOP = sqe(0)
def noise(sec):
    r = Ring(); e = time.monotonic() + sec
    while time.monotonic() < e: r.do(NOP); r.empty()
def round_(name, wants, give, slots=False):
    "each ring's thread sleeps for as many as `wants` says; `give` hands them out"
    seen = [None] * N; up = [0] * N; turns = 30; early = [0] * N; hurt = []
    gate = threading.Barrier(N + 1); done = threading.Barrier(N + 1)
    def one(i):
        slot = None
        if slots: u = ctypes.create_string_buffer(struct.pack('IIQ', 0xffffffff, 0, R[i].fd)); c.syscall(L(427), L(R[i].fd), L(20), u, L(1)); slot = struct.unpack_from('I', u)[0]
        for _ in range(turns):
            gate.wait(); rc = R[i].sleep(wants(i), slot)
            if rc < 0: hurt.append(rc)
            if R[i].have() < wants(i): early[i] += 1
            up[i] += 1; done.wait(); 
    k = [threading.Thread(target=one, args=(i,), daemon=True) for i in range(N)]; [x.start() for x in k]
    late = 0
    for _ in range(turns):
        gate.wait(); t = time.monotonic(); give()
        try: done.wait(20)
        except threading.BrokenBarrierError: print(name, 'STUCK', [i for i in range(N) if up[i] != max(up)]); os._exit(1)
        late += time.monotonic() - t > 5; [r.empty() for r in R]
    [x.join() for x in k]; print(name, 'woken', sum(up), 'too early', sum(early), 'late', late, 'wrong', len(hurt), flush=True)
def one_by_one():
    for k in range(4):
        for i in range(N): R[i].do(NOP)
def backwards():
    time.sleep(0.005)
    for i in reversed(range(N)): R[i].do(NOP, NOP); R[i].do(NOP, NOP)
def beside(): t = threading.Thread(target=noise, args=(0.02,)); t.start(); one_by_one(); t.join()
def others():
    def some(a):
        for k in range(4):
            for i in range(a, N, 4): R[i].do(NOP)
    k = [threading.Thread(target=some, args=(a,)) for a in range(4)]; [x.start() for x in k]; [x.join() for x in k]
for name, give in (('one by one', one_by_one), ('backwards', backwards), ('beside another ring', beside), ('four who give', others)):
    round_(name, lambda i: 1 + i % 4, give)
round_('by its number', lambda i: 4, one_by_one, True)
# a timer that comes ends the sleep of who wants more than there is; the others sleep on
r = R[0]; r.do(sqe(11, addr=ts(0.3), n=1, data=1)); o = []; h = [threading.Thread(target=lambda i=i: (R[i].sleep(2), o.append(i)), daemon=True) for i in range(1, N)]; [x.start() for x in h]
t = threading.Thread(target=noise, args=(0.6,)); t.start(); a = time.monotonic(); rc = r.sleep(5); print('a timer ends it', rc, r.have(), 0.2 < time.monotonic() - a < 3, 'the others', len(o)); t.join()
[R[i].do(NOP) for i in range(1, N)]; time.sleep(0.2); print('one of two', len(o)); [R[i].do(NOP) for i in range(1, N)]; [x.join(10) for x in h]; print('both', len(o)); [x.empty() for x in R]
# asleep with a time of its own
def until(i): b = struct.pack('QIIQ', 0, 0, 0, ts(0.2 + i % 4 / 10)); q = ctypes.create_string_buffer(b); a = time.monotonic(); rc = c.syscall(L(426), L(R[i].fd), L(0), L(1), L(9), q, L(24)); late[i] = (rc, ctypes.get_errno(), -0.02 < time.monotonic() - a - 0.2 - i % 4 / 10 < 2)
late = [None] * N; h = [threading.Thread(target=until, args=(i,)) for i in range(N)]; [x.start() for x in h]; noise(0.8); [x.join() for x in h]; print('own times', set(late))
