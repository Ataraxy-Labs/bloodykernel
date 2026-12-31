# Reads of a connection that find their bytes, or find none and do not wait: each row has to be what Linux says.
import ctypes, errno, fcntl, hashlib, os, select, signal, socket, struct, termios, threading, time

os.path.exists("/bin/busybox") and os.system("/bin/busybox ifconfig lo 127.0.0.1 up")

libc = ctypes.CDLL(None, use_errno=True)
WAIT = socket.MSG_DONTWAIT


def row(name, *what):
    print(name, *what, flush=True)


def why(f, *a):
    try:
        r = f(*a)
        return len(r) if isinstance(r, bytes) else r
    except OSError as e:
        return errno.errorcode[e.errno]


def tcp():
    l = socket.socket()
    l.bind(("127.0.0.1", 0))
    l.listen(1)
    a = socket.create_connection(l.getsockname())
    b, _ = l.accept()
    l.close()
    a.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    return a, b


def inq(s):
    return struct.unpack("i", fcntl.ioctl(s, termios.FIONREAD, b"\0" * 4))[0]


def polled(s):
    p = select.poll()
    p.register(s, select.POLLIN | select.POLLOUT | select.POLLRDHUP)
    return [e for _, e in p.poll(0)]


def arrives(s, n):
    end = time.time() + 20
    while inq(s) < n and time.time() < end:
        time.sleep(0.001)


for kind, make in (("tcp", tcp), ("unix", socket.socketpair)):
    # one byte at a time, then nothing
    a, b = make()
    out = []
    for r in range(50):
        a.send(bytes(range(r, r + 10)))
        arrives(b, 10)
        got = b"".join(b.recv(1, WAIT) if i % 2 else os.read(b.fileno(), 1) for i in range(10))
        out.append(got == bytes(range(r, r + 10)) and why(b.recv, 1, WAIT) == "EAGAIN")
    row(kind, "bytes", out.count(True))

    # what is left is known everywhere
    a.send(b"x" * 100)
    arrives(b, 100)
    left = []
    for i in range(5):
        b.recv(7, WAIT)
        left.append(inq(b))
    row(kind, "left", left, polled(b), b.recv(3, socket.MSG_PEEK), len(b.recv(500, WAIT)), inq(b), polled(b))

    # more than is there, and an address that is none: nothing is lost
    a.send(b"abcdefgh")
    arrives(b, 8)
    b.recv(1, WAIT)
    ctypes.set_errno(0)
    r = libc.recv(b.fileno(), ctypes.c_void_p(8), 3, WAIT)
    row(kind, "nowhere", r, errno.errorcode.get(ctypes.get_errno()), b.recv(100, WAIT))

    # pieces that lie behind each other, read in odd lengths
    want = hashlib.sha256()
    got = hashlib.sha256()
    total = 0
    for i in range(12):
        d = bytes([i]) * (9001 + i)
        a.sendall(d)
        want.update(d)
        total += len(d)
    seen = 0
    k = 0
    while seen < total:
        k += 1
        d = b.recv([1, 5000, 13, 40000][k % 4])
        seen += len(d)
        got.update(d)
    row(kind, "pieces", seen == total, got.digest() == want.digest(), why(b.recv, 1, WAIT))

    # whether it waits can change between two reads
    b.setblocking(False)
    first = [why(b.recv, 1) for _ in range(3)]
    b.setblocking(True)
    b.setsockopt(socket.SOL_SOCKET, socket.SO_RCVTIMEO, struct.pack("ll", 0, 60000))
    t = time.time()
    second = why(os.read, b.fileno(), 1)
    row(kind, "waits", first, second, time.time() - t >= 0.05)
    b.setsockopt(socket.SOL_SOCKET, socket.SO_RCVTIMEO, struct.pack("ll", 0, 0))

    # one that sleeps is woken, though the read before it found nothing
    ok = 0
    for i in range(40):
        why(b.recv, 1, WAIT)
        t = threading.Timer(0.002, a.send, (b"w",))
        t.start()
        ok += b.recv(1) == b"w"
        t.join()
    row(kind, "woken", ok)

    # the end: first what is there, then nothing for ever, never EAGAIN
    a.send(b"last")
    arrives(b, 4)
    b.recv(1, WAIT)
    a.shutdown(socket.SHUT_WR)
    row(kind, "end", b.recv(1, WAIT), b.recv(9, WAIT), [why(b.recv, 1, WAIT) for _ in range(3)], polled(b))
    row(kind, "back", b.send(b"yes"), a.recv(2), why(a.recv, 5, WAIT), why(a.recv, 1, WAIT))
    a.close()
    b.close()

    # emptied, and then the end comes
    a, b = make()
    a.send(b"q")
    arrives(b, 1)
    r = [b.recv(1, WAIT), why(b.recv, 1, WAIT), why(b.recv, 1, WAIT)]
    a.close()
    time.sleep(0.02)
    row(kind, "gone", r, [why(b.recv, 1, WAIT) for _ in range(2)])
    b.close()

    # the number means another connection
    a, b = make()
    c, d = make()
    a.send(b"aaaa")
    c.send(b"cccc")
    arrives(b, 4)
    arrives(d, 4)
    r = [os.read(b.fileno(), 1), os.read(d.fileno(), 1)]
    os.dup2(d.fileno(), b.fileno())
    r += [os.read(b.fileno(), 1), os.read(d.fileno(), 2), why(b.recv, 1, WAIT)]
    row(kind, "other", r)
    for s in (a, b, c, d):
        s.close()

    # who sends more than there is room for goes on when it is read, in small steps
    a, b = make()
    n = 3 << 20
    t = threading.Thread(target=a.sendall, args=(b"m" * n,))
    t.start()
    seen = 0
    while seen < n:
        seen += len(b.recv(1 if seen % 3 == 0 else 7001))
    t.join(20)
    row(kind, "room", seen == n, t.is_alive())

    # two programs take from one connection while a third sends: each byte comes once
    n = 60000
    r, w = os.pipe()
    kids = []
    for _ in range(2):
        p = os.fork()
        if p == 0:
            a.close()
            count = [0] * 251
            while True:
                try:
                    d = b.recv(1, WAIT)
                except BlockingIOError:
                    select.select([b], [], [])
                    continue
                if not d:
                    break
                count[d[0]] += 1
            os.write(w, struct.pack("251I", *count))
            os._exit(0)
        kids.append(p)
    b.close()
    data = bytes(i % 251 for i in range(n))
    for i in range(0, n, 37):
        a.sendall(data[i:i + 37])
    a.close()
    signal.alarm(120)
    count = [0] * 251
    for p in kids:
        for i, x in enumerate(struct.unpack("251I", os.read(r, 1004))):
            count[i] += x
        os.waitpid(p, 0)
    signal.alarm(0)
    row(kind, "shared", count == [data.count(i) for i in range(251)])

