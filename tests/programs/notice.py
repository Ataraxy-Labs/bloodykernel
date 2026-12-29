# fanotify and userfaultfd. Prints the same on Linux and on Bloody Kernel.
import warnings; warnings.simplefilter('ignore')
import ctypes, os, struct, errno, signal, time, mmap, tempfile, sys, threading, select, fcntl
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def miss(n): import sys; sys.stderr.write(f"NO NUMBER {n}\n"); return n+100000
def sc(n, *a):
    ctypes.set_errno(0); r = c.syscall(L(M86[n] if n in M86 else miss(n)), *[L(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
S = ctypes.create_string_buffer
def T(name, f):
    try: print(name, f(), flush=True)
    except BaseException as e: print(name, 'raised', repr(e), flush=True)
os.chdir(tempfile.mkdtemp())
def E(f, *a, **k):
    try: r = f(*a, **k); return 'ok'
    except OSError as e: return errno.errorcode[e.errno]
AT = -100; me = os.getpid()
def init(flags=2, give=0): return sc(262, flags, give)
def mark(f, flags, mask, path, d=AT): return sc(263, f, flags, mask, d, path)
def kid(f):
    p = os.fork()
    if p == 0:
        try: f(); os._exit(0)
        except OSError as e: os._exit(e.errno)
    return p
def ended(p): return os.waitpid(p, 0)[1]
def fid(p): b = S(struct.pack('Ii', 128, 0), 136); return b.raw[:8+struct.unpack('I', b.raw[:4])[0]] if sc(264, AT, p, b, S(4), 0x200) == 0 else None
def whose(h):
    for p in (b'd', b'd/a', b'd/s/a', b'd/m', b'd/n', b'd/s'):
        if fid(p) == h: return p.decode()
    return 'gone'
def events(f, names={}):
    o = []
    try: b = os.read(f, 65536)
    except BlockingIOError: return o
    while b:
        n, v, r, m, mask, fd, pid = struct.unpack('IBBHQii', b[:24]); x = [hex(mask), names.get(pid, pid)]
        if fd >= 0: x.append(os.readlink(f'/proc/self/fd/{fd}').rsplit('/', 1)[-1]); x.append(fcntl.fcntl(fd, 3) & 0xc03); os.close(fd)
        elif mask != 0x4000: x.append(fd)
        i = b[24:n]
        while i:
            k, _, l = struct.unpack('BBH', i[:4]); hb, ht = struct.unpack('Ii', i[12:20]); x.append((k, i[20+hb:l].rstrip(b'\0'), i[4:12] != bytes(8), whose(i[12:20+hb]))); i = i[l:]
        o.append(tuple(x)); b = b[n:]
    return o
def asks():
    f = init(); g = init(6); d = init(0xe02); o = [f > 0, g > 0, d > 0, init(0x8000), init(12), init(0x802), init(0x606), init(0, 3), init(0, 0x40)]
    o += [mark(f, 1, 1, b'none'), mark(f, 1, 0, b'.'), mark(f, 0, 1, b'.'), mark(f, 3, 1, b'.'), mark(f, 1, 1 << 33, b'.'), mark(f, 0x800, 1, b'.'), mark(99, 1, 1, b'.'), mark(0, 1, 1, b'.'), mark(f, 1, 0x100, b'.'), mark(f, 1, 4, b'.'), mark(f, 1, 0x10000, b'.'), mark(g, 1, 0x10000, b'.'), mark(d, 1, 0x100, b'.'), mark(d, 0x11, 0x100, b'.'), mark(f, 2, 1, b'.'), mark(f, 0x11, 1, b'.'), mark(f, 0x12, 1, b'.'), mark(f, 0x12, 1, b'.'), mark(f, 0x80, 0, b'.'), mark(f, 0x82, 1, b'.'), mark(f, 0x111, 1, b'.'), mark(f, 9, 1, b'/etc/passwd'), mark(f, 1, 1, 0, os.open('.', 0)), mark(d, 1, 0x10000000, b'.') if False else 0, mark(f, 1, 0x10000000, b'.'), mark(f, 0x401, 1, b'.'), mark(f, 0x421, 1, b'.'), E(os.write, f, b'x'*8), E(os.write, g, struct.pack('iI', 5, 1)), E(os.write, g, struct.pack('iI', 5, 7)), E(os.write, g, b'x'), E(os.read, f, 10)]
    for x in (f, g, d): os.close(x)
    return o
T('fanotify asks', asks)
os.mkdir('d'); os.mkdir('d/s')
def plain():
    f = init(2, 0); o = [mark(f, 1, 0x3b | 0x08000000, b'd'), events(f)]
    def work():
        with open('d/a', 'w') as x: x.write('hello')
        with open('d/a') as x: x.read()
    p = kid(work); o += [ended(p), events(f, {p: 'kid'})]
    open('d/a').close(); r = select.select([f], [], [], 0)[0] == [f]; o += [r, events(f, {me: 'me'}), select.select([f], [], [], 0)[0]]
    os.listdir('d'); o.append(events(f, {me: 'me'})); mark(f, 1, 0x40000000, b'd'); os.listdir('d'); o.append(events(f, {me: 'me'}))
    o += [mark(f, 0x21, 1, b'd/a'), open('d/a').read(), events(f, {me: 'me'}), E(open('d/a', 'a').write, 'more'), events(f, {me: 'me'}), open('d/a').read(), events(f, {me: 'me'})]
    o += [mark(f, 0x61, 0x20, b'd/a'), open('d/a').read(), events(f, {me: 'me'}), mark(f, 2, 0x3b, b'd'), mark(f, 0x80, 0, b'.'), open('d/a').read(), events(f)]
    os.close(f); return o
T('fanotify events', plain)
def order():
    f = init(2, 2); o = [mark(f, 1, 0x1b, b'd/a')]; x = open('d/a', 'r+'); y = open('d/a'); p = kid(lambda: open('d/a').read()); ended(p); x.write('z'); x.close(); y.close()
    b = os.read(f, 30); o.append((struct.unpack('IBBHQii', b)[4], struct.unpack('IBBHQii', b)[6] == p)); os.close(struct.unpack('IBBHQii', b)[5]); o.append(events(f, {me: 'me', p: 'kid'})); os.close(f); return o
T('fanotify order', order)
def ids(flags):
    def go():
        f = init(2 | flags); o = [mark(f, 1, 0x40000000 | 0x08000000 | 0xfff, b'd')]
        def show(): o.append(events(f, {me: 'me'}))
        open('d/n', 'w').close(); show(); os.mkdir('d/k'); show(); os.rename('d/n', 'd/m'); show(); os.chmod('d/m', 0o600); show(); os.unlink('d/m'); show(); os.rmdir('d/k'); show(); os.listdir('d'); show(); os.chmod('d', 0o755); show()
        mark(f, 1, 0x40000c04, b'd/a'); os.rename('d/a', 'd/s/a'); show(); os.rename('d/s/a', 'd/a'); show(); os.close(f); return o
    return go
for x in (0x200, 0x400, 0xc00, 0xe00): T(f'fanotify ids {x:x}', ids(x))
def handle():
    b = S(struct.pack('Ii', 128, 0), 136); m = S(4); r = sc(264, AT, b'd/a', b, m, 0x200); n, t = struct.unpack('Ii', b.raw[:8]); f = init(0x202); mark(f, 1, 0x20, b'd/a'); open('d/a').close(); e = os.read(f, 4096); os.close(f); z = S(8)
    return r, e[24+12:24+12+8+n] == b.raw[:8+n], sc(264, AT, b'd/a', z, m, 0x200), struct.unpack('I', z.raw[:4])[0] == n, sc(264, AT, b'none', b, m, 0x200)
T('file handles', handle)
def question():
    f = init(6); o = [mark(f, 1, 0x10000 | 0x08000000, b'd'), mark(f, 1, 0x20000, b'd/a')]
    def answer(p, yes, n=1):
        for _ in range(n):
            select.select([f], [], [], 5); e = struct.unpack('IBBHQii', os.read(f, 24)); o.append((hex(e[4]), e[6] == p)); o.append(E(os.write, f, struct.pack('iI', e[5], 1 if yes else 2))); o.append(E(os.write, f, struct.pack('iI', e[5], 1))); os.close(e[5])
        o.append(ended(p))
    p = kid(lambda: os.close(os.open('d/a', 0))); answer(p, True); p = kid(lambda: os.close(os.open('d/a', 0))); answer(p, False)
    p = kid(lambda: os.read(os.open('d/a', 0), 5)); answer(p, True, 2)
    def slow(): signal.signal(14, lambda *a: None); signal.setitimer(0, .05); os.open('d/a', 0)
    p = kid(slow); time.sleep(.15); answer(p, True)
    p = kid(lambda: (os.close(f), os.open('d/a', 0))); time.sleep(.05); os.close(f); o.append(ended(p)); return o
T('fanotify questions', question)
def running():
    open('d/x', 'w').write('#!/bin/sh\nexit 3\n'); os.chmod('d/x', 0o755); f = init(6); o = [mark(f, 1, 0x40000, b'd/x'), mark(f, 1, 0x1000, b'd/x')]
    for yes in (1, 2):
        p = kid(lambda: os.execv('d/x', ['x'])); e = None
        while e is None or not e[4] & 0x40000: select.select([f], [], [], 5); e = struct.unpack('IBBHQii', os.read(f, 24)); o.append(hex(e[4])); (e[4] & 0x40000 and os.write(f, struct.pack('iI', e[5], yes))); os.close(e[5])
        o += [ended(p), [x[0] for x in events(f)]]
    os.close(f); return o
T('fanotify running', running)
# userfaultfd
get = lambda a, n: (lambda b: (ctypes.memmove(b, a, n), b.raw)[1])(S(n))
P = 4096; mm = c.mmap; mm.restype = ctypes.c_long; mm.argtypes = [L, L, ctypes.c_int, ctypes.c_int, ctypes.c_int, L]
def mk(n=8, prot=3, flags=0x22, fd=-1):
    # alone in the middle of nowhere, so that Linux's 16 kB pages of a neighbour never reach in
    a = (mm(0, 64*P, 0, 0x22, -1, 0) + 16*P) & ~(16*P-1); return mm(a, n*P, prot, flags | 0x10, fd, 0)
CAN = 0x14da1
def out(f, nr, *q): r = io(f, nr, *q); return r[0], r[1][-1]
def io(f, nr, *q):
    b = S(struct.pack(f'{len(q)}Q', *[x & (1 << 64)-1 for x in q])); r = sc(29, f, nr, b); return r, struct.unpack(f'{len(q)}q', b.raw[:8*len(q)])
API, REG, UNREG, WAKE, COPY, ZERO, MOVE, WP, CONT, POIS = 0xc018aa3f, 0xc020aa00, 0x8010aa01, 0x8010aa02, 0xc028aa03, 0xc020aa04, 0xc028aa05, 0xc018aa06, 0xc020aa07, 0xc020aa08
def new(feat=0, flags=0x800): f = sc(282, flags); io(f, API, 0xaa, feat, 0); return f
def msg(f):
    try: b = os.read(f, 32)
    except OSError as e: return errno.errorcode[e.errno]
    return struct.unpack('QQQQ', b)
def uapi():
    f = sc(282, 0x800); o = [f > 0, sc(282, 2), select.select([f], [f], [f], 0) != ([], [], []), msg(f), io(f, REG, mk(), P, 1, 0)[0], io(f, API, 0xab, 0, 0), io(f, API, 0xaa, 1 << 40, 0)]
    r, (a, feat, i) = io(f, API, 0xaa, 0, 0); o += [r, a, feat & CAN == CAN, hex(i & (1 << 64)-1), io(f, API, 0xaa, 0, 0)[0], msg(f)]
    a = mk(); r = io(f, REG, a, 4*P, 1, 0); o += [r[0], hex(r[1][3] & 0x7c)]; r = io(f, REG, a, 4*P, 3, 0); o += [r[0], hex(r[1][3] & 0x7c)]
    o += [io(f, REG, a, 4*P, 0, 0)[0], io(f, REG, a, 4*P, 8, 0)[0], io(f, REG, a+1, 4*P, 1, 0)[0], io(f, REG, a, 0, 1, 0)[0], io(f, REG, P*16, P, 1, 0)[0], io(f, UNREG, P*16, P)[0], io(f, UNREG, a, 4*P)[0], sc(29, f, 0xc020aa44, 0), E(os.write, f, b'x'*8)]
    g = new(); io(f, REG, a, P, 1, 0); o.append(io(g, REG, a, P, 1, 0)[0]); os.close(f); o.append(io(g, REG, a, P, 1, 0)[0]); os.close(g); return o
T('userfaultfd asks', uapi)
def filler(f, how, n, out):
    def go():
        for i in range(n):
            select.select([f], [], [], 5); m = msg(f); out.append(m); how(m)
    t = threading.Thread(target=go); t.start(); return t
def missing():
    f = new(); a = mk(); src = mk(); ctypes.memset(src, 65, 8*P); io(f, REG, a, 8*P, 1, 0); got = []
    t = filler(f, lambda m: io(f, COPY, m[2], src, P, 0, 0), 2, got); x = get(a+P+5, 3); ctypes.memset(a+3*P+9, 66, 1); t.join(); o = [x, get(a+3*P+8, 3), [(m[0], m[1], m[2]-a) for m in got]]
    o += [io(f, COPY, a+P, src, P, 0, 0)[0::1][0], io(f, COPY, a+P, src, P, 0, 0)[1][4], io(f, COPY, a, src, 3*P, 0, 0)[0], io(f, COPY, a+4*P, src, 2*P, 0, 0)[1][4], get(a+5*P, 2), io(f, COPY, a+6*P, P, P, 0, 0)[0], io(f, COPY, a+6*P, src, P, 9, 0)[0], io(f, COPY, src, src, P, 0, 0)[0], out(f, ZERO, a+6*P, P, 0, 0), get(a+6*P, 2), out(f, ZERO, a+6*P, P, 0, 0)]
    # a call that needs the page, and zeroes
    got.clear(); r, w = os.pipe(); os.write(w, b'through a pipe'); t = filler(f, lambda m: io(f, ZERO, m[2], P, 0, 0), 1, got); o += [sc(63, r, L(a+7*P), 14)]; t.join(); o += [get(a+7*P, 15), [(m[1], m[2]-a) for m in got]]
    # thrown away pages are missing again; the watcher leaves
    sc(233, a, P, 4); got.clear(); t = filler(f, lambda m: (time.sleep(.02), io(f, UNREG, a, 8*P)), 1, got); o.append(get(a, 1)); t.join(); o.append(len(got)); os.close(f); return o
T('userfaultfd missing', missing)
def many():
    f = new(0x100 | 0x800); a = mk(); src = mk(); ctypes.memset(src, 67, P); io(f, REG, a, 8*P, 1, 0); tids = []; got = []; vals = []
    def touch(k): tids.append(threading.get_native_id()); vals.append(get(a+P+k, 1))
    ts = [threading.Thread(target=touch, args=(k,)) for k in range(4)]; [t.start() for t in ts]; time.sleep(.1); b = os.read(f, 4096); got = [struct.unpack('QQQQ', b[i:i+32]) for i in range(0, len(b), 32)]
    o = [len(got), sorted(m[2]-a-P for m in got), sorted(m[3] for m in got) == sorted(tids), io(f, COPY, a+P, src, P, 1, 0)[0], len(vals)]; time.sleep(.03); o.append(len(vals)); o.append(io(f, WAKE, a+P, P)[0]); [t.join() for t in ts]; o.append(vals); os.close(f); return o
T('userfaultfd threads', many)
def protect():
    f = new(1); a = mk(); ctypes.memset(a, 68, 4*P); o = [io(f, REG, a, 8*P, 2, 0)[0], io(f, WP, a, 2*P, 1)[0], io(f, WP, a, 2*P, 3)[0], io(f, WP, a, 2*P, 9)[0], get(a, 2)]; got = []
    t = filler(f, lambda m: io(f, WP, m[2], P, 0), 2, got); ctypes.memset(a, 69, 1); ctypes.memset(a+P+4, 69, 1); t.join(); o += [get(a, 2), [(m[0], m[1], m[2]-a) for m in got]]; ctypes.memset(a+2*P, 70, 1); g = new(); b = mk(); io(g, REG, b, P, 1, 0); o.append(io(g, WP, b, P, 1)[0])
    s = mk(); ctypes.memset(s, 71, P); h = new(1); d = mk(); io(h, REG, d, P*2, 3, 0); o.append(io(h, COPY, d, s, P, 2, 0)[0]); got.clear(); t = filler(h, lambda m: io(h, WP, m[2], P, 0), 1, got); ctypes.memset(d, 72, 1); t.join(); o += [got[0][1], get(d, 2)]; [os.close(x) for x in (f, g, h)]; return o
T('userfaultfd protect', protect)
def shared():
    m = sc(279, b'm', 0); os.ftruncate(m, 8*P); a = mk(8, 3, 1, m); b = mk(8, 3, 1, m); s = mk(); ctypes.memset(s, 73, 8*P); f = new(0x20 | 0x400); r = io(f, REG, a, 8*P, 5, 0); o = [r[0], hex(r[1][3] & 0xbc)]; got = []
    t = filler(f, lambda m: io(f, COPY, m[2], s, P, 0, 0), 1, got); o.append(get(a, 2)); t.join(); ctypes.memset(b+P, 74, 1); t = filler(f, lambda m: (o.append(io(f, COPY, m[2], s, P, 0, 0)[0]), o.append(io(f, CONT, m[2], P, 0, 0)[0])), 1, got); x = get(a+P, 2); t.join(); o.append(x)
    o += [[(m[1], m[2]-a) for m in got], get(b, 2), io(f, CONT, a+4*P, P, 0, 0)[0]]; os.close(f); os.close(m); return o
T('userfaultfd shared', shared)
def rest():
    f = new(0x80 | 0x4000 | 0x10000); a = mk(); s = mk(); ctypes.memset(s, 75, 2*P); io(f, REG, a, 8*P, 1, 0); hits = []
    p = kid(lambda: (signal.signal(7, signal.SIG_DFL), 0)); ended(p)
    def die(at):
        q = os.fork()
        if q == 0: g = new(0x80); io(g, REG, a, 8*P, 1, 0); get(at, 1); os._exit(0)
        return ended(q)
    r, w = os.pipe(); os.write(w, b'xy'); o = [sc(63, r, L(a), 2), die(a), out(f, POIS, a+P, P, 0, 0), out(f, POIS, a+P, P, 0, 0), sc(63, r, L(a+P), 2), ctypes.memset(s, 75, 2*P) == s, out(f, MOVE, a+2*P, s, 2*P, 0, 0), get(a+2*P, 2), get(s, 2), io(f, MOVE, a+2*P, s, P, 0, 0)[0], io(f, MOVE, a+5*P, mk(), P, 0, 0)[0], io(f, MOVE, a+5*P, mk(), P, 2, 0)[1][-1]]
    os.close(f); o.append(get(a+7*P, 1)); return o
T('userfaultfd rest', rest)
