# Which space a right must hold in: one try for each doubtful place, as root, without one right, and as root of a space of one's own. Changes no setting.
import ctypes, struct, os, errno, socket, sys, platform, fcntl
L = ctypes.CDLL(None, use_errno=True); arm = platform.machine() == 'aarch64'
def e(r): return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def buf(b): return ctypes.create_string_buffer(bytes(b), max(len(b), 1))
def t(f, *a):
    try: r = f(*a); return 0 if r is None else r
    except OSError as x: return errno.errorcode.get(x.errno, x.errno)
def caps(*gone):
    w = [0xffffffff & ~sum(1 << x for x in gone if x < 32), 0x1ff & ~sum(1 << x - 32 for x in gone if x >= 32)]; o = buf(bytes(24)); h = buf(struct.pack('II', 0x20080522, 0)); L.capget(h, o); a = struct.unpack('6I', o.raw[:24]); w = [w[0] & a[1], w[1] & a[4]]
    return e(L.capset(buf(struct.pack('II', 0x20080522, 0)), buf(struct.pack('6I', w[0], w[0], 0, w[1], w[1], 0))))
def opt(lv, n, v, kind=socket.SOCK_DGRAM, fam=socket.AF_INET): s = socket.socket(fam, kind); r = t(s.setsockopt, lv, n, v); s.close(); return r
def twice(): s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); r = [t(s.setsockopt, 1, 25, b'lo\0'), t(s.setsockopt, 1, 25, b'lo\0'), t(s.setsockopt, 1, 25, b'\0')]; s.close(); return r
def letters():
    q = L.msgget(0, 0o1600); d = buf(bytes(256)); L.msgctl(q, 2, d); i = 88 // 8; w = list(struct.unpack('32Q', d.raw[:256])); r = []
    for n in (w[i] - 1, 1 << 24): w[i] = n; r.append(e(L.msgctl(q, 1, buf(struct.pack('32Q', *w)))))
    L.msgctl(q, 0, 0); return r
def low():
    s = socket.socket(); r = t(s.bind, ('127.0.0.1', 81)); s.close(); return r
def join(bit, name):
    sys.stdout.flush(); p = os.fork()
    if p == 0: f = os.open('/proc/self/ns/' + name, 0); r = L.setns(f, bit); os._exit(0 if r == 0 else ctypes.get_errno())
    return errno.errorcode.get(os.waitpid(p, 0)[1] >> 8, 0)
def ask(f, c, a=0): return t(lambda: fcntl.ioctl(f, c, struct.pack('Q', a)) and 0)
os.close(os.open('/tmp/whofile', os.O_CREAT | os.O_RDWR, 0o666)); os.chmod('/tmp/whofile', 0o666)
PIPE = os.pipe()[0]
def every(name):
    f = os.open('/tmp/whofile', 0); print('==', name)
    print('options', 'mark', opt(1, 36, 5), 'send force', opt(1, 32, 5000), 'receive force', opt(1, 33, 5000), 'priority', opt(1, 12, 6), opt(1, 12, 7), 'debug', opt(1, 1, 1), 'transparent', opt(0, 19, 1), 'bind to device', twice())
    print('letters', letters(), 'low port', low(), 'freeze', ask(f, 0xc0045877), ask(f, 0xc0045878), 'place on disk', ask(f, 1), 'block size', ask(f, 2))
    r, q = os.pipe(); z = socket.socket(); o = os.open('/proc/self/stat', 0); d = os.open('/tmp', 0); print('freeze what is no file', [ask(x, 0xc0045878) for x in (r, z.fileno(), o, d)]); [os.close(x) for x in (r, q, o, d)]; z.close()
    r, q = os.pipe(); m = os.fstat(r); print('a pipe given away', [t(os.fchown, r, u, g) for u, g in ((-1, m.st_gid), (m.st_uid, -1), (-1, 7), (7, -1), (-1, -1))], 'mode', t(os.fchmod, r, 0o600), 'one of root', [t(os.fchown, PIPE, u, g) for u, g in ((-1, 0), (0, 0), (-1, 7))], t(os.fchmod, PIPE, 0o600)); os.close(r); os.close(q)
    print('join', [(n, join(b, n)) for n, b in (('mnt', 0x20000), ('uts', 0x4000000), ('ipc', 0x8000000), ('net', 0x40000000), ('cgroup', 0x2000000), ('pid', 0x20000000), ('time', 0x80))])
    print('names', e(L.sethostname(b'x', 1)), e(L.setdomainname(b'x', 1)), 'nice', t(os.setpriority, 0, 0, -1), 'marks on a file', ask(f, 0x40086602, 0x10), ask(f, 0x40086602, 0), 'xattr', t(os.setxattr, '/tmp/whofile', 'trusted.a', b'1'), t(os.setxattr, '/tmp/whofile', 'security.a', b'1'), 'handles', e(L.open_by_handle_at(-100, buf(struct.pack('Ii', 8, 1) + bytes(8)), 0)), flush=True); os.close(f)
def inside(name, *steps):
    sys.stdout.flush(); p = os.fork()
    if p == 0:
        L.unshare(0x4000000 | 0x8000000) # its own names and letters
        r = [s() for s in steps]
        if any(r): print(name, r)
        try: every(name)
        except Exception as x: print(name, 'ended by', repr(x), flush=True)
        os._exit(0)
    os.waitpid(p, 0)
own = lambda: e(L.unshare(0x10000000)); rest = lambda: e(L.unshare(0x20000 | 0x4000000 | 0x8000000 | 0x40000000 | 0x2000000))
def ids():
    r, w = os.pipe(); a, b = os.pipe(); p = os.getpid(); k = os.fork()
    if k == 0:
        os.read(r, 1); open(f'/proc/{p}/uid_map', 'w').write('0 0 1000'); open(f'/proc/{p}/gid_map', 'w').write('0 0 1000'); os._exit(0)
    x = own(); os.write(w, b'1'); os.waitpid(k, 0); return x
inside('root'); inside('without net admin', lambda: caps(12)); inside('without net admin and raw', lambda: caps(12, 13)); inside('without resource', lambda: caps(24)); inside('without chroot', lambda: caps(18)); inside('without admin', lambda: caps(21)); inside('without raw io and low ports', lambda: caps(17, 10))
inside('root of a space of its own', ids); inside('and of all the others too', ids, rest); net = lambda: e(L.unshare(0x40000000)); inside('new network without low ports', net, lambda: caps(10)); inside('an ordinary user in a new network', net, lambda: os.setresuid(1000, 1000, 1000)); inside('an ordinary user', lambda: os.setresuid(1000, 1000, 1000))
