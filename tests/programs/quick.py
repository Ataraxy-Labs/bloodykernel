# Entries that take from a connection what is there and do not wait, in all the places where they might differ from entries that go the long way
import array, ctypes, mmap, os, select, socket as S, struct, threading, time, warnings
warnings.simplefilter('ignore')
os.path.exists('/bin/busybox') and os.system('/bin/busybox ifconfig lo 127.0.0.1 up')
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long; A = ctypes.addressof
FIXED, DRAIN, LINK, HARD = 1, 2, 4, 8; NOW = 64
def sqe(op, fd=-1, off=0, addr=0, n=0, how=0, data=0, flags=0, prio=0, buf=0): return struct.pack('<BBHiQQIIQHHiQQ', op, flags, prio, fd, off, addr, n, how, data, buf, 0, 0, 0, 0)
class Ring:
    told = 3 # whether the word about more that waits is shown: for local sockets that changed from one Linux to the next
    def __init__(s, n=16):
        p = ctypes.create_string_buffer(120); s.fd = c.syscall(L(425), L(n), p); q = s.p = struct.unpack('30I', p.raw); s.n, s.c = q[0], q[1]
        s.m = mmap.mmap(s.fd, max(q[16]+s.n*4, q[25]+s.c*16), offset=0); s.e = mmap.mmap(s.fd, s.n*64, offset=0x10000000); s.t = 0
        for i in range(s.n): struct.pack_into('I', s.m, q[16]+i*4, i)
    def do(s, *q, want=None):
        for x in q: i = (s.t & (s.n-1))*64; s.e[i:i+64] = x; s.t += 1
        want = len(q) if want is None else want; struct.pack_into('I', s.m, s.p[11], s.t)
        s.rc = c.syscall(L(426), L(s.fd), L(len(q)), L(want), L(1 if want else 0), L(0), L(0)); return s.got()
    def wait(s, n): c.syscall(L(426), L(s.fd), L(0), L(n), L(1), L(0), L(0)); return s.got()
    def got(s):
        o = []; h, t = (struct.unpack_from('I', s.m, s.p[i])[0] for i in (20, 21))
        while h != t: o.append(struct.unpack_from('<QiI', s.m, s.p[25]+(h & (s.c-1))*16)[:s.told]); h += 1
        struct.pack_into('I', s.m, s.p[20], h); return o
def tcp(): l = S.create_server(('127.0.0.1', 0)); a = S.create_connection(l.getsockname()); d, _ = l.accept(); l.close(); return a, d
b = ctypes.create_string_buffer(70000); at = A(b)
def take(x, n=1, how=NOW, data=1, **k): return sqe(27, x if isinstance(x, int) else x.fileno(), addr=k.pop('addr', at), n=n, how=how, data=data, **k)
r = Ring()
for name, make in (('tcp', tcp), ('unix', S.socketpair)):
    r.told = 3 if name == 'tcp' else 2; x, y = make(); print(name, 'nothing there', r.do(take(x)))
    y.send(b'abcdef'); time.sleep(.02); print(name, 'one', r.do(take(x)), b[:1], 'the rest', r.do(take(x, 100)), b[:5], 'again', r.do(take(x, 100)))
    y.send(b'abcdef'); time.sleep(.02); print(name, 'three at once', r.do(take(x, 1, data=1), take(x, 2, data=2, addr=at+10), take(x, 9, data=3, addr=at+20)), b[0:1], b[10:12], b[20:23])
    y.send(b'abc'); time.sleep(.02); print(name, 'no bytes asked', r.do(take(x, 0)), 'bad address', r.do(take(x, 3, addr=8)), 'still there', r.do(take(x, 3)), b[:3])
    y.send(b'abc'); time.sleep(.02); print(name, 'only looked at', r.do(take(x, 3, how=NOW | 2)), 'taken', r.do(take(x, 3)))
    y.send(b'abc'); time.sleep(.02); print(name, 'number bad', r.do(take(999)), 'a file', r.do(take(os.open('/', 0))), 'a pipe', r.do(take(os.pipe()[0])))
    print(name, 'wrong words', r.do(take(x, 3, prio=0x8000)), r.do(take(x, 3, buf=0, flags=FIXED)))
    y.send(b'def'); time.sleep(.02); print(name, 'linked', sorted(r.do(take(x, 2, data=1, flags=LINK), take(x, 2, data=2))), sorted(r.do(take(x, 100, data=3, flags=LINK), sqe(0, data=4))), sorted(r.do(take(x, 1, data=5, flags=LINK), sqe(0, data=6))), sorted(r.do(take(x, 1, data=7, flags=HARD), sqe(0, data=8))))
    p, q = os.pipe(); y.send(b'xyz'); time.sleep(.02)
    print(name, 'behind a drain', r.do(sqe(22, p, addr=at+50, n=1, data=1), take(x, 1, data=2, flags=DRAIN), take(x, 1, data=3), want=0), end=' '); os.write(q, b'.'); print(r.wait(3), r.do(take(x, 5, data=4)))
    y.shutdown(1); time.sleep(.02); print(name, 'the end', r.do(take(x)), r.do(take(x, 0)), r.do(take(x)))
    y.close(); time.sleep(.02); print(name, 'gone', r.do(take(x)))
    x, y = make(); y.send(b'q'); time.sleep(.02); x.shutdown(0); print(name, 'shut here', r.do(take(x)), r.do(take(x)))
    x, y = make(); x.setblocking(False); y.send(b'q' * 9); time.sleep(.02); print(name, 'a file that does not wait', r.do(take(x, 4)), r.do(take(x, 4, how=0)), x.getblocking())
