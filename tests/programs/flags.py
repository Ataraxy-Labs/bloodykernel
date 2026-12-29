# what chattr sets on a file (never changes, only grows, not in backups, no reading times), who may, and what statx tells
import ctypes, os, errno, struct, fcntl
L = ctypes.CDLL(None, use_errno=True); L.syscall.restype = ctypes.c_long; l = ctypes.c_long; arm = os.uname().machine == 'aarch64'
N = dict(statx=291, get=468, set=469, access=439) if arm else dict(statx=332, get=468, set=469, access=439)
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def miss(n): import sys; sys.stderr.write(f"NO NUMBER {n}\n"); return n+100000
def sc(n, *a): ctypes.set_errno(0); r = L.syscall(l(N[n]), *[l(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def e(f, *a, **k):
    try: r = f(*a, **k); return 'ok' if r is None or isinstance(r, int) and r > 2 else r
    except OSError as x: return errno.errorcode[x.errno]
def go(uid, f):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        try:
            if uid: os.setgroups([]); os.setresgid(uid, uid, uid); os.setresuid(uid, uid, uid)
            os.write(w, repr(f()).encode())
        except BaseException as x: os.write(w, repr(x).encode())
        os._exit(0)
    os.close(w); d = b''
    while x := os.read(r, 65536): d += x
    os.close(r); os.waitpid(p, 0); return d.decode()
def sx(p, m=0xfff):
    b = ctypes.create_string_buffer(256); r = sc('statx', -100, p.encode(), 0, m, b)
    if r: return r
    mask, blk, at = struct.unpack_from('<IIQ', b, 0); known, = struct.unpack_from('<Q', b, 56); born, ch = struct.unpack_from('<q', b, 80)[0], struct.unpack_from('<q', b, 96)[0]
    return hex(mask & 0x5fff), blk, hex(at & 0x2070), hex(known & 0x203070), (0 < born <= ch) if mask & 0x800 else born
def ask(p, c, n=28, v=b''):
    f = os.open(p, os.O_RDONLY | os.O_NONBLOCK)
    try: b = bytearray(v.ljust(n, b'\0')); fcntl.ioctl(f, c, b); return bytes(b[:8]).rstrip(b'\0').hex() or '0'
    except OSError as x: return errno.errorcode[x.errno]
    finally: os.close(f)
GET, SET, XGET, XSET = 0x80086601, 0x40086602, 0x801c581f, 0x401c5820
def put(p, v): return ask(p, SET, v=struct.pack('<q', v))
os.chdir('/tmp'); os.chmod('/tmp', 0o777); os.umask(0)
def fresh(n): open(n, 'w').write('abc'); os.chown(n, 1000, 1000); return n
print('none', [ask(p, c) for p in ('/tmp', '/proc/version', '/dev/null') for c in (GET, XGET, 0x80047601)], [sx(p) for p in ('/', '/proc', '/proc/version')], [sx('/', m)[0] for m in (0, 0x40, 0x80, 0x800, 0x4000)], os.stat('/proc').st_blksize, flush=True)
f = fresh('f')
for v in (0x40, 0x80, 0x20, 0x10, 1, 0x800, 0xf0, 0): print('set', hex(v), put(f, v), ask(f, GET), ask(f, XGET), sx(f)[2], flush=True)
for v in (8, 0x10, 0x40, 0x80, 0xd8, 0x20, 1, 0): print('setx', hex(v), ask(f, XSET, v=struct.pack('<I', v)), ask(f, GET), end=' ')
print(ask(f, XSET, v=struct.pack('<II', 0, 4096)), ask(f, XSET, v=struct.pack('<IIII', 0, 0, 0, 7)), flush=True)
print('who', go(1000, lambda: [put(f, x) for x in (0x40, 0x10, 0x20, 0)]), go(1001, lambda: [put(f, x) for x in (0x40, 0)]), flush=True)
def tries(p):
    d = os.path.dirname(p); q = d + '/other'; open(q, 'w').close() if not os.path.exists(q) else 0
    r = [e(os.open, p, x) for x in (0, 1, 2, 1 | os.O_APPEND, os.O_RDONLY | os.O_TRUNC, 1 | os.O_APPEND | os.O_TRUNC)]
    return r + [e(os.truncate, p, 1), e(os.chmod, p, 0o600), e(os.chown, p, 5, 5), e(os.utime, p), e(os.utime, p, (1, 1)), e(os.setxattr, p, 'user.a', b'x'), e(os.link, p, d + '/l'), e(os.rename, p, d + '/r'), e(os.rename, q, p), e(os.unlink, p), sc('access', -100, p.encode(), 2, 0)]
os.mkdir('d')
for v in (0x10, 0x20):
    p = fresh('d/x'); put(p, v); print('file', hex(v), tries(p), end=' '); g = os.open(p, os.O_RDWR | os.O_APPEND) if v == 0x20 else os.open(p, 0)
    print([e(os.posix_fallocate, g, 0, 100)], end=' '); put(p, 0); print(e(os.unlink, p), flush=True)
def into(d): return [e(os.open, d + '/n', os.O_CREAT | 1), e(os.mkdir, d + '/m'), e(os.symlink, 'a', d + '/s'), e(os.rename, d + '/other', d + '/k'), e(os.unlink, d + '/other'), e(os.chmod, d, 0o755), e(os.rmdir, d + '/m'), e(os.rmdir, d), e(os.rename, d, 'dd')]
for v in (0x10, 0x20): os.system('rm -rf d; mkdir d; : > d/other'); put('d', v); print('folder', hex(v), into('d'), sorted(os.listdir('d')), end=' '); put('d', 0); print(flush=True)
os.system('rm -rf d dd; mkdir d'); put('d', 0xc0); open('d/a', 'w').close(); os.mkdir('d/b'); os.symlink('a', 'd/c'); print('handed on', ask('d/a', GET), ask('d/b', GET)); put('d', 0)
def fa(n, path, v, size, fl=0, d=-100): b = ctypes.create_string_buffer(v.ljust(64, b'\xff')); r = sc(n, d, path, b, size, fl); return r, b.raw[:40].rstrip(b'\xff').hex() if n == 'get' and r == 0 else ''
k = os.open(f, os.O_RDWR); i = struct.pack('<QIIII', 8 | 0x80, 0, 0, 0, 0)
print('by name', fa('set', b'f', i, 24), fa('get', b'f', b'', 24), fa('get', b'f', b'', 40), fa('get', b'f', b'', 23), fa('get', b'f', b'', 4097), fa('get', b'f', b'', 24, 0x200), fa('get', b'', b'', 24, 0x1000, k), fa('get', b'', b'', 24, 0, k), fa('get', b'f', b'', 24, 0, 99), fa('get', b'nix', b'', 24), fa('set', b'f', i, 32), fa('set', b'f', i + bytes(8), 32), fa('set', b'f', struct.pack('<QQQ', 1 << 40, 0, 0), 24), fa('set', b'f', bytes(24), 24), go(1000, lambda: fa('set', b'f', i, 24)))
