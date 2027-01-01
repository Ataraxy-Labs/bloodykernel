# Pipes that two programs fill and empty at once, and that are full most of the time: every byte once and in order, whoever lies down over a full one is told, and the ends are closed meanwhile
import errno, fcntl, hashlib, os, random, select, signal, struct, termios, threading, time, warnings
warnings.simplefilter("ignore") # of a fork beside threads, which are over by then
K = 1024; SIZES = [1, 100, 512, 4 * K - 1, 4 * K, 4 * K + 1, 8 * K, 16 * K, 16 * K + 1, 64 * K - 1, 64 * K, 64 * K + 1, 100 * K]
BLOCK = random.Random(1).randbytes(1 << 20); signal.signal(signal.SIGPIPE, signal.SIG_IGN)
def child(f, *a):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        os.close(r); signal.alarm(100)
        try: os.write(w, repr(f(*a)).encode())
        finally: os._exit(0)
    os.close(w); return p, r
def answer(c): d = os.read(c[1], 9999); os.close(c[1]); s = os.waitpid(c[0], 0)[1]; return eval(d) if d and s == 0 else 'ended by %d' % s
def put(w, seed, total, sizes, r=-1, rest=0, poll=False):
    if r >= 0: os.close(r)
    if poll: os.set_blocking(w, False); q = select.poll(); q.register(w, select.POLLOUT)
    g = random.Random(seed); h = hashlib.sha1(); n = 0
    while n < total:
        k = g.choice(sizes); a = g.randrange(len(BLOCK) - k); d = BLOCK[a:a + k]; h.update(d); n += k
        while d:
            try: d = d[os.write(w, d):]
            except BlockingIOError: q.poll()
        if rest and g.random() < rest: time.sleep(.001)
    os.close(w); return h.hexdigest(), n
def get(r, seed, sizes, w=-1, rest=0, poll=False):
    if w >= 0: os.close(w)
    if poll: os.set_blocking(r, False); q = select.epoll(); q.register(r, select.EPOLLIN)
    g = random.Random(seed); h = hashlib.sha1(); n = 0
    while True:
        try: d = os.read(r, g.choice(sizes))
        except BlockingIOError: q.poll(); continue
        if not d: return h.hexdigest(), n
        h.update(d); n += len(d)
        if rest and g.random() < rest: time.sleep(.001)
for name, sizes, more in (('4 KB', [4 * K], {}), ('16 KB', [16 * K], {}), ('small', SIZES[:5], {}), ('all', SIZES, {}), ('slow reader', SIZES, {'rr': .05}), ('slow writer', SIZES, {'wr': .05}), ('polled writer', SIZES, {'wp': True}), ('polled reader', SIZES, {'rp': True}), ('both polled', SIZES, {'wp': True, 'rp': True})):
    good = []
    for threads in (False, True):
        cs = []
        for i in range(3):
            r, w = os.pipe(); total = 1 << 20 if name == 'small' or more else 12 << 20
            if threads:
                b = {}; t = [threading.Thread(target=lambda b=b, w=w, i=i: b.__setitem__('w', put(w, i, total, sizes, rest=more.get('wr', 0), poll=more.get('wp')))), threading.Thread(target=lambda b=b, r=r, i=i: b.__setitem__('r', get(r, 50 + i, sizes, rest=more.get('rr', 0), poll=more.get('rp'))))]
                [x.start() for x in t]; cs.append((t, b, r))
            else:
                a = child(put, w, i, total, sizes, r, more.get('wr', 0), more.get('wp')); c = child(get, r, 50 + i, sizes, w, more.get('rr', 0), more.get('rp')); os.close(r); os.close(w); cs.append((a, c))
        for c in cs:
            if threads: [x.join() for x in c[0]]; os.close(c[2]); good.append(c[1]['w'] == c[1]['r'])
            else: good.append(answer(c[0]) == answer(c[1]))
    print(name + ':', 'every byte once and in order', good)
