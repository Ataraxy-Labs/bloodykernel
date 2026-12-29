# programs that lock themselves in: landlock, sealed and secret memory, keyrings, restartable sequences. Prints the same on Linux and on Bloody Kernel.
import ctypes, os, struct, errno, signal, time, mmap, tempfile, socket, sys, threading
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
def child(f):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        try: o = repr(f())
        except BaseException as e: o = ' raised ' + repr(e)
        os.write(w, o.encode()); os._exit(0)
    os.close(w); o = b''
    while x := os.read(r, 65536): o += x
    os.close(r); s = os.waitpid(p, 0)[1]; return o.decode() if s == 0 else (o.decode(), s)
def E(f, *a, **k):
    try: r = f(*a, **k); return 'ok'
    except OSError as e: return errno.errorcode[e.errno]
# landlock
def rs(fs=0, net=0, scope=0, size=24): return sc(444, struct.pack('QQQ', fs, net, scope)[:size], size, 0)
def rule(r, access, path): f = os.open(path, os.O_PATH); x = sc(445, r, 1, struct.pack('=Qi', access, f), 0); os.close(f); return x
def port(r, access, p): return sc(445, r, 2, struct.pack('QQ', access, p), 0)
def lock(r): return sc(167, 38, 1, 0, 0, 0), sc(446, r, 0)
def wr(p, m='w'):
    with open(p, m) as f: f.write('x')
def rd(p):
    with open(p) as f: f.read()
def asks():
    r = rs(4); p = os.open('/etc/passwd', 0)
    o = [sc(444, 0, 0, 1), sc(444, 0, 0, 0), sc(444, b'x'*8, 0, 1), rs(0), rs(1 << 40), rs(1, 9), rs(1, 0, 9), rs(4, 0, 0, 7), sc(444, struct.pack('5Q', 4, 0, 0, 0, 1), 40, 0), sc(444, struct.pack('5Q', 4, 0, 0, 0, 0), 5000, 0)]
    o += [rule(r, 8, '/etc'), rule(r, 0, '/etc'), rule(r, 4, '/etc'), sc(445, 99, 1, struct.pack('=Qi', 4, p), 0), sc(445, p, 1, struct.pack('=Qi', 4, p), 0), sc(445, r, 1, struct.pack('=Qi', 4, 99), 0), sc(445, r, 9, struct.pack('=Qi', 4, p), 0), sc(445, r, 1, struct.pack('=Qi', 4, p), 1), sc(445, r, 1, 0, 0), port(r, 1, 80)]
    o += [sc(446, 99, 0), sc(446, p, 0), sc(446, r, 64), port(rs(0, 1), 1, 70000), port(rs(0, 1), 0, 7), port(rs(0, 1), 2, 7), port(rs(0, 1), 1, 7), rule(rs(12), 12, '/etc/passwd'), E(os.read, r, 5)]
    return o
T('landlock asks', lambda: child(asks))
ALL = 0xffff
def tree():
    for d in ('in', 'in/sub', 'out', 'out/sub'): os.mkdir(d)
    for f in ('in/a', 'in/b', 'out/a', 'out/b'): open(f, 'w').write('hello')
    open('out/x.sh', 'w').write('#!/bin/sh\nexit 0\n'); os.chmod('out/x.sh', 0o755)
tree()
def walls():
    held = open('out/b', 'r+'); r = rs(ALL); o = [rule(r, ALL, 'in'), rule(r, 0xd, '/usr'), rule(r, 0xd, '/lib'), lock(r)]
    o += [E(rd, 'in/a'), E(rd, 'out/a'), E(wr, 'in/a'), E(wr, 'in/new'), E(wr, 'out/a'), E(wr, 'out/new'), E(os.listdir, 'in'), E(os.listdir, 'out'), E(os.stat, 'out/a'), E(os.mkdir, 'in/d'), E(os.mkdir, 'out/d'), E(os.rmdir, 'in/d'), E(os.rmdir, 'out/sub')]
    o += [E(os.unlink, 'in/new'), E(os.unlink, 'out/a'), E(os.symlink, 'a', 'in/l'), E(os.symlink, 'a', 'out/l'), E(os.mkfifo, 'in/p'), E(os.mkfifo, 'out/p'), E(os.rename, 'in/a', 'in/c'), E(os.rename, 'in/c', 'in/sub/a'), E(os.rename, 'in/b', 'out/c'), E(os.rename, 'out/a', 'in/z'), E(os.link, 'in/b', 'in/sub/b'), E(os.link, 'in/b', 'out/c'), E(os.link, 'out/a', 'in/y')]
    o += [E(os.truncate, 'in/b', 2), E(os.truncate, 'out/a', 2), E(held.read), E(held.truncate, 1), E(os.chmod, 'out/a', 0o600), E(os.chdir, 'out'), E(os.open, 'a', os.O_PATH)]
    p = os.fork()
    if p == 0: os._exit([0, 13].index({'ok': 0}.get(E(rd, 'a'), 13)))
    o.append(os.waitpid(p, 0)[1] >> 8); return o
