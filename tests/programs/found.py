# what tests/fuzz found, cut down to the few calls that matter; each line failed before its fix
import ctypes, errno, mmap, os, select, signal, struct, sys, time
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long; ALL, CLONE = 0x40000000, 0x80000000
def sc(n, *a):
    ctypes.set_errno(0); r = c.syscall(L(n), *[L(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def T(name, f):
    try: print(name, f(), flush=True)
    except BaseException as e: print(name, 'raised', repr(e), flush=True)
def child(f): # what it says, and how it ends
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        try: os.write(w, repr(f()).encode())
        except BaseException as e: os.write(w, repr(e).encode())
        finally: os._exit(0)
    os.close(w); s = os.waitpid(p, 0)[1]; b = b''
    while x := os.read(r, 999): b += x
    os.close(r); return b.decode(), s
os.chdir(os.environ.get('HERE', '/w')); st = ctypes.create_string_buffer(256); A = ctypes.addressof; signal.signal(signal.SIGPIPE, signal.SIG_IGN)

# a child that ends without SIGCHLD is seen by those only that ask for it
def silent(): # clone without a signal
    p = sc(56, 0, 0, 0, 0, 0)
    if p == 0: os._exit(5)
    return p
def waits():
    p = silent(); time.sleep(.2); a = sc(61, p, st, 1, 0), sc(61, -1, st, 0, 0), sc(247, 0, 0, st, 0x1000005, 0); b = sc(61, p, st, CLONE, 0) == p, st.raw[1]
    q = os.fork()
    if q == 0: os._exit(6)
    time.sleep(.2); d = sc(61, q, st, CLONE | 1, 0), sc(61, q, st, ALL, 0) == q, st.raw[1]; return a, b, d
T('wait', lambda: child(waits))
def turned(): # a new program ends like any other, whatever clone was told
    p = sc(56, 0, 0, 0, 0, 0)
    if p == 0: os.execv('/bin/true', ['true'])
    time.sleep(.5); return sc(61, p, st, 0, 0) == p
T('wait for a new program', lambda: child(turned))
def group_one():
    os.setpgid(0, 0); p = os.fork()
    if p == 0: os._exit(0)
    return sc(247, 2, 1, st, 4, 0), os.waitpid(p, 0)[1]
T('group 1 is not everybody', lambda: child(group_one))

# the first program of the machine gets no signal that it did not ask for
def first(): return [sc(62, 1, s) for s in (10, 12, 36)], time.sleep(.3), os.path.exists('/proc/1/stat')
T('signals to number 1', first)

# those for the thread come before those for the program
def order():
    got = []; S = [10, 12, 23]; [signal.signal(s, lambda *a: None) for s in S]; signal.pthread_sigmask(signal.SIG_BLOCK, S); me = os.getpid()
    os.kill(me, 10); sc(234, me, me, 12); sc(234, me, me, 23); return [signal.sigtimedwait(S, 0).si_signo for _ in S]
T('order of signals', lambda: child(order))

# a pipe nobody reads: nothing at all can still be written
def nothing():
    r, w = os.pipe(); os.close(r); v = (ctypes.c_uint64 * 2)(A(st), 0); return sc(1, w, st, 0), sc(20, w, v, 1), sc(1, w, st, 1)
T('nothing into a broken pipe', nothing)

# open
def opens():
    open('f', 'w').write('abc'); a = sc(2, b'made', 0x200000 | 0x42 | 0x200, 0o600), os.path.exists('made'), sc(2, b'f', 0x200000 | 0x200, 0) > 2, os.path.getsize('f')
    os.makedirs('d', exist_ok=True); return a, sc(2, b'd', 0x10040, 0o600), sc(2, b'g', 0x10042, 0o600), os.path.exists('g'), sc(2, b'd', 0x200, 0), sc(2, b'd', 0x410000, 0o600), sc(2, b'.', 0x400002, 0o600)
T('open', opens)

def empty_path(): os.path.exists('h') and os.unlink('h'); return sc(265, -100, b'f', -100, b'h', 0x1000), os.path.exists('h'), sc(265, -100, b'', -100, b'i', 0x1000)
T('linkat with a path', empty_path)

# mprotect changes what stands before a gap, and says that there was one
def gap():
    P = 4096; a = sc(9, 0, 4 * P, 3, 0x22, -1, 0); sc(11, a + 2 * P, P); r = sc(10, a, 4 * P, 1), sc(10, a + 2 * P, P, 1)
    return r, [l.split()[1] for l in open('/proc/self/maps') if a <= int(l.split('-')[0], 16) < a + 4 * P]
T('mprotect over a gap', gap)

# futexes and an eventfd
def futexes():
    f = ctypes.c_uint32(1); q = A(f); return sc(202, q, 256, 1, 0, 0, 0), sc(202, q, 256 | 1, 1, 0, 0, 0), sc(202, q, 10, 1, 0, 0, 0), sc(202, q, 10, 1, 0, 0, 1)
T('futex', lambda: (signal.alarm(20), futexes(), signal.alarm(0))[1])

def counts(): e = sc(290, 0, 0x800); one = struct.pack('QQ', 1, 0); return sc(1, e, one, 16), sc(1, e, one, 7), sc(1, e, one, 8), sc(0, e, st, 100)
T('eventfd', counts)

# a pipe of packets: one read, one write; each has a page of the pipe for itself, and a longer write is several
def packets():
    r, w = os.pipe2(os.O_DIRECT | os.O_NONBLOCK); p = select.poll(); p.register(w, 4); a = []
    for x in (b'ab', b'cd', b'e' * 5000, b'0123456789', b'z'): os.write(w, x)
    a += [os.read(r, 9), os.read(r, 9), len(os.read(r, 9999)), len(os.read(r, 9999)), os.read(r, 4), os.read(r, 9)]; os.writev(w, [b'x', b'', b'yz']); a += [os.read(r, 9), os.write(w, b''), sc(0, r, st, 9)]
    n = 0
    while n < 99 and sc(1, w, b'1', 1) == 1: n += 1
    a += [n, p.poll(0), os.read(r, 9), len(p.poll(0)), os.write(w, b'2'), [os.read(r, 9) for _ in range(16)][-1], hex(sc(72, w, 3, 0)), hex(sc(72, r, 3, 0))]; return a
T('packets', lambda: (signal.alarm(20), packets(), signal.alarm(0))[1])
def big_packets(): # a write longer than the pipe waits for room, and still comes page by page
    r, w = os.pipe2(os.O_DIRECT); p = os.fork()
    if p == 0: os.close(r); os._exit(os.write(w, bytes(range(256)) * 400) != 102400)
    os.close(w); got = []
    while x := os.read(r, 99999): got.append(len(x))
    return got.count(4096), len(got), os.waitpid(p, 0)[1]
T('long packets', lambda: (signal.alarm(20), big_packets(), signal.alarm(0))[1])

# a descriptor that is only a place
def place():
    f = os.open('f', 0x200000); t = os.stat('f'); return [sc(*x) for x in ((91, f, 0o600), (93, f, 0, 0), (74, f), (75, f), (77, f, 0), (73, f, 2), (16, f, 0x541b, st), (306, f), (72, f, 4, 0), (72, f, 5, st), (280, f, 0, 0, 0))], [sc(*x) for x in ((5, f, st), (138, f, st), (72, f, 1, 0))], sc(72, f, 1030, 0) > 2, os.stat('f') == t
T('O_PATH', place)

def seeks(): m = ctypes.c_uint64(512); return [[sc(8, f, 5, h) for h in (0, 1, 2, 9)] for f in (sc(290, 0, 0), sc(291, 0), sc(289, -1, A(m), 8, 0), sc(283, 1, 0), sc(294, 0), os.pipe()[0])]
T('places in what has none', seeks)
def odd_time(): signal.pthread_sigmask(0, [10]); os.kill(os.getpid(), 10); m = ctypes.c_uint64(512); return sc(128, A(m), 0, struct.pack('qq', 0, 1 << 40), 8), sc(128, A(m), 0, struct.pack('qq', 0, 0), 8)
T('a time that is none', lambda: child(odd_time))
T('utimensat', lambda: (sc(280, -100, b'f', 0, 1), sc(280, -100, b'f', 0, 0x100)))
T('memfd', lambda: hex(sc(72, os.memfd_create('m'), 3, 0)))

# without a free descriptor nothing is made, emptied or taken from a queue
def no_more():
    import resource, socket
    open('t', 'w').write('abc'); u = socket.socket(socket.AF_UNIX); u.bind('door'); u.listen(4); v = socket.socket(socket.AF_UNIX); v.connect('door'); v.send(b'hi'); resource.setrlimit(7, (30, 4096)); last = [os.dup(0) for _ in range(30 - len(os.listdir('/proc/self/fd')) + 1)][-1]
    a = [sc(2, b'new', 0x42, 0o600), os.path.exists('new'), sc(2, b't', 0x201, 0), os.path.getsize('t'), sc(2, b'', 0, 0), sc(2, 1, 0, 0), sc(240, b'q1', 0x42, 0o600, 0), sc(43, u.fileno(), 0, 0), sc(43, u.fileno(), 0, 0)]
    p = sc(56, 0x1000 | 17, 0, st, 0, 0); os._exit(0) if p == 0 else 0; a += [p, sc(61, -1, st, 0, 0)]
    os.close(last); a.append(sc(240, b'q1', 0, 0, 0)); n = sc(43, u.fileno(), 0, 0); return a, n == last, os.read(n, 9)
T('no descriptor left', lambda: child(lambda: (signal.alarm(20), no_more())[1]))

# descriptors sent along with no bytes at all are let go of, and the pipe ends
def with_nothing():
    import socket; o = []
    for typ in (1, 2):
        a, b = socket.socketpair(socket.AF_UNIX, typ); r, w = os.pipe2(os.O_NONBLOCK); n = a.sendmsg([], [(1, 1, struct.pack('i', w))]); os.close(w); b.close()
        try: o.append((n, os.read(r, 9)))
        except OSError as e: o.append((n, errno.errorcode[e.errno]))
    return o
T('descriptors with no bytes', with_nothing)

# letters: only to one that is connected to nobody or to us; whoever lets go of the other end loses what waits, and the other hears of it
def letters():
    import socket; U = lambda n: (lambda s: (s.bind(n), s.setblocking(False), s)[2])(socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM))
    def t(f, *a):
        try: return f(*a)
        except OSError as e: return errno.errorcode[e.errno]
    a, b = U('la'), U('lb'); a.connect('lb'); b.connect('la'); a.send(b'one'); b.send(b'two'); o = [sc(42, a.fileno(), struct.pack('H14s', 0, b''), 16)] + [t(x.recv, 9) for x in (a, b, b)] + [t(b.send, b'x'), t(a.recv, 9), t(a.send, b'x')]
    d, e = U('ld'), U('le'); a.connect('ld'); d.connect('la'); a.send(b'old'); p = select.poll(); p.register(a, 5); o += [t(e.connect, 'la'), t(e.sendto, b'x', 'ld'), t(d.connect, 'le'), p.poll(0)[0][1], t(d.recv, 9), t(a.send, b'x'), t(a.send, b'x'), t(a.sendto, b'x', 'ld')]; return o
T('letters', lambda: child(letters))

# of several children the one made first, wherever its place is
def eldest(end):
    def kid(k):
        p = os.fork()
        if p == 0: time.sleep(20) if not end else time.sleep(.1 * (3 - k)); os._exit(k)
        return p
    ps = [kid(k) for k in range(3)]; os.kill(ps[0], 9) if not end else 0; os.waitpid(ps[0], 0); ps.append(kid(3))
    if not end: [os.kill(p, 19) for p in ps[1:]]
    time.sleep(.6); o = [ps.index(os.waitpid(-1, 0 if end else os.WUNTRACED)[0]) for _ in ps[1:]]
    if not end: [os.kill(p, 9) for p in ps[1:]]
    return o
T('the eldest child first', lambda: (child(lambda: eldest(True)), child(lambda: eldest(False))))
T('waitid of nobody', lambda: [sc(247, k, i, st, 5, 0) for k in (1, 2) for i in (0, -1, -5)])
def wake_ops():
    m = (ctypes.c_uint * 2)(7, 7); p = A(m); o = []
    for op, arg, cmp, with_ in ((0, -1, 0, 7), (1, -1, 2, 0), (1, 1, 0, -1), (1, 5, 5, 0), (3, -2, 4, 0), (4, 1, 1, 0), (8, 4, 0, 0), (5, 0, 0, 0), (0, 1, 6, 0)): o.append((sc(202, p, 0x85, 1, 1, p + 4, op << 28 | cmp << 24 | (arg & 0xfff) << 12 | with_ & 0xfff), hex(m[1])))
    return o, sc(202, p, 0x85, 1, 1, p + 2, 0)
T('futex: wake and change', wake_ops)
def far():
    m = sc(9, 0, 0x6000, 3, 0x22, -1, 0); sc(11, m + 0x4000, 0x2000); return [(sc(10, m + 0x1000, n, p), [x.split()[1] for x in open('/proc/self/maps') if m <= int(x.split('-')[0], 16) < m + 0x4000]) for n, p in ((1 << 47, 1), (1 << 63, 0))], sc(10, m, -1, 1), sc(10, 0xffff800000000000, 4096, 1)
T('mprotect far over a gap', lambda: child(far))
def parts(): # a program's memory is given and taken by what its maps say
    m = sc(9, 0, 0x4000, 3, 0x22, -1, 0); b = ctypes.create_string_buffer(0x1000); [sc(10, m + 0x1000 * k, 0x1000, p) for k, p in ((1, 2), (2, 1), (3, 4))]; return [[sc(n, os.getpid(), struct.pack('QQ', A(b), 512), 1, struct.pack('QQ', m + o, 512), 1, 0) for n in (310, 311)] for o in (0xf00, 0x1000, 0x1f00, 0x2000, 0x3000)]
T('process_vm by the maps', lambda: child(parts))

# a call is told where memory is before anything else is looked at: no bytes at a place that is none, and a length that ends nowhere
def places():
    f = os.open('t', 0x42); os.write(f, b'0123456789'); r, w = os.pipe2(os.O_NONBLOCK); n = os.open('/dev/null', 2); K = 0xffff888000000000; o = [[sc(k, x, p, l) for p, l in ((K, 0), (A(st), 1 << 62), (A(st), -1), (1, 0))] for k, x in ((0, f), (1, f), (0, n), (1, n), (0, r), (1, w))]
    V = lambda *l: struct.pack('%dQ' % (2 * len(l)), *[y & (1 << 64) - 1 for x in l for y in x]); g = A(st)
    o += [[sc(k, x, V(*l), len(l), 0, 0) for l in (((K, 0),), ((g, 3), (K, 5)), ((K, 0), (g, 3)), ((g, 1), (g, -1)), ((g, 0),))] for k, x in ((295, f), (296, f), (20, w), (20, n), (278, w))]
    return o, [sc(k, f, st, l, p) for k in (17, 18) for l, p in ((5, (1 << 63) - 1), (5, (1 << 63) - 5), (0, (1 << 63) - 1))], sc(295, f, V((g, 1)), 1, (1 << 63) - 1, 0)
T('places that are none', places)
def nothing_in():
    import socket; o = []
    for typ in (1, 2):
        a, b = socket.socketpair(socket.AF_UNIX, typ); a.setblocking(False); o += [sc(45, a.fileno(), st, 0, 0, 0, 0), sc(0, a.fileno(), st, 0), sc(b.send(b'x') and 45, a.fileno(), st, 0, 0, 0, 0)]
    b.close(); return o
T('recv of nothing', nothing_in)
def memfd_more():
    f = os.memfd_create('m', 2); os.write(f, b'x' * 9000); return [sc(285, f, m, 4096, 4096) for m in (0, 1, 3, 8, 0x10, 0x11, 0x20, 0x40, 0x41)], os.fstat(f).st_size
T('fallocate of a memfd', memfd_more)
def odd_flags():
    f = os.open('t', 2); r, w = os.pipe(); d = ctypes.create_string_buffer(b'abc', 16); V = lambda n: struct.pack('QQ', A(d), n); g = (0, 8, 0x10, 0x30, 0x100); return [[sc(k, x, V(n), 1, p, 0, fl) for fl in g] for k, x in ((327, f), (328, f), (328, w)) for n, p in ((3, 0), (0, 0), (3, -1))], sc(327, r, V(3), 1, -1, 0, 8), sc(20, w, V(0), 1)
T('flags of one read or write', odd_flags)
T('flock', lambda: (lambda f: [sc(73, x, k) for x in (f, 99) for k in (1, 8, 11, 3, 0, 0x23, 0x101)])(os.open('t', 2)))
def also():
    import socket; a, b = socket.socketpair(); f = os.open('t', 2); m = sc(9, 0, 0x4000, 3, 0x22, -1, 0); sc(10, m + 0x1000, 0x1000, 1); p = select.poll(); p.register(a, 0x7fff); p.register(f, 0x7fff); e = os.fork()
    if e == 0: os._exit(0)
    time.sleep(.2); o = [sc(247, 0, 0, st, 3, 0), sc(247, 1, e, st, 5, 0)]; o += [[hex(x[1]) for x in p.poll(0)]]
    r = sc(25, m, 0x3000, 0x3000, 0) == m, sc(25, m, 0x3000, 0x4000, 1), sc(25, m, 0x3000, 0x1000, 0) == m, sc(28, m + 0x1000, 0x1000, 4); return o, r
T('waitid, poll, mremap', lambda: child(also))
T('timers that wake a machine', lambda: [sc(283, k, 0x80000) > 2 for k in (8, 9)])
T('half of O_SYNC', lambda: hex(sc(72, os.open('f', 0x100000), 3, 0)))
def not_mine():
    os.chmod('.', 0o777); open('mine', 'w').close(); os.chmod('mine', 0o666); f = os.open('mine', 2); a = sc(72, f, 4, 0x40000); sc(72, f, 4, 0); os.setresgid(1000, 1000, 1000); os.setresuid(1000, 1000, 1000); return a, sc(72, f, 4, 0x40000), sc(2, b'mine', 0x40000, 0)
T('O_NOATIME', lambda: child(not_mine))
def bounds(): m = sc(9, 0, 0x4000, 3, 0x22, -1, 0); e = sc(291, 0); return sc(10, m, 0x1000, 8 | 1), sc(10, m, 0x1000, 16), sc(25, m, 0x2000, 0x1fff, 5), [sc(232, e, st, n, 0) for n in (1, 178956970, 178956971, 0)]
T('a few edges', bounds)
def letters_out(): # over UDP: there are no urgent ones, and a word beside a message that means nothing is refused
    import socket; u = socket.socket(2, 2); u.setblocking(False); o = [sc(45, u.fileno(), st, 9, 1, 0, 0)]
    for k in (77, 1):
        try: o.append(u.sendmsg([b'x'], [(1, k, b'abcd')], 0, ('127.0.0.1', 9)))
        except OSError as e: o.append(errno.errorcode[e.errno])
    return o[:2]
T('letters over UDP', letters_out)

# bytes that the kernel moves by itself: all that was asked for, and both sides agree on how many when a signal came
import socket, threading, fcntl, hashlib
BIG = bytes(i * 7 % 251 for i in range(1000003))
def big(): open('big', 'wb').write(BIG); return os.open('big', 0)
def lo(): fcntl.ioctl(socket.socket(2, 2), 0x8914, struct.pack('16sh14s', b'lo', 0x49, b''))
def copies():
    f = big(); g = os.open('out', 0x242, 0o600); n = os.open('/dev/null', 1); p, q = ctypes.c_uint64(5), ctypes.c_uint64(0)
    o = [sc(40, g, f, 0, 2000000), open('out', 'rb').read() == BIG, os.lseek(f, 0, 1), sc(40, n, f, ctypes.byref(p), 900000), p.value]; os.ftruncate(g, 0); p.value = 3
    return o, sc(326, f, ctypes.byref(p), g, ctypes.byref(q), 700000, 0), p.value, q.value, open('out', 'rb').read() == BIG[3:700003], sc(40, n, os.open('/dev/zero', 0), 0, 3000000)
T('copies in the kernel', copies)
T('a device to copy machines by', lambda: os.path.exists('/dev/fork'))
def itself(): # sendfile sees what it adds itself, copy_file_range does not
    o = []
    for n, size, at, want in ((40, 100, 100, 1000), (40, 70000, 70000, 300000), (326, 100, 200, 1000), (326, 100, 50, 1000), (326, 70000, 70001, 300000)):
        open('s', 'wb').write(BIG[:size]); a = os.open('s', 2); b = os.open('s', 2); os.lseek(b, at, 0); r = sc(40, b, a, 0, want) if n == 40 else sc(326, a, 0, b, 0, want, 0); o.append((r, os.lseek(a, 0, 1), os.lseek(b, 0, 1), hashlib.md5(open('s', 'rb').read()).hexdigest()[:8])); os.close(a); os.close(b)
    return o
T('a file to itself', itself)
def tcp(): lo(); l = socket.create_server(('127.0.0.1', 0)); a = socket.create_connection(l.getsockname()); return a, l.accept()[0]
def through(mk):
    a, b = mk(); f = big(); got = []
    def rd():
        while x := b.recv(50000): got.append(x)
    t = threading.Thread(target=rd); t.start(); r = sc(40, a.fileno(), f, 0, 5000000); a.shutdown(1); t.join(); return r, b''.join(got) == BIG, os.lseek(f, 0, 1)
T('a file to a socket', lambda: [through(m) for m in (socket.socketpair, tcp)])
def there(b): # all that has come
    b.setblocking(False); n = b''; time.sleep(.3)
    while 1:
        try: x = b.recv(1 << 20)
        except BlockingIOError: return n
        n += x; time.sleep(.05)
def cut_short(mk, how):
    a, b = mk(); a.setsockopt(1, 7, 9000); f = big(); p = ctypes.c_uint64(0); r, w = os.pipe(); sc(72, w, 1031, 1 << 20); os.write(w, BIG[:900000]); os.close(w); signal.signal(signal.SIGALRM, lambda *x: None); signal.setitimer(signal.ITIMER_REAL, .5)
    k = sc(40, a.fileno(), f, ctypes.byref(p) if how == 1 else 0, 1000000) if how < 2 else sc(275, r, 0, a.fileno(), 0, 900000, 0)
    at = p.value if how == 1 else os.lseek(f, 0, 1) if how == 0 else 900000 - sum(len(x) for x in iter(lambda: os.read(r, 99999), b'')); n = there(b); return type(k) == int and 0 < k < 900000, at == k, n == BIG[:k]
T('a signal while the kernel sends', lambda: [child(lambda: cut_short(m, how)) for m in (socket.socketpair, tcp) for how in range(3)])
def to_pipe(): # a page of a file, or a piece of a page, takes a page's place
    o = []; f = big(); m = mmap.mmap(-1, 1 << 18); at = A(ctypes.c_char.from_buffer(m))
    for had in (0, 100, 61440, 61441, 65536):
        r, w = os.pipe2(2048); os.write(w, b'x' * had); os.lseek(f, 0, 0); o += [sc(40, w, f, 0, 200000), sc(275, f, 0, w, 0, 100, 0)]
    r, w = os.pipe(); os.lseek(f, 0, 0); o += [sc(40, w, f, 0, 200000)]; V = lambda *v: struct.pack('QQ' * len(v), *[x for y in v for x in y])
    for v in (V((at, 200000)), V((at + 100, 200000)), V(*[(at + i * 4096, 10) for i in range(20)])): r, w = os.pipe(); o += [sc(278, w, v, len(v) // 16, 2), sc(278, w, v, len(v) // 16, 2) if len(v) < 99 else 0]
    return o, [sc(278, x, 0, 0, 0) for x in (f, r, 99)], sc(40, w, r, st, 5)
T('into a pipe', to_pipe)
def torn(): # a page that cannot be read whole does not go into a pipe
    m = sc(9, 0, 0x4000, 3, 0x22, -1, 0); ctypes.memset(m, 97, 0x3000); sc(11, m + 0x3000, 0x1000); o = []
    for had, off, n in ((0, 0x2ffe, 9), (0, 0x1ff0, 5000), (0, 0x0ff0, 20000), (100, 0x2fff, 2), (100, 0x1ff0, 4106), (0, 0x3000, 1)):
        r, w = os.pipe2(2048); os.write(w, b'x' * had) if had else 0; k = sc(1, w, m + off, n); os.close(w); o.append((k, len(os.read(r, 99999))))
    return o
T('a torn write', torn)
def full(): # how much of a long write a pipe takes
    o = []
    for room, had, n in ((4096, 8, 4097), (4096, 9, 5959), (65536, 4095, 1 << 17), (65536, 1, 1 << 17), (65536, 4000, 131172), (65536, 100, 65436), (65536, 100, 65437)):
        for vec in (0, 1): r, w = os.pipe2(2048); sc(72, w, 1031, room); os.write(w, BIG[:had]); k = os.writev(w, [BIG[had:had + 7], BIG[had + 7:had + n]]) if vec else os.write(w, BIG[had:had + n]); os.close(w); o.append((k, b''.join(iter(lambda: os.read(r, 1 << 20), b'')) == BIG[:had + k]))
    return o
T('a long write', full)

# names of sockets
def names_():
    lo(); s = socket.socket(); s.setblocking(False); o = [s.connect_ex(('127.0.0.1', 1))]; time.sleep(.2); N = lambda: (s.getsockname()[0], s.getsockname()[1] != 0); o += [N(), s.getsockopt(1, 4), N()]
    un = [socket.socket(1, t) for t in (1, 2, 5, 1)]
    def E(f, *a):
        try: f(*a); return 0
        except OSError as e: return errno.errorcode[e.errno]
    o += [E(u.bind, b'\0same') for u in un]; un[0].listen(); o += [E(socket.socket(1, t).connect, b'\0same') for t in (1, 2, 5)]; un[0].close(); o += [E(socket.socket(1, 1).connect, b'\0same')]
    a, b = tcp(); v4 = struct.pack('HHI8x', 2, 0, 0); u = b'\x01\0x\0'; six = [socket.socket(10, t) for t in (1, 2)]; o += [sc(42, a.fileno(), u, 4), sc(42, socket.socket().fileno(), u, 4), [sc(49, x.fileno(), v4 + b'\0' * k, 16 + k) for x in six for k in (0, 12)]]
    n = socket.socket(); return o, sc(45, n.fileno(), st, 1, 1, 0, 0), sc(45, n.fileno(), st, 1, 0, 0, 0)
T('names of sockets', names_)
def shut():
    a, b = tcp(); b.shutdown(2); R = lambda s, *f: sc(45, s.fileno(), st, 99, 0x40, 0, 0); W = lambda s: sc(44, s.fileno(), b'abc', 3, 0x40, 0, 0); o = [R(a), W(a)]; time.sleep(.2); o += [R(b), W(a), R(a), R(b)]
    for typ in (2, 5, 1): a, b = socket.socketpair(1, typ); a.shutdown(0); o += [R(a)]; a.shutdown(1); b.close(); o += [W(a)]
    n = [ctypes.c_int(k) for k in (0, 1, 2, 3, 4)]; s = socket.socket(); s.setsockopt(0, 1, 8); ctypes.memset(st, 0, 9); return o, [(sc(55, s.fileno(), 0, k, st, ctypes.byref(x)), x.value, st.raw[0]) for k in (1, 2) for x in n]
T('shut both ways', shut)
def small_things():
    u = socket.socket(2, 2); o = [sc(44, u.fileno(), st, 5, 0, 0, 0), u.getsockname()[0], u.getsockname()[1] != 0]; m = sc(9, 0, 0x10000, 3, 0x22, -1, 0); sc(11, m + 0x2000, 0xe000); a = [sc(25, m, 0x4000, 0x1000, 3, m + 0x8000) == m + 0x8000]; m = sc(9, 0, 0x10000, 3, 0x22, -1, 0); sc(11, m + 0x2000, 0xe000); a += [sc(25, m, 0x1000, 0x1000, 5, m + 0x9000) == m + 0x9000, sc(25, m, 0x1000, 0x1000, 5, m + 0x9000) != m + 0x9000]
    x, y = socket.socketpair(); y.send(b'abc'); f = sc(2, b'.', 0x410002, 0o600); e = sc(290, 5, 0); p = select.poll(); p.register(e, 0x7fff); open('u', 'w').write('x' * 9000)
    l = []
    for back in (0, 1): i, j = socket.socketpair(1, 2); i.send(b'one'); j.send(b'two') if back else 0; l += [sc(42, i.fileno(), b'\0\0', 2), sc(45, j.fileno(), st, 9, 0x40, 0, 0), sc(45, j.fileno(), st, 9, 0x40, 0, 0)]
    return o, a, l, sc(45, x.fileno(), st, 9, 0x2040, 0, 0), sc(45, u.fileno(), st, 9, 0x2040, 0, 0), hex(sc(72, f, 3)), hex(p.poll(0)[0][1])
T('small things', small_things)
def twins(): # who else says that there is something, or room
    lo(); a, b = socket.socketpair(); b.send(b'x'); t, u = tcp(); u.send(b'x'); d = socket.socket(2, 2); r, w = os.pipe(); r2, w2 = os.pipe(); os.write(w2, b'x'); e1 = sc(290, 3, 0); tm = sc(283, 1, 0); sc(286, tm, 0, struct.pack('4Q', 0, 0, 0, 1), 0)
    i = sc(294, 0); sc(254, i, b'.', 0x100); open('told', 'w').close(); k = os.fork()
    if k == 0: os._exit(0)
    time.sleep(.3); q = sc(434, k, 0); ep = select.epoll(); ep.register(r2, 1); o = {}
    for n, f in dict(near=a.fileno(), tcp=t.fileno(), udp=d.fileno(), r=r2, w=w, count=e1, timer=tm, ears=i, pid=q, epoll=ep.fileno(), null=os.open('/dev/null', 2), file=os.open('f', 2)).items():
        p = select.poll(); p.register(f, 0x7fff); v = [hex(x[1]) for x in p.poll(0)]
        for ev in (0x40, 0x100, 0x200, 0x80, 0x47df):
            g = select.epoll()
            try: g.register(f, ev); v += [hex(x[1]) for x in g.poll(.05)] or ['-']
            except OSError as x: v += [errno.errorcode[x.errno]]
        o[n] = ' '.join(v)
    return o
T('the twins of ready', twins)

# lengths and places at the edge
def edges():
    m = sc(9, 0, 0x2000, 3, 0x22, -1, 0); sc(11, m + 0x1000, 0x1000); f = big(); n = os.open('/dev/null', 2); z = os.open('/dev/zero', 2); g = os.open('g2', 0x42, 0o600); H = 0x7fffffffffffffff
    a = [sc(17, f, m + 0xff0, k, p) for k, p in ((100, 0), (10000, 5), (64, 0xfff))]
    b = [sc(k, 0x10000, L(-1), 4) for k in (149, 150, 26, 28)], sc(7, L(-1), 0, 0), sc(7, 1, 0, 0), sc(10, 0x10000, 0, 0x10), sc(28, 0x10000, L(-4096), 4)
    V = lambda *v: struct.pack('QQ' * len(v), *[x for y in v for x in y]); v = V((A(st), H), (A(st), 5))
    d = [sc(k, x, v, c_) for k, x, c_ in ((20, g, 2), (19, g, 2))], sc(1, g, st, L(H)), [sc(8, x, 5, 4) for x in (n, z)], [sc(18, x, st, 100, L(H)) for x in (n, z)]
    q = ctypes.c_uint64(2**64 - 1); r = ctypes.byref(q); e = [sc(326, f, 0, g, r, 512, 0), sc(326, f, r, g, 0, 512, 0), sc(326, f, 0, g, r, 0, 0), sc(326, f, r, g, 0, 0, 0)]; q.value = 5; e += [sc(326, f, r, g, 0, L(-1), 0)]; q.value = 2**64 - 5000; e += [sc(326, f, r, g, 0, 10, 0)]
    return a, b, d, e, os.path.getsize('g2')
T('edges', edges)
def telling(): # O_ASYNC, and what cannot tell
    f = big(); r, w = os.pipe(); s = socket.socket(); x = (f, r, s.fileno(), os.open('/dev/null', 2), sc(290, 0, 0), sc(283, 1, 0)); on = ctypes.c_int(1); a = [sc(72, y, 4, 0x2000) for y in x], [sc(72, y, 3) & 0x2000 for y in x]
    return a, [sc(16, y, 0x5452, ctypes.byref(on)) for y in x], sc(16, f, 0x40049409, 999)
T('who can tell', telling)
T('memory that may be locked', lambda: __import__('resource').getrlimit(8))
def late_timer():
    f = sc(283, 1, 0); o = []
    for every in (0, 3600): sc(286, f, 0, struct.pack('4Q', every, 0, 0, 1000000), 0); time.sleep(.1); sc(287, f, st); v = struct.unpack('4Q', st.raw[:32]); o.append((v[:2], v[2] > 3590, v[3] > 1))
    return o, [hex(sc(72, os.open('.', k), 3)) for k in (0, 0x10000, 0x400)]
T('a timer that has rung', late_timer)
def first_fault(): # two things are wrong: which one is told
    r, w = os.pipe(); f = big(); g = os.open('g3', 0x42, 0o600); p = ctypes.c_uint64(0); os.lseek(f, 1 << 40, 0); e = os.fork()
    if e == 0: time.sleep(1); os._exit(0)
    V = struct.pack('QQ', A(st), 8); a = [sc(286, 99, 4, struct.pack('4Q', 0, 0, 0, 0), 0), sc(109, e, -1), sc(109, 999999, -1), sc(247, 3, 99, st, 0, 0), sc(247, 3, 99, st, 4, 0), sc(77, 99, L(-1))]
    b = [sc(275, w, ctypes.byref(p), r, 0, 9, 0), sc(275, w, 0, r, 0, 9, 0), sc(40, g, w, ctypes.byref(p), 9), sc(40, r, r, ctypes.byref(p), 9), sc(40, r, f, 0, 9), sc(327, w, V, 1, 5, 0, 4), sc(327, w, V, 1, L(-1), 0, 4)]
    d = [sc(259, -100, b'x', 0o40755, 0), sc(259, -100, b'x', 0o120755, 0), sc(72, f, 1033, 99), sc(72, g, 1033, 99), sc(8, f, L(0x7ffffffffffff000), 1), sc(2, b'.', 2, 0), sc(2, b'.', 0x201, 0), [sc(53, k, t, q, st) for k in (2, 10) for t in (1, 4, 5) for q in (0, 99, -1)], sc(41, 2, 1, -1), sc(41, 2, 1, 999)]; os.waitpid(e, 0)
    def user(): os.chmod('.', 0o755); os.setresgid(9, 9, 9); os.setresuid(9, 9, 9); return sc(2, b'.', 2, 0), sc(2, b'.', 0x201, 0)
    return a, b, d, child(user)
T('the first fault', first_fault)

# memory moved: what would fail changes nothing first, and lengths go round as they do on Linux
def moved():
    P = 4096; m = sc(9, 0, 32 * P, 3, 0x22, -1, 0); c.memset(L(m), 65, 32 * P); at = lambda k: ctypes.string_at(m + k * P, 1); sh = sc(9, 0, 4 * P, 3, 0x21, -1, 0); c.memset(L(sh), 66, P)
    sc(10, m + 8 * P, P, 1); a = [sc(25, m, 2 * P, 2 * P, 5, m + P), sc(25, m, 2 * P, 2 * P, 5, m + 1), sc(25, m + 7 * P, 2 * P, 2 * P, 5, m + 20 * P), at(0), at(1), at(7)]
    d = sc(25, sh, -1, 2 * P, 3, m + 24 * P) == m + 24 * P, at(24), at(26); sc(11, m + 30 * P, P)
    return a, d, sc(25, m + 30 * P, -1, P, 0, 0), sc(25, m, -1, P, 0, 0), sc(25, m, P, -1, 1, 0), sc(9, 0, -1, 3, 0x22, -1, 0)
T('memory moved', moved)
def sure(): # what a mapping must know, or be refused
    f = os.open('sync', 0x42, 0o600); os.write(f, b'x' * 4096); r, w = os.pipe(); return [sc(9, 0, 4096, 3, k, f, 0) if isinstance(sc(9, 0, 4096, 3, k, f, 0), str) else 'ok' for k in (3, 0x80003, 0x4003, 1)], sc(9, 0x20000000, 4096, 3, 0x100013, f, 0), sc(9, 0, 4096, 1, 1, w, 0), sc(9, 0, 4096, 1, 1, r, 0), sc(9, 0, 4096, 3, 1, r, 0)
T('mappings that must be sure', sure)
def shared_word(): # FUTEX_WAKE_OP looks at both words before it changes the second
    v = ctypes.c_uint32(7); m = sc(9, 0, 4096, 0, 0x22, -1, 0); return [(sc(202, a, op, 1, 1, ctypes.byref(v), 0x01001001), v.value) for a, op in ((m, 5), (-4096, 5), (-4096, 0x85), (A(st), 5))]
T('a wake with a change', shared_word)
def turned_user(): # another user for files alone: nobody may look into it any more
    a = sc(157, 3); sc(122, 1000); b = sc(157, 3); sc(157, 4, 1); sc(122, 1000); d = sc(157, 3); sc(123, 1000); return a, b, d, sc(157, 3)
T('dumpable', lambda: child(turned_user))
def elder(): # an elder that takes over children is told of those that ended before, too
    got = []; sc(157, 36, 1); signal.pthread_sigmask(signal.SIG_BLOCK, [17]); r, w = os.pipe(); a = os.fork()
    if a == 0:
        b = sc(56, 0, 0, 0, 0, 0)
        if b == 0: os._exit(3)
        os.write(w, struct.pack('i', b)); time.sleep(.3); os._exit(4)
    b = struct.unpack('i', os.read(r, 4))[0]; time.sleep(.8); x = signal.sigtimedwait([17], 2); return x.si_pid == b, x.si_status, sorted(os.waitstatus_to_exitcode(os.wait()[1]) for _ in range(2))
T('taken over', lambda: child(elder))
def peers():
    s, t = socket.socketpair(); a = t.getpeername(); s.bind('\0fz-late'); b = t.getpeername(); u = socket.socket(); u.setblocking(False); l = socket.socket(); l.bind(('127.0.0.1', 0)); q = l.getsockname(); l.close(); e = u.connect_ex(q); time.sleep(.2)
    return a, b, errno.errorcode[e], [sc(45, u.fileno(), st, 9, 0, 0, 0) for _ in range(3)], sc(44, u.fileno(), st, 1, 0x4000, 0, 0), socket.socket().getsockname()[1]
T('names and ends of sockets', peers)
def beyond(): # without a wait: nothing to come is no reason to refuse
    r, w = os.pipe(); s = socket.socket(); q = select.epoll(); x = os.open('/dev/null', 2); z = os.open('/dev/zero', 0); V = struct.pack('QQ', A(st), 8); magic = []
    for h in (r, s.fileno(), q.fileno()): magic.append((sc(138, h, st), hex(struct.unpack('Q', st.raw[:8])[0])))
    return [sc(327, h, V, 1, L(-1), 0, 8) for h in (x, z, r)], magic, sc(5, -100, st), sc(262, -100, b'', st, 0x1000)
T('without a wait', beyond)
def said_first():
    r, w = os.pipe(); f = os.open('g4', 0x42, 0o600); k = struct.pack('4Q', 0, 1 << 40, 0, 0); s = socket.socket()
    return sc(286, 999, 0, k, 0), sc(232, 999, st, 0, 0), sc(232, 999, st, 1, 0), sc(254, 999, b'.', 0), sc(109, -5, 0), sc(247, 3, -1, st, 4, 0), sc(76, b'none', -1), sc(45, 999, -1, 9, 0, 0, 0), [sc(16, a, 0x40049409, b) for a, b in ((f, 999), (f, r), (r, w), (s.fileno(), r), (f, os.open('.', 0)), (f, f))], sc(16, f, 0x4020940d, -1)
T('what is said first', said_first)

# a pipe of packets that splice and tee work on as well
def packets():
    D = 0x4800; f = os.open('pk', 0x42, 0o600); os.write(f, b'0123456789'); o = []
    def rd(h, n):
        try: return os.read(h, n)
        except OSError as e: return errno.errorcode[e.errno]
    r, w = os.pipe2(D); x, y = os.pipe2(0x800); os.write(w, b'abc'); os.write(w, b'defgh'); o.append((sc(275, r, 0, y, 0, 2, 2), rd(x, 99), rd(r, 99), rd(r, 99), rd(r, 99)))
    os.write(w, b'abcdef'); o.append((sc(275, r, 0, y, 0, 99, 2), rd(x, 99))); os.write(w, b'z'); o.append((rd(r, 99), rd(r, 99)))
    k = ctypes.c_uint64(0); o.append(sc(275, f, ctypes.byref(k), w, 0, 5, 2)); os.write(w, b'ab'); os.write(w, b'cd'); o.append([rd(r, 3), rd(r, 99), rd(r, 99), rd(r, 99)]) # what came by splice is no packet
    a, b = os.pipe2(D); os.write(w, b'abc'); os.write(w, b'de'); o.append((sc(276, r, b, 99, 2), rd(a, 99), rd(a, 99), rd(r, 2), rd(r, 99), rd(r, 99)))
    os.write(w, bytes(range(200)) * 25); os.write(w, b'end'); o.append((sc(275, r, 0, b, 0, 4500, 2), len(rd(a, 9999)), len(rd(a, 9999)), len(rd(r, 9999)), rd(r, 9), rd(a, 9))); os.close(w); os.close(a); o.append(sc(276, r, b, 9, 0)); return o
T('packets and splice', packets)
def last_places(): # places near the last one, and files in no mount
    n = os.open('/dev/null', 2); f = os.open('g5', 0x42, 0o600); os.write(f, b'x' * 100); k = ctypes.c_uint64((1 << 63) - 4096); q = select.epoll(); m = sc(319, b'm', 0)
    def user(): os.setresgid(9, 9, 9); os.setresuid(9, 9, 9); return sc(72, q.fileno(), 4, 0x40000), sc(72, os.pipe()[0], 4, 0x40000)
    os.lseek(f, 17461, 0); sc(16, f, 0x541b, st); left = struct.unpack('i', st.raw[:4])[0]
    return left, sc(17, n, st, 9, L((1 << 63) - 1)), sc(18, n, st, 9, L((1 << 63) - 1)), sc(40, f, f, ctypes.byref(k), 65536), sc(326, f, 0, m, 0, 9, 0), child(user), sc(20, n, struct.pack('QQ', A(st), (1 << 63) - 1), 1)
T('the last places', last_places)
def more_sockets():
    u = socket.socket(2, 2); a = sc(42, u.fileno(), struct.pack('H14x', 1), 16), u.getsockname()[1] > 0, sc(49, u.fileno(), struct.pack('H14x', 2), 16)
    v = socket.socket(); v.setblocking(False); l = socket.socket(); l.bind(('127.0.0.1', 0)); q = l.getsockname(); b = v.connect_ex(q); time.sleep(.1); b = errno.errorcode[b], sc(50, v.fileno(), 5); l.listen()
    x = socket.create_connection(q); y = l.accept()[0]; x.send(b'hello', 0x8001); time.sleep(.1); p = select.poll(); p.register(y, 1); d = len(p.poll(0)), y.recv(9)
    z = socket.socket(2, 2); e = sc(48, z.fileno(), 2), sc(42, z.fileno(), socket.inet_aton('127.0.0.1') and struct.pack('!BBH4s8x', 2, 0, 9, socket.inet_aton('127.0.0.1')), 16), sc(44, z.fileno(), st, 1, 0x4000, 0, 0)
    s, t = socket.socketpair(); s.setsockopt(1, 16, 1); s.shutdown(0); return a, b, d, e, s.recvmsg(9, 99)[:2], s.recvmsg(0, 99)[:2]
T('more of sockets', more_sockets)
def once_shut(): # a socket that was shut before it had another end, or whose other end was shut both ways
    def say(f):
        try: return f()
        except OSError as e: return errno.errorcode[e.errno]
    def polled(s): p = select.poll(); p.register(s, 0x2fff); return sum(x[1] for x in p.poll(0))
    o = []
    for t in (1, 2):
        for how in (0, 1, 2): s = socket.socket(2, t); s.setblocking(False); o.append((say(lambda: s.shutdown(how)), polled(s), say(lambda: s.recv(5)), say(lambda: s.send(b'a')), say(lambda: s.sendto(b'a', ('127.0.0.1', 9)))))
    l = socket.socket(); l.bind(('127.0.0.1', 0)); l.listen(); a = socket.create_connection(l.getsockname()); b = l.accept()[0]; b.shutdown(2); time.sleep(.1); return o, say(lambda: a.send(b'q')), time.sleep(.1), say(lambda: a.send(b'q')), say(lambda: a.shutdown(2))
T('once shut', once_shut)
def comes_along(): # names, descriptors and words that are easy to miss
    o = []; r = os.pipe()[0]; g = [(1, 1, struct.pack('i', r))]; m = lambda b, *a: (lambda x: (x[0], [(q[0], q[1], len(q[2])) for q in x[1]]))(b.recvmsg(*a))
    a, b = socket.socketpair(); a.sendmsg([b'abc'], g); o.append((m(b, 0, 99), m(b, 9, 99))); a.sendmsg([b'abc'], g); o.append((m(b, 0, 99, 2), m(b, 0, 99, 2), m(b, 1, 99), m(b, 9, 99)))
    for t in (1, 2, 5): a, b = socket.socketpair(1, t); a.send(b'q'); a.bind('\0late%d' % t); o.append(b.recvfrom(5))
    s = socket.socket(); o.append([sc(54, s.fileno(), 0, x, st, 0) for x in (1, 2, 6, 7, 8, 10, 11, 12, 13, 15, 20)]); r, w = os.pipe(); y, z = os.pipe(); o.append((sc(40, w, y, 0, 0), sc(40, w, y, 0, 5)))
    for f in (r, a.fileno()): o.append((sc(260, f, b'', 5, 6, 0x1000), sc(452, f, b'', 0o640, 0x1000), os.fstat(f).st_uid, oct(os.fstat(f).st_mode)))
    clock = [int(x.split('-')[0], 16) for x in open('/proc/self/maps') if '[vvar]' in x][0]; o.append([sc(28, clock, 4096, h) for h in (4, 9, 10, 11, 16, 17, 20, 19)]); return o
T('what comes along', comes_along)
def said_right(): # how much waits, a second view of shared pages, and who gets no signal
    a, b = socket.socketpair(1, 5); a.send(b'q' * 5); a.send(b'w' * 7); sc(16, b.fileno(), 0x541b, st); n = struct.unpack('i', st.raw[:4])[0]
    m = sc(9, 0, 8192, 3, 0x21, -1, 0); r = sc(25, m, 0, 4096, 0), type(sc(25, m, 0, 4096, 1)), sc(25, m, L(-1), 4096, 0)
    def quiet():
        signal.signal(signal.SIGPIPE, signal.SIG_DFL); u = socket.socket(2, 2); sc(48, u.fileno(), 1); return sc(44, u.fileno(), st, 1, 0, struct.pack('!BBH4s8x', 2, 0, 9, socket.inet_aton('127.0.0.1')), 16)
    v = socket.socket(); sc(48, v.fileno(), 0); v.listen(); return n, r, child(quiet), sc(45, v.fileno(), st, 9, 0x40, 0, 0)
T('said right', said_right)
def cut_away(): # a file that gets shorter takes its pages from maps of one's own, too, but a hole does not
    def look(a): p = os.fork(); p or os._exit(ctypes.c_ubyte.from_address(a).value); s = os.waitpid(p, 0)[1]; return s >> 8 if s & 127 == 0 else -(s & 127)
    o = []
    for flags, how in ((2, 1), (2, 0), (0x2002, 0), (0x8002, 0), (1, 1)):
        f = os.open('cut', 0x242, 0o600); os.write(f, b'\7' * 12288); m = sc(9, 0, 16384, 3, flags, f, 0); how and ctypes.memset(m + 4096, 9, 8192)
        h = sc(285, f, 3, 0, 4096); x = [look(m + i * 4096) for i in range(4)]; os.ftruncate(f, 4097); y = [look(m + i * 4096) for i in range(4)]; os.ftruncate(f, 12288); o.append((h, x, y, [look(m + i * 4096) for i in range(4)], ctypes.string_at(m + 4096, 2))); os.close(f); sc(11, m, 16384)
    return o
T('cut away', cut_away)
def number_nowhere(): # clone with a place for the child's number that cannot be written
    p = sc(56, 0x100011, 0, 8, 0, 0)
    if p == 0: os._exit(7)
    if not isinstance(p, int): return p
    q, s = os.waitpid(p, 0); return q == p, s >> 8
T('a number for nowhere', number_nowhere)
