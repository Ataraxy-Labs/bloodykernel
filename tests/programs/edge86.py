# what only x86 has, at the edges: rights over the machine, stacks and pointers at the ends of memory, filters before everything
import ctypes, os, sys, struct, errno, signal, mmap, time, tempfile
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long
def sc(n, *a):
    ctypes.set_errno(0); r = c.syscall(L(n), *[L(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
S = ctypes.create_string_buffer
def T(name, f):
    if len(sys.argv) > 1 and sys.argv[1] not in name: return # one alone
    try: print(name, f(), flush=True)
    except BaseException as e: print(name, 'raised', repr(e), flush=True)
os.chdir(tempfile.mkdtemp())
def child(f):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        try: os.write(w, repr(f()).encode())
        except BaseException as e: os.write(w, repr(e).encode())
        finally: os._exit(0)
    os.close(w); s = os.waitpid(p, 0)[1]; return os.read(r, 9999).decode(), s
# whoever is master of a user space of its own is not that of the machine: ports, and its end
def nomaster():
    def go(uid):
        if uid: os.setgroups([]); os.setgid(uid); os.setuid(uid)
        u = sc(272, 0x10000000); return u, sc(173, 0x80, 1, 1), sc(172, 3), sc(169, 1, 2, 3), sc(169, 0xfee1dead, 672274793, 0), sc(169, 0xfee1dead, 672274793, 0x1234567)
    return child(lambda: go(0)), child(lambda: go(1234))
T('master of a space of its own', nomaster)
# in a space of numbers of its own the end is that of its first program, and the machine goes on
def ends(what):
    def go():
        sc(272, 0x20000000); p = os.fork()
        if p == 0:
            if sc(169, 0xfee1dead, 672274793, 0x89abcdef) != 'EINVAL': os._exit(7)
            sc(169, 0xfee1dead, 672274793, what); time.sleep(5); os._exit(9)
        return os.waitpid(p, 0)[1]
    return child(go)
T('the end of a space of its own', lambda: [ends(x) for x in (0x01234567, 0xCDEF0123, 0x4321FEDC)])
T('thread pointers that are not a program\'s', lambda: child(lambda: [(sc(56, 0x80011, 0, 0, 0, v - 2**64 if v >> 63 else v), sc(158, 0x1002, v - 2**64 if v >> 63 else v), sc(158, 0x1001, v - 2**64 if v >> 63 else v)) for v in (1 << 63, 1 << 56, 0xffff888000000000, 2**64 - 1)]))
# stacks at the ends of memory: the program ends, or the call works, and the machine goes on
def ending(code, before=None):
    p = os.fork()
    if p == 0:
        try:
            before and before(); m = mmap.mmap(-1, 4096, prot=7); m[:len(code)] = code; ctypes.CFUNCTYPE(L)(ctypes.addressof(ctypes.c_char.from_buffer(m)))()
        finally: os._exit(0)
    s = os.waitpid(p, 0)[1]; return s & 127, s >> 8
SP = (0, 1, 8, 128, 255, 1032, 4096, 2**64 - 8, 2**64 - 1, 1 << 63, 0x7ffffffff000, 0xffff888000000000)
mov = lambda reg, v: reg + struct.pack('<Q', v)
T('back from a handler, no stack', lambda: [ending(mov(b'\x48\xbc', v) + b'\xb8\x0f\0\0\0\x0f\x05\x0f\x0b') for v in SP])
def hears(n): return lambda: (signal.signal(n, lambda *a: os._exit(3)), sc(131, S(struct.pack('QiiQ', 0, 2, 0, 0)), 0))
T('a handler, no stack', lambda: [ending(mov(b'\x48\xbc', v) + b'\x0f\x0b', hears(4)) for v in SP])
def other(at, n):
    def f(): signal.signal(10, lambda *a: None); r = sc(131, S(struct.pack('QiiQ', at, 0, 0, n)), 0); r == 0 or os._exit(5)
    return f
# getpid, kill(it, 10), exit(4): once, since a handler that comes back would find a bad instruction again and again
ONCE = b'\xb8\x27\0\0\0\x0f\x05\x89\xc7\xbe\x0a\0\0\0\xb8\x3e\0\0\0\x0f\x05\xbf\4\0\0\0\xb8\x3c\0\0\0\x0f\x05'
T('a handler, stacks beyond the end', lambda: [ending(ONCE, other(a, n)) for a, n in ((2**64 - 8192, 8192), (2**64 - 8192, 1 << 40), (1 << 63, 1 << 63), (0, 1 << 47), (0, 8192), (2**64 - 1, 2**64 - 1), (0x7fffffffe000, 65536))])
def lowtimes():
    open('t', 'w').close(); n = S(b't'); t = S(bytes(32)); o = []
    for nr in (132, 235):
        for v in SP: o.append(ending(b'\x48\x89\xe5' + mov(b'\x48\xbf', ctypes.addressof(n)) + mov(b'\x48\xbe', ctypes.addressof(t)) + mov(b'\x48\xbc', v) + b'\xb8' + struct.pack('<I', nr) + b'\x0f\x05\x48\x89\xec\x48\xf7\xd8\x48\x89\xc7\xb8\x3c\0\0\0\x0f\x05'))
    return sorted(set(o))
T('times set, no stack', lowtimes)
# a program's filter hears of every call first, whatever it is and whoever answers it
def first():
    N = (169, 157, 330, 331, 329, 172, 173, 156, 158, 132, 21, 4, 39, 7, 34, 999, 0x40000027, 0x7fffffff)
    code = struct.pack('HBBI', 0x20, 0, 0, 0) + b''.join(struct.pack('HBBI', 0x15, 0, 1, n) + struct.pack('HBBI', 6, 0, 0, 0x50000 | 71 + i % 3) for i, n in enumerate(N)) + struct.pack('HBBI', 6, 0, 0, 0x7fff0000)
    b = S(code, len(code)); q = S(struct.pack('HxxxxxxQ', len(code) // 8, ctypes.addressof(b))); sc(157, 38, 1, 0, 0, 0); r = sc(317, 1, 0, q); o = [sc(n, 0, 0, 0, 0, 0) for n in N if n != 34]
    return r, o
T('filters come first', lambda: child(first))
def strict():
    def go(n):
        p = os.fork()
        if p == 0: sc(157, 22, 1, 0, 0, 0); c.syscall(L(n), L(0), L(0), L(0), L(0)); c.syscall(L(60), L(3))
        s = os.waitpid(p, 0)[1]; return s
    return [go(n) for n in (169, 157, 330, 172, 39)]
T('only four calls left', lambda: child(strict))
# a file system served by a program, and lists with absurd lengths for its questions and answers
def served():
    try: f = os.open('/dev/fuse', os.O_RDWR | os.O_NONBLOCK)
    except OSError as e: return errno.errorcode[e.errno]
    os.mkdir('m'); c.mount.restype = ctypes.c_int
    if c.mount(b'x', b'm', b'fuse', 0, b'fd=%d,rootmode=40000,user_id=0,group_id=0' % f): return errno.errorcode[ctypes.get_errno()]
    b = S(65536); a = ctypes.addressof(b); o = []
    for v in ([(a, 1 << 62)] * 4, [(a, 1 << 63)] * 2, [(a, 2**64 - 1)] * 2, [(a, 1 << 46)] * 9, [(2**64 - 4096, 8192)], [(a, 4096), (0x7ffffffff000, 1)]):
        x = S(struct.pack('%dQ' % (2 * len(v)), *sum(v, ()))); o.append((sc(20, f, x, len(v)), sc(19, f, x, len(v)) if v[0][1] != 1 << 46 else 0))
    r = sc(19, f, S(struct.pack('QQ', a, 65536)), 1); o.append(r > 40 if isinstance(r, int) else r); c.umount2(b'm', 2); os.close(f); return o
T('questions and answers of absurd lengths', served)
# other owners for a whole tree of files: only for who is master of its file system
def owners():
    os.mkdir('own'); c.mount(b'o', b'own', b'tmpfs', 0, None); open('own/f', 'w').close(); os.chown('own/f', 0, 0)
    def go():
        os.setgroups([]); os.setresgid(1000, 1000, 1000); os.setresuid(1000, 1000, 1000); c.prctl(4, 1, 0, 0, 0); first = os.open('/proc/self/ns/user', 0)
        if c.unshare(0x10020000): return errno.errorcode[ctypes.get_errno()]
        for a, b in (('setgroups', b'deny'), ('uid_map', b'0 1000 1'), ('gid_map', b'0 1000 1')): os.write(os.open('/proc/self/' + a, os.O_WRONLY), b)
        me = os.open('/proc/self/ns/user', 0); m = sc(428, -100, b'own', 1); o = [isinstance(m, int)]
        if not isinstance(m, int): return o, m
        for u in (me, first, 999, os.open('/dev/null', 0)): o.append(sc(442, m, b'', 0x1000, S(struct.pack('4Q', 0x100000, 0, 0, u)), 32))
        os.mkdir('/tmp/t'); c.mount(b't', b'/tmp/t', b'tmpfs', 0, None); k = sc(428, -100, b'/tmp/t', 1); o += [isinstance(k, int)] + [sc(442, k, b'', 0x1000, S(struct.pack('4Q', 0x100000, 0, 0, u)), 32) for u in (me, first)]
        c.umount2(b'/tmp/t', 2); os.rmdir('/tmp/t'); s = os.stat('own/f'); return o, s.st_uid
    os.chmod('.', 0o755); r = child(go); c.umount2(b'own', 2); return r
T('other owners for a tree', owners)
