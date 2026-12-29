# debuggers (ptrace). Prints the same on Linux and on Bloody Kernel.
import ctypes, os, struct, errno, signal, time, mmap, sys, threading
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def miss(n): import sys; sys.stderr.write(f"NO NUMBER {n}\n"); return n+100000
def sc(n, *a):
    ctypes.set_errno(0); r = c.syscall(L(M86[n] if n in M86 else miss(n)), *[L(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
S = ctypes.create_string_buffer
def pt(op, pid, addr=0, data=0): return sc(117, op, pid, addr, data)
def T(name, f):
    try: print(name, f(), flush=True)
    except BaseException as e: print(name, 'raised', repr(e), flush=True)
def fork(f):
    p = os.fork()
    if p == 0:
        try: f()
        except BaseException as e: print('kid', repr(e), flush=True)
        finally: os._exit(7)
    return p
WALL = 0x40000000
def st(s):
    if s == 0xffff: return 'went'
    if s & 0xff == 0x7f: return f'stop {s>>8&255}' + (f' event {s>>16}' if s >> 16 else '')
    return f'exit {s>>8}' if s & 127 == 0 else f'killed {s&127}'
def w(p, o=0): q, s = os.waitpid(p, WALL | o); return st(s) if q == p else (0 if q == 0 else ('other', st(s)))
def regs(p, kind=1, n=216):
    b = S(n); v = S(struct.pack('QQ', ctypes.addressof(b), n), 16); r = pt(0x4204, p, kind, v); return b.raw[:struct.unpack('QQ', v.raw)[1]] if r == 0 else r
def setregs(p, raw, kind=1): b = S(raw, len(raw)); return pt(0x4205, p, kind, S(struct.pack('QQ', ctypes.addressof(b), len(raw)), 16))
def R(p): return list(struct.unpack('27Q', regs(p)))
def nr(p): return struct.unpack('q', struct.pack('Q', R(p)[15]))[0]
def setnr(p, n): r = R(p); r[15] = n & (1 << 64) - 1; return setregs(p, struct.pack('27Q', *r))
def info(p):
    b = S(128); r = pt(0x4202, p, 0, b); return struct.unpack('iii', b.raw[:12])[::2] if r == 0 else r
def msg(p): b = S(8); pt(0x4201, p, 0, b); return struct.unpack('Q', b.raw)[0]
def sysinfo(p):
    b = S(96); r = pt(0x420e, p, 96, b)
    if isinstance(r, str): return r
    k = b.raw[0]; a = hex(struct.unpack('I', b.raw[4:8])[0])
    if k in (1, 3): return ['enter', '', 'filter'][k-1], a, struct.unpack('Q', b.raw[24:32])[0], struct.unpack('Q', b.raw[32:40])[0], *((struct.unpack('I', b.raw[80:84])[0],) if k == 3 else ())
    return ('leave', r, struct.unpack('q', b.raw[24:32])[0], b.raw[32]) if k == 2 else ('none', r)
def me(): assert pt(0, 0) == 0; os.kill(os.getpid(), 19)
code = mmap.mmap(-1, 4096, prot=7); base = ctypes.addressof(ctypes.c_char.from_buffer(code))
def asm(w_): code[:len(w_)] = w_; return ctypes.CFUNCTYPE(L, L, L)(base)
svc = lambda n: 0xd2800008 | n << 5
page = mmap.mmap(-1, 4096, flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS); at = ctypes.addressof(ctypes.c_char.from_buffer(page)); page[:16] = b'the watched word'

def basic():
    f = asm(bytes([0xb8, 39, 0, 0, 0, 15, 5, 0xc3]))
    def kid(): me(); f(5, 6); os._exit(page[0])
    p = fork(kid); o = [w(p), info(p), sysinfo(p)]; v = S(8); o += [pt(1, p, at, v), v.raw, pt(4, p, at, struct.unpack('Q', b'Z' * 8)[0]), pt(1, p, 8, v), pt(1, p, at+1, v), v.raw]
    o += [pt(7, p, 0, 99), pt(9999, p), pt(0x4200, p, 0, 1 << 30), pt(16, p), pt(0x4206, p, 0, 0), pt(0x4207, p), pt(0x4208, p), pt(7, p), pt(7, p), w(p), pt(7, p)]; return o

import time
def early():
    def kid():
        me(); q = os.fork()
        if q == 0: os._exit(4)
        os.waitpid(q, 0); os.posix_spawn('/bin/true', ['true'], {}); os.wait(); t = threading.Thread(target=lambda: None); t.start(); t.join(); time.sleep(.3); os.execv('/bin/true', ['true'])
    p = fork(kid); w(p); pt(0x4200, p, 0, 0x7f | 0x100000); o = {}; names = {p: 'A'}; ev = []; pt(7, p); 
    while names:
        q, s = os.waitpid(-1, WALL)
        if q not in names: names[q] = 'BCDEFG'[len(ev and set(x[0] for x in ev)) - 1] if 0 else f'kid{len(o)}'; o[q] = 1
        x = st(s); m = msg(q) if s >> 16 else ''
        if s >> 16 in (1, 2, 3, 5): m = 'pid'
        if s >> 16 == 4: m = 'old pid'
        ev.append((names[q], x, m)); sig = 0
        if not x.startswith('stop'): del names[q]; continue
        if s >> 16 == 0 and s >> 8 & 255 not in (5, 19): sig = s >> 8 & 255
        pt(7, q, 0, sig)
    return [[(a, b) for n, a, b in ev if n == k] for k in ('A', 'kid0', 'kid1', 'kid2')]
def late():
    def kid():
        me(); q = os.fork()
        if q == 0: os._exit(4)
        os.waitpid(q, 0); os.posix_spawn('/bin/true', ['true'], {}); os.wait(); t = threading.Thread(target=lambda: time.sleep(9), daemon=True); t.start(); time.sleep(.2); os.execv('/bin/true', ['true'])
    p = fork(kid); w(p); pt(0x4200, p, 0, 0x7f | 0x100000); o = {}; names = {p: 'A'}; ev = []; pt(7, p); 
    while names:
        q, s = os.waitpid(-1, WALL)
        if q not in names: names[q] = 'BCDEFG'[len(ev and set(x[0] for x in ev)) - 1] if 0 else f'kid{len(o)}'; o[q] = 1
        x = st(s); m = msg(q) if s >> 16 else ''
        if s >> 16 in (1, 2, 3, 5): m = 'pid'
        if s >> 16 == 4: m = 'old pid'
        ev.append((names[q], x, m)); sig = 0
        if not x.startswith('stop'): del names[q]; continue
        if s >> 16 == 0 and s >> 8 & 255 not in (5, 19): sig = s >> 8 & 255
        pt(7, q, 0, sig)
    return [[(a, b) for n, a, b in ev if n == k] for k in ('A', 'kid0', 'kid1', 'kid2')]
T('ended before the exec', early)
T('alive at the exec', late)
def events():
    def kid():
        me(); q = os.fork()
        if q == 0: os._exit(4)
        os.waitpid(q, 0); os.posix_spawn('/bin/true', ['true'], {}); os.wait(); t = threading.Thread(target=lambda: None); t.start(); t.join(); os.execv('/bin/true', ['true'])
    p = fork(kid); w(p); pt(0x4200, p, 0, 0x7f | 0x100000); o = {}; names = {p: 'A'}; ev = []; pt(7, p); 
    while names:
        q, s = os.waitpid(-1, WALL)
        if q not in names: names[q] = 'BCDEFG'[len(ev and set(x[0] for x in ev)) - 1] if 0 else f'kid{len(o)}'; o[q] = 1
        x = st(s); m = msg(q) if s >> 16 else ''
        if s >> 16 in (1, 2, 3, 5): m = 'pid'
        if s >> 16 == 4: m = 'old pid'
        ev.append((names[q], x, m)); sig = 0
        if not x.startswith('stop'): del names[q]; continue
        if s >> 16 == 0 and s >> 8 & 255 not in (5, 19): sig = s >> 8 & 255
        pt(7, q, 0, sig)
    return [[(a, b) for n, a, b in ev if n == k] for k in ('A', 'kid0', 'kid1', 'kid2')]
for k in range(6): T('as it falls', events)