T('landlock walls', lambda: child(walls))
def two():
    r = rs(4 | 2); o = [rule(r, 6, 'in'), lock(r)]; r = rs(4); o += [rule(r, 4, 'out'), lock(r)]
    return o + [E(rd, 'in/b'), E(rd, 'out/a'), E(wr, 'in/b'), E(wr, 'out/a'), E(os.mkdir, 'out/k'), E(os.rename, 'out/k', 'in/k'), E(os.rename, 'out/k', 'out/k2')]
T('landlock twice', lambda: child(two))
def deep():
    o = []
    sc(167, 38, 1, 0, 0, 0)
    for i in range(17): o.append(sc(446, rs(1), 0))
    return o
T('landlock layers', lambda: child(deep))
def run():
    r = rs(1); o = [rule(r, 1, '/usr'), rule(r, 1, '/lib'), lock(r)]
    def go(p):
        k = os.fork()
        if k == 0:
            try: os.execv(p, [p])
            except OSError as e: os._exit(e.errno)
        return os.waitpid(k, 0)[1] >> 8
    return o + [go('out/x.sh'), go('/usr/bin/true')]
T('landlock running', lambda: child(run))
def net():
    l = socket.create_server(('127.0.0.1', 0)); p = l.getsockname()[1]; r = rs(0, 3); o = [port(r, 2, p), port(r, 1, 0), lock(r)]
    a = socket.socket(); b = socket.socket(); d = socket.socket()
    return o + [E(a.connect, ('127.0.0.1', p)), E(b.connect, ('127.0.0.1', 1)), E(b.bind, ('127.0.0.1', 0)), E(d.bind, ('127.0.0.1', 45671))]
T('landlock ports', lambda: child(net))
def scope():
    l = socket.socket(socket.AF_UNIX); l.bind('\0guard-test'); l.listen(); me = os.getpid()
    def kid():
        o = [lock(rs(0, 0, 3))]; s = socket.socket(socket.AF_UNIX); o += [E(s.connect, '\0guard-test'), E(os.kill, me, 0), E(os.kill, os.getpid(), 0)]
        k = os.fork()
        if k == 0: time.sleep(5); os._exit(0)
        o.append(E(os.kill, k, 9)); os.waitpid(k, 0); return o
    return child(kid)
T('landlock scopes', scope)
def right():
    os.setuid(1000); r = rs(4); a = sc(446, r, 0); return a, lock(r)
T('landlock needs a promise', lambda: child(right))
# sealed memory
P = 4096; mm = c.mmap; mm.restype = ctypes.c_long; mm.argtypes = [L, L, ctypes.c_int, ctypes.c_int, ctypes.c_int, L]
def mk(n=4, prot=3, flags=0x22, at=0, fd=-1): return mm(at, n*P, prot, flags, fd, 0)
def seal():
    a = mk(6); ctypes.memset(a, 65, 6*P)
    o = [sc(462, a+1, P, 0), sc(462, a, P, 1), sc(462, a, 0, 0), sc(462, a+P, 2*P, 0), sc(462, a+P, P, 0), sc(226, a, P, 1), sc(226, a+P, P, 1), sc(226, a, 3*P, 1), sc(215, a+2*P, P), sc(215, a, 6*P), sc(216, a+P, P, 2*P, 1), sc(216, a+P, P, 0, 0)]
    o += [mk(1, 3, 0x32, a+P) == -1, ctypes.get_errno() >= 0, sc(233, a+P, P, 4), ctypes.string_at(a+P, 1), sc(215, a+4*P, P), sc(215, a+3*P, P), sc(462, a+2*P, 4*P, 0), sc(462, -4096, P, 0)]
    ro = mk(2, 1); o += [sc(462, ro, P, 0), sc(233, ro, P, 4), sc(233, ro+P, P, 4), sc(233, ro, P, 3)]
    ctypes.memset(a+P, 66, 1); o.append(ctypes.string_at(a+P, 2)); return o
