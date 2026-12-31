# A ring as event loops set it up (one thread, a registered number, no list of entries), handed one entry at a time that takes from a connection and does not wait: each row has to be what Linux says.
import ctypes, errno, mmap, os, select, signal, socket as S, struct, threading, time

os.path.exists("/bin/busybox") and os.system("/bin/busybox ifconfig lo 127.0.0.1 up")
libc = ctypes.CDLL(None, use_errno=True)
libc.syscall.restype = ctypes.c_long
L = ctypes.c_long
NOW = 64
buf = ctypes.create_string_buffer(70000)
AT = ctypes.addressof(buf)


def row(*what):
    print(*what, flush=True)


def call(*a):
    r = libc.syscall(*[x if not isinstance(x, int) else L(x) for x in a])
    return r if r >= 0 else errno.errorcode[ctypes.get_errno()]


class Ring:
    def __init__(s, sq=128, cq=4096):
        q = struct.pack("30I", 0, cq, 0x130d8, *[0] * 27)
        p = ctypes.create_string_buffer(q, 120)
        s.fd = call(425, sq, p)
        q = struct.unpack("30I", p.raw)
        s.sq, s.cq, s.sqt, s.cqh, s.cqt, s.cqes = q[0], q[1], q[11], q[20], q[21], q[25]
        s.m = mmap.mmap(s.fd, s.cqes + s.cq * 16)
        s.e = mmap.mmap(s.fd, s.sq * 64, offset=0x10000000)
        s.t = 0
        call(427, s.fd, 12, 0, 0)
        u = ctypes.create_string_buffer(struct.pack("IIQ", 0xffffffff, 0, s.fd), 16)
        call(427, s.fd, 20, u, 1)
        s.no = struct.unpack("I", u.raw[:4])[0]

    def put(s, op, fd, off=0, addr=0, n=0, how=0, data=0, prio=0, bits=0):
        i = s.t % s.sq * 64
        s.e[i:i + 64] = struct.pack("<BBHiQQIIQQQQ", op, bits, prio, fd, off, addr, n, how, data, 0, 0, 0)
        s.t += 1
        struct.pack_into("I", s.m, s.sqt, s.t)

    def enter(s, submit=1, least=0, flags=17):
        return call(426, s.no, submit, least, flags, 0, 0)

    def got(s):
        h, t = struct.unpack_from("I", s.m, s.cqh)[0], struct.unpack_from("I", s.m, s.cqt)[0]
        o = []
        while h != t:
            o.append(struct.unpack_from("<QiI", s.m, s.cqes + h % s.cq * 16))
            h = (h + 1) & 0xffffffff
        struct.pack_into("I", s.m, s.cqh, h)
        return o

    def take(s, x, n=1, data=7, addr=AT, how=NOW):
        s.put(27, x.fileno(), addr=addr, n=n, how=how, data=data)
        r = s.enter()
        return r, s.got()


def tcp():
    l = S.create_server(("127.0.0.1", 0))
    a = S.create_connection(l.getsockname())
    b, _ = l.accept()
    l.close()
    a.setsockopt(S.IPPROTO_TCP, S.TCP_NODELAY, 1)
    return a, b


def arrives(s, n):
    end = time.time() + 20
    while len(s.recv(n, S.MSG_PEEK)) < n and time.time() < end:
        time.sleep(0.001)


r = Ring()
row("ring", r.sq, r.cq, r.no)

# byte by byte, over all pages of entries and answers more than once
a, b = tcp()
good = 0
for k in range(50):
    d = bytes((k + i) % 251 for i in range(100))
    a.send(d)
    arrives(b, 100)
    for i in range(100):
        x = r.take(b, data=k * 1000 + i)
        good += x == (1, [(k * 1000 + i, 1, 4 if i < 99 else 0)]) and buf[0] == d[i:i + 1]
    good += r.take(b) == (1, [(7, -11, 0)])
row("bytes", good)

# other lengths, an address that is none, a number that is none
a.send(b"abcdefghij")
arrives(b, 10)
row("lengths", r.take(b), r.take(b, 3), buf[:3], r.take(b, 2, addr=8), r.take(b, 100), buf[:6], r.take(b, 0), r.take(b))
a.send(b"abc")
arrives(b, 3)
r.take(b)
r.put(27, 900, addr=AT, n=1, how=NOW)
row("no file", r.enter(), r.got(), r.take(b))

# several entries, none, and answers that are left lying
a.send(b"0123456789")
arrives(b, 10)
r.take(b, 2)
for i in range(3):
    r.put(27, b.fileno(), addr=AT + i, n=1, how=NOW, data=i)
row("three", r.enter(1), r.enter(2), r.enter(1), r.got(), buf[:3], r.enter(0))
for i in range(3):
    r.put(27, b.fileno(), addr=AT + i, n=1, how=NOW, data=i)
    r.enter()
row("later", r.got(), buf[:3])

# more answers than there is room for
s = Ring(4, 8)
a.send(bytes(range(40)))
arrives(b, 40)
out = [s.take(b)]
for i in range(12):
    s.put(27, b.fileno(), addr=AT + i, n=1, how=NOW, data=i)
    out.append(s.enter())
x = s.got()
s.enter(0)
row("full", out, [y[:2] for y in x], [y[:2] for y in s.got()], buf[:12])
b.recv(100)

# an entry that waits gets its answer though the thread only reads something else
c, d = tcp()
r.put(6, d.fileno(), how=1, data=50)
row("waits", r.enter(), r.got())
a.send(b"x" * 300)
arrives(b, 300)
seen = []
for i in range(200):
    if i == 100:
        c.send(b"!")
        time.sleep(0.02)
    seen += r.take(b)[1]
