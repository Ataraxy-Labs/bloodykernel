# io_uring, without any library. Prints the same on Linux and on Bloody Kernel.
import warnings; warnings.simplefilter('ignore')
import ctypes, os, struct, errno, mmap, socket, select, signal, tempfile, time, threading
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def miss(n): import sys; sys.stderr.write(f"NO NUMBER {n}\n"); return n+100000
def sc(n, *a):
    ctypes.set_errno(0); r = c.syscall(L(M86[n] if n in M86 else miss(n)), *[L(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
B = ctypes.create_string_buffer
A = lambda b: ctypes.addressof(b)
def T(name, f):
    try: print(name, f(), flush=True)
    except BaseException as e: print(name, 'raised', repr(e), flush=True)
os.chdir(tempfile.mkdtemp())
keep = []
def S(b, n=None): x = B(b, n) if n else B(b); keep.append(x); return A(x)
def sqe(op, fd=-1, off=0, addr=0, len=0, how=0, data=0, fl=0, prio=0, buf=0, idx=0, a3=0): return struct.pack('<BBHiQQIIQHHIQQ', op, fl, prio, fd, off & (1<<64)-1, addr, len & 0xffffffff, how, data, buf, 0, idx & 0xffffffff, a3, 0)
class Ring:
    def __init__(s, n=8, flags=0, cq=0):
        p = B(120); struct.pack_into('III', p, 0, 0, cq, flags); s.fd = sc(425, n, p)
        if isinstance(s.fd, str): raise OSError(s.fd)
        q = s.p = struct.unpack('30I', p.raw); s.n, s.c = q[0], q[1]; s.flags = flags
        s.m = mmap.mmap(s.fd, max(q[16]+s.n*4, q[25]+s.c*16), offset=0); s.e = mmap.mmap(s.fd, s.n*64, offset=0x10000000)
        for i in range(s.n): struct.pack_into('I', s.m, q[16]+i*4, i)
    def g(s, i): return struct.unpack_from('I', s.m, s.p[i])[0]
    def push(s, *q):
        t = s.g(11)
        for x in q: i = (t & (s.n-1))*64; s.e[i:i+64] = x; t += 1
        struct.pack_into('I', s.m, s.p[11], t)
    def enter(s, n, want=0, fl=None, arg=0, size=0): return sc(426, s.fd, n, want, (1 if want else 0) if fl is None else fl, arg, size)
    def got(s):
        h, t, o = s.g(20), s.g(21), []
        while h != t: o.append(struct.unpack_from('<QiI', s.m, s.p[25]+(h & (s.c-1))*16)); h += 1
        struct.pack_into('I', s.m, s.p[20], h); return o
    def do(s, *q, want=None): s.push(*q); r = s.enter(len(q), len(q) if want is None else want); return r, s.got()
    def later(s, n, wait=1.0):
        o = []; e = time.time()+wait
        while len(o) < n and time.time() < e: s.enter(0, 1, 9, A(ts(wait)), 24); o += s.got()
        return o
def ts(sec): t = S(struct.pack('qq', int(sec), int(sec % 1*1e9))); x = B(struct.pack('QIIQ', 0, 8, 0, t)); keep.append(x); return x
def tm(sec): return S(struct.pack('qq', int(sec), int(sec % 1*1e9)))
def reg(r, op, arg=0, n=0): return sc(427, r.fd, op, arg, n)
U = 0xffffffffffffffff
def setup():
    r = Ring(5); o = [r.n, r.c, r.p[5] & 0x2bfff == 0x2bfff, r.g(12), r.g(13), r.g(22), r.g(23)]
    for n, f, q in [(0,0,0),(40000,0,0),(40000,16,0),(8,1<<20,0),(8,4,0),(8,8,64),(8,8,4),(8,8,0),(8,0x2000,0),(8,0x3000,0),(8,0x200,0),(8,0x20000,0),(8,2,0),(3,0x10000,0)]:
        p = B(120); struct.pack_into('III', p, 0, 0, q, f); x = sc(425, n, p); o.append(x if isinstance(x, str) else (os.close(x), struct.unpack('II', p.raw[:8]))[1])
    return o
T('setup', setup)
def files():
    r = Ring(16); f = r.do(sqe(18, -100, 0, S(b'a'), 0o600, os.O_RDWR | os.O_CREAT, 1)); fd = f[1][0][1]; o = [f[0], fd > 2]
    b = B(32); keep.append(b); v = S(struct.pack('4Q', S(b'vec1'), 4, S(b'-two'), 4)); w = S(struct.pack('4Q', A(b), 3, A(b)+10, 9)); st = B(256)
    o += [r.do(sqe(23, fd, 0, S(b'hello ring'), 10, data=2)), r.do(sqe(22, fd, 6, A(b), 20, data=3)), b.raw[:4], r.do(sqe(2, fd, 10, v, 2, data=4)), r.do(sqe(1, fd, 5, w, 2, data=5)), b.raw[:20]]
    o += [r.do(sqe(23, fd, U, S(b'cur'), 3)), r.do(sqe(22, fd, U, A(b), 3)), b.raw[:3], r.do(sqe(3, fd, data=6)), r.do(sqe(17, fd, 0, 100, 0, data=7)), os.fstat(fd).st_size, r.do(sqe(55, fd, 5, data=8)), os.fstat(fd).st_size]
    o += [r.do(sqe(21, -100, A(st), S(b'a'), 0xfff, 0, 9)), struct.unpack('Q', st.raw[40:48]), r.do(sqe(24, fd, 0, 0, 5, 1)), r.do(sqe(8, fd, 0, 0, 5, 0))]
    o += [r.do(sqe(37, -100, 0, S(b'dir'), 0o700)), r.do(sqe(35, -100, S(b'dir/b'), S(b'a'), -100)), r.do(sqe(38, -100, S(b'ln'), S(b'dir/b'))), r.do(sqe(39, -100, S(b'hard'), S(b'dir/b'), -100)), sorted(os.listdir('.')), r.do(sqe(36, -100, 0, S(b'ln'))), r.do(sqe(36, -100, 0, S(b'dir'), 0, 0x200)), r.do(sqe(28, -100, S(struct.pack('QQQ', 0, 0, 8)), S(b'../x'), 24)), sorted(os.listdir('.'))]
    o += [r.do(sqe(19, fd, data=10)), r.do(sqe(19, fd, data=11)), r.do(sqe(22, 99, 0, A(b), 1)), r.do(sqe(18, -100, 0, S(b'none'), 0, 0)), r.do(sqe(0, data=77)), r.do(sqe(200, data=78)), r.do(sqe(0, prio=0), sqe(63), sqe(0)), r.do(sqe(25, addr=0, len=4096, how=0))]
    return o
T('files', files)
def pipes():
    r = Ring(8); a, b = os.pipe(); x = B(16); o = [r.do(sqe(22, a, 0, A(x), 16, data=1), want=0)]; os.write(b, b'late'); o += [r.later(1), x.raw[:4]]
    os.set_blocking(a, False); o += [r.do(sqe(22, a, U, A(x), 16, data=2), want=0)]; os.write(b, b'nb'); o += [r.later(1), r.do(sqe(22, a, U, A(x), 16, how=0, data=3), sqe(23, b, U, S(b'both'), 4, data=4), want=2)]
    o += [r.do(sqe(62, 0, addr=A(x)))[1][0][1], os.write(struct.unpack('ii', x.raw[:8])[1], b'p')]
    e = os.eventfd(0); o += [r.do(sqe(22, e, U, A(x), 8, data=5), want=0)]; os.eventfd_write(e, 7); o += [r.later(1), x.raw[:8]]
    f = os.open('sp', os.O_RDWR | os.O_CREAT); os.write(f, b'splice me'); os.set_blocking(a, True)
    o += [r.do(sqe(30, b, U, 3, 6, 0, 6, idx=f)), os.read(a, 9), r.do(sqe(30, b, 0, 0, 6, 0, 6, idx=a))[1]]; os.close(b); o += [r.do(sqe(22, a, U, A(x), 9, data=7))]; return o
T('pipes', pipes)
def poll():
    r = Ring(8); a, b = os.pipe(); o = [r.do(sqe(6, a, how=1, data=1), sqe(6, b, how=4, data=2), want=1)]; os.write(b, b'x'); o += [r.later(1)]
    o += [r.do(sqe(6, a, how=1, len=1, data=3), want=0)]; os.write(b, b'y'); o += [r.later(1), r.do(sqe(7, addr=3, data=4), want=2), r.do(sqe(7, addr=3, data=5))]
    os.read(a, 9); r.do(sqe(6, a, how=1, data=6), want=0); o += [sorted(r.do(sqe(14, addr=6, data=7), want=2)[1]), r.do(sqe(14, addr=6, data=8))]
    for i in (1, 2, 3): r.do(sqe(6, a, how=1, data=i), want=0)
    o += [sorted(r.do(sqe(14, a, how=3, data=9), want=4)[1])]
    r.do(sqe(6, a, how=1, data=1), want=0); r.do(sqe(6, a, how=1, data=2), want=0); o += [sorted(r.do(sqe(14, how=5, data=9), want=3)[1])]
    r.do(sqe(6, a, how=1, data=1), want=0); o += [r.do(sqe(7, off=50, addr=1, len=4, data=2))]; os.close(b); o += [r.later(1)]; return o
T('poll', poll)
def timeouts():
    r = Ring(8); t = time.time(); o = [r.do(sqe(11, addr=tm(.05), len=1, data=1)), .045 < time.time()-t < .3, r.do(sqe(11, addr=tm(9), len=1, off=1, data=2), sqe(0, data=3))]
    r.do(sqe(11, addr=tm(9), len=1, data=4), want=0); o += [sorted(r.do(sqe(12, addr=4, data=5), want=2)[1]), r.do(sqe(12, addr=4, data=6))]
    r.do(sqe(11, addr=tm(9), len=1, data=7), want=0); o += [r.do(sqe(12, off=tm(.02), addr=7, how=2, data=8)), r.later(1)]
    now = time.monotonic()+.03; o += [r.do(sqe(11, addr=tm(now), len=1, how=1, data=9)), r.do(sqe(11, addr=tm(.1), len=1, off=3, how=64, data=10), want=3), r.do(sqe(11, addr=tm(1), len=2, data=11)), r.do(sqe(11, addr=0, len=1, data=12))]
    x = ts(.3); o += [r.enter(0, 1, 9, A(x), 24), r.enter(0, 1, 9, A(x), 8)]; return o
T('timeouts', timeouts)
def links():
    r = Ring(16); a, b = os.pipe(); f = os.open('l', os.O_RDWR | os.O_CREAT); x = B(16)
    o = [r.do(sqe(23, f, 0, S(b'linked'), 6, data=1, fl=4), sqe(22, f, 0, A(x), 6, data=2, fl=4), sqe(3, f, data=3)), x.raw[:6]]
    o += [r.do(sqe(22, 99, 0, 0, 1, data=1, fl=4), sqe(0, data=2, fl=4), sqe(0, data=3), sqe(0, data=4))[0], r.do(sqe(22, f, 0, A(x), 16, data=1, fl=4), sqe(0, data=2)), r.do(sqe(22, 99, 0, 0, 1, data=1, fl=8), sqe(0, data=2, fl=4), sqe(0, data=3))]
    r.got(); o += [r.do(sqe(22, a, U, A(x), 9, data=1, fl=4), sqe(15, addr=tm(.03), len=1, data=2)), r.do(sqe(0, data=1, fl=4), sqe(15, addr=tm(3), len=1, data=2))]
    o += [r.do(sqe(15, addr=tm(.03), len=1, data=2)), r.do(sqe(0, data=1, fl=64), sqe(22, 99, data=2, fl=64), sqe(0, data=3), want=2), r.do(sqe(22, a, U, A(x), 9, data=1), sqe(0, data=2, fl=2), sqe(0, data=3), want=0)]; os.write(b, b'go'); o += [r.later(3)]
    o += [r.do(sqe(0, data=1, fl=4), sqe(99, data=2, fl=4), sqe(0, data=3))]; r.enter(9); r.got(); return o
T('links', links)
def net():
    r = Ring(16); r.do(sqe(45, 1, 1, 0, 0, data=1)); l = socket.socket(socket.AF_UNIX); l2 = l.fileno(); ad = lambda n: S(struct.pack('H', 1)+n+b'\0'); o = []
    q = r.do(sqe(56, l2, 7, ad(b'sock'), data=2)); o += [q, r.do(sqe(57, l2, 0, 0, 5, data=3)), r.do(sqe(13, l2, data=4), want=0)]; k = socket.socket(socket.AF_UNIX)
    z = sorted(r.do(sqe(16, k.fileno(), 7, ad(b'sock'), data=5), want=2)[1]); srv = z[0][1]; o += [z[1], srv > 2]; x = B(16)
    o += [r.do(sqe(27, srv, 0, A(x), 16, data=6), want=0), sorted(r.do(sqe(26, k.fileno(), 0, S(b'over'), 4, data=7), want=2)[1]), x.raw[:4], r.do(sqe(27, srv, 0, A(x), 16, 0x40, data=8))]
    m = S(struct.pack('QIIQQQQi', 0, 0, 0, S(struct.pack('QQ', S(b'message'), 7)), 1, 0, 0, 0), 56); n = S(struct.pack('QIIQQQQi', 0, 0, 0, S(struct.pack('QQ', A(x), 16)), 1, 0, 0, 0), 56)
    o += [r.do(sqe(9, k.fileno(), 0, m, 1, data=9)), r.do(sqe(10, srv, 0, n, 1, data=10)), x.raw[:7]]
    k.send(b'ab'); o += [r.do(sqe(27, srv, 0, A(x), 5, 0x100, data=11), want=0)]; k.send(b'cde'); o += [r.later(1), x.raw[:5]]; o += [r.do(sqe(34, k.fileno(), 0, 0, 1, data=12)), r.do(sqe(27, srv, 0, A(x), 5, data=13)), r.do(sqe(26, k.fileno(), 0, A(x), 1, data=14))]
    r.do(sqe(13, l2, prio=1, data=15), want=0); ks = [socket.socket(socket.AF_UNIX) for _ in range(3)]; [s.connect('sock') for s in ks]; o += [[(d, v > 2, f) for d, v, f in r.later(3)], sorted(r.do(sqe(14, addr=15, data=16), want=2)[1]), r.do(sqe(16, socket.socket(socket.AF_UNIX).detach(), 7, ad(b'nono'), data=17))]; return o
T('sockets', net)
def buffers():
    r = Ring(16); a, b = socket.socketpair(); m = B(4096); keep.append(m); o = [r.do(sqe(31, 4, 10, A(m), 8, buf=1, data=1)), r.do(sqe(27, a.fileno(), fl=32, buf=1, data=2), want=0)]; b.send(b'one'); o += [r.later(1), m.raw[:3], r.do(sqe(32, 2, buf=1, data=3)), r.do(sqe(27, a.fileno(), fl=32, buf=1, data=4), want=0)]
    b.send(b'0123456789'); o += [r.later(1), r.do(sqe(22, a.fileno(), U, 0, 8, fl=32, buf=1, data=5)), r.do(sqe(32, 9, buf=1, data=6)), r.do(sqe(32, 9, buf=7, data=6))]
    ring = mmap.mmap(-1, 4096); at = A(ctypes.c_char.from_buffer(ring)); o += [reg(r, 22, S(struct.pack('QIHH3Q', at, 4, 2, 0, 0, 0, 0)), 1), reg(r, 22, S(struct.pack('QIHH3Q', at, 3, 3, 0, 0, 0, 0)), 1)]
    for i in range(4): struct.pack_into('QIH', ring, i*16, A(m)+i*100, 6, i)
    struct.pack_into('H', ring, 14, 4); o += [r.do(sqe(27, a.fileno(), prio=2, fl=32, buf=2, data=7), want=0)]
    for x in (b'aa', b'bbb', b'c'): b.send(x); o.append(r.later(1))
    b.send(b'last'); o.append(r.later(1)); b.send(b'none left'); o += [r.later(1), m.raw[:2]+m.raw[100:103]+m.raw[200:201]+m.raw[300:304]]
    h = B(struct.pack('II8I', 2, 0, *[0]*8)); o += [reg(r, 26, A(h), 1), struct.unpack('II', h.raw[:8]), reg(r, 23, S(struct.pack('QIHH3Q', 0, 0, 2, 0, 0, 0, 0)), 1), reg(r, 23, S(struct.pack('QIHH3Q', 0, 0, 2, 0, 0, 0, 0)), 1)]; return o
T('buffers', buffers)
def table():
    r = Ring(16); f = os.open('t', os.O_RDWR | os.O_CREAT); os.write(f, b'fixed!'); x = B(4096); keep.append(x); o = [reg(r, 3), reg(r, 2, S(struct.pack('4i', f, -1, -1, -1)), 4), reg(r, 2, S(struct.pack('i', f)), 1)]; os.close(f)
    o += [r.do(sqe(22, 0, 0, A(x), 6, fl=1, data=1)), x.raw[:6], r.do(sqe(22, 1, 0, A(x), 6, fl=1, data=2)), r.do(sqe(22, 9, 0, A(x), 6, fl=1, data=2)), r.do(sqe(18, -100, 0, S(b't'), 0, 0, 3, idx=3)), r.do(sqe(22, 2, 0, A(x), 3, fl=1, data=4)), r.do(sqe(18, -100, 0, S(b't'), 0, 0, 5, idx=-1)), r.do(sqe(19, 0, idx=3, data=6)), r.do(sqe(19, 0, idx=3, data=7)), r.do(sqe(18, -100, 0, S(b't'), 0, 0, 3, idx=9))]
    g = os.open('t', 0); o += [reg(r, 6, S(struct.pack('IIQ', 2, 0, S(struct.pack('ii', g, -2)))), 2), r.do(sqe(20, off=2, addr=S(struct.pack('i', -1)), len=1, data=8)), r.do(sqe(54, 0, fl=1, data=9))[1][0][1] > 2, reg(r, 3), r.do(sqe(22, 0, 0, A(x), 6, fl=1, data=1))]
    o += [reg(r, 13, S(struct.pack('IIQQQ', 8, 1, 0, 0, 0)), 32), reg(r, 25, S(struct.pack('IIQ', 5, 2, 0)))] + [r.do(sqe(18, -100, 0, S(b't'), 0, 0, i, idx=-1))[1] for i in range(3)]
    v = S(struct.pack('4Q', A(x), 100, 0, 0)); o += [reg(r, 1), reg(r, 0, v, 2), reg(r, 0, v, 2), r.do(sqe(5, g, 0, A(x), 3, data=1)), r.do(sqe(4, g, 0, A(x)+50, 6, data=2)), x.raw[50:56], r.do(sqe(4, g, 0, A(x)+99, 6, data=3)), r.do(sqe(4, g, 0, A(x), 6, buf=1, data=3)), r.do(sqe(4, g, 0, A(x), 6, buf=5, data=3)), reg(r, 1)]
    e = os.eventfd(0, os.EFD_NONBLOCK); o += [reg(r, 4, S(struct.pack('i', e)), 1), reg(r, 4, S(struct.pack('i', e)), 1), r.do(sqe(0), sqe(0)), os.eventfd_read(e) > 0, reg(r, 5), reg(r, 5)]; return o
T('own files and memory', table)
def more():
    r = Ring(4, cq=0); q = Ring(4); o = []
    for i in range(3): r.push(*[sqe(0, data=i*4+j) for j in range(4)]); o.append(r.enter(4))
    o += [r.g(15) & 2]; a = r.got(); r.enter(0, 0, 1); a += r.got(); o += [[x[0] for x in a], r.g(15) & 2, r.do(sqe(40, q.fd, 1234, 0, 55, data=1)), q.got(), r.do(sqe(40, 0, 1234, 0, 55, data=1))]
    p = select.epoll(); p.register(q.fd, 1); o += [len(p.poll(0))]; q.push(sqe(0, data=5)); q.enter(1); o += [len(p.poll(0)), q.got(), len(p.poll(0))]
    m = B(16+63*8); o += [reg(r, 8, A(m), 63), m.raw[0], sum(m.raw[18+i*8] for i in range(63)) >= 62, reg(r, 9), reg(r, 10, 0, 1), reg(r, 10, 0, 1)]
    d = Ring(4, 64); d.push(sqe(0, data=1)); o += [d.enter(1), reg(d, 11, S(struct.pack('HBB3IHBB3I', 1, 0, 0, 0, 0, 0, 0, 12, 0, 0, 0, 0)), 2), reg(d, 12), d.enter(1), d.got(), d.do(sqe(3, 0, data=2)), reg(d, 8, A(m), 1)]
    s = Ring(4, 2); s.push(sqe(0, data=9)); o += [s.enter(1, 1, 3), s.got()]
    w = mmap.mmap(-1, 4096); at = A(ctypes.c_char.from_buffer(w)); o += [r.do(sqe(51, 0x82, 1, at, a3=0xffffffff, data=1)), r.do(sqe(51, 0x82, 0, at, a3=0xffffffff, data=2), want=0), sorted(r.do(sqe(52, 0x82, 1, at, a3=0xffffffff, data=3), want=2)[1])]
    r.do(sqe(53, 0, 0, S(struct.pack('QQIIQQII', 0, at, 0x82, 0, 0, at+4, 0x82, 0)), 2, data=4), want=0); o += [sorted(r.do(sqe(52, 0x82, 1, at+4, a3=0xffffffff, data=5), want=2)[1])]
    k = os.fork()
    if k == 0: time.sleep(.03); os._exit(6)
    i = B(128); o += [r.do(sqe(50, k, A(i), 0, 1, idx=4, data=6)), struct.unpack('i', i.raw[24:28])]; ep = select.epoll(); ev = os.eventfd(0); o += [r.do(sqe(29, ep.fileno(), ev, S(struct.pack('IIQ', 1, 0, 42)), 1, data=7))]; r.do(sqe(59, ep.fileno(), 0, A(i), 4, data=8), want=0); os.eventfd_write(ev, 1); o += [r.later(1), struct.unpack('Q', i.raw[8:16])]
    o += [reg(r, 24, S(struct.pack('QiIqqB', 1, -1, 0, -1, -1, 0), 64), 1), sc(426, 0, 0, 0, 0, 0, 0), sc(426, 99, 0, 0, 0, 0, 0), r.enter(0, 0, 0x4000)]; return o
T('more', more)
def life():
    r = Ring(8); a, b = os.pipe(); x = B(8); t = threading.Thread(target=lambda: r.do(sqe(22, a, U, A(x), 8, data=1), want=0)); t.start(); t.join(); o = [r.later(1)]
    got = []; signal.signal(14, lambda *a: got.append(1)); signal.setitimer(0, .03); o += [r.enter(0, 1), got]
    slot = B(struct.pack('IIQ', 0xffffffff, 0, r.fd)); o += [reg(r, 20, A(slot), 1), struct.unpack('I', slot.raw[:4])]; r.push(sqe(0, data=3)); o += [sc(426, 0, 1, 1, 17, 0, 0), r.got(), reg(r, 21, S(struct.pack('IIQ', 0, 0, 0)), 1), sc(426, 0, 0, 0, 16, 0, 0)]
    r.do(sqe(22, a, U, A(x), 8, data=1), want=0); r.m.close(); r.e.close(); os.close(r.fd); time.sleep(.05); os.write(b, b'mine'); o += [os.read(a, 4)]; return o
T('life', life)
