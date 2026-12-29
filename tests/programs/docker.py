# what runc, containerd and dockerd lean on beyond containers themselves. Prints the same on Linux and on Bloody Kernel.
import warnings, ctypes, os, errno, struct, threading, tempfile, signal, select, time, socket
warnings.simplefilter("ignore")
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def miss(n): import sys; sys.stderr.write(f"NO NUMBER {n}\n"); return n+100000
def sc(n, *a):
    ctypes.set_errno(0); r = c.syscall(L(M86[n] if n in M86 else miss(n)), *[L(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def T(name, f):
    try: print(name, f(), flush=True)
    except BaseException as e: print(name, 'raised', repr(e), flush=True)
def child(f):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        try: o = repr(f())
        except BaseException as e: o = 'raised ' + repr(e)
        os.write(w, o.encode()); os._exit(0)
    os.close(w); b = b''
    while (x := os.read(r, 65536)): b += x
    os.close(r); os.waitpid(p, 0); return b.decode()
def thread(f):
    o = []; t = threading.Thread(target=lambda: o.append(E(f))); t.start(); t.join(); return o[0]
def E(f, *a):
    try: r = f(*a); return 0 if r is None else r
    except OSError as e: return errno.errorcode[e.errno]
ns = lambda k: os.readlink(f'/proc/thread-self/ns/{k}')
def mid(fd):
    b = ctypes.create_string_buffer(256); r = sc(291, fd, b'', 0x1000, 0x1900, b); return struct.unpack_from('Q', b, 144)[0] if r == 0 else r
def strict():
    def P(): f = sc(430, b'proc', 1); sc(431, f, 6, None, None, 0); m = sc(432, f, 1, 14); os.close(f); return m
    a, b = P(), P(); how = lambda fl, res: struct.pack('QQQ', fl, 0, res); o = [os.fstat(a).st_ino, mid(a) != mid(b), os.stat('/proc').st_ino, os.stat('/sys').st_ino, sc(437, b, b'self', how(0x288000, 0), 24)]; keep = open('/etc/hosts')
    for res in (0, 1, 2, 4, 8, 16, 7):
        t = sc(437, b, b'thread-self', how(0x280000, res & ~6), 24); r = []
        for p, fl in ((b'fd', 0x2a0000), (b'../..', 0x2a0000), (b'fd/%d' % keep.fileno(), 0x2a0000), (b'fd/%d' % keep.fileno(), 0x280000), (b'cwd', 0x280000)):
            x = sc(437, t, p, how(fl, res), 24); r.append(x if isinstance(x, str) else mid(x) == mid(b)); isinstance(x, int) and os.close(x)
        o.append((res, r)); os.close(t)
    return o
def modes():
    d = tempfile.mkdtemp(); os.chdir(d); open('f', 'w').close(); os.mknod('n', 0o20600, os.makedev(1, 3)); os.symlink('f', 's'); o = []
    for p in ('f', 'n', 's', '.'):
        fd = os.open(p, 0x208000); o.append((sc(452, fd, b'', 0o640, 0x1000), oct(os.lstat(p).st_mode), sc(452, fd, b'', 0o600, 0), sc(452, -100, p.encode(), 0o604, 0x100), oct(os.lstat(p).st_mode)))
    return o, sc(452, -100, b'f', 0o600, 0x200), sc(452, 99, b'', 0o600, 0x1000)
T('modes by descriptor', lambda: child(modes))
def fifo():
    d = tempfile.mkdtemp(); os.mkfifo(d + '/p'); r = os.open(d + '/p', os.O_RDONLY | os.O_NONBLOCK); q = select.poll(); q.register(r, 1); e = select.epoll(); e.register(r, 1 | 1 << 31); o = [q.poll(0), e.poll(0), os.read(r, 9)]
    w = os.open(d + '/p', os.O_WRONLY); o += [q.poll(0), e.poll(0)]; os.write(w, b'0'); o += [q.poll(0), e.poll(0), os.read(r, 9), q.poll(0)]; os.close(w); o += [q.poll(0), e.poll(0), os.read(r, 9)]; r2 = os.open(d + '/p', os.O_RDONLY | os.O_NONBLOCK); q = select.poll(); q.register(r2, 1); o += [q.poll(0)]; return [[y[1] for y in x] if isinstance(x, list) else x for x in o]
T('named pipe', fifo)
T('strict paths', lambda: child(strict))
def pidfd():
    b = ctypes.c_int(-1); p = sc(220, 0x1000 | 17, None, ctypes.byref(b), 0, 0)
    if p == 0: os._exit(7)
    r = select.select([b.value], [], [], 5)[0] == [b.value]; s = os.waitid(3, b.value, os.WEXITED); return r, s.si_status, s.si_pid == p, os.get_inheritable(b.value), sc(220, 0x101000 | 17, None, ctypes.byref(b), 0, 0), sc(220, 0x401000 | 17, None, ctypes.byref(b), 0, 0)
T('clone with a descriptor', pidfd)
def threads():
    host = socket.gethostname(); me = {k: ns(k) for k in ('uts', 'net', 'mnt', 'ipc', 'cgroup')}; cwd = os.getcwd(); o = []; hold = threading.Event(); go = threading.Event()
    def f():
        r = sc(97, 0x4000000 | 0x40000000 | 0x8000000); c.sethostname(b'inthread', 8); c.mount(None, b'/', None, 0x44000, None)
        r2 = sc(97, 0x20000); c.mount(None, b'/', None, 0x44000, None); d = tempfile.mkdtemp(); r3 = c.mount(b't', d.encode(), b'tmpfs', 0, None); open(d + '/x', 'w').write('1'); os.chdir(d)
        k = socket.socket(); con = E(k.connect, ('127.0.0.1', 9)); o.append((r, r2, r3, socket.gethostname(), [k for k in me if ns(k) != me[k]], os.listdir('.'), con, d)); go.set(); hold.wait(5); o.append((socket.gethostname(), os.listdir('.')))
    t = threading.Thread(target=f); t.start(); go.wait(5); d = o[0][-1]; o[0] = o[0][:-1]
    out = [socket.gethostname() == host, {k: ns(k) for k in me} == me, os.getcwd() == cwd, os.listdir(d)]; hold.set(); t.join(); return o, out
T('threads apart', lambda: child(threads))
def entering():
    f = os.open('/proc/self/ns/mnt', 0); n = os.open('/proc/self/ns/net', 0); u = os.open('/proc/self/ns/user', 0)
    a = thread(lambda: sc(268, f, 0x20000)); b = thread(lambda: (sc(97, 0x200), sc(268, f, 0x20000), os.getcwd())); d = thread(lambda: (sc(97, 0x40000000), sc(268, n, 0x40000000), ns('net') == os.readlink('/proc/self/ns/net'))); return a, b, d, thread(lambda: (sc(97, 0x10000000), sc(268, u, 0)))
def busy():
    ev = threading.Event(); t = threading.Thread(target=ev.wait); t.start(); r = entering(); ev.set(); t.join(); return r
T('entering from a thread', lambda: child(busy))
def inherits():
    def f():
        sc(97, 0x4000000); c.sethostname(b'above', 5); a = thread(socket.gethostname); p = child(socket.gethostname); c.sethostname(b'later', 5); return a, p, thread(socket.gethostname)
    return thread(f), socket.gethostname() == H
H = socket.gethostname()
T('what a thread passes on', lambda: child(inherits))
def rights():
    s = open('/proc/thread-self/status').read(); return [int(l.split()[1], 16) & 0xffffffff & ~0 for l in s.splitlines() if l.startswith(('CapPrm', 'CapEff', 'CapAmb'))]
few = 1 << 0 | 1 << 5 | 1 << 6 | 1 << 7
def capset(eff, prm, inh=0): return sc(91, struct.pack('Ii', 0x20080522, 0), struct.pack('6I', eff, prm, inh, 0, 0, 0))
def whose(): # another user that keeps what it had, as runc does it before it starts a program
    o = [capset(few, few), sc(167, 8, 1), sc(146, 1000, 7, 7), os.getresuid(), rights(), capset(1, 1), rights(), sc(146, 1000, 9, 9), sc(146, 0, 0, 0), sc(144, 5, 1, 1)]
    return o
def gone(): return [capset(few, few), sc(146, 1000), rights(), capset(1, 1), sc(146, 0)]
def poor(): return [capset(33, 33), sc(146, 1000), sc(144, 1000), sc(147, 0, 0, 0), rights()]
def back(): return [capset(few, few), sc(147, -1, 1000, -1), rights(), sc(147, -1, 0, -1), rights()]
def after(): os.setresuid(1000, 1000, 1000); return [os.popen('grep Cap...: /proc/self/status | grep -v CapBnd').read(), sc(146, 1000)]
def pts():
    o = []
    for opts in (b'newinstance,ptmxmode=0666,mode=0620,gid=5', b''):
        d = tempfile.mkdtemp(); o.append(sc(40, b'devpts', d.encode(), b'devpts', 0, opts)); o.append(sorted((x, os.stat(d + '/' + x).st_ino) for x in os.listdir(d))); o.append(os.stat(d).st_ino)
        m = os.open(d + '/ptmx', os.O_RDWR | os.O_NOCTTY); import fcntl
        fcntl.ioctl(m, 0x40045431, struct.pack('i', 0)); n = struct.unpack('i', fcntl.ioctl(m, 0x80045430, b'1234'))[0]; s = fcntl.ioctl(m, 0x5441, os.O_RDWR | os.O_NOCTTY)
        z = os.stat(d + '/%d' % n); o += [n, os.readlink('/proc/self/fd/%d' % s) == d + '/%d' % n, z.st_ino, oct(z.st_mode), z.st_gid, z.st_rdev]
        f = tempfile.mkdtemp() + '/console'; open(f, 'w').close(); o += [sc(40, b'/proc/self/fd/%d' % s, f.encode(), b'', 4096, b''), os.stat(f).st_rdev]
        os.write(s, b'x'); o.append(os.read(m, 9)); os.close(s); os.close(m); o.append(sorted(os.listdir(d))); o.append([l.split()[3] for l in open('/proc/self/mounts') if l.split()[1] == d])
    return o
def zero(): f = os.open('/proc/self/oom_score_adj', os.O_WRONLY); n = os.write(f, b'7\0'); return n, open('/proc/self/oom_score_adj').read()
def orphan(): # the wish to end with its parent isn't passed on
    sc(167, 1, 9); return child(lambda: (sc(167, 2, B := ctypes.create_string_buffer(4)), B.raw))
T('another user with its rights', lambda: child(whose)); T('without', lambda: child(gone)); T('no right to change', lambda: child(poor)); T('only for a while', lambda: child(back)); T('a program after', lambda: child(after))
T('terminals of its own', lambda: child(lambda: (sc(97, 0x20000), sc(40, b'none', b'/', b'', 0x44000, b''), pts())[2]))
T('ends in a zero', lambda: child(zero)); T('parent', lambda: child(orphan))
