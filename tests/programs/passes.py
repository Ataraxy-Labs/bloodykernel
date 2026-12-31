# a stream that goes from one connection through a pipe to another by splice, mixed with all else one can do with that pipe. Prints the same on Linux and on Bloody Kernel.
import ctypes, errno, fcntl, os, random, resource, select, signal, socket, struct, sys, tempfile, termios, threading, time
sys.stdout.reconfigure(line_buffering=True); signal.alarm(280)
try: # nobody but a bare machine lacks this
    q = socket.socket(); fcntl.ioctl(q, 0x8914, struct.pack('16sH14x', b'lo', 0x41)); q.close()
except OSError: pass
BASE = b''.join(struct.pack('<I', i * 2654435761 & 0xffffffff) for i in range(1 << 18)); BASE += BASE[:1 << 20]
def bytes_at(i, n): i %= 1 << 20; return BASE[i:i + n]
def pair(kind):
    if kind == 'unix': return socket.socketpair()
    l = socket.create_server(('127.0.0.1', 0)); a = socket.create_connection(l.getsockname()); b, _ = l.accept(); l.close(); return a, b
def E(f, *a, **k):
    try: return f(*a, **k)
    except OSError as e: return errno.errorcode[e.errno]
tee = ctypes.CDLL(None).tee; tee.argtypes = (ctypes.c_int, ctypes.c_int, ctypes.c_size_t, ctypes.c_uint)
def held(fd): return struct.unpack('i', fcntl.ioctl(fd, termios.FIONREAD, b'0000'))[0]
def kid(f, *shut):
    p = os.fork()
    if p == 0:
        code = 1
        try:
            for x in shut: x.close()
            f(); code = 0
        finally: os._exit(code)
    return p
def writes(s, n, rnd):
    i = 0
    while i < n: i += s.send(bytes_at(i, min(n - i, rnd.choice((1, 100, 4096, 5000, 32768, 65536, 90000, 300000)))))
def reads(s, n, rnd):
    i = 0
    while True:
        b = s.recv(rnd.choice((7, 3000, 32768, 65536, 100000, 400000)))
        if not b: break
        if b != bytes_at(i, len(b)): print('wrong bytes near', i)
        i += len(b)
        if rnd.random() < .02: time.sleep(.002)
    if i != n: print('came', i, 'of', n)
def passes(x, y, n, rnd, size, wait):
    "one turn after the other, each in another way"
    r, w = os.pipe(); r2, w2 = os.pipe()
    if size: fcntl.fcntl(w, 1031, size)
    fl = 0 if wait else 2; x.setblocking(wait); y.setblocking(wait); i = 0
    def out(f):
        while True:
            try: return f()
            except BlockingIOError: select.select([], [y], [])
    while True:
        try: k = os.splice(x.fileno(), w, rnd.choice((1, 5000, 65536, 70000, 1 << 20)), flags=fl)
        except BlockingIOError: select.select([x], [], []); continue
        if not k: break
        if rnd.random() < .3: # a second piece behind the first
            try: k += os.splice(x.fileno(), w, 1 << 20, flags=2)
            except BlockingIOError: pass
        if held(r) != k: print('holds', held(r), 'not', k)
        how = rnd.randrange(8)
        if how == 0: b = os.read(r, 1 << 20); assert b == bytes_at(i, len(b)); y.setblocking(True); y.sendall(b); y.setblocking(wait); k -= len(b); i += len(b)
        elif how == 1: t = tee(r, w2, 1 << 20, 0); b = os.read(r2, t); assert t > 0 and b == bytes_at(i, len(b))
        elif how == 2: t = os.splice(r, w2, 30000, flags=2); b = os.read(r2, t); assert b == bytes_at(i, t); y.setblocking(True); y.sendall(b); y.setblocking(wait); k -= t; i += t
        while k: j = out(lambda: os.splice(r, y.fileno(), rnd.choice((k, k, k, 1, 40000)), flags=fl)); k -= j; i += j
    if i != n: print('passed', i, 'of', n)
    for f in (r, w, r2, w2): os.close(f)
def stream(up, down, n, seed, size, wait):
    a, b = pair(up); d, e = pair(down); l = [kid(lambda: writes(a, n, random.Random(seed)), b, d, e), kid(lambda: reads(e, n, random.Random(seed + 1)), a, b, d), kid(lambda: passes(b, d, n, random.Random(seed + 2), size, wait), a, e)]
    for x in (a, b, d, e): x.close()
    return l
for up in ('tcp', 'unix'):
    for down in ('tcp', 'unix'):
        l = [p for j in range(4) for p in stream(up, down, 6000000 + j, j * 10 + 1, (0, 1 << 20)[j & 1], j > 1)]
        print(up, 'to', down, [os.waitpid(p, 0)[1] for p in l] == [0] * 12)
# one step at a time
def all_out(r, y, k):
    while k: k -= os.splice(r, y.fileno(), k, flags=2)
