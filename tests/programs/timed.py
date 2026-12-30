# Timers wait in a ring while a pipe is written and read beside them. Then they are shortened, put off, ended, counted down or run out: each answers once, in time
import ctypes, mmap, os, struct, threading, time
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long; keep = []
def sqe(op, fd=-1, off=0, addr=0, n=0, how=0, data=0, bits=0): return struct.pack('<BBHiQQIIQHHIQQ', op, bits, 0, fd, off, addr, n, how, data, 0, 0, 0, 0, 0)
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
rd, wr = os.pipe()
def news(k=50):
    for _ in range(k): os.write(wr, b'x'); os.read(rd, 1)
def until(r, n, most=5):
    "answers with their time in tenths of a second, while news goes on beside them"
    o = []; t = time.monotonic()
    while len(o) < n and time.monotonic() - t < most:
        news(5); r.do()
        for d, v in r.got(): o.append((d, v, round((time.monotonic() - t) * 5) / 5))
    return o
def asleep(r, n):
    "the same, but asleep in the ring"
    t = time.monotonic(); r.do(want=n); return [(d, v) for d, v in r.got()], round((time.monotonic() - t) * 5) / 5
T, REMOVE, READ = 11, 12, 22
for kind, look in (('awake', until), ('asleep', asleep)):
    def fresh(sec, **k): r = Ring(); r.do(sqe(T, addr=ts(sec), n=1, data=1, **k)); news(); return r
    r = fresh(0.4); print(kind, 'runs out', look(r, 1))
    r = fresh(60); r.do(sqe(REMOVE, addr=1, off=ts(0.4), how=2, data=2)); print(kind, 'shortened', look(r, 2))
    r = fresh(0.4); r.do(sqe(REMOVE, addr=1, off=ts(1), how=2, data=2)); print(kind, 'put off', look(r, 2))
    r = fresh(60); r.do(sqe(REMOVE, addr=1, data=2)); print(kind, 'ended', sorted(look(r, 2)[0] if kind == 'asleep' else [x[:2] for x in look(r, 2)]))
    r = fresh(60); r.do(sqe(14, addr=1, data=2)); print(kind, 'cancelled', sorted(look(r, 2)[0] if kind == 'asleep' else [x[:2] for x in look(r, 2)]))
    r = fresh(60, off=2); r.do(sqe(0, data=5)); news(); r.do(sqe(0, data=6)); print(kind, 'counted down', look(r, 3))
    r = fresh(0.4, how=64, off=3); print(kind, 'three times', look(r, 3))
    r = Ring(); [r.do(sqe(T, addr=ts(s), n=1, data=int(s * 10))) for s in (1.2, 0.4, 0.8)]; news(); print(kind, 'in order', look(r, 3))
    r = Ring(); b = ctypes.create_string_buffer(8); p, q = os.pipe(); r.do(sqe(READ, p, 2**64-1, ctypes.addressof(b), 1, data=3, bits=4), sqe(15, addr=ts(0.4), n=1, data=4)); news(); print(kind, 'a read with a time', sorted(look(r, 2)[0] if kind == 'asleep' else [x[:2] for x in look(r, 2)]))
# somebody else's thread shortens the timer of one who already sleeps
r = Ring(); r.do(sqe(T, addr=ts(60), n=1, data=1)); news(); t = time.monotonic()
def later(): time.sleep(0.4); news(); r.do(sqe(REMOVE, addr=1, off=ts(0.4), how=2, data=2))
h = threading.Thread(target=later); h.start(); c.syscall(L(426), L(r.fd), L(0), L(2), L(1), L(0), L(0)); h.join(); print('shortened by another', sorted(r.got()), round((time.monotonic() - t) * 5) / 5)
# a program ends while its timers wait, and others go on
k = os.fork()
if k == 0: r = Ring(); [r.do(sqe(T, addr=ts(60), n=1, data=i)) for i in range(20)]; news(); os._exit(0)
os.waitpid(k, 0); news(500); r = Ring(); r.do(sqe(T, addr=ts(0.4), n=1, data=1)); print('after one that ended', until(r, 1))
