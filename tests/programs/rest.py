# the rarer calls. Prints the same on Linux and on Bloody Kernel.
import ctypes, os, struct, errno, signal, time, socket, mmap
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long
L = ctypes.c_long
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def miss(n): import sys; sys.stderr.write(f"NO NUMBER {n}\n"); return n+100000
def sc(n, *a):
    ctypes.set_errno(0); r = c.syscall(L(M86[n] if n in M86 else miss(n)), *[L(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def child(f):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        os.close(r)
        try: o = repr(f())
        except BaseException as e: o = 'raised ' + repr(e)
        os.write(w, o.encode()); os._exit(0)
    os.close(w); b = b''
    while (x := os.read(r, 65536)): b += x
    os.close(r); s = os.waitpid(p, 0)[1]; return b.decode(), s & 127, s >> 8
# message queues
q = sc(186, 0, 0o1600); print('queue', q >= 0 if isinstance(q, int) else q, sc(186, 55, 0))
def snd(k, t, f=0): return sc(189, q, struct.pack('q', k) + t, len(t), f)
def rcv(k, f=0, n=100):
    b = ctypes.create_string_buffer(200); r = sc(188, q, b, n, k, f); return (r, struct.unpack('q', b.raw[:8])[0], b.raw[8:8+r]) if isinstance(r, int) else r
print(snd(3, b'three'), snd(1, b'one'), snd(2, b'two'), snd(1, b'again'), snd(0, b'x'), snd(1, b'x' * 9000))
ds = ctypes.create_string_buffer(120); print(sc(187, q, 2, ds), struct.unpack('QQ', ds.raw[72:88]), struct.unpack('I', ds.raw[96:100])[0] == os.getpid())
print(rcv(2), rcv(-2), rcv(1, 0x2000), rcv(0, 0, 1), rcv(0, 0x1000, 2), rcv(0, 0x800))
def late(): time.sleep(.05); return snd(7, b'late')
p = os.fork()
if p == 0: late(); os._exit(0)
print(rcv(7), os.waitpid(p, 0)[1])
p = os.fork()
if p == 0: time.sleep(.05); sc(187, q, 0, 0); os._exit(0)
print(rcv(0), os.waitpid(p, 0)[1], rcv(0))
# filters
def prog(*ins): b = ctypes.create_string_buffer(b''.join(struct.pack('HBBI', *i) for i in ins)); return b, ctypes.create_string_buffer(struct.pack('HxxxxxxQ', len(ins), ctypes.addressof(b)))
def flt(ret, nr=174): return prog((0x20, 0, 0, 4), (0x15, 0, 3, 0xc000003e), (0x20, 0, 0, 0), (0x15, 0, 1, M86.get(nr,nr)), (6, 0, 0, ret), (6, 0, 0, 0x7fff0000))
def put(ret, nr=174, nnp=True):
    if nnp: c.prctl(38, L(1), L(0), L(0), L(0))
    k, f = flt(ret, nr); return sc(277, 1, 0, f)
print('seccomp', sc(277, 2, 0, struct.pack('I', 0x50000)), sc(277, 2, 0, struct.pack('I', 0x12340000)), c.prctl(21))
print(child(lambda: (put(0x50000 | 13), sc(174), sc(172) == os.getpid(), c.prctl(21), child(lambda: sc(174)))))
print(child(lambda: (put(0x50000 | 13), put(0x50000 | 1), sc(174))))
print(child(lambda: (put(0x80000000), sc(174))))
def trap():
    got = []; signal.signal(31, lambda *a: got.append(a[0])); r = put(0x30000); sc(174); return r, got
print(child(trap))
def arg():
    c.prctl(38, L(1), L(0), L(0), L(0)); k, f = prog((0x20, 0, 0, 0), (0x15, 0, 3, 3), (0x20, 0, 0, 16), (0x35, 0, 1, 900), (6, 0, 0, 0x50000 | 5), (6, 0, 0, 0x7fff0000)); r = c.prctl(22, L(2), f, L(0), L(0)); return r, sc(57, 901), sc(57, 899)
print(child(arg))
print(child(lambda: sc(277, 1, 0, prog((0x15, 5, 0, 0), (6, 0, 0, 0))[1])), child(lambda: sc(277, 1, 0, prog((0x20, 0, 0, 0))[1])), child(lambda: sc(277, 0, 0, 0)))
# another program's memory
m = mmap.mmap(-1, 8192); m[:5] = b'hello'; at = ctypes.addressof(ctypes.c_char.from_buffer(m))
def peek():
    b = ctypes.create_string_buffer(8); v = struct.pack('QQ', ctypes.addressof(b), 5); r = struct.pack('QQ', at, 5); o = [sc(270, os.getppid(), v, 1, r, 1, 0), b.raw[:5]]
    b.raw = b'HELLO\0\0\0'; o.append(sc(271, os.getppid(), v, 1, r, 1, 0)); o.append(sc(270, os.getppid(), v, 1, struct.pack('QQ', 16, 5), 1, 0)); o.append(sc(270, 99999, v, 1, r, 1, 0)); return o
priv = ctypes.create_string_buffer(b'abcde'); at = ctypes.addressof(priv); print('memory', child(peek), priv.raw)
# elders
def elder():
    c.prctl(36, L(1), L(0), L(0), L(0)); r, w = os.pipe(); p = os.fork()
    if p == 0:
        if os.fork() == 0: time.sleep(.05); os.write(w, struct.pack('i', os.getppid())); os._exit(7)
        os._exit(3)
    a = os.waitpid(p, 0)[1] >> 8; b = os.waitpid(-1, 0)[1] >> 8; return a, b, struct.unpack('i', os.read(r, 4))[0] == os.getpid()
print('elder', child(elder))
# rights, tee, vmsplice, the rest
def caps():
    h = struct.pack('Ii', 0x20080522, 0); d = ctypes.create_string_buffer(24); sc(90, h, d); e, p_ = struct.unpack('II', d.raw[:8]); n = struct.pack('6I', e & ~(1 << 18), p_ & ~(1 << 18), 0, 0, 0, 0); r = sc(91, h, n); return r, sc(51, b'/'), sc(91, h, d.raw), e >> 18 & 1
print('rights', child(caps))
r, w = os.pipe(); r2, w2 = os.pipe(); os.write(w, b'twice'); print('tee', sc(77, r, w2, 3, 0), os.read(r, 9), os.read(r2, 9), sc(77, r, w2, 9, 2), sc(77, r, w, 9, 0))
b = ctypes.create_string_buffer(b'from memory'); print('vmsplice', sc(75, w, struct.pack('QQ', ctypes.addressof(b), 11), 1, 0), os.read(r, 99))
f = os.open('/tmp/rest', os.O_RDWR | os.O_CREAT); os.write(f, b'0123456789'); o = ctypes.create_string_buffer(9); v = struct.pack('QQ', ctypes.addressof(o), 4)
print('preadv2', sc(286, f, v, 1, 2, 0, 0), o.raw[:4], sc(286, f, v, 1, -1, 0, 0), os.lseek(f, 3, 0), sc(286, f, v, 1, -1, 0, 0), o.raw[:4], sc(286, f, v, 1, 0, 0, 0x4000), sc(287, f, v, 1, 0, 0, 0), os.pread(f, 9, 0))
print('kcmp', sc(272, os.getpid(), os.getpid(), 0, f, os.dup(f)), sc(272, os.getpid(), os.getpid(), 0, f, r) in (1, 2), sc(272, os.getpid(), os.getpid(), 1, 0, 0))
print('persona', sc(92, 0xffffffff), sc(92, 0x40000), sc(92, 0xffffffff)); a = ctypes.create_string_buffer(56); print('sched', sc(275, 0, a, 48, 0), struct.unpack('II', a.raw[:8]), sc(275, 0, a, 40, 0), sc(274, 0, a, 0))
l = ctypes.create_string_buffer(8); h = ctypes.create_string_buffer(8); print('robust', sc(100, 0, h, l), struct.unpack('Q', l.raw)[0], sc(100, 99999, h, l))
# stacks at addresses that look like firmware calls (0xc1d2a000 and so on): a trap from there must reach the kernel all the same
def stacks():
    o = []; F = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_void_p)
    for hi in (0x80, 0x84, 0x86, 0x95, 0xc0, 0xc1, 0xc2, 0xc3, 0xc4, 0xc5, 0xc6, 0xc7, 0xff):
        for low in (0, 0x8000):
            at = 0x4200000000 | hi << 24 | low; a = ctypes.create_string_buffer(64); t = ctypes.c_ulong(); n = []
            if sc(222, at, 0x40000, 3, 0x100022, -1, 0) != at: o.append((hex(at), 'taken')); continue
            f = F(lambda x: n.append(os.getppid() > 0 and len(bytearray(300000))) or 0)
            c.pthread_attr_init(a); c.pthread_attr_setstack(a, ctypes.c_void_p(at), ctypes.c_size_t(0x40000)); r = c.pthread_create(ctypes.byref(t), a, f, None)
            if r == 0: c.pthread_join(t, None)
            if (r, n) != (0, [300000]): o.append((hex(at), r, n))
            sc(215, at, 0x40000)
    return o
print('stacks', child(stacks))
