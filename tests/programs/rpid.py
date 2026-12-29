# Descriptors of processes, and the settings that count: numbers of new processes, pipe sizes, timer slack.
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def m86(n):
    if n not in M86: raise SystemExit(f"NO NUMBER {n}")
    return M86[n]
import ctypes, os, errno, struct, fcntl, signal, time
L = ctypes.CDLL(None, use_errno=True)
# Two of these settings are the whole machine's. A guardian outside the test puts them back however it ends.
KEEP = {p: open(p).read() for p in ('/proc/sys/fs/pipe-max-size', '/proc/sys/fs/nr_open')}
def back():
    for p, v in KEEP.items():
        if open(p).read() != v: open(p, 'w').write(v)
work = os.fork()
if work:
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP): signal.signal(s, lambda *a: (back(), os._exit(1)))
    end = time.time() + 25
    try:
        while os.waitpid(work, os.WNOHANG)[0] == 0:
            if time.time() > end: print('raised: took too long'); os.kill(work, 9); break
            time.sleep(.05)
    finally: back()
    os._exit(0)
def e(r): return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def sc(*a): return e(L.syscall(*[ctypes.c_long(x) if isinstance(x, int) else x for x in (m86(a[0]), *a[1:])]))
def info(fd, mask, size=80, null=False):
    b = ctypes.create_string_buffer(struct.pack('Q', mask) + b'\0' * 72, 80)
    r = e(L.ioctl(fd, ctypes.c_ulong(3 << 30 | size << 16 | 0xff << 8 | 11), None if null else b)); v = struct.unpack('QQIIIIIIIIIIIi', b.raw[:64]); return r, v[0], v[2:4], v[5:13], v[13]
def child(f=lambda: time.sleep(60)):
    p = os.fork()
    if p == 0:
        try: f()
        finally: os._exit(7)
    return p
def show(n, *a): print(n, *a, flush=True)
def put(p, s):
    try: h = os.open(p, os.O_WRONLY); os.write(h, s.encode()); os.close(h); return 'ok'
    except OSError as x: return errno.errorcode[x.errno]
def low(f):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        os.setgroups([]); os.setresgid(1000, 1000, 1000); os.setresuid(1000, 1000, 1000); L.prctl(4, 1, 0, 0, 0)
        try: s = repr(f())
        except Exception as x: s = 'broke ' + repr(x)
        os.write(w, s.encode()); os._exit(0)
    os.close(w); s = os.read(r, 65536).decode(); os.close(r); os.waitpid(p, 0); return s
c = child(lambda: (os.setresgid(5, 6, 7), os.setresuid(1, 2, 3), time.sleep(60))); time.sleep(.2); fd = os.pidfd_open(c)
i = info(fd, 0); show('info', i[0], i[1] & 15, i[2] == (c, c), i[3:]); show('exit asked early', info(fd, 8)[1] & 8)
show('bad', info(fd, 0, null=True), info(fd, 0, 32)[0], info(os.open('/dev/null', 0), 0)[0], info(fd, 0, 64)[0])
os.kill(c, 9); time.sleep(.2); show('dead', info(fd, 8)[0], info(fd, 8)[1] & 15); os.waitpid(c, 0); show('gone', info(fd, 0)[0], info(fd, 8)[:2], info(fd, 8)[4], sc(424, fd, 0, None, 0))
c = child(lambda: None); fd = os.pidfd_open(c); os.waitpid(c, 0); show('left', info(fd, 8)[4]); show('as user', low(lambda: (info(os.pidfd_open(os.getppid()), 0)[0], sc(424, os.pidfd_open(os.getppid()), 0, None, 0))))
c = child(); d = os.open(f'/proc/{c}', os.O_RDONLY | os.O_DIRECTORY); show('folder', sc(424, d, 0, None, 0), sc(424, d, 65, None, 0), sc(424, d, 0, None, 1 << 9), sc(424, os.open('/proc', 0), 0, None, 0), sc(424, os.open('/tmp', 0), 0, None, 0), sc(424, os.open('/proc/self/status', 0), 0, None, 0), sc(424, d, 9, None, 0))
os.waitpid(c, 0); show('folder of one gone', sc(424, d, 0, None, 0))
def apart():
    L.unshare(0x20000000); p = os.fork()
    if p == 0: X.append((info(fd, 8)[0], info(fd, 0)[0], info(live, 0)[0], info(os.pidfd_open(1), 0)[2])); os.write(W[1], repr(X).encode()); os._exit(0)
    os.waitpid(p, 0)
