# who may leave the group mark on a file, who may open unseen, and what stat, chown, openat2 and file handles say to wrong questions
import ctypes, os, errno, struct
L = ctypes.CDLL(None, use_errno=True); L.syscall.restype = ctypes.c_long; l = ctypes.c_long; arm = os.uname().machine == 'aarch64'
N = dict(chownat=54, statat=79, statx=291, openat2=437, name=264, byh=265) if arm else dict(chownat=260, statat=262, statx=332, openat2=437, name=303, byh=304)
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def miss(n): import sys; sys.stderr.write(f"NO NUMBER {n}\n"); return n+100000
def sc(n, *a): ctypes.set_errno(0); r = L.syscall(l(N[n]), *[l(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def e(f, *a, **k):
    try: return f(*a, **k)
    except OSError as x: return errno.errorcode[x.errno]
def go(uid, groups, f):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        try:
            os.setgroups(groups); os.setresgid(uid, uid, uid); os.setresuid(uid, uid, uid); os.write(w, repr(f()).encode())
        except BaseException as x: os.write(w, repr(x).encode())
        os._exit(0)
    os.close(w); d = b''
    while x := os.read(r, 65536): d += x
    os.close(r); os.waitpid(p, 0); return d.decode()
def m(p): s = os.stat(p); return oct(s.st_mode & 0o7777), s.st_uid, s.st_gid
os.umask(0); os.chdir('/tmp'); os.chmod('/tmp', 0o777)
os.mkdir('d'); os.chown('d', 1000, 8); os.chmod('d', 0o2777); open('d/f', 'w').close(); os.chown('d/f', 1000, 8)
def make(t):
    out = []
    for i, (mode, mask) in enumerate([(0o2777, 0), (0o2777, 0o10), (0o2767, 0), (0o6755, 0o22)]):
        os.umask(mask); n = f'd/{t}{i}'; os.close(os.open(n, os.O_CREAT | os.O_WRONLY, mode)); out.append(m(n)); os.mknod(n + 'k', mode | 0o10000); out.append(m(n + 'k')); os.mkdir(n + 'd', mode); out.append(m(n + 'd'))
        x = os.open('d', os.O_TMPFILE | os.O_RDWR, mode); s = os.fstat(x); out.append((oct(s.st_mode & 0o7777), s.st_gid)); os.close(x)
    os.umask(0); return out
print('made by another', go(1000, [], lambda: make('a')), flush=True)
print('made by a member', go(1000, [8], lambda: make('b')), flush=True)
print('made by root', go(0, [], lambda: make('c')), flush=True)
def ch(p): r = []; [r.append((e(os.chmod, p, x), m(p))) for x in (0o2755, 0o6777, 0o2700)]; return r
for g in ([], [8]): print('changed', g, go(1000, g, lambda: ch('d/f')), go(1000, g, lambda: ch('d')), flush=True)
os.chmod('d', 0o777); open('o', 'w').close(); os.chmod('o', 0o666)
print('unseen', [go(u, [], lambda: type(e(os.open, p, os.O_RDONLY | os.O_NOATIME))) for u in (0, 1000) for p in ('o', 'd/f')], go(1000, [], lambda: e(os.open, 'o', os.O_RDONLY | os.O_NOATIME)))
b = ctypes.create_string_buffer(256); f = os.open('o', os.O_RDWR)
print('stat', [sc('statat', -100, b'o', b, x) for x in (0, 0x100, 0x800, 0x2000, 0x4000, 0x6000, 0x200, 9999, -1)], [sc('statx', -100, b'o', x, y, b) for x, y in ((0, 0), (0x6000, 0), (-1, 0), (0, 0xffffffff), (0, 0x80000000), (0, 0x7fffffff))])
print('chown', [sc('chownat', f, p, 5, 5, x) for p in (b'o', b'') for x in (0, 0x100, 0x1000, 0x1100, 0x200, 9999)], sc('chownat', -100, b'd/f', 7, 7, 0x1000), m('d/f'), m('o'), go(1000, [], lambda: sc('chownat', -100, b'o', 1, 1, 9999)))
def o2(size, extra=b''): h = ctypes.create_string_buffer(struct.pack('<QQQ', 0, 0, 0) + extra + b'\0' * 8200); r = sc('openat2', -100, b'o', h, size); return r if isinstance(r, str) else 'ok'
print('openat2', o2(24), o2(32), o2(32, b'\0' * 7 + b'x'), o2(25, b'\0x'), o2(4096), o2(4097), o2(23), o2(0))
h = ctypes.create_string_buffer(struct.pack('<II', 128, 0) + bytes(128)); i = ctypes.c_int(); r = sc('name', -100, b'o', h, ctypes.byref(i), 0)
p = os.pipe()[0]; q = os.open('/proc', os.O_RDONLY); print('handles', r, [x if isinstance(x, str) else 'ok' for x in [sc('byh', d, h, 0) for d in (-100, f, p, q, 99)]])