row("waits", len([y for y in seen if y[:2] == (7, 1)]), [y[:2] for y in seen if y[0] == 50])
t = ctypes.create_string_buffer(struct.pack("QQ", 0, 20000000), 16)
r.put(11, -1, addr=ctypes.addressof(t), n=1, data=60)
r.enter()
end = time.time() + 20
seen = []
while not any(y[0] == 60 for y in seen) and time.time() < end:
    seen += r.take(b)[1]
row("timer", [y[:2] for y in seen if y[0] == 60])
b.recv(1000, NOW) if select.select([b], [], [], 0)[0] else None
t = ctypes.create_string_buffer(struct.pack("QQ", 20, 0), 16)
a.send(b"12345678")
arrives(b, 8)
r.take(b)
r.put(11, -1, off=3, addr=ctypes.addressof(t), n=1, data=61)
row("after three", r.enter(), [r.take(b)[1] for _ in range(2)], sorted(r.take(b)[1]), r.take(b)[1])
b.recv(100)

# whoever polls the ring is woken at once, though it began after the ring was in use and the thread that reads never pauses
def spin(until):
    end = time.perf_counter() + 5
    while not until() and time.perf_counter() < end:
        pass
late = []
for k in range(6):
    q = Ring()
    a.send(b"y" * 100)
    arrives(b, 100)
    for i in range(5):
        q.take(b)
    state = {}
    def watch():
        e = select.epoll()
        e.register(q.fd, select.EPOLLIN)
        state["there"] = True
        state["n"] = len(e.poll(5))
        state["at"] = time.perf_counter()
    h = threading.Thread(target=watch)
    h.start()
    spin(lambda: "there" in state)
    t = time.perf_counter() + 0.05
    spin(lambda: time.perf_counter() > t)
    q.put(27, b.fileno(), addr=AT, n=1, how=NOW)
    t = time.perf_counter()
    q.enter()
    spin(lambda: "at" in state or time.perf_counter() > t + 2)
    late.append((state.get("n"), state.get("at", t + 9) - t < 0.5))
    h.join()
    b.recv(1000)
a.send(b"y" * 100)
arrives(b, 100)
row("watched", late)

# a counter that hears of answers, asked for in the middle
s = Ring()
s.take(b), s.take(b)
ev = os.eventfd(0, 0x800)
g = ctypes.create_string_buffer(struct.pack("i", ev), 4)
row("counter", call(427, s.fd, 4, g, 1), s.take(b), s.take(b), os.eventfd_read(ev), call(427, s.fd, 5, 0, 0), s.take(b))

# another thread may not use it, and the same number means another ring there
o = []
def other():
    s.put(27, b.fileno(), addr=AT, n=1, how=NOW, data=9)
    o.append(call(426, s.fd, 1, 0, 1, 0, 0))
    q = Ring()
    o.extend([q.no, q.take(b), q.take(b)])
h = threading.Thread(target=other)
h.start()
h.join()
row("thread", o, s.enter(), s.got())

# the number means another connection, and then none
a2, b2 = tcp()
a2.send(b"zz")
arrives(b2, 2)
s.take(b)
os.dup2(b2.fileno(), b.fileno())
x = [s.take(b), buf[0]]
y = b.fileno()
b.close()
s.put(27, y, addr=AT, n=1, how=NOW)
row("other", x, s.enter(), s.got())

# the end of a connection, and one thrown away
for kind, make in (("tcp", tcp), ("unix", S.socketpair)):
    a, b = make()
    a.send(b"end")
    arrives(b, 3)
    x = [s.take(b), s.take(b)]
    a.shutdown(S.SHUT_WR)
    time.sleep(0.02)
    row(kind, "end", [[z[1][0][:2] for z in x], [s.take(b)[1][0][:2] for _ in range(3)]])
a, b = tcp()
a.send(b"e")
arrives(b, 1)
x = [s.take(b), s.take(b)]
a.setsockopt(S.SOL_SOCKET, S.SO_LINGER, struct.pack("ii", 1, 0))
a.close()
time.sleep(0.02)
row("reset", x, [s.take(b)[1][0][:2] for _ in range(2)])

# somebody sends all the while, and answers are kept until there are many
a, b = tcp()
n = 150000
data = bytes(i % 251 for i in range(n))
def send():
    for i in range(0, n, 61):
        a.sendall(data[i:i + 61])
    a.shutdown(S.SHUT_WR)
kid = os.fork()
if kid == 0:
    send()
    os._exit(0)
out = bytearray()
k = 0
signal.alarm(150)
over = False
while not over:
    for i in range(50):
        r.put(27, b.fileno(), addr=AT + i, n=1, how=NOW, data=i)
        r.enter()
    for d, v, _ in r.got():
        if v == 1:
            out += buf[d]
        over = over or v == 0
signal.alarm(0)
os.waitpid(kid, 0)
row("stream", bytes(out) == data)

# the ring's number given up, and a filter that forbids the call
u = ctypes.create_string_buffer(struct.pack("IIQ", s.no, 0, 0), 16)
a, b = tcp()
a.send(b"q" * 50)
arrives(b, 50)
x = [s.take(b)[0], s.take(b)[0]]
row("given up", x, call(427, s.fd, 21, u, 1), s.take(b)[0], r.take(b))
code = struct.pack("HBBI" * 4, 0x20, 0, 0, 0, 0x15, 0, 1, 426, 6, 0, 0, 0x50000 | errno.EXDEV, 6, 0, 0, 0x7fff0000)
keep = ctypes.create_string_buffer(code)
prog = ctypes.create_string_buffer(struct.pack("HxxxxxxQ", 4, ctypes.addressof(keep)))
x = [r.take(b), r.take(b)]
libc.prctl(38, 1, 0, 0, 0)
row("filter", x, libc.prctl(22, 2, prog), r.take(b), r.take(b))
print("over")
