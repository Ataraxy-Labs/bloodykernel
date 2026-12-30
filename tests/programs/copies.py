# sendfile and copy_file_range from file to file: every byte, at every kind of place, with everything a write has to respect
import ctypes, errno, fcntl, os, random, resource, signal, zlib
L = ctypes.CDLL(None, use_errno=True); C = L.syscall; C.restype = ctypes.c_long; N = ctypes.c_long; P = 4096
def call(no, *a):
    ctypes.set_errno(0); r = C(N(no), *a); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def place(x): return None if x is None else ctypes.byref(x)
def send(o, i, n, at=None): return call(40, o, i, place(at), N(n))
def rang(i, a, o, b, n): return call(326, i, place(a), o, place(b), N(n), 0)
def data(n, s): return random.Random(s).randbytes(n)
def opened(p, d=b''): f = os.open(p, os.O_RDWR | os.O_CREAT | os.O_TRUNC, 0o644); os.write(f, d); return f
def all_of(f): n = os.fstat(f).st_size; return b''.join(os.pread(f, 65536, i) for i in range(0, n, 65536))
os.makedirs('/w/copies', exist_ok=True); L.mount(b'tmpfs', b'/w/copies', b'tmpfs', 0, b'size=8m'); os.makedirs('/var/tmp/copies', exist_ok=True)

# pieces of every size at every place, against the same thing done in Python; the whole file is compared, so a byte beside the piece counts too
for where in ('/w/copies', '/var/tmp/copies'):
    bad = 0; R = random.Random(7); src = data(300000, 1); s = opened(where + '/s', src); d = opened(where + '/d', data(200000, 2)); want = bytearray(data(200000, 2))
    edge = [0, 1, 4095, 4096, 4097, 8191, 8192, 65535, 65536, 65537]
    for k in range(400):
        a = R.choice(edge) + R.choice((0, 0, R.randrange(90000))); b = R.choice(edge) + R.choice((0, 0, R.randrange(90000))); n = R.choice((1, 100, 4095, 4096, 4097, 8192, 20000, 70000)); left = n; x = ctypes.c_longlong(a); y = ctypes.c_longlong(b)
        if k % 2: os.lseek(d, b, 0)
        while left:
            r = send(d, s, left, x) if k % 2 else rang(s, x, d, y, left)
            if type(r) is str or r == 0: break
            left -= r
        e = b + n - left
        if len(want) < e: want += bytes(e - len(want))
        want[b:e] = src[a:a + n - left]
        if left or x.value != a + n or (os.lseek(d, 0, 1) if k % 2 else y.value) != e or all_of(d) != want: bad += 1; want = bytearray(all_of(d))
    print(where, 'wrong pieces', bad, 'source as it was', all_of(s) == src)
    # past the end, at the end, over the end
    for a in (299999, 300000, 300001):
        x = ctypes.c_longlong(a); os.ftruncate(d, 0); os.lseek(d, 0, 0); print('from', a, send(d, s, 5000, x), x.value, os.fstat(d).st_size)
    # holes in the source, over old bytes, and past the end of the target
    h = opened(where + '/h', b'a' * 100); os.pwrite(h, b'z' * 100, 5 * P + 50); os.ftruncate(h, 9 * P + 5); want = all_of(h)
    for old, at in ((b'q' * 50000, 0), (b'', 0), (b'q' * 10, 3 * P), (b'q' * 10, 3 * P + 7)):
        t = opened(where + '/t', old); x = ctypes.c_longlong(0); y = ctypes.c_longlong(at); n = 0
        while (r := rang(h, x, t, y, 99999)) and type(r) is int: n += r
        w = bytearray(old) + bytes(max(0, at + len(want) - len(old))); w[at:at + len(want)] = want; print('holes', at, r, n, all_of(t) == w)
        os.close(t)
    # one file onto itself: apart, over itself
    f = opened(where + '/f', src[:50000]); x = ctypes.c_longlong(0); y = ctypes.c_longlong(20000); print('itself', rang(f, x, f, y, 20001), rang(f, x, f, y, 10000), all_of(f) == src[:20000] + src[:10000] + src[30000:50000])
    y.value = 48000; print('grows', rang(f, x, f, y, 10000), os.fstat(f).st_size, zlib.crc32(all_of(f)))
    # what is mapped shows the new bytes at once, a private copy of a page keeps its own
    import mmap
    m = mmap.mmap(d, 0) if os.fstat(d).st_size else None; t = opened(where + '/m', b'o' * 3 * P); m = mmap.mmap(t, 3 * P); v = mmap.mmap(t, 3 * P, mmap.MAP_PRIVATE); m[0]; v[0] = 33; v[P]
    x = ctypes.c_longlong(0); os.lseek(t, 0, 0); send(t, s, 3 * P, x); print('mapped', m[:] == src[:3 * P], v[0], v[1] == 111, v[P:] == src[P:3 * P])
    m[5] = 1; print('and back', os.pread(t, 1, 5), os.pread(s, 6, 0) == src[:6])
    # the target's id bits and time go as with a write, the size limit holds
    t = opened(where + '/u'); os.fchmod(t, 0o6755); os.fchown(t, 1000, 1000); os.fchmod(t, 0o6755); os.utime(t, (1, 1)); os.chmod(where, 0o777)
    p = os.fork()
    if p == 0: os.setgroups([]); os.setgid(1000); os.setuid(1000); x = ctypes.c_longlong(0); send(t, s, 10, x); os._exit(0)
    os.waitpid(p, 0); print('bits', oct(os.fstat(t).st_mode), os.fstat(t).st_mtime > 9)
    signal.signal(signal.SIGXFSZ, signal.SIG_IGN); old = resource.getrlimit(resource.RLIMIT_FSIZE); resource.setrlimit(resource.RLIMIT_FSIZE, (10000, old[1])); t = opened(where + '/l'); os.lseek(t, 5000, 0); x = ctypes.c_longlong(0)
    print('limit', send(t, s, 20000, x), send(t, s, 20000, x), os.fstat(t).st_size, x.value); resource.setrlimit(resource.RLIMIT_FSIZE, old)

s = os.open('/w/copies/s', os.O_RDWR)
for name, seal in (('grow', 4), ('write', 8), ('shrink', 2)):
    m = os.memfd_create('m', os.MFD_ALLOW_SEALING); os.write(m, b'k' * 9000); fcntl.fcntl(m, 1033, seal); r = []
    for at, n in ((0, 5000), (8000, 5000)): os.lseek(m, at, 0); x = ctypes.c_longlong(0); r.append(send(m, s, n, x))
    print('sealed', name, r, os.fstat(m).st_size)
# a full file system: what went in counts, then it says so; the bytes that are there are right
os.makedirs('/w/full', exist_ok=True); L.mount(b'tmpfs', b'/w/full', b'tmpfs', 0, b'size=64k'); t = opened('/w/full/t'); os.lseek(t, 0, 0); x = ctypes.c_longlong(0); r = []; n = 0
while type(q := send(t, s, 40000, x)) is int and q: n += q
print('full', q, n, x.value, os.fstat(t).st_size, all_of(t) == all_of(s)[:n]); os.close(t); L.umount(b'/w/full')
