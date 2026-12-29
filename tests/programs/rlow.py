# limits, processors, urgency and file rights: a root of its own user space is nobody outside, and others' programs are not one's own
import ctypes, os, errno, struct, time, resource
L = ctypes.CDLL(None, use_errno=True); L.syscall.restype = ctypes.c_long; l = ctypes.c_long; arm = os.uname().machine == 'aarch64'; B = ctypes.create_string_buffer
N = dict(aff=122, sets=119, setp=118, seta=274, prio=140, prl=261, clone3=435) if arm else dict(aff=203, sets=144, setp=142, seta=314, prio=141, prl=302, clone3=435)
def put_(p, s):
    f = os.open(p, os.O_WRONLY)
    try: return os.write(f, str(s).encode()) and 'ok'
    finally: os.close(f)
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def miss(n): import sys; sys.stderr.write(f"NO NUMBER {n}\n"); return n+100000
def sc(n, *a): ctypes.set_errno(0); r = L.syscall(l(N[n]), *[l(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def e(f):
    try: return f()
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
def space(*flags):
    if L.unshare(0x10000000): return errno.errorcode[ctypes.get_errno()]
    m = str(UID)
    L.prctl(4, 1, 0, 0, 0); put_('/proc/self/setgroups', 'deny'); put_('/proc/self/uid_map', f'0 {m} 1'); put_('/proc/self/gid_map', f'0 {m} 1'); return os.getuid()
UID = 1000
def raise_(what):
    def more(a, b):
        try: resource.setrlimit(what, (a, b)); return 'ok'
        except (ValueError, OSError): return 'no'
    s, h = resource.getrlimit(what); a = 1000 if h == -1 or h > 2000 else h // 2; resource.setrlimit(what, (a // 2, a)); return more(a // 2, a + 1)
W = (resource.RLIMIT_NPROC, resource.RLIMIT_CORE, resource.RLIMIT_MEMLOCK, resource.RLIMIT_NOFILE)
def pr(*a): ctypes.set_errno(0); r = L.prctl(*[ctypes.c_ulong(x) for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
print('limits', go(1000, lambda: [raise_(w) for w in W]), go(1000, lambda: (space(), [raise_(w) for w in W])), flush=True)
print('flusher', go(1000, lambda: pr(57, 1, 0, 0, 0)), go(1000, lambda: (space(), pr(57, 1, 0, 0, 0))), go(0, lambda: pr(57, 1, 0, 0, 0)), flush=True)
def victim(uid):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        if uid: os.setgroups([]); os.setresgid(uid, uid, uid); os.setresuid(uid, uid, uid)
        os.write(w, b'x'); time.sleep(99); os._exit(0)
    os.read(r, 1); os.close(r); os.close(w); return p
def steer(v):
    m = B(struct.pack('Q', 1), 8); z = B(4); a = B(struct.pack('IIQiIQQQ', 48, 0, 0, 0, 0, 0, 0, 0), 48); q = B(struct.pack('2Q', 100, 100), 16)
    return dict(aff=sc('aff', v, 8, m), sets=sc('sets', v, 0, z), batch=sc('sets', v, 3, z), setp=sc('setp', v, z), seta=sc('seta', v, a, 0), prio=sc('prio', 0, v, 5), user=sc('prio', 0, v, 7), prl=sc('prl', v, 4, q, 0), none=sc('sets', 999999, 0, z))
for a in (0, 1000, 2000):
    for b in (0, 1000, 2000):
        v = victim(a); print(f'{b} steers {a}', go(b, lambda: steer(v)), flush=True); os.kill(v, 9); os.waitpid(v, 0)
v = victim(1000); print('a root of 2000 steers 1000', (globals().__setitem__('UID', 2000), go(2000, lambda: (space(), steer(v))))[1], flush=True); os.kill(v, 9); os.waitpid(v, 0); UID = 1000
print('sooner', go(1000, lambda: [sc('prio', 0, 0, x) for x in (5, 3, 6)]), go(1000, lambda: (space(), [sc('prio', 0, 0, x) for x in (5, 3)])), flush=True)
os.makedirs('/tmp/r', exist_ok=True); os.chmod('/tmp/r', 0o777)
for n, u in (('mine', 1000), ('theirs', 0), ('else', 2000)): open('/tmp/r/' + n, 'w').write('x'); os.chmod('/tmp/r/' + n, 0o777); os.chown('/tmp/r/' + n, u, u)
v2 = struct.pack('5I', 0x02000001, 1, 0, 0, 0)
def put(n): return e(lambda: os.setxattr('/tmp/r/' + n, 'security.capability', v2) or 'ok')
def get(n): return e(lambda: os.getxattr('/tmp/r/' + n, 'security.capability').hex())
print('file rights', go(1000, lambda: [put(n) for n in ('mine', 'theirs', 'else')]), go(1000, lambda: (space(), [(put(n), get(n)) for n in ('mine', 'theirs', 'else')])), flush=True)
print('as seen outside', get('mine'), get('theirs')); print('taken away', go(1000, lambda: (space(), [e(lambda: os.removexattr('/tmp/r/' + n, 'security.capability') or 'ok') for n in ('mine', 'theirs')])))
print('by root', put('theirs'), get('theirs'), go(1000, lambda: (space(), e(lambda: os.removexattr('/tmp/r/theirs', 'security.capability') or 'ok'))))
def pick(sp):
    if sp: space()
    a = B(struct.pack('8Q', 0, 0, 0, 0, 17, 0, 0, 0) + struct.pack('2Q', ctypes.addressof(T), 1), 80); r = sc('clone3', a, 80)
    if r == 0: os._exit(0)
    return r if isinstance(r, str) else os.waitpid(r, 0)[1]
T = B(struct.pack('I', 77777), 4)
print('own number', go(1000, lambda: pick(False)), go(1000, lambda: pick(True)), go(0, lambda: pick(False)))
print('whiteout', go(1000, lambda: (open('/tmp/r/w', 'w').close(), L.syscall(l(276 if arm else 316), l(-100), B(b'/tmp/r/w'), l(-100), B(b'/tmp/r/w2'), l(4)), ctypes.get_errno())[1:]))
