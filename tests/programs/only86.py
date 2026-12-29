# calls and shapes only x86 has
import ctypes, os, struct, errno, signal, mmap, time, tempfile
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long
def sc(n, *a):
    ctypes.set_errno(0); r = c.syscall(L(n), *[L(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
S = ctypes.create_string_buffer
def T(name, f):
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
def dents():
    for n in ('a', 'bb', 'ccccccccc'): open(n, 'w').close()
    os.mkdir('d'); os.symlink('a', 'l'); f = os.open('.', os.O_RDONLY); b = S(4096); n = sc(78, f, b, 4096); o = []; i = 0
    while i < n:
        k = struct.unpack('H', b.raw[i+16:i+18])[0]; o.append((b.raw[i+18:i+k].split(b'\0')[0], b.raw[i+k-1], k)); i += k
    return sorted(o), sc(78, f, b, 4096), sc(78, 99, b, 4096), sc(78, os.open('a', 0), b, 4096)
T('old folder lists', dents)
def times():
    open('t', 'w').close(); s = lambda: (os.stat('t').st_atime, os.stat('t').st_mtime)
    return sc(132, b't', struct.pack('qq', 5, 9)), s(), sc(235, b't', struct.pack('4q', 7, 500000, 8, 250000)), s(), sc(261, -100, b't', struct.pack('4q', 1, 0, 2, 999999)), s(), sc(235, b't', struct.pack('4q', 1, 1000000, 2, 0)), sc(132, b'none', 0), sc(132, b't', 0), abs(s()[0] - time.time()) < 5, abs(sc(201, 0) - time.time()) < 3
T('old ways to set times', times)
def waits():
    r, w = os.pipe(); o = [sc(7, struct.pack('iHH', r, 1, 0), 1, 0), sc(23, r + 1, S(struct.pack('Q', 1 << r), 128), 0, 0, S(struct.pack('qq', 0, 1000)))]; os.write(w, b'x'); b = S(struct.pack('iHH', r, 1, 0)); o += [sc(7, b, 1, 1000), b.raw[6]]
    e = sc(213, 5); o += [sc(233, e, 1, r, struct.pack('<IQ', 1, 0x1122334455667788)), sc(213, 0)]; v = S(24); o += [sc(232, e, v, 2, 100), v.raw[:12]]; signal.signal(14, lambda *a: None); o += [sc(37, 100), 98 < sc(37, 0) <= 100]; signal.signal(14, signal.SIG_DFL); return o
T('old ways to wait', waits)
def files():
    o = [sc(85, b'new', 0o600), sc(83, b'dir', 0o700), sc(82, b'new', b'n2'), sc(86, b'n2', b'n3'), sc(88, b'n2', b's'), sc(90, b'n3', 0o640), oct(os.stat('n2').st_mode), sc(21, b'n2', 4), sc(21, b'zz', 0), sc(87, b'n3'), sc(84, b'dir'), sc(87, b'zz')]; b = S(9); f = os.open('n2', os.O_RDWR | os.O_NOFOLLOW | os.O_CLOEXEC); return o[1:], sc(89, b's', b, 9), b.raw[:2], sc(33, f, f), sc(33, 99, 5), hex(sc(72, f, 3, 0)), sc(72, f, 4, 0x4800), hex(sc(72, f, 3, 0)), open(f'/proc/self/fdinfo/{f}').read().split('\n')[1], sc(2, b's', 0x20000), sc(2, b'n2', 0x10000), sc(133, b'fifo', 0o10600, 0), sc(136, os.stat('.').st_dev, S(32)) == 0
T('old ways with files', files)
def own():
    v = S(8); o = [sc(158, 0x1003, v), sc(158, 0x1004, v), sc(158, 0x1001, 4096), sc(158, 0x1004, v), v.raw, sc(158, 0x1001, 0), sc(158, 0x1001, 1 << 63), sc(158, 0x1011, 0), sc(158, 0x9999, 0), sc(154, 0, S(64), 64), sc(154, 1, S(4), 4), sc(154, 9, 0, 0), sc(172, 4), sc(172, 0), sc(173, 0, 0, 1), sc(173, 65536, 1, 1), sc(173, 1, 1, 0)]; return o
T('segments and ports', own)
T('gone calls', lambda: [sc(n, 0, 0, 0, 0) for n in (156, 174, 177, 178, 180, 181, 182, 183, 184, 185, 205, 211, 214, 215, 236, 400, 423, 500, 9999)])
def sem():
    import stat; s = sc(64, 0, 3, 0o1600); b = S(b'\xee' * 160, 160); o = [sc(66, s, 0, 2, b), struct.unpack('Q', b.raw[80:88])[0], b.raw[104:110], b.raw[20:22]]; sc(66, s, 0, 0, 0); return o
T('semaphores', sem)
T('switches', lambda: [sc(157, n, a, b, 0, 0) for n, a, b in ((53, 0, 4), (55, 0, 0), (55, 1, 0), (56, 0, 0), (50, 0, 0), (51, 0, 0), (54, 0, 0), (26, 3, 0), (25, 0, 0))])
class SI(ctypes.Structure): _fields_ = [('no', ctypes.c_int), ('err', ctypes.c_int), ('code', ctypes.c_int), ('pad', ctypes.c_int), ('addr', ctypes.c_ulong), ('nr', ctypes.c_int), ('arch', ctypes.c_uint)]
def sud():
    code = mmap.mmap(-1, 4096, prot=7); base = ctypes.addressof(ctypes.c_char.from_buffer(code)); sel = S(8); at = ctypes.addressof(sel)
    code[:8] = bytes([0xb8, 39, 0, 0, 0, 15, 5, 0xc3]); f = ctypes.CFUNCTYPE(L)(base); got = []
    code[64:73] = bytes([0xb8, 15, 0, 0, 0, 15, 5, 0xcc, 0xcc]) # the way back, itself allowed only while the byte says so
    H = ctypes.CFUNCTYPE(None, ctypes.c_int, ctypes.POINTER(SI), ctypes.c_void_p)
    def h(n, i, u): sel[0] = b'\0'; got.append((n, i[0].code, i[0].addr - base, i[0].nr, hex(i[0].arch)))
    hh = H(h); sa = struct.pack('QQQQ', ctypes.cast(hh, ctypes.c_void_p).value, 0x04000004, base + 64, 0); o = [sc(13, 31, sa, 0, 8), sc(157, 59, 2, 0, 0, 0) and 0, sc(157, 59, 0, 1, 0, 0), sc(157, 59, 1, 5, 0, 0), sc(157, 59, 1, 0, 0, at)]
    sel[0] = b'\1'; r = f(); o += [r, got[:], f() == os.getpid(), sc(157, 59, 0, 0, 0, 0)]; sel[0] = b'\1'; o.append(f() == os.getpid()); return o
T('calls sent back', lambda: child(sud))
T('sent back, bad byte', lambda: child(lambda: (sc(157, 59, 1, 0, 0, ctypes.addressof(S(b'\7'))), os.getpid()))[1])
def sig():
    # what a handler sees of the machine
    code = mmap.mmap(-1, 4096, prot=7); base = ctypes.addressof(ctypes.c_char.from_buffer(code)); o = []; H = ctypes.CFUNCTYPE(None, ctypes.c_int, ctypes.POINTER(SI), ctypes.c_void_p)
    def h(n, i, u):
        g = lambda k: struct.unpack('Q', ctypes.string_at(u + 40 + k * 8, 8))[0]; o.append((n, i[0].code, i[0].addr - base if n in (4, 8) or i[0].addr > 1 << 32 else i[0].addr, g(16) - base, hex(g(18)), g(20), hex(g(19)), g(22) if n == 11 and i[0].code != 128 else '')); ctypes.memmove(u + 40 + 128, struct.pack('QQ', base + 100, g(17) & ~0x100), 16)
    hh = H(h); c.sigaction.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p]; sa = struct.pack('Q', ctypes.cast(hh, ctypes.c_void_p).value) + bytes(128) + struct.pack('QQ', 4, 0); [c.sigaction(n, sa, None) for n in (4, 5, 7, 8, 11)]; code[100] = 0xc3
    for b in (b'\x0f\x0b', b'\xcc', b'\xf4', b'\x31\xc9\xf7\xf1', b'\xa1' + struct.pack('Q', 0x1000), b'\xa1' + struct.pack('Q', 1 << 63), b'\xcd\x80\xc3', b'\xf1', b'\x9c\x81\x0c\x24\x00\x01\x00\x00\x9d\x90\x90'):
        if b[:2] == b'\xcd\x80': continue
        code[:len(b)] = b; ctypes.CFUNCTYPE(L)(base)()
    return o
T('a probe call out of place', lambda: child(lambda: sc(335))[1])
T('faults', lambda: child(sig))
def ldt():
    d = lambda i, base, lim, fl: struct.pack('4I', i, base, lim, fl); r = lambda v: v - (1 << 32) if isinstance(v, int) and v >> 31 else v; b = S(b'\7' * 64, 64); w = lambda fn, x, n=16: r(sc(154, fn, x, n)); o = [r(sc(154, 0, b, 64)), b.raw[0]]
    m = mmap.mmap(-1, 4096, flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS | 0x40, prot=7); base = ctypes.addressof(ctypes.c_char.from_buffer(m)); m[8:16] = b'segment!'
    o += [w(17, d(0, base, 4095, 1)), w(17, d(3, 0x12345678, 0xfffff, 0x51)), w(1, d(1, 1, 1, 0x71)), w(17, d(9000, 0, 0, 1)), w(17, d(2, 0, 0, 7)), w(17, d(2, 0, 0, 0x28)), w(17, None), w(17, d(0, 0, 0, 1), 8), r(sc(154, 0, b, 64)), b.raw[8:].hex()]
    # mov eax, 7 (entry 0 of the table); mov fs, ax; mov rax, fs:[8]; the old fs base comes back at the end
    m[100:140] = bytes([0x53, 0xf3, 0x48, 0x0f, 0xae, 0xc3, 0xb8, 7, 0, 0, 0, 0x8e, 0xe0, 0x64, 0x48, 0x8b, 4, 0x25, 8, 0, 0, 0, 0x31, 0xc9, 0x8e, 0xe1, 0xf3, 0x48, 0x0f, 0xae, 0xd3, 0x5b, 0xc3]) + bytes(7)
    f = ctypes.CFUNCTYPE(L)(base + 100); o.append(f().to_bytes(8, 'little')); r2, w2 = os.pipe(); p = os.fork()
    if p == 0: v = f(); sc(154, 17, d(0, base + 8, 4095, 1), 16); os.write(w2, v.to_bytes(8, 'little') + f().to_bytes(8, 'little', signed=True)); os._exit(0)
    os.waitpid(p, 0); o += [os.read(r2, 16)[:8], f().to_bytes(8, 'little')]; got = []; t = threading.Thread(target=lambda: got.append(f().to_bytes(8, 'little'))); t.start(); t.join(); o += got
    # a selector that is loaded stays through calls and turns, and the table outlives neither exec nor a clearing
    m[200:240] = bytes([0xb8, 0x1f, 0, 0, 0, 0x8e, 0xe8, 0xb8, 39, 0, 0, 0, 0x0f, 5, 0x31, 0xc0, 0x8c, 0xe8, 0x31, 0xc9, 0x8e, 0xe9, 0xc3]) + bytes(17); g = ctypes.CFUNCTYPE(L)(base + 200); o.append(g())
    o.append(os.popen("python3 -c 'import ctypes; print(ctypes.CDLL(None).syscall(154, 0, bytes(64), 64))'").read()); return o
import threading, warnings; warnings.simplefilter('ignore')
T('own segments', lambda: child(ldt))
def ports():
    m = mmap.mmap(-1, 4096, prot=7); base = ctypes.addressof(ctypes.c_char.from_buffer(m)); m[:7] = bytes([0x89, 0xfa, 0x31, 0xc0, 0xec, 0xc3, 0x90]); f = ctypes.CFUNCTYPE(L, ctypes.c_int)(base)
    dies = lambda p: child(lambda: f(p) >= 0)[1]; o = [dies(0x80), sc(173, 0x80, 2, 1), f(0x80) >= 0, dies(0x82), child(lambda: f(0x81) >= 0), sc(173, 0x80, 1, 0), dies(0x80), f(0x81) >= 0, sc(173, 0x81, 1, 0), dies(0x81), sc(173, 0x81, 9, 0)]
    o += [sc(172, 1), dies(0x80), sc(172, 3), f(0x80) >= 0, sc(172, 3), child(lambda: (f(0x71) >= 0, sc(172, 0), sc(172, 3)))]
    m[16:18] = b'\xfa\xc3'; o += [child(ctypes.CFUNCTYPE(None)(base + 16))[1], sc(172, 0), dies(0x80), sc(172, 7), sc(173, 0, 65536, 1), f(0x3fd) >= 0, sc(173, 0, 65536, 0), sc(173, 65535, 2, 1), sc(173, 0, 1 << 32, 1)]
    c.prctl(8, 0); u = S(struct.pack('II', 0x20080522, 0)); o += [c.capset(u, bytes(24)), sc(172, 3), sc(173, 0x80, 1, 1), sc(173, 0x80, 1, 0)]; return o
T('ports', lambda: child(ports))
def watch():
    P = lambda *a: sc(101, *a); m = mmap.mmap(-1, 4096); at = ctypes.addressof(ctypes.c_char.from_buffer(m)); code = mmap.mmap(-1, 4096, prot=7); base = ctypes.addressof(ctypes.c_char.from_buffer(code)); code[:9] = bytes([0x48, 0x8b, 7, 0x48, 0x89, 6, 0x90, 0xc3, 0x90]); f = ctypes.CFUNCTYPE(L, L, L)(base)
    p = os.fork()
    if p == 0:
        P(0, 0, 0, 0); os.kill(os.getpid(), 19)
        for i in range(3): f(at, at + 8)
        t = threading.Thread(target=lambda: f(at, at + 8)); t.start(); t.join(); q = os.fork()
        if q == 0: f(at, at + 8); os._exit(3)
        os._exit(os.waitpid(q, 0)[1] >> 8)
    U = lambda k: 848 + 8 * k; v = S(8)
    def peek(a): r = P(3, p, a, v); return struct.unpack('Q', v.raw)[0] if r == 0 else r
    def wait():
        s = os.waitpid(p, 0)[1]
        if not os.WIFSTOPPED(s): return s
        b = S(128); P(0x4202, p, 0, b); i = struct.unpack('iii', b.raw[:12]); return s >> 8, i[2], struct.unpack('Q', b.raw[16:24])[0] - base if i[2] in (2, 4) else '', peek(128) - base if i[2] in (2, 4) else '', hex(peek(U(6))), hex(peek(144) & 0x10100)
    o = [wait()[0], [hex(peek(U(k))) for k in range(8)], P(6, p, U(0), at), P(6, p, U(0), at + 1), P(6, p, U(4), 1), P(6, p, U(5), 0), P(6, p, U(7), 0x20001), P(6, p, U(7), 0xd0001), P(6, p, U(7), 0x30001), P(6, p, U(7), 0x40001), hex(peek(U(7))), P(6, p, U(0), at + 1), P(6, p, U(0), at), P(6, p, U(7), 0x30001 | 0xc0000)]
    go = lambda n=7: (P(n, p, 0, 0), wait())[1]; o += [hex(peek(U(7))), go(), go(9)]
    o += [P(6, p, U(1), at + 8), P(6, p, U(0), base + 7), P(6, p, U(7), 0), P(6, p, U(7), 0xd00005), P(6, p, U(7), 0xd00000), P(6, p, U(0), base + 7), P(6, p, U(7), 0xd00005), go(), go(), go(9), P(6, p, U(6), 0), hex(peek(U(6))), P(6, p, U(7), 0), hex(peek(U(7))), peek(U(1)) == at + 8, go()]; return o
T('watched addresses', lambda: child(watch))

def noclock():
    m = mmap.mmap(-1, 4096, prot=7); m[:3] = b'\x0f\x31\xc3'; f = ctypes.CFUNCTYPE(ctypes.c_int)(ctypes.addressof(ctypes.c_char.from_buffer(m))); v = S(4); g = lambda: (sc(157, 25, v), v.raw[0])[1]; dies = lambda: child(lambda: f() != 0)[1]
    o = [g(), dies(), sc(157, 26, 2), g(), dies(), child(g), sc(157, 26, 1), g(), dies(), sc(157, 26, 2)]; p = os.fork()
    if p == 0: os.execvp('python3', ['python3', '-c', 'import os, ctypes; c = ctypes.CDLL(None); v = bytes(4); c.syscall(157, 25, v); os._exit(v[0])'])
    o.append(os.waitpid(p, 0)[1] >> 0); return o
T('the clock forbidden', lambda: child(noclock))

def low():
    M = 1 << 20; mm = lambda h, n, fl=0x62, pr=3: sc(9, h, n, pr, fl, -1, 0); isin = lambda v: v if isinstance(v, str) else 1 << 30 <= v < 1 << 31; a = mm(0, M); o = [isin(a), isin(mm(0, M, 0x61)), isin(mm(0, M, 0x63)), mm(0x20000000, M) == 0x20000000, isin(mm(0x20000000, M)), isin(mm(1 << 32, M)), isin(mm((1 << 31) - 4096, M)), mm(0, (1 << 31) + 4096), mm(0, 3 << 29)]
    b = mm(0, 512 * M, pr=0); o += [isin(b), mm(0, 768 * M, pr=0), sc(11, b, 512 * M), isin(mm(0, 768 * M, pr=0)), mm(0x30000000, 4096, 0x72) == 0x30000000]; return o
T('memory below 2 GB', lambda: child(low))

def boxed():
    r, w = os.pipe(); u, g = os.getuid(), os.getgid(); p = sc(56, 0x30000000 | 17, 0, 0, 0, 0)
    if p == 0:
        def go():
            time.sleep(.2); open('/proc/self/setgroups', 'w').write('deny'); open('/proc/self/uid_map', 'w').write(f'5 {u} 1'); open('/proc/self/gid_map', 'w').write(f'7 {g} 1'); open('bx', 'w').close(); o = [os.getpid(), sc(39), sc(102), sc(104), sc(107), sc(108), sc(111)]
            for n in (57, 58):
                q = sc(n)
                if q == 0: sc(60, 3)
                o += [q, sc(61, q, 0, 0, 0)]
            b = S(256); o += [sc(92, b'bx', 5, 7), sc(92, b'bx', 0, 0), sc(94, b'bx', 5, -1), sc(93, os.open('bx', 0), -1, 7)]; o += [(sc(n, a, b), struct.unpack('II', b.raw[28:36])) for n, a in ((4, b'bx'), (6, b'bx'), (5, os.open('bx', 0)))]; return o + [sc(109, 0, 0), sc(121, 1), sc(62, 1, 0), sc(62, 4000, 0), sc(105, 5), sc(105, 0)]
        try: x = repr(go())
        except BaseException as e: x = repr(e)
        os.write(w, x.encode()); os._exit(0)
    os.close(w); x = os.read(r, 9999).decode(); os.waitpid(p, 0); return x
import time
T('old calls in spaces of their own', boxed)
def appending():
    open('ap1', 'w').write('hello'); open('ap2', 'w').write('12345678'); i = os.open('ap1', 0); o = os.open('ap2', os.O_WRONLY | os.O_APPEND); r, w = os.pipe(); os.write(w, b'zz')
    a = [sc(326, i, 0, o, 0, 5, 0), sc(40, o, i, 0, 5), sc(275, r, 0, o, 0, 2, 0), os.system('cat ap1 >> ap2'), open('ap2').read()]; o = os.open('ap2', 1); return a + [sc(326, i, 0, o, 0, 5, 0), open('ap2').read()]
T('adding to the end', appending)
def clocks():
    t = lambda s, n: struct.pack('qq', s, n)
    return [sc(227, 0, ctypes.create_string_buffer(t(s, n), 16), 0, 0, 0, 0) for s, n in ((8277292036, 0), (1 << 62, 0), (-1, 0), (0, 0), (0, 1000000000))] + [sc(164, ctypes.create_string_buffer(t(5, 1000000), 16), 0, 0, 0, 0, 0)]
T('times the clock is not set to', clocks)

# things that happen by themselves while another processor watches the clock: the old alarm in a program that only computes, and sleeps after the clock was set
def alone():
    import signal, time
    rang = []; signal.signal(14, lambda *a: rang.append(1)); q = os.fork()
    if q == 0: time.sleep(1000); os._exit(0)
    def busy(s):
        end = time.monotonic() + s
        while time.monotonic() < end and not rang: pass
    o = []; busy(.5)
    for i in range(2): rang.clear(); t = time.monotonic(); sc(37, 1); busy(6); o.append((len(rang), time.monotonic() - t < 4))
    rang.clear()
    for d in (36000, -36000):
        for i in range(2):
            busy(.4); r = S(16); sc(228, 0, r); a, b = struct.unpack('qq', r.raw); x = S(struct.pack('qq', a + d // 2, b)); o.append(sc(227, 0, x)); t = time.monotonic()
            for k in range(3): time.sleep(.1)
            o.append(time.monotonic() - t < 4)
    os.kill(q, 9); os.waitpid(q, 0); return o
T('by itself', lambda: child(alone))
