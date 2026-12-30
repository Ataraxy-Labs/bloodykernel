# work and memory follow from what is there, not from how far out it lies or how long a chain is; and what changes in between is looked at again
import array, base64, ctypes, errno, fcntl, mmap, os, select, signal, socket, struct, time, zlib
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long; P = 4096
def sc(n, *a):
    ctypes.set_errno(0); r = c.syscall(L(n), *[L(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 or r < -4095 else errno.errorcode[ctypes.get_errno()]
def T(name, f):
    try: print(name, f(), flush=True)
    except BaseException as e: print(name, 'raised', repr(e), flush=True)
def user(f): # what an ordinary user is told, or the signal he ends with
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        os.setgroups([]); os.setresgid(1000, 1000, 1000); os.setresuid(1000, 1000, 1000)
        try: o = repr(f())
        except OSError as e: o = errno.errorcode[e.errno]
        os.write(w, o.encode()); os._exit(0)
    os.close(w); b = b''
    while x := os.read(r, 999): b += x
    os.close(r); s = os.waitpid(p, 0)[1]; return b.decode() or s
def e(f):
    try: return f()
    except OSError as x: return errno.errorcode[x.errno]
def soon(f): # for what Linux does a little later
    for _ in range(100):
        if f(): return True
        time.sleep(.1)
    return False
def free(): os.sync(); return int([l for l in open('/proc/meminfo') if l.startswith('MemFree')][0].split()[1]) >> 10
os.makedirs('/tmp/t', exist_ok=True); c.mount(b't', b'/tmp/t', b'tmpfs', 0, None); os.chdir('/tmp/t'); os.umask(0)

# mremap of nothing makes a second place for shared memory; put onto the first place it finds nothing left
def onto():
    b = sc(9, 0, 16 * P, 0, 0x22, -1, 0); sc(11, b, 16 * P); s = sc(9, b, P, 3, 0x31, -1, 0); r = sc(25, s, 0, P, 3, s); return r, sc(11, b, 16 * P)
T('mremap onto itself', lambda: user(onto))

# a folder that gets another parent is written to, and one must be allowed to; a file is not, nor a folder that stays
def folders():
    for d, m, u in (('all', 0o777, 0), ('mine', 0o777, 1000), ('all/his', 0o755, 0), ('all/his2', 0o755, 0), ('all/own', 0o755, 1000), ('mine/x', 0o777, 1000), ('mine/y', 0o777, 0)): os.mkdir(d, m); os.chown(d, u, u)
    os.close(os.open('all/file', 64, 0o600)); os.close(os.open('mine/file2', 64, 0o600)); swap = lambda a, b: sc(316, -100, a, -100, b, 2); to = lambda a, b: sc(82, a, b)
    return user(lambda: [to(b'all/his', b'all/hers'), to(b'all/hers', b'mine/hers'), to(b'all/hers', b'mine/file2'), to(b'all/hers', b'mine/x'), to(b'all/own', b'mine/own'), to(b'all/file', b'mine/file'), swap(b'all/his2', b'mine/x'), swap(b'mine/x', b'all/his2'), swap(b'mine/file', b'all/his2'), swap(b'all/hers', b'all/his2'), swap(b'mine/x', b'all'), to(b'mine/y', b'all/y')]), sorted(os.listdir('all')), sorted(os.listdir('mine'))
T('folders that move', folders)

# room for more than there is: an answer at once, and nothing is kept of the attempt
def room():
    os.mkdir('small'); c.mount(b't', b'small', b'tmpfs', 0, b'size=1m'); h = os.open('small/f', 66); g = os.open('f', 66); os.pwrite(h, b'x', 9 * P); os.pwrite(g, b'x', 1 << 40); at = free(); t = time.time(); s = lambda f: (os.fstat(f).st_size, os.fstat(f).st_blocks)
    r = [sc(285, h, 0, 0, 1 << 21), sc(285, h, 1, 5 * P, 1 << 50), s(h), sc(285, g, 0, 0, 1 << 40), sc(285, g, 1, P, 1 << 60), sc(285, g, 0, 1 << 40, 1 << 62), s(g), sc(285, h, 0, 0, 1 << 19), s(h), sc(285, h, 3, P, 1 << 60), s(h)]
    q = time.time() - t < 20; os.close(h); os.close(g); sc(166, b'small', 0); os.unlink('f'); return r, q, soon(lambda: at - free() < 9)
T('fallocate', room)

# a file system on a disk, in a file
IM = 'c-pJD_4d|YufqW%3=d{U1m0?LeYMEDP^iW4+@fX+s~x*E^+aW_Y<wX7L&&bf;)m9*j^;9fmWtahBAp#85^lfeR)2W!&w;c2b0({>B;=^Nx|kbQxt2${SZFW0k@l`?sj$<u-23Xy>-PLDTd^<dVnkQ>>WT^H>?L3QJeF6!e5Ymo#;v#FUYO0Bv_b6E!@oP~!nOS}J?mAEJ?XgX=IbxSa3J8t^W~cj#n^w=>u=Nc<6>Z7=$WB&?f3bcN1nfCWMF7mc>Vvscz(}Yd_VUye4ViDZP`Em_iuenZ7r<qBJbH-+1~lQjs>WxE%dGP-~Sequm1;f4s>K%umb4?|JZ@#6_60I;KTM!EA_8216j`Jr3Dzs2m6wNq4QblvB|sLUoEny^wul+@K5`>=huXmQ@j68Iw)p;U27-bJ2!?0`mx_W&)>S~kGgKr<WGN=2etfRXBY*eU=+{?G~EBfBwKpj1ppbAsH6'
def disk():
    os.makedirs('d', exist_ok=True); open('im', 'wb').write(zlib.decompress(zlib.decompress(base64.b85decode(IM))))
    try:
        k = fcntl.ioctl(os.open('/dev/loop-control', 2), 0x4c82); p = '/dev/loop%d' % k
        if not os.path.exists(p): os.mknod(p, 0o60660, os.makedev(7, k))
        l = os.open(p, 2); fcntl.ioctl(l, 0x4c00, os.open('im', 2))
    except OSError: p = '/dev/vda' # a Linux without loop devices
    ctypes.set_errno(0); c.mount(p.encode(), b'd', b'ext4', 0, None); os.makedirs('d/u', exist_ok=True); os.chmod('d/u', 0o777); return ctypes.get_errno()
T('disk', disk)
T('far in a file on it', lambda: (lambda f: [sc(8, f, x, 0) for x in (1 << 40, 1 << 44, 1 << 62)])(os.open('d/u/far', 0x42)))
# a map may reach far past the end of its file. A touch there is a bus error, and leaves nothing behind
def past(at):
    h = os.open('d/u/p', 66); os.ftruncate(h, 100); a = sc(9, 0, P, 3, 1, h, at); ctypes.memset(a, 1, 1)
def beyond(): m = free(); r = [user(lambda: past(x << 30)) for x in (1, 100, 1000, *range(900, 930))]; return set(r), soon(lambda: m - free() < 9), os.stat('d/u/p').st_blocks
T('touches past the end', beyond)

# files with one byte each, a long way out
FAR = (1 << 40) - (1 << 20)
def far():
    m = free(); t = time.time(); h = [os.open('d/u/f%d' % i, 66) for i in range(60)]; r = {os.pwrite(x, b'x', FAR) for x in h}; a = m - free() < 9; x = h[0]
    r = r, a, os.fstat(x).st_blocks, os.lseek(x, 0, 3) == FAR, os.pwrite(x, b'y', FAR // 2), os.lseek(x, 0, 3) == FAR // 2, os.lseek(x, FAR // 2, 4) == FAR // 2 + P, os.pread(x, 2, FAR), sc(285, x, 3, P, FAR - P), os.lseek(x, 0, 3) == FAR, os.fstat(x).st_blocks
    [os.close(x) for x in h]; [os.unlink('d/u/f%d' % i) for i in range(60)]; return r, soon(lambda: m - free() < 9), time.time() - t < 30
T('one byte far out', far)
def sparse(): h = os.open('s', 66); t = time.time(); return os.pwrite(h, b'x', 1 << 61), os.fstat(h).st_blocks, os.lseek(h, 0, 3) == 1 << 61, time.time() - t < 5
T('further out, in memory', sparse)

# open files in messages: a chain of them, those that only lie in their own messages, and how many there may be
def give(s, *f): s.sendmsg([b'x'], [(1, 1, array.array('i', [x if isinstance(x, int) else x.fileno() for x in f]))])
def nr(): [x.close() for x in socket.socketpair()]; return int(open('/proc/sys/fs/file-nr').read().split()[0])
def chain(n):
    a, last = socket.socketpair(); a.close()
    for k in range(n):
        a, b = socket.socketpair()
        try: give(a, last)
        except OSError as e: return k, errno.errorcode[e.errno]
        a.close(); last.close(); last = b
    x = last.recvmsg(9, 99)[1][0][2]; os.close(array.array('i', x)[0]); return len(x)
import resource
def deep(): resource.setrlimit(7, (1024, 1024)); return user(lambda: chain(1000)), user(lambda: chain(3000)), chain(3000)
def back(f, more=int): # Linux looks for them when another one is closed
    n = nr(); r = f(); return r, soon(lambda: (more(), nr() - n < 60)[1])
T('deep', lambda: back(deep))
def pairs(k=socket.SOCK_STREAM): a, b = socket.socketpair(type=k); return a, b
def itself(k): a, b = pairs(k); give(a, b); return a, b
def each(k): a, b = pairs(k); give(a, a); give(b, b); return a, b
def two(k): a, b = pairs(k); d, e = pairs(k); give(a, e); give(d, b); return a, b, d, e
def three(k): a, b = pairs(k); d, e = pairs(k); f, g = pairs(k); give(a, e); give(d, g); give(f, b, b); return a, b, d, e, f, g
def waiting(k): l = socket.socket(1); l.bind(b'\0bounds%d' % time.time_ns()); l.listen(5); d = socket.socket(1); d.connect(l.getsockname()); give(d, l, d); return l, d
def watched(k): e = select.epoll(); f = select.epoll(); a, b = pairs(k); e.register(b, 1); give(a, e, f, b); return a, b, e, f
def rounds(f, k, n=100):
    for _ in range(n): [x.close() for x in f(k)]
for f in (itself, each, two, three, waiting, watched): T(f.__name__, lambda: [back(lambda: rounds(f, k), lambda: rounds(f, k, 1)) for k in (1, 5)])
def kept(): # one that can still be read is left alone, and what came with it
    a, b = pairs(); d, e = pairs(); give(a, d); give(d, b); os.write(e.fileno(), b'yes'); d.close(); rounds(itself, 1); time.sleep(.3); nr(); x = socket.socket(fileno=array.array('i', b.recvmsg(9, 99)[1][0][2])[0]); a.close(); return x.recv(9), len(e.recvmsg(9, 99)[1])
T('still in use', kept)
def ring(): r = sc(425, 4, bytearray(120) and ctypes.create_string_buffer(120)); a, b = pairs(); return 'EINVAL' if isinstance(r, str) else e(lambda: give(a, r))
T('a ring in a message', ring)

# epolls in epolls: there are far more ways through them than epolls
def nest(n, deep):
    a = [[select.epoll() for _ in range(n)] for _ in range(deep)]; t = time.time()
    for x, y in zip(a, a[1:]):
        for p in x:
            for q in y: p.register(q, 1)
    if deep > 4: return a[0][0].poll(0), time.time() - t < 30
    top = a[0][0]; low = a[3][n - 1]; s = select.epoll(); s.register(top, 1); r = [top.poll(0), s.poll(0)]; k = sc(290, 0, 0x800); low.register(k, 1); r += [len(top.poll(0))]; os.write(k, bytes([1] + [0] * 7))
    r += [len(top.poll(0)), len(top.poll(5, 1)), len(s.poll(0))]; os.read(k, 8); r += [top.poll(0), s.poll(0)]
    m = sc(283, 1, 0); low.register(m, 1); sc(286, m, 0, struct.pack('4Q', 0, 0, 0, 300000000), 0); r += [top.poll(0), len(top.poll(20, 1)), len(top.poll(0))]; sc(286, m, 0, bytes(32), 0); r += [top.poll(0)]
    top.modify(a[1][0], 1 | 1 << 31); [top.unregister(x) for x in a[1][1:]]; os.write(k, bytes([1] + [0] * 7)); r += [len(top.poll(0)), top.poll(0)]; os.write(k, bytes([1] + [0] * 7)); r += [len(top.poll(0)), top.poll(0)]
    for x, y in ((low, top), (select.epoll(), s), (low, select.epoll())): r += [e(lambda: x.register(y, 1))]
    return r, time.time() - t < 30
T('epolls in epolls', lambda: (nest(20, 5), nest(3, 4)))

# a read that may not wait gives what is in memory; a hole may be read or not
def ready():
    f = os.open('d/ready', os.O_RDWR | os.O_CREAT | os.O_TRUNC, 0o600); d = bytes(i * 7 % 251 for i in range(10000)); os.write(f, d); b = ctypes.create_string_buffer(16384); v = (ctypes.c_uint64 * 4)(ctypes.addressof(b), 3000, ctypes.addressof(b) + 3000, 13000)
    def at(o): b[:] = bytes(16384); return sc(327, f, v, 2, o, 0, 8)
    r = at(0), b.raw[:10001] == d + b'\0', at(9000), b.raw[:1001] == d[9000:] + b'\0', at(10000), at(1 << 40); os.lseek(f, 5000, 0); r += at(-1), b.raw[:5000] == d[5000:], os.lseek(f, 0, 1), sc(328, f, v, 1, 0, 0, 8); os.close(f); os.unlink('d/ready'); return r
T('ready already', ready)