for kind in ('tcp', 'unix'):
    a, b = pair(kind); d, e = pair(kind); r, w = os.pipe(); a.sendall(bytes_at(0, 40000)); time.sleep(.1)
    k = os.splice(b.fileno(), w, 40000); os.write(w, b'tail'); print(kind, 'then a write', k, held(r), os.read(r, 99999) == bytes_at(0, 40000) + b'tail', held(r), select.select([r], [w], [], 0) == ([], [w], []))
    a.sendall(bytes_at(0, 100000)); time.sleep(.1); b.setblocking(False); n = 0
    try:
        while True: n += os.splice(b.fileno(), w, 1 << 20, flags=2)
    except BlockingIOError: pass
    # how much a pipe holds is counted in pages here and in pieces on Linux, so only what is in it counts
    print('as much as fits', 0 < n <= 100000, held(r) == n)
    print('half of it', os.splice(r, d.fileno(), 20000), e.recv(20000, socket.MSG_WAITALL) == bytes_at(0, 20000), held(r) == n - 20000); d.sendall(b'mid'); k = os.splice(r, d.fileno(), 1 << 20); got = e.recv(k + 3, socket.MSG_WAITALL); print('in order', got == b'mid' + bytes_at(20000, k))
    m = held(r); c = os.read(r, 1 << 20) if m else b''; left = 100000 - n; c += b.recv(1 << 20) if left else b''; print('the rest', c == bytes_at(20000 + k, m + left))
    # nobody takes it: the pipe keeps what found no room
    d.setblocking(False); sent = 0
    try:
        while sent < 1 << 26: a.sendall(bytes_at(sent, 50000)); b.setblocking(True); k = os.splice(b.fileno(), w, 50000); sent += k; all_out(r, d, k)
    except BlockingIOError: pass
    kept = held(r); got = 0; good = True; e.settimeout(1)
    try:
        while True:
            b_ = e.recv(1 << 20); good = good and b_ == bytes_at(got, len(b_)); got += len(b_)
    except TimeoutError: pass
    print('no room', 0 < sent < 1 << 26, kept > 0, good, os.read(r, 1 << 20) == bytes_at(got, kept), E(os.splice, r, d.fileno(), 9, flags=2))
    b.setblocking(True); a.sendall(b'last words'); a.shutdown(1); print('the end', os.splice(b.fileno(), w, 99), os.splice(b.fileno(), w, 99), os.read(r, 99))
    for x in (a, b, d, e): x.close()
a, b = pair('unix'); d, e = pair('unix'); r, w = os.pipe(); a.sendall(bytes_at(0, 50000)); os.splice(b.fileno(), w, 50000); e.close(); print('nobody there', E(os.splice, r, d.fileno(), 50000), held(r), os.read(r, 99999) == bytes_at(0, 50000))
a.sendall(bytes_at(0, 50000)); os.splice(b.fileno(), w, 50000); os.close(r); a.send(b'y'); print('no reader', E(os.write, w, b'x'), E(os.splice, b.fileno(), w, 9, flags=2), held(b.fileno())); os.close(w)
# all that waits goes in one call, not 64 KB at a time
a, b = pair('unix'); d, e = pair('unix'); r, w = os.pipe(); fcntl.fcntl(w, 1031, 1 << 20); a.sendall(bytes_at(0, 150000))
k = os.splice(b.fileno(), w, 1 << 20); print('in one call', k, os.splice(r, d.fileno(), 1 << 20), held(e.fileno()), e.recv(150000) == bytes_at(0, k))
for x in (a, b, d, e): x.close()
os.close(r); os.close(w)
# into a file and to where nobody wants it
for kind in ('tcp', 'unix'):
    a, b = pair(kind); r, w = os.pipe(); fcntl.fcntl(w, 1031, 1 << 20); n = 9000000; rnd = random.Random(7)
    with tempfile.TemporaryFile() as f, open('/dev/null', 'wb', 0) as none:
        p = kid(lambda: writes(a, n, rnd), b); a.close(); i = 0; at = []
        while k := os.splice(b.fileno(), w, 1 << 20):
            while k:
                if rnd.random() < .3: j = os.splice(r, none.fileno(), rnd.choice((k, 1, 5000)))
                elif rnd.random() < .2: g = os.read(r, 3000); j = len(g); at.append((i, j)); os.pwrite(f.fileno(), g, i)
                else: at.append((i, 0)); j = os.splice(r, f.fileno(), rnd.choice((k, k, 1, 70000)), offset_dst=i); at[-1] = i, j
                k -= j; i += j
        print(kind, 'into a file', os.waitpid(p, 0)[1], i == n, held(r), sum(j for _, j in at) > n // 3, all(os.pread(f.fileno(), j, i) == bytes_at(i, j) for i, j in at)); b.close()
        a, b = pair(kind)
        def came(n): a.sendall(bytes_at(0, n)); time.sleep(.1); return os.splice(b.fileno(), w, n)
        print('its place', came(20000), os.lseek(f.fileno(), 100, 0), os.splice(r, f.fileno(), 9000), os.lseek(f.fileno(), 0, 1), held(r), os.pread(f.fileno(), 9000, 100) == bytes_at(0, 9000), os.splice(r, none.fileno(), 1000), os.read(r, 99999) == bytes_at(10000, 10000))
        hard = resource.getrlimit(resource.RLIMIT_FSIZE)[1]; signal.signal(signal.SIGXFSZ, signal.SIG_IGN); os.ftruncate(f.fileno(), 0); came(20000); resource.setrlimit(resource.RLIMIT_FSIZE, (12288, hard)); k = os.splice(r, f.fileno(), 20000, offset_dst=0); print('no more than it may', k, E(os.splice, r, f.fileno(), 9, offset_dst=12288), held(r)); resource.setrlimit(resource.RLIMIT_FSIZE, (hard, hard)); print('the rest stayed', os.read(r, 99999) == bytes_at(k, 20000 - k))
        g = os.open('/proc/self/fd/%d' % f.fileno(), os.O_WRONLY | os.O_APPEND); came(500); print('only at the end', E(os.splice, r, g, 500), held(r)); os.close(g)
        g = os.open('/dev/null', os.O_RDONLY); print('not open for it', E(os.splice, r, g, 500), held(r)); os.close(g)
    for x in (a, b): x.close()
    os.close(r); os.close(w)
print('end')