T('sealed memory', lambda: child(seal))
def secret():
    f = sc(447, 0); g = sc(447, 0x80000); o = [f > 2, g > 2, sc(447, 1), os.get_inheritable(g), E(os.ftruncate, f, 8192), os.fstat(f).st_size, E(os.write, f, b'x'), E(os.read, f, 5), E(os.pread, f, 5, 0), mk(2, 3, 2, 0, f)]
    a = mk(2, 3, 1, 0, f); ctypes.memset(a, 67, 8192); b = mk(2, 1, 1, 0, f); o += [a > 0, ctypes.string_at(b+4096, 3), E(os.ftruncate, f, 4096)]
    r, w = os.pipe(); o.append(sc(64, w, L(a), 4)); return o
T('secret memory', lambda: child(secret))
# keyrings
pos = lambda x: x if isinstance(x, str) else x > 0
KC = lambda op, *a: sc(219, op, *a)
def add(t, d, v, ring): return sc(217, t, d, v, len(v) if v else 0, ring)
def text(op, k, n=200): b = S(n); r = KC(op, k, b, n); return r if isinstance(r, str) else (r, b.raw[:min(r, n)])
def keys():
    s = KC(1, 0); a = add(b'user', b'one', b'secret', -3); o = [pos(s), pos(a), text(11, a), text(6, a), text(6, s), KC(11, a, S(3), 3), text(11, s)[1] == struct.pack('i', a), sc(218, b'user', b'one', 0, 0) == a, sc(218, b'user', b'two', 0, 0), KC(10, -3, b'user', b'one', 0) == a, KC(10, -3, b'user', b'no', 0)]
    o += [add(b'user', b'one', b'new', -3) == a, text(11, a), KC(2, a, b'third', 5), text(11, a), KC(2, a, b'', 0), add(b'user', b'e', b'', -3), add(b'nokind', b'e', b'x', -3), add(b'.x', b'e', b'x', -3), add(b'', b'e', b'x', -3), add(b'user', b'', b'x', -3), add(b'user', b'big', b'x'*32768, -3), add(b'logon', b'plain', b'x', -3), add(b'user', b'e', b'x', 12345), add(b'keyring', b'k', b'data', -3), add(b'user', b'e', b'x', -9), add(b'user', b'e', b'x', a)]
    g = add(b'logon', b'svc:me', b'hid', -3); o += [pos(g), text(11, g), text(6, g)]
    r = add(b'keyring', b'inner', None, -3); q = add(b'user', b'deep', b'd', r); o += [pos(r), pos(q), text(6, r), KC(10, -3, b'user', b'deep', 0) == q, KC(8, s, r), KC(8, a, r), KC(9, a, r), KC(9, a, r), KC(8, a, q), KC(30, q, r, -3, 0), KC(9, q, -3), text(11, q)]
    o += [KC(5, a, 0x3f000000), text(11, a), KC(5, a, 0x80000000), KC(5, a, 0), text(11, a), KC(6, a, 0, 0)]
    z = add(b'user', b'z', b'z', -3); o += [KC(15, z, 1), text(11, z), KC(3, z), text(11, z), sc(218, b'user', b'z', 0, 0), KC(3, 12345)]
    y = add(b'user', b'y', b'y', -3); o += [KC(21, y), KC(10, -3, b'user', b'y', 0), KC(7, r), text(11, r), KC(7, z), KC(4, r, -1, -1), KC(99), KC(29, r, 0, 0), KC(29, r, 0, 0), add(b'user', b'e', b'x', r)]
    o += [KC(0, -1, 0), pos(KC(0, -1, 1)), KC(0, -2, 0), pos(KC(0, -2, 1)), pos(KC(0, -4, 0)), pos(KC(0, -5, 0)), KC(0, -6, 0), KC(0, -7, 0), text(6, -1), text(6, -2), text(6, -4), text(6, -5), KC(14, -1), KC(14, 3), KC(14, -1), KC(14, 99), KC(14, 0)]
    b = add(b'user', b'large', b'x'*5000, -3); o += [pos(b), text(11, b, 5000)[0], add(b'big_key', b'q', b'x', -3)]
    e = add(b'user', b'soon', b'x', -3); KC(15, e, 1); time.sleep(1.1); o.append(text(11, e)); return o
