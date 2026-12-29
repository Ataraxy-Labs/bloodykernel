# newer and rarer calls. Prints the same on Linux and on Bloody Kernel.
import ctypes, os, struct, errno, signal, time, select, threading, mmap, tempfile, sys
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
def fork(f):
    p = os.fork()
    if p == 0:
        try: f()
        finally: os._exit(7)
    return p
# process descriptors
def pidfd():
    p = fork(lambda: time.sleep(.05)); fd = sc(434, p, 0); a = select.select([fd], [], [], 0)[0] == []; b = select.select([fd], [], [], 2)[0] == [fd]; r = os.waitid(3, fd, os.WEXITED); return a, b, r.si_status, r.si_pid == p, sc(424, fd, 0, 0, 0), sc(434, p, 0), sc(434, 0, 0), sc(434, 1, 5)
T('pidfd', pidfd)
def kill():
    p = fork(lambda: time.sleep(9)); fd = os.pidfd_open(p); signal.pidfd_send_signal(fd, 15); return os.waitpid(p, 0)[1], sc(424, 0, 15, 0, 0)
T('kill by descriptor', kill)
def take():
    r, w = os.pipe(); r2, w2 = os.pipe()
    def kid(): f = os.open('/etc/passwd', 0); os.dup2(f, 50); os.write(w, b'x'); os.read(r2, 1)
    p = fork(kid); os.read(r, 1); fd = os.pidfd_open(p); g = sc(438, fd, 50, 0); o = os.read(g, 5), sc(438, fd, 99, 0); os.write(w2, b'x'); os.waitpid(p, 0); return o
T('take a descriptor', take)
# clone3
def cl(flags, sig, pidfd=0, size=88): return struct.pack('11Q', flags, pidfd, 0, 0, sig, 0, 0, 0, 0, 0, 0)[:size]
def clone3():
    b = S(4); r = sc(435, cl(0x1000, 17, ctypes.addressof(b)), 88)
    if r == 0: os._exit(5)
    fd = struct.unpack('i', b.raw)[0]; q = os.waitid(3, fd, os.WEXITED); return r > 0, q.si_status, sc(435, cl(0, 17), 10), sc(435, cl(17, 0), 88), sc(435, cl(0, 99), 88)
T('clone3', clone3)
def clear():
    signal.signal(10, lambda *a: None); signal.signal(12, signal.SIG_IGN); r = sc(435, cl(0x100000000, 17), 88)
    if r == 0:
        b = S(32); g = lambda s: (sc(134, s, 0, b, 8), struct.unpack('Q', b.raw[:8])[0])[1]; os._exit(g(10)*10+g(12))
    return os.waitpid(r, 0)[1] >> 8
T('clone3 clears handlers', clear)
T('threads', lambda: (lambda o: ([t.start() for t in o], [t.join() for t in o], len(o))[2])([threading.Thread(target=lambda: time.sleep(.01)) for _ in range(8)]))
# openat2
os.makedirs('d/e'); open('d/f', 'w').write('in'); open('out', 'w').write('out'); os.symlink('/f', 'd/abs'); os.symlink('../out', 'd/up'); os.symlink('f', 'd/ok'); D = os.open('d', os.O_RDONLY)
def o2(p, res, flags=0, mode=0, size=24):
    r = sc(437, D, p, struct.pack('QQQ', flags, mode, res)+bytes(max(0, size-24)), size)
    if isinstance(r, str): return r
    s = os.read(r, 9) if flags == 0 and not os.path.isdir(f'/proc/self/fd/{r}') else 'open'; os.close(r); return s
T('openat2', lambda: [o2(b'f', 0), o2(b'../out', 0), o2(b'../out', 8), o2(b'up', 8), o2(b'abs', 8), o2(b'ok', 8), o2(b'e/../f', 8), o2(b'abs', 16), o2(b'../../f', 16), o2(b'/f', 16), o2(b'/f', 8), o2(b'ok', 4), o2(b'f', 4), o2(b'none', 0), o2(b'f', 0x100), o2(b'f', 0, 0, 0o600), o2(b'new', 0, 0o101, 0o600), o2(b'f', 0, size=16)])
# futexes
def fx():
    m = mmap.mmap(-1, 4096); at = ctypes.addressof(ctypes.c_char.from_buffer(m)); W = lambda i, v: struct.pack('QQII', v, at+i*4, 2, 0); o = []
    now = lambda d: struct.pack('qq', *divmod(int((time.monotonic()+d)*1e9), 10**9))
    o += [sc(449, W(0, 1), 1, 0, 0, 1), sc(449, W(0, 0)+W(1, 0), 2, 0, now(.03), 1), sc(449, W(0, 0), 1, 1, 0, 1)]
    p = fork(lambda: (time.sleep(.05), sc(454, at+4, 0xffffffff, 1, 2))); o.append(sc(449, W(0, 0)+W(1, 0), 2, 0, now(3), 1)); os.waitpid(p, 0)
    p = fork(lambda: (time.sleep(.05), sc(454, at, 1, 1, 2))); o.append(sc(455, at, 0, 1, 2, now(3), 1)); os.waitpid(p, 0)
    o += [sc(455, at, 5, 1, 2, now(1), 1), sc(455, at, 0, 1, 2, now(.02), 1), sc(454, at, 1, 5, 2), sc(454, at, 0, 1, 2), sc(456, W(0, 0)+W(1, 0), 0, 1, 1), sc(456, W(0, 3)+W(1, 0), 0, 1, 1)]; return o