# several writers, each of at most a page: no write is torn, and each one's come in order
def many(w, i, r):
    os.close(r); g = random.Random(i)
    for n in range(1500): k = g.choice([16, 200, 2000, 4096]); os.write(w, struct.pack('IIII', i, n, k, 0) + bytes([i]) * (k - 16))
r, w = os.pipe(); cs = [child(many, w, i, r) for i in range(4)]; os.close(w); f = open(r, 'rb'); nexts = [0] * 4; torn = 0
while h := f.read(16):
    i, n, k, _ = struct.unpack('IIII', h); b = f.read(k - 16); torn += n != nexts[i] or b != bytes([i]) * (k - 16); nexts[i] += 1
f.close(); print('four writers: torn or out of order', torn, 'came', nexts, [answer(c) for c in cs])
# a full pipe, after it was in use from both sides: what is said of it, and who may still write
def busy():
    r, w = os.pipe(); c = child(put, w, 7, 4 << 20, [4 * K], r); n = 0
    while n < 4 << 20: n += len(os.read(r, 4 * K))
    answer(c); return r, w
def fill(w, k):
    os.set_blocking(w, False); n = 0
    try:
        while True: n += os.write(w, b'f' * k)
    except BlockingIOError: pass
    os.set_blocking(w, True); return n
def waits(r): return struct.unpack('i', fcntl.ioctl(r, termios.FIONREAD, b'    '))[0]
def ready(fd, ev): p = select.poll(); p.register(fd, ev); return [e for _, e in p.poll(0)]
for k in (4 * K, 2 * K, 512):
    r, w = busy(); n = fill(w, k); print('full of', k, n, 'waiting', waits(r), 'may write', ready(w, select.POLLOUT), 'may read', ready(r, select.POLLIN))
    os.read(r, 4095); print(' after 4095 bytes', ready(w, select.POLLOUT)); os.read(r, 1); print(' after one more', ready(w, select.POLLOUT), waits(r)); os.close(r); os.close(w)
def lies(w, r, k):
    os.close(r); t = time.monotonic()
    try: n = os.write(w, b'x' * k)
    except OSError as e: n = errno.errorcode[e.errno]
    return n, time.monotonic() - t > .1
for k in (1, 4 * K, 10 * K):
    for end in ('read', 'closed', 'killed'):
        r, w = busy(); fill(w, 4 * K); c = child(lies, w, r, k); os.close(w); time.sleep(.3)
        if end == 'read':
            n = 0
            while n < 64 * K + k: n += len(os.read(r, 4 * K))
            print(k, 'more over a full one, then it is read:', answer(c), 'all came', n, 'and the end', os.read(r, 9))
            os.close(r)
        elif end == 'closed': os.close(r); print(k, 'more, then nobody reads:', answer(c))
        else: os.kill(c[0], 9); print(k, 'more, then the writer is killed:', answer(c)); n = 0
        if end == 'killed':
            while d := os.read(r, 4 * K): n += len(d)
            print(' the rest and the end', n); os.close(r)
# one sleeps over a full one in a write, another in a poll, a third in an epoll: all are told
r, w = busy(); fill(w, 4 * K); got = []
def a(): os.write(w, b'y' * 100); got.append('write')
def b(): p = select.poll(); p.register(w, select.POLLOUT); p.poll(20000) and got.append('poll')
def c(): p = select.epoll(); p.register(w, select.EPOLLOUT); p.poll(20) and got.append('epoll')
ts = [threading.Thread(target=x) for x in (a, b, c)]; [t.start() for t in ts]; time.sleep(.3); print('before', got); os.read(r, 12 * K); [t.join() for t in ts]; print('after', sorted(got))
# who read only computes from then on: the one who sleeps hears of it from the read, not from whatever happens next
late = []
for i in range(5):
    r, w = busy(); fill(w, 4 * K); c = child(lambda: (os.close(r), os.write(w, b'z' * 4 * K), time.monotonic())[2]); os.close(w); time.sleep(.2); os.read(r, 4 * K); t = time.monotonic()
    while time.monotonic() < t + .5: pass
    late.append(answer(c) - t > .25); os.close(r)
print('told late', late)
