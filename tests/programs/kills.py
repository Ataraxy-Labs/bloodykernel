# who may send a signal to whom, by every call that sends one; and stacks and thread areas at absurd addresses
import ctypes, os, errno, signal, struct, time
L = ctypes.CDLL(None, use_errno=True); L.syscall.restype = ctypes.c_long; l = ctypes.c_long; arm = os.uname().machine == 'aarch64'
N = dict(kill=129, tkill=130, tgkill=131, rtq=138, tgq=240, clone=220, clone3=435, pso=434, pss=424) if arm else dict(kill=62, tkill=200, tgkill=234, rtq=129, tgq=297, clone=56, clone3=435, pso=434, pss=424)
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def miss(n): import sys; sys.stderr.write(f"NO NUMBER {n}\n"); return n+100000
def sc(n, *a):
    ctypes.set_errno(0); r = L.syscall(l(N[n]), *[l(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def info(s, code): return ctypes.create_string_buffer(struct.pack('iii', s, 0, code) + b'\0' * 116, 128)
def T(n, f):
    try: r = f()
    except OSError as e: r = errno.errorcode[e.errno]
    print(n, r, flush=True)
def child(f):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        try: os.write(w, repr(f()).encode())
        except BaseException as e: os.write(w, repr(e).encode())
        os._exit(0)
    os.close(w); d = b''
    while x := os.read(r, 65536): d += x
    os.close(r); s = os.waitpid(p, 0)[1]; return d.decode() + (f' status {s}' if s else '')
def victim(ids):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        signal.signal(10, lambda *a: None)
        if ids: os.setgroups([]); os.setresgid(ids[0], ids[0], ids[0]); os.setresuid(*ids)
        os.write(w, b'x')
        while True: time.sleep(9)
    os.read(r, 1); os.close(r); os.close(w); return p
def every(v, who):
    fd = os.pidfd_open(v)
    def go():
        os.setgroups([]); os.setresgid(who[0], who[0], who[0]); os.setresuid(*who); o = {}
        for s in (0, 10):
            o[s] = [sc('kill', v, s), sc('tkill', v, s), sc('tgkill', v, v, s)] + [sc('rtq', v, s, info(s, c)) for c in (-1, 0, -6)] + [sc('tgq', v, v, s, info(s, c)) for c in (-1, 0, -6)] + [sc('pss', fd, s, None, 0), sc('pss', fd, s, info(s, -1), 0), sc('pss', fd, s, info(s, 0), 0)]
        return o
    r = child(go); os.close(fd); return r
for name, ids in (('root', None), ('1000', (1000,) * 3), ('1000 saved 2000', (1000, 1000, 2000)), ('1000 as 3000', (1000, 3000, 3000)), ('3000 as 1000', (3000, 1000, 3000))):
    for w in ((1000,) * 3, (2000,) * 3, (2000, 1000, 2000), (1000, 2000, 2000)):
        v = victim(ids); T(f'{w} to {name}', lambda: every(v, w)); T(' still there', lambda: os.waitpid(v, os.WNOHANG)); os.kill(v, 9); os.waitpid(v, 0)
T('bad numbers', lambda: [sc('rtq', os.getpid(), 65, info(65, -1)), sc('rtq', 0, 0, info(0, -1)), sc('rtq', 99999, 0, info(0, -1)), sc('rtq', 99999, 0, info(0, 0)), sc('rtq', os.getpid(), 0, 1), sc('tgq', os.getpid(), 99999, 0, info(0, -1)), sc('tkill', 99999, 0)])
def cont():
    v = victim(None)
    def go(): os.setgroups([]); os.setresgid(1000, 1000, 1000); os.setresuid(1000, 1000, 1000); return sc('kill', v, 18), sc('tkill', v, 18), sc('rtq', v, 18, info(18, -1))
    a = child(go)
    def far(): os.setsid(); return go()
    b = child(far); os.kill(v, 9); os.waitpid(v, 0); return a, b
T('go on', cont)
def three(stack, size, tls=0, fl=0):
    a = ctypes.create_string_buffer(struct.pack('8Q', fl, 0, 0, 0, 17, stack, size, tls), 64); r = sc('clone3', a, 64)
    if r == 0: os._exit(0)
    if isinstance(r, int): r = 'child', os.waitpid(r, 0)[1]
    return r
T('stacks', lambda: [child(lambda: three(*x)) for x in ((1 << 63, 1 << 63), (2**64 - 16, 4096), (2**64 - 4096, 4096), (1 << 48, 1 << 20), (4096, 2**64 - 4096))])
def frame():
    # a signal's frame that says the other stack lies at the very end
    pg = ctypes.create_string_buffer(65536); base = ctypes.addressof(pg)
    class SS(ctypes.Structure): _fields_ = [('sp', ctypes.c_void_p), ('fl', ctypes.c_int), ('sz', ctypes.c_size_t)]
    o = []
    for sp, z in ((2**64 - 8192, 8192), (2**64 - 4096, 8192), (1 << 63, 1 << 63), (base, 2**64 - 8192)):
        s = SS(sp, 0, z); ctypes.set_errno(0); r = L.sigaltstack(ctypes.byref(s), None); o.append(r if r == 0 else errno.errorcode[ctypes.get_errno()])
    return o
T('other stacks', lambda: child(frame))
def run_there(sp, z):
    # a handler on such a stack: the program ends, nothing else does
    class SS(ctypes.Structure): _fields_ = [('sp', ctypes.c_void_p), ('fl', ctypes.c_int), ('sz', ctypes.c_size_t)]
    class SA(ctypes.Structure): _fields_ = [('h', ctypes.c_void_p), ('mask', ctypes.c_ulong * 16), ('fl', ctypes.c_int), ('r', ctypes.c_void_p)]
    H = ctypes.CFUNCTYPE(None, ctypes.c_int)(lambda s: None); a = SA(); a.h = ctypes.cast(H, ctypes.c_void_p).value; a.fl = 0x08000000; s = SS(sp, 0, z)
    p = os.fork()
    if p == 0: L.sigaltstack(ctypes.byref(s), None); L.sigaction(10, ctypes.byref(a), None); os.kill(os.getpid(), 10); os._exit(3)
    return os.waitpid(p, 0)[1] & 127
T('a handler there', lambda: [run_there(*x) for x in ((2**64 - 8192, 8192), (2**64 - 4096, 8192), (1 << 63, 1 << 63), (1 << 63, 8192), (8192, 8192), (1 << 47, 8192))])