T('futexes', fx)
# POSIX message queues
def mq():
    sc(181, b'qq'); q = sc(180, b'qq', 0o102, 0o600, struct.pack('8q', 0, 3, 16, 0, 0, 0, 0, 0)); b = S(16); pr = S(4); a = S(64)
    rc = lambda t=0: (lambda r: (r, b.raw[:r], struct.unpack('I', pr.raw)[0]) if isinstance(r, int) else r)(sc(183, q, b, 16, pr, t)); at = lambda d: struct.pack('qq', *divmod(int((time.time()+d)*1e9), 10**9))
    o = [sc(182, q, b'low', 3, 1, 0), sc(182, q, b'high', 4, 9, 0), sc(182, q, b'low2', 4, 1, 0), sc(182, q, b'full', 4, 1, at(.02)), sc(182, q, b'x'*17, 17, 1, 0)]
    sc(185, q, 0, a); o += [struct.unpack('4q', a.raw[:32]), select.select([q], [q], [], 0)[:2] == ([q], []), rc(), rc(), rc(), rc(at(.02)), sc(183, q, b, 5, 0, 0)]
    got = []; signal.signal(10, lambda *x: got.append(x[0])); o.append(sc(184, q, struct.pack('QiI', 5, 10, 0)+bytes(48))); o.append(sc(184, q, struct.pack('QiI', 5, 10, 0)+bytes(48))); sc(182, q, b'ring', 4, 0, 0); time.sleep(.01); o += [got, rc()]
    p = fork(lambda: (time.sleep(.05), sc(182, q, b'later', 5, 2, 0))); o.append(rc()); os.waitpid(p, 0); o += [sc(180, b'qq', 0o302, 0o600, 0), sc(181, b'qq'), sc(181, b'qq'), sc(180, b'qq', 2, 0, 0), sc(180, b'a/b', 0o102, 0o600, 0), rc(at(-1))]; return o
T('mq', mq)
# disk queues
def aio():
    x = S(8); r = sc(0, 4, x); ctx = struct.unpack('Q', x.raw)[0]; f = os.open('aio', os.O_RDWR | os.O_CREAT); w = S(b'hello aio'); b = S(9); e = os.eventfd(0)
    cb = lambda d, op, buf, n, off, fl=0, rf=0, fd=f: S(struct.pack('QIIHHIQQqQII', d, 0, 0, op, 0, fd, ctypes.addressof(buf), n, off, 0, fl, rf), 64)
    A, B, C = cb(11, 1, w, 9, 0), cb(22, 0, b, 5, 4, 1, e), cb(33, 0, b, 5, 0, fd=99); P = lambda *q: struct.pack(f'{len(q)}Q', *map(ctypes.addressof, q))
    o = [r, sc(2, ctx, 1, P(A)), sc(2, ctx, 1, P(B)), sc(2, ctx, 1, P(C)), os.eventfd_read(e)]; v = S(128); n = sc(4, ctx, 2, 4, v, 0); o += [n, sorted((struct.unpack('Q', v.raw[i*32:i*32+8])[0], struct.unpack('q', v.raw[i*32+16:i*32+24])[0]) for i in range(2)), b.raw[:5], sc(4, ctx, 0, 4, v, 0), sc(1, ctx), sc(1, ctx), sc(0, 0, S(8))]; return o
T('aio', aio)
# the rest
def misc():
    b = S(b'\0'*400); u = S(8); o = [sc(151, -1), sc(152, -1)]
    m = mmap.mmap(-1, 8192); m[0] = 1; at = ctypes.addressof(ctypes.c_char.from_buffer(m)); st = S(8); 
    o += [sc(162, b'home', 4), (sc(160, b), b.raw[325:].split(b'\0')[0])[1], sc(162, b'x'*65, 65)]
    got = []; signal.signal(12, lambda *a: got.append(a[0])); i = S(struct.pack('iii', 12, 0, -1)+bytes(12)+struct.pack('Q', 7), 128); o += [sc(240, os.getpid(), threading.get_native_id(), 12, i), got, sc(240, os.getpid(), 999999, 12, i)]
    f = os.open('cs', os.O_RDWR | os.O_CREAT); os.write(f, b'x'*9000); r = S(40); o += [sc(451, f, struct.pack('QQ', 0, 0), r, 0), struct.unpack('Q', r.raw[:8])[0], sc(451, f, struct.pack('QQ', 4096, 1), r, 0), struct.unpack('Q', r.raw[:8])[0]]
    p = os.pidfd_open(os.getpid()); o += [sc(440, p, struct.pack('QQ', at, 8192), 1, 20, 0), sc(440, p, struct.pack('QQ', at, 8192), 1, 77, 0), sc(448, p, 0)]; return o
T('misc', misc)