r.told = 3; x, y = tcp(); x.send(b'left'); time.sleep(.02); y.close(); time.sleep(.02); print('cut off', r.do(take(x)), r.do(take(x)), r.do(take(x, how=0)))
u = S.socket(); print('no connection', r.do(take(u))); u = S.create_server(('127.0.0.1', 0)); print('one that listens', r.do(take(u)))
u = S.socket(S.AF_INET, S.SOCK_DGRAM); print('letters', r.do(take(u))); x, y = S.socketpair(S.AF_UNIX, S.SOCK_SEQPACKET); y.send(b'one'); y.send(b'two'); print('records', r.do(take(x, 2)), r.do(take(x, 9)))
# descriptors that come with the bytes are dropped, and closed
r.told = 2; x, y = S.socketpair(); p, q = os.pipe(); y.sendmsg([b'ab'], [(S.SOL_SOCKET, S.SCM_RIGHTS, array.array('i', [q]))]); os.close(q); print('with a descriptor', r.do(take(x, 1)), 'its end', select.select([p], [], [], 1)[0] == [p], r.do(take(x, 5)))
# those that may wait: what is there comes at once, and else they wait for it
r.told = 3; x, y = tcp(); y.send(b'abcd'); time.sleep(.02); print('may wait', r.do(take(x, 2, how=0)), r.do(take(x, 9, how=0)), r.do(take(x, 3, how=0), want=0), end=' '); y.send(b'efg'); print(r.wait(1), b[:3])
# a registered file, a full ring of answers, and who listens to the ring
x, y = tcp(); f = ctypes.create_string_buffer(struct.pack('i', x.fileno())); print('registered', c.syscall(L(427), L(r.fd), L(2), f, L(1))); y.send(b'abc'); time.sleep(.02)
print('registered', r.do(take(0, 2, flags=FIXED)), r.do(take(1, 2, flags=FIXED)), r.do(take(0, 9, flags=FIXED)))
e = select.epoll(); e.register(r.fd, 1); ev = os.eventfd(0, 0x800); g = ctypes.create_string_buffer(struct.pack('i', ev)); c.syscall(L(427), L(r.fd), L(4), g, L(1)); y.send(b'z'); time.sleep(.02)
r.t += 0; i = (r.t & 15)*64; r.e[i:i+64] = take(x); r.t += 1; struct.pack_into('I', r.m, r.p[11], r.t); c.syscall(L(426), L(r.fd), L(1), L(0), L(0), L(0), L(0)); print('told', len(e.poll(1)), os.eventfd_read(ev), r.got(), len(e.poll(0)))
s = Ring(2); y.send(b'0123456789'); time.sleep(.02)
for k in range(8): i = (s.t & (s.n-1))*64; s.e[i:i+64] = take(x, 1, data=k); s.t += 1; struct.pack_into('I', s.m, s.p[11], s.t); c.syscall(L(426), L(s.fd), L(1), L(0), L(0), L(0), L(0))
print('more answers than room', [z[:2] for z in s.got()], [z[:2] for z in s.wait(1)])
# two threads, two rings, one connection: every byte comes once and in order
x, y = tcp(); n = 20000; out = [[], []]
def eat(k):
    w = Ring(); m = ctypes.create_string_buffer(8); z = take(x, 1, addr=A(m))
    while True:
        v = w.do(z)[0][1]
        if v == 1: out[k].append(m.raw[0])
        elif v == 0: return
        elif v != -11: print('oh', v); return
h = [threading.Thread(target=eat, args=(k,)) for k in (0, 1)]; [z.start() for z in h]
for k in range(n // 200): y.send(bytes(range(200)))
y.shutdown(1); [z.join() for z in h]; print('two who take', len(out[0]) + len(out[1]), sum(out[0]) + sum(out[1]) == sum(range(200)) * (n // 200))
