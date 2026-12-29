# shared memory, semaphores, messages and POSIX queues: owner and mode
import ctypes, os, errno, struct
L = ctypes.CDLL(None, use_errno=True); L.syscall.restype = ctypes.c_long; l = ctypes.c_long; arm = os.uname().machine == 'aarch64'
N = dict(shmget=194, shmctl=195, shmat=196, shmdt=197, semget=190, semctl=191, semtimed=192, semop=193, msgget=186, msgctl=187, msgrcv=188, msgsnd=189, mqo=180, mqu=181) if arm else dict(shmget=29, shmctl=31, shmat=30, shmdt=67, semget=64, semctl=66, semtimed=220, semop=65, msgget=68, msgctl=71, msgrcv=70, msgsnd=69, mqo=240, mqu=241)
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def miss(n): import sys; sys.stderr.write(f"NO NUMBER {n}\n"); return n+100000
def sc(n, *a): ctypes.set_errno(0); r = L.syscall(l(N[n]), *[l(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def ok(r): return r if isinstance(r, str) else 'ok'
def child(who, f):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        try:
            if who: os.setgroups([]); os.setresgid(who[1],) if 0 else os.setresgid(who[1], who[1], who[1]); os.setresuid(who[0], who[0], who[0])
            os.write(w, repr(f()).encode())
        except BaseException as x: os.write(w, repr(x).encode())
        os._exit(0)
    os.close(w); d = b''
    while x := os.read(r, 65536): d += x
    os.close(r); os.waitpid(p, 0); return eval(d.decode()) if d[:1] in b'[({0123456789' or d[:1] == b"'" else d.decode()
B = ctypes.create_string_buffer
def key(k, n):
    class x: pass
    return k * 1000 + n
WHO = {'owner': (1000, 1000), 'group': (2000, 1000), 'other': (2000, 2000), 'root': None}; K = 0x51000
def shm(i, k):
    o = [ok(sc('shmget', k, 100, f)) for f in (0, 0o400, 0o600, 0o200, 0o777)]
    for f in (0, 0o10000, 0o100000):
        r = sc('shmat', i, 0, f); o.append(ok(r)); isinstance(r, int) and sc('shmdt', r)
    b = B(256); o.append(ok(sc('shmctl', i, 2, b))); return o
def setmode(n, i, m, who, *mid):
    # what stat gave, with another mode, put back
    b = B(256); r = sc(n, i, *mid, 2, b)
    if isinstance(r, str): return r
    d = bytearray(b.raw); struct.pack_into('I', d, 20, m)
    if who: struct.pack_into('II', d, 4, *who)
    b = B(bytes(d), 256); return ok(sc(n, i, *mid, 1, b))
def sem(i, k):
    b = B(256); op = lambda n: B(struct.pack('HhH', 0, n, 0o4000), 6); v = B(struct.pack('HH', 1, 1), 4)
    return [ok(sc('semget', k, 1, f)) for f in (0, 0o400, 0o600)] + [ok(sc('semctl', i, 0, c, 0)) for c in (12, 11, 14, 15)] + [ok(sc('semctl', i, 0, 16, 1)), ok(sc('semctl', i, 0, 13, b)), ok(sc('semctl', i, 0, 17, v)), ok(sc('semctl', i, 0, 2, b)), ok(sc('semop', i, op(1), 1)), ok(sc('semop', i, op(0), 1)), ok(sc('semop', i, op(-1), 1))]
def msg(i, k):
    b = B(256); m = B(struct.pack('q', 1) + b'hi', 16)
    return [ok(sc('msgget', k, f)) for f in (0, 0o400, 0o600)] + [ok(sc('msgsnd', i, m, 2, 0o4000)), ok(sc('msgrcv', i, b, 2, 0, 0o4000)), ok(sc('msgctl', i, 2, b))]
def end(n, i, *mid): return ok(sc(n, i, *mid, 0, 0))
n = 0
for mode in (0o600, 0o660, 0o666, 0o640, 0o444, 0o200, 0):
    for name, make, use, ctl, mid in (('shm', lambda k: sc('shmget', k, 100, 0o3000 | mode), shm, 'shmctl', ()), ('sem', lambda k: sc('semget', k, 2, 0o3000 | mode), sem, 'semctl', (0,)), ('msg', lambda k: sc('msgget', k, 0o3000 | mode), msg, 'msgctl', ())):
        for w in WHO:
            n += 1; i = child(WHO['owner'], lambda: make(K + n)); print(name, oct(mode), w, child(WHO[w], lambda: use(i, K + n)), 'set', child(WHO[w], lambda: setmode(ctl, i, 0o666, None, *mid)), 'end', child(WHO[w], lambda: end(ctl, i, *mid)), 'again', child(None, lambda: end(ctl, i, *mid)), flush=True)
def given():
    global n; n += 1; i = child(None, lambda: sc('shmget', K + n, 100, 0o3600)); a = child((2000, 2000), lambda: ok(sc('shmat', i, 0, 0))); b = child(None, lambda: setmode('shmctl', i, 0o600, (2000, 2000))); c = child((2000, 2000), lambda: ok(sc('shmat', i, 0, 0)))
    s = B(256); sc('shmctl', i, 2, s); return a, b, c, struct.unpack_from('5I', s.raw, 4), child((2000, 2000), lambda: end('shmctl', i))
print('given away', given())
for mode in (0o600, 0o660, 0o644, 0o622, 0):
    os.umask(0); print('queue', oct(mode), child((1000, 1000), lambda: ok(sc('mqo', B(b'q'), 0o302, mode, 0))), {w: child(WHO[w], lambda: [ok(sc('mqo', B(b'q'), f, 0, 0)) for f in (0, 1, 2, 0o102, 0o302)]) for w in WHO}, 'end', child((2000, 1000), lambda: ok(sc('mqu', B(b'q')))), child((1000, 1000), lambda: ok(sc('mqu', B(b'q')))), flush=True)
os.umask(0o77); print('umask', child((1000, 1000), lambda: ok(sc('mqo', B(b'q'), 0o302, 0o666, 0))), child((2000, 2000), lambda: ok(sc('mqo', B(b'q'), 0, 0, 0))), child(None, lambda: ok(sc('mqu', B(b'q')))))
big = lambda a, b: B(struct.pack('8q', 0, a, b, 0, 0, 0, 0, 0), 64)
print('sizes', [child(w, lambda: [(ok(sc('mqo', B(b'q'), 0o302, 0o600, big(a, b))), ok(sc('mqu', B(b'q')))) for a, b in ((10, 8192), (11, 8192), (10, 8193))]) for w in ((1000, 1000), None)])