X = []; W = os.pipe(); live = os.pidfd_open(os.getpid()); c = child(apart); os.waitpid(c, 0); show('from another space', os.read(W[0], 999).decode())
def ino(): c = child(); o = os.stat(f'/proc/{c}').st_ino, os.stat(f'/proc/{c}/.').st_ino; os.kill(c, 9); os.waitpid(c, 0); return o
a = ino(); put('/proc/sys/kernel/ns_last_pid', str(c)); z = ino(); show('folders have numbers of their own', a[0] == a[1], a[0] != z[0])
c = child(); n = os.pidfd_open(c, os.O_NONBLOCK); b = ctypes.create_string_buffer(128)
show('not waiting', sc(95, 3, n, b, 4, None), sc(95, 3, n, b, 5, None)); os.kill(c, 9); time.sleep(.2); show('then', sc(95, 3, n, b, 4, None), sc(95, 3, n, b, 4, None))
def again(k):
    c = child(lambda: None); a, d = os.pidfd_open(c), os.open(f'/proc/{c}', os.O_RDONLY); os.waitpid(c, 0)
    r = put('/proc/sys/kernel/ns_last_pid', str(c - 1)); z = child(); o = (r, z - c, sc(424, a, 0, None, 0), sc(424, d, 0, None, 0), info(a, 8)[4], sc(95, 3, a, b, 5, None)); os.kill(z, 9); os.waitpid(z, 0); return o
show('the same number again', again(0)); show('a number in use', put('/proc/sys/kernel/ns_last_pid', str(os.getpid() - 1)), (lambda c: (c != os.getpid(), os.kill(c, 9), os.waitpid(c, 0) and 0))(child()))
show('last number', put('/proc/sys/kernel/ns_last_pid', '-1'), put('/proc/sys/kernel/ns_last_pid', 'x'), low(lambda: put('/proc/sys/kernel/ns_last_pid', '500')))
def pipes():
    o = []
    r, w = os.pipe(); o.append(fcntl.fcntl(w, 1032))
    for v in (0, 1, 4097, 65536, 65537, 1 << 20, (1 << 20) + 1, 1 << 31, (1 << 31) + 1):
        o.append((v, e(L.fcntl(w, 1031, ctypes.c_uint(v)))))
    L.fcntl(w, 1031, 65536); os.set_blocking(w, False); o.append(os.write(w, b'x' * 9000)); o.append(e(L.fcntl(w, 1031, 4096))); return o
P = '/proc/sys/fs/pipe-max-size'
show('pipes', pipes()[:7], low(pipes)); show('most', put(P, '5000'), open(P).read()); show('pipes then', pipes(), low(pipes)); show('most', [(put(P, x), open(P).read()) for x in ('0', '1', '-1', '2147483649', '65537', '1048576')], low(lambda: put(P, '4096')))
def slack(): return L.prctl(30), open('/proc/self/timerslack_ns').read()
def kid(f):
    r, w = os.pipe(); p = child(lambda: os.write(w, repr(f()).encode())); os.waitpid(p, 0); return os.read(r, 999).decode()
S = lambda v: L.prctl(29, ctypes.c_ulong(v), 0, 0, 0)
show('slack', slack(), S(1), slack(), S(70000), slack(), kid(lambda: (slack(), S(5), slack(), S(0), slack())), S(0), slack(), put('/proc/self/timerslack_ns', '123'), slack(), put('/proc/self/timerslack_ns', '0'), slack())
c = child(); show('slack of another', put(f'/proc/{c}/timerslack_ns', '9'), open(f'/proc/{c}/timerslack_ns').read()); os.kill(c, 9); os.waitpid(c, 0)
import resource; resource.setrlimit(resource.RLIMIT_NOFILE, (9000, 9000)); os.dup2(1, 5000); N = '/proc/sys/fs/nr_open'; was = open(N).read()
def alone(clone):
    # a table of descriptors shared with another program, and one that is not
    c = L.syscall(ctypes.c_long(56), ctypes.c_long(17 | (0x400 if clone else 0)), None, None, None, None)
    if c == 0: time.sleep(.6); os._exit(0)
    try: h = os.open(N, os.O_WRONLY); r = os.write(h, b'4096'), e(L.unshare(0x400)), e(L.syscall(ctypes.c_long(56), ctypes.c_long(17), None, None, None, None))
    finally: os.lseek(h, 0, 0); os.write(h, was.strip().encode())
    if r[2] == 0: os._exit(0)
    return r if r[2] == 'EMFILE' else r[:2]
show('few', kid(lambda: alone(True)), kid(lambda: alone(False)), put(N, '32'))
os._exit(0)