# thrown away: what is said once is said once
a, b = tcp()
a.send(b"zz")
arrives(b, 2)
b.recv(1, WAIT)
b.recv(1, WAIT)
r = why(b.recv, 1, WAIT)
a.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
a.close()
time.sleep(0.02)
row("tcp", "reset", r, why(b.recv, 1, WAIT), why(b.recv, 1, WAIT))

# a descriptor that comes along is not kept by who only reads
a, b = socket.socketpair()
r, w = os.pipe()
a.send(b"1")
b.recv(1, WAIT)
socket.send_fds(a, [b"23"], [w])
os.close(w)
row("unix", "gift", b.recv(1, WAIT), b.recv(5, WAIT), os.read(r, 1))

# more connections than have a place, by turns
many = [socket.socketpair() for _ in range(30)]
ok = 0
for i in range(20):
    for a, b in many:
        a.send(bytes([i, i + 1]))
    for a, b in many:
        ok += b.recv(1, WAIT) == bytes([i])
    for a, b in many:
        ok += b.recv(9, WAIT) == bytes([i + 1]) and why(b.recv, 1, WAIT) == "EAGAIN"
row("many", ok)
# a filter that forbids it is asked, though the reads before it were answered at once
a, b = socket.socketpair()
a.send(b"123456789")
r, w = os.pipe()
p = os.fork()
if p == 0:
    out = [why(b.recv, 1, WAIT) for _ in range(3)]
    code = struct.pack("HBBI" * 4, 0x20, 0, 0, 0, 0x15, 0, 1, 45, 6, 0, 0, 0x50000 | errno.EXDEV, 6, 0, 0, 0x7fff0000)
    keep = ctypes.create_string_buffer(code)
    prog = ctypes.create_string_buffer(struct.pack("HxxxxxxQ", 4, ctypes.addressof(keep)))
    out += [libc.prctl(38, 1, 0, 0, 0), libc.prctl(22, 2, prog)]
    out += [why(b.recv, 1, WAIT) for _ in range(3)] + [why(os.read, b.fileno(), 1)]
    os.write(w, repr(out).encode())
    os._exit(0)
os.waitpid(p, 0)
row("filter", os.read(r, 500).decode(), why(b.recv, 9, WAIT), why(b.recv, 1, WAIT))
print("over")
