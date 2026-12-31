# Rings and what others do without them: an entry that waits for a pipe or a word hears of it, however quick the way was on which it changed
import ctypes, fcntl, mmap, os, select, struct, sys, threading, time
sys.stdout.reconfigure(line_buffering=True)
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long; A = ctypes.addressof; B = ctypes.create_string_buffer; FAR = (1 << 64) - 1
def call(*a): r = c.syscall(*[L(x) for x in a]); return r if r >= 0 else -ctypes.get_errno()
def sqe(op, fd=-1, off=0, addr=0, n=0, how=0, data=0, flags=0, buf=0, slot=0, more=0): return struct.pack('<BBHiQQIIQHHiQQ', op, flags, 0, fd, off & FAR, addr & FAR, n, how, data, buf, 0, slot, more, 0)
class Ring:
    def __init__(s, n=32, long=0):
        p = B(120); s.fd = call(425, n, A(p)); q = s.p = struct.unpack('30I', p.raw); s.n, s.c = q[0], q[1]
        s.m = mmap.mmap(s.fd, max(q[16]+s.n*4, q[25]+s.c*16) + long, offset=0); s.e = mmap.mmap(s.fd, s.n*64 + long, offset=0x10000000); s.t = 0
        for i in range(s.n): struct.pack_into('I', s.m, q[16]+i*4, i)
    def do(s, *q):
        for x in q: i = (s.t & (s.n-1))*64; s.e[i:i+64] = x; s.t += 1
        struct.pack_into('I', s.m, s.p[11], s.t); return call(426, s.fd, len(q), 0, 0, 0, 0)
    def got(s, n=0, most=2):
        o = []; end = time.monotonic() + most
        while True:
            h, t = (struct.unpack_from('I', s.m, s.p[i])[0] for i in (20, 21))
            while h != t: o.append(struct.unpack_from('<Qi', s.m, s.p[25]+(h & (s.c-1))*16)); h += 1
            struct.pack_into('I', s.m, s.p[20], h)
            if len(o) >= n or time.monotonic() > end: return o
            select.select([s.fd], [], [], .05)
def pipe():
    p, q = os.pipe(); fcntl.fcntl(p, 4, 0x800)
    for _ in range(20): os.write(q, b'ab'); os.read(p, 2)
    return p, q
def none(p):
    for _ in range(5):
        try: print('oh', os.read(p, 1))
        except BlockingIOError: pass
r = Ring(); b = B(4096); at = A(b)
def blocking(p): fcntl.fcntl(p, 4, 0); return p
for name, e in (('read', lambda p: sqe(22, p, FAR, at, 9, data=1)), ('poll', lambda p: sqe(6, p, how=1, data=1)), ('readv', lambda p: sqe(1, p, FAR, V, 1, data=1))):
    v = B(struct.pack('QQ', at, 9)); V = A(v)
    p, q = pipe(); r.do(e(blocking(p))); print(name, 'waits', r.got(), end=' '); fcntl.fcntl(p, 4, 0x800); none(p); os.write(q, b'xyz'); print(r.got(1), end=' ')
    r.do(e(blocking(p))) if name == 'poll' else None; print(r.got(1 if name == 'poll' else 0), end=' '); fcntl.fcntl(p, 4, 0x800)
    try: print('left', os.read(p, 9))
    except BlockingIOError: print('left nothing')
    for _ in range(20): os.write(q, b'ab'); os.read(p, 2)
    r.do(e(blocking(p))); fcntl.fcntl(p, 4, 0x800); none(p); os.close(q); print(name, 'the end', [x[1] for x in r.got(1)])
# many times
p, q = pipe(); bad = 0
for i in range(300): r.do(sqe(6, p, how=1, data=i)); none(p); os.write(q, b'x'); bad += r.got(1) != [(i, 1)]; os.read(p, 1); bad > 2 and (print("lost", flush=True), os._exit(1))
print('asked and told', bad)
# room: a full pipe that somebody empties
p, q = os.pipe(); fcntl.fcntl(q, 4, 0x800)
while True:
    try: os.write(q, b'x' * 4096)
    except BlockingIOError: break
r.do(sqe(6, q, how=4, data=5)); print('full', r.got(), end=' '); os.read(p, 65536); print(r.got(1))
# bytes moved from a pipe to another
p, q = pipe(); x, y = pipe(); blocking(p); blocking(y); blocking(x); r.do(sqe(30, y, FAR, FAR, 5, slot=p, data=6)); print('moved', r.got(), end=' '); time.sleep(.05); os.write(q, b'hello'); z = r.got(1); print(z, z and os.read(x, 9))
# two programs beside a ring that has nothing to do with them
p, q = pipe(); x, y = pipe(); fcntl.fcntl(p, 4, 0); fcntl.fcntl(x, 4, 0); k = os.fork()
if not k:
    for i in range(500): os.write(y, os.read(p, 1))
    os._exit(0)
n = 0
for i in range(500): os.write(q, bytes([i & 255])); n += os.read(x, 1)[0] == i & 255
os.waitpid(k, 0); print('to and fro', n)
# words
w = mmap.mmap(-1, 4096); wa = A(ctypes.c_char.from_buffer(w)); wake = lambda i, n=1: call(202, wa + i * 4, 129, n, 0, 0, 0)
print('nobody waits', wake(0), wake(7)); r.do(sqe(51, 130, 0, wa, more=0xffffffff, data=7)); print('a word', r.got(), wake(1), wake(0), r.got(1), wake(0))
struct.pack_into('I', w, 0, 3); r.do(sqe(51, 130, 0, wa, more=0xffffffff, data=8)); print('another value', r.got(1))
v = B(b''.join(struct.pack('QQII', 0, wa + i * 4, 130, 0) for i in (3, 4))); r.do(sqe(53, 0, 0, A(v), 2, data=9)); print('two words', r.got(), wake(4), r.got(1))
bad = 0
for i in range(300): struct.pack_into('I', w, 8, i); r.do(sqe(51, 130, i, wa + 8, more=0xffffffff, data=i)); struct.pack_into('I', w, 8, i + 1); n = wake(2); bad += n != 1 or r.got(1) != [(i, 0)]; bad > 2 and (print("lost", flush=True), os._exit(1))
print('waited and woken', bad)
l = threading.Condition(); turn = [0]
def other():
    for i in range(300):
        with l: l.wait_for(lambda: turn[0] % 2 == 1); turn[0] += 1; l.notify()
h = threading.Thread(target=other); h.start()
for i in range(300):
    with l: l.wait_for(lambda: turn[0] % 2 == 0); turn[0] += 1; l.notify()
h.join(); print('two threads', turn[0])
# more asked for than a ring has
s = Ring(8, 8192); s.do(sqe(0, data=3)); print('a longer map', s.got(1))
