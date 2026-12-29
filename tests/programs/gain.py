# ways for a program without rights to gain some; each must fail as on Linux
import ctypes, os, errno, struct, shutil, socket
L = ctypes.CDLL(None, use_errno=True); L.syscall.restype = ctypes.c_long; l = ctypes.c_long; L.ptrace.restype = ctypes.c_long; arm = os.uname().machine == 'aarch64'
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def miss(n): import sys; sys.stderr.write(f"NO NUMBER {n}\n"); return n+100000
def sc(n, *a):
    ctypes.set_errno(0); r = L.syscall(l(n), *[l(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def pt(op, p, a=0, d=0): ctypes.set_errno(0); r = L.ptrace(l(op), l(p), l(a), l(d)); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def T(n, f):
    try: r = f()
    except OSError as e: r = errno.errorcode[e.errno]
    print(n, r, flush=True)
def low(f, u=1000):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        os.setgroups([]); os.setresgid(u, u, u); os.setresuid(u, u, u)
        try: os.write(w, repr(f()).encode())
        except OSError as e: os.write(w, errno.errorcode[e.errno].encode())
        os._exit(0)
    os.close(w); d = b''
    while x := os.read(r, 65536): d += x
    os.close(r); s = os.waitpid(p, 0)[1]; return d.decode() + (f' status {s}' if s else '')
os.makedirs('/var/gain', exist_ok=True); os.chmod('/var/gain', 0o755); shutil.copy(shutil.which('python3'), '/var/gain/py'); os.chown('/var/gain/py', 0, 0); os.chmod('/var/gain/py', 0o4755)
who = 'import os; print(os.getresuid(), flush=True)'
def ran(traced):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        os.dup2(w, 1)
        if traced: pt(0, 0)
        os.execv('/var/gain/py', ['py', '-c', who])
    os.close(w)
    while True:
        _, s = os.waitpid(p, 0)
        if not os.WIFSTOPPED(s): break
        sig = os.WSTOPSIG(s); pt(7, p, 0, 0 if sig == 5 else sig)
    return os.read(r, 100).decode().strip(), s
T('set-id, alone', lambda: low(lambda: ran(False))); T('set-id, followed', lambda: low(lambda: ran(True))); T('set-id, followed by root', lambda: ran(True))
def sleeper(ids, fd=None):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        os.setgroups([]); os.setresgid(ids[1], ids[1], ids[1]); os.setresuid(*ids[0]); L.prctl(4, 1, 0, 0, 0); os.write(w, b'x')
        import time; time.sleep(60); os._exit(0)
    os.read(r, 1); os.close(r); os.close(w); return p
secret = os.open('/etc/shadow' if os.path.exists('/etc/shadow') else '/etc/passwd', os.O_RDONLY)
for name, ids in (('same', ((1000,) * 3, 1000)), ('run as root', ((1000, 0, 0), 1000)), ('saved root', ((1000, 1000, 0), 1000)), ('other group', ((1000,) * 3, 1001)), ('other', ((2000,) * 3, 1000)), ('root', ((0, 0, 0), 0))):
    p = sleeper(ids)
    def go():
        fd = os.pidfd_open(p); a = sc(438, fd, secret, 0); a = 'got it' if isinstance(a, int) else a; b = sc(438, fd, 999, 0)
        c = pt(0x4206, p); c == 0 and pt(17, p)
        return a, b, c
    T('descriptors and following: ' + name, lambda: low(go)); os.kill(p, 9); os.waitpid(p, 0)
def space():
    L.prctl(4, 1, 0, 0, 0)
    if L.unshare(0x10020000): return errno.errorcode[ctypes.get_errno()]
    [os.write(os.open('/proc/self/' + a, os.O_WRONLY), b) for a, b in (('setgroups', b'deny'), ('uid_map', b'0 1000 1'), ('gid_map', b'0 1000 1'))]; return None
def again():
    if e := space(): return e
    f = sc(433, -100, b'/', 0); o = [f if isinstance(f, str) else 'open']
    if isinstance(f, int): o += [sc(431, f, 0, b'ro', None, 0), sc(431, f, 7, None, None, 0)]
    ctypes.set_errno(0); r = L.mount(None, b'/', None, 0x21, None); o.append(r if r == 0 else errno.errorcode[ctypes.get_errno()])
    m = sc(428, -100, b'/', 1); at = ctypes.create_string_buffer(struct.pack('4Q', 0x100000, 0, 0, os.open('/proc/self/ns/user', 0)), 32)
    if isinstance(m, int): x = sc(442, m, b'', 0x1000, at, 32); o.append('no' if isinstance(x, str) else 'OTHER OWNERS')
    return o
T('the root of all, from a space of its own', lambda: low(again)); os.path.exists('/var/gain/w') or open('/var/gain/w', 'w').write('x'); T('still to write', lambda: os.path.exists('/var/gain/w'))
print('absurd', flush=True)
buf = ctypes.create_string_buffer(4096); at = ctypes.addressof(buf); NQ = 138 if arm else 129
T(' siginfo', lambda: [sc(NQ, os.getpid(), 0, x) for x in (-1, -8, -9, 1 << 62)])
def offs(s):
    if L.unshare(0x80): return errno.errorcode[ctypes.get_errno()]
    try: os.write(os.open('/proc/self/timens_offsets', os.O_WRONLY), s.encode()); return 'taken'
    except OSError as e: return errno.errorcode[e.errno]
def kid(f, *a):
    r, w = os.pipe(); p = os.fork()
    if p == 0: os.write(w, repr(f(*a)).encode()); os._exit(0)
    os.close(w); d = os.read(r, 4096); os.close(r); os.waitpid(p, 0); return d.decode()
T(' clocks', lambda: [kid(offs, x) for x in ('monotonic 99999999999999 0\n', 'monotonic -99999999999999 0\n', 'boottime 99999999999999999999999 0\n', 'monotonic 5 999999999\n', 'monotonic 5 1000000000\n')])
a, b = socket.socketpair(); SM, RM = (211, 212) if arm else (46, 47)
def msg(*v): return ctypes.create_string_buffer(struct.pack('7Q', *v), 56)
T(' messages', lambda: [sc(SM, a.fileno(), x, 0x40) for x in (-1, -16, -48, 1 << 62)] + [sc(SM, a.fileno(), msg(0, 0, i, n, c, m, 0), 0x40) for i, n, c, m in ((2**64 - 8, 1, 0, 0), (at, 2**63, 0, 0), (0, 0, at, 2**64 - 8), (0, 0, 2**64 - 8, 64))])