T('keys', lambda: child(keys))
def heirs():
    s = KC(1, b'named'); a = add(b'user', b'mine', b'v', -3); t = add(b'user', b'own', b'v', -2)
    def kid(): return KC(0, -3, 0) == s, text(11, a), KC(0, -2, 0), KC(10, -3, b'user', b'mine', 0) == a, KC(1, 0) != s, sc(218, b'user', b'mine', 0, 0), text(6, s)
    def low(): os.setgroups([]); os.setgid(1000); os.setuid(1000); return text(11, a), KC(2, a, b'w', 1), KC(3, a), KC(5, a, 0x3f3f3f3f), text(6, a)
    return child(kid), child(low), KC(1, b'named') == s
T('keys and children', lambda: child(heirs))
# restartable sequences
T('rseq sizes', lambda: (c.getauxval(27), c.getauxval(28)))
code = '''
import ctypes, struct, errno, signal
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long
def sc(n, *a):
    ctypes.set_errno(0); r = c.syscall(L(M86[n] if n in M86 else miss(n)), *[L(x) for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
mm = c.mmap; mm.restype = ctypes.c_long; mm.argtypes = [L, L, ctypes.c_int, ctypes.c_int, ctypes.c_int, L]
A = mm(0, 4096, 3, 0x22, -1, 0); X = mm(0, 4096, 7, 0x22, -1, 0); r = lambda n=32, f=0, s=0x1234, p=A: sc(293, p, n, f, s)
o = [r(32, 1), r(), r(), r(33), r(32, 0, 5), r(32, 1, 5), r(32, 1), r(32, 0, 0x1234, A+8), r(8), r(32, 0, 1, 1 << 60), r()]
# spin inside a sequence until a signal or a switch breaks it: x0 = area, x1 = descriptor
w = [0xd2800002, 0xf9000401, 0x91000442, 0x17ffffff, 0x1234, 0xaa0203e0, 0xd65f03c0]
ctypes.memmove(X, struct.pack('7I', *w), 28); ctypes.memmove(X+256, struct.pack('IIQQQ', 0, 0, X+8, 8, X+20), 32)
c.__clear_cache(L(X), L(X+64)) if hasattr(c, '__clear_cache') else None
f = ctypes.CFUNCTYPE(ctypes.c_ulong, L, L)(X); hits = []
signal.signal(14, lambda *a: hits.append(1)); signal.setitimer(0, .05)
n = f(A, X+256); o += [n > 0, struct.unpack('Q', ctypes.string_at(A+8, 8))[0]]
import time; time.sleep(.06); o.append(hits)
print(o, flush=True)
ctypes.memmove(X+16, struct.pack('I', 0x9999), 4); signal.signal(14, signal.SIG_DFL); signal.signal(10, lambda *a: 0)
import os
p = os.fork()
if p == 0: signal.setitimer(0, .05); signal.signal(14, lambda *a: 0); f(A, X+256); os._exit(0)
print(os.waitpid(p, 0)[1])
'''
import subprocess
T('rseq alone', lambda: subprocess.run([sys.executable, '-c', code], env={'GLIBC_TUNABLES': 'glibc.pthread.rseq=0'}, capture_output=True, text=True).stdout.split('\n'))
def lsm():
    b = S(256); n = S(struct.pack('I', 256), 4); r = sc(461, b, n, 0); ids = struct.unpack(f'{r}Q', b.raw[:8*r]); m = S(struct.pack('I', 4), 4)
    return r >= 2, struct.unpack('I', n.raw)[0] == 8*r, {100, 110} <= set(ids), sc(461, b, m, 0), struct.unpack('I', m.raw)[0] == 8*r, sc(461, b, n, 1), sc(461, b, 0, 0), sc(460, 100, b, 32, 0)
T('lsm', lsm)
