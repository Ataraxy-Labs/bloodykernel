# Pieces of every length around those where a stream is copied another way (8, 16, 32 and 64 KB), read in other pieces than they were written in: every byte once, in order, whoever sends and reads meanwhile
import fcntl, hashlib, mmap, os, random, resource, signal, socket, struct, threading, warnings
warnings.simplefilter("ignore") # of a fork beside threads, which are over by then
x = socket.socket(); fcntl.ioctl(x, 0x8914, struct.pack('16sh14x', b'lo', 0x49)); x.close()
K = 1024; EDGES = [1, 100, 2 * K - 1, 2 * K, 2 * K + 1, 4 * K - 1, 4 * K, 4 * K + 1] + [n * K + d for n in (8, 12, 16, 24, 32, 64, 128) for d in (-1, 0, 1)]
BLOCK = random.Random(1).randbytes(1 << 20)
def pair(kind):
    if kind == 'unix': return socket.socketpair()
    l = socket.socket(); l.bind(('127.0.0.1', 0)); l.listen(); c = socket.create_connection(l.getsockname()); a, _ = l.accept(); l.close(); return a, c
def sends(s, seed, total):
    g = random.Random(seed); h = hashlib.sha1(); done = 0
    while done < total:
        n = g.choice(EDGES); a = g.randrange(len(BLOCK) - n); d = BLOCK[a:a + n]
        if g.random() < .3: k = g.randrange(n + 1); m = s.sendmsg([d[:k], d[k:]]); s.sendall(d[m:])
        else: s.sendall(d)
        h.update(d); done += n
    s.shutdown(socket.SHUT_WR); return h.hexdigest(), done
def reads(s, seed):
    g = random.Random(seed); h = hashlib.sha1(); done = 0; peeks = True
    while True:
        n = g.choice(EDGES); how = g.random()
        if how < .2:
            p = s.recv(n, socket.MSG_PEEK); d = s.recv(len(p), socket.MSG_WAITALL) if p else b''; peeks &= p == d
        elif how < .4: d = s.recv(n, socket.MSG_WAITALL)
        else: d = s.recv(n)
        if not d: return h.hexdigest(), done, peeks
        h.update(d); done += len(d)
for kind in ('unix', 'tcp'):
    for who in ('threads', 'programs'):
        good = []; kids = []
        for k in range(4):
            a, b = pair(kind)
            if who == 'threads':
                box = {}; ts = [threading.Thread(target=lambda s=b, k=k, box=box: box.__setitem__('s', sends(s, k, 6 << 20))), threading.Thread(target=lambda s=a, k=k, box=box: box.__setitem__('r', reads(s, 90 + k)))]
                [t.start() for t in ts]; kids.append((ts, box))
            else:
                r, w = os.pipe(); pid = os.fork()
                if pid == 0: a.close(); os.write(w, repr(sends(b, k, 6 << 20)).encode()); os._exit(0)
                b.close(); os.close(w); rr, rw = os.pipe(); pid2 = os.fork()
                if pid2 == 0: os.write(rw, repr(reads(a, 90 + k)).encode()); os._exit(0)
                a.close(); os.close(rw); kids.append(((pid, pid2), (r, rr)))
        for t, o in kids:
            if who == 'threads': [y.join() for y in t]; s, r = o['s'], o['r']
            else: [os.waitpid(y, 0) for y in t]; s, r = eval(os.read(o[0], 999)), eval(os.read(o[1], 999))
            good.append(s == r[:2] and r[2])
        print(kind, who, 'every byte once and in order', good)
# memory that ends in the middle of a piece: nothing of the page behind is sent, and what came before is right
for n in (8 * K, 16 * K, 24 * K, 40 * K):
    a, b = socket.socketpair(); C = __import__('ctypes').CDLL(None, use_errno=True); m = mmap.mmap(-1, 64 * K); at = __import__('ctypes').addressof(__import__('ctypes').c_char.from_buffer(m)); m[:] = BLOCK[:64 * K]
    c = __import__('ctypes').c_void_p; z = __import__('ctypes').c_size_t
    C.mprotect(c(at + 32 * K), z(32 * K), 0); C.send.restype = __import__('ctypes').c_ssize_t
    ok = C.send(b.fileno(), c(at + 32 * K - n + 4 * K if n < 32 * K else at), z(n), 0); e = __import__('ctypes').get_errno() if ok < 0 else 0
    b.close(); d = b''.join(iter(lambda: a.recv(65536), b'')); s = 32 * K - n + 4 * K if n < 32 * K else 0
    print('ends in memory nobody may read,', n, 'what came is right', d == BLOCK[s:s + len(d)], 'as many as were said', len(d) == max(ok, 0), 'an error or fewer', ok < n); C.mprotect(c(at + 32 * K), z(32 * K), 3)
# the same behind a piece that waits: that one stays whole, and what is sent next follows it
for kind in ('unix', 'tcp'):
    for n in (1000, 2 * K, 3000, 6000):
        T = __import__('ctypes'); a, b = pair(kind); C = T.CDLL(None, use_errno=True); m = mmap.mmap(-1, 32 * K); m[:] = BLOCK[:32 * K]; at = T.addressof(T.c_char.from_buffer(m)); C.send.restype = T.c_ssize_t
        C.mprotect(T.c_void_p(at + 16 * K), T.c_size_t(16 * K), 0); b.sendall(b'first' * 100)
        ok = C.send(b.fileno(), T.c_void_p(at + 16 * K - n // 2), T.c_size_t(n), 0); e = T.get_errno() if ok < 0 else 0
        b.sendall(b'last' * 100); b.close(); d = b''.join(iter(lambda: a.recv(65536), b'')); s = 16 * K - n // 2
        print(kind, n, 'behind a piece that waits: an error or fewer', ok < n, e, 'all in order', d == b'first' * 100 + BLOCK[s:s + max(ok, 0)] + b'last' * 100); C.mprotect(T.c_void_p(at + 16 * K), T.c_size_t(16 * K), 3)
# what waits unread takes room, but not many times its own
def free(): return int([l for l in open('/proc/meminfo') if l.startswith('MemFree')][0].split()[1]) / 1024
resource.setrlimit(resource.RLIMIT_NOFILE, (4096, 4096))
warm = [socket.socketpair() for _ in range(300)]; [b.sendall(BLOCK[:16 * K]) for a, b in warm]; del warm; f = free()
for n in (8 * K, 16 * K, 32 * K):
    f = free(); ps = [socket.socketpair() for _ in range(300)]; g = free()
    for a, b in ps:
        for _ in range(64 * K // n): b.sendall(BLOCK[:n])
    used = g - free(); print('300 sockets with 64 KB each in pieces of', n, 'take less than half as much again', used < 1.5 * 18.75)
    print('and hold it', all(a.recv(64 * K, socket.MSG_WAITALL) == (BLOCK[:n] * (64 * K // n)) for a, b in ps)); del ps
