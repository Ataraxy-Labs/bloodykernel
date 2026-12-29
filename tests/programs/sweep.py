import warnings; warnings.simplefilter("ignore")
# the corners that used to be refused. Prints the same on Linux and on Bloody Kernel.
import ctypes, os, struct, errno, signal, time, select, threading, mmap, tempfile, sys, fcntl, resource, socket, stat
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long; c.mmap.restype = ctypes.c_void_p
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def miss(n): import sys; sys.stderr.write(f"NO NUMBER {n}\n"); return n+100000
def sc(n, *a):
    ctypes.set_errno(0); r = c.syscall(L(M86[n] if n in M86 else miss(n)), *[L(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
S = ctypes.create_string_buffer
def E(f, *a):
    try: return f(*a)
    except OSError as e: return errno.errorcode[e.errno]
def T(name, f):
    try: print(name, f(), flush=True)
    except BaseException as e: print(name, 'raised', repr(e), flush=True)
TMP = tempfile.mkdtemp(); ROOT = tempfile.mkdtemp(dir='/var/tmp'); os.chdir(TMP)
def fork(f):
    p = os.fork()
    if p == 0:
        try: r = f(); os._exit(r if isinstance(r, int) else 0)
        except BaseException as e: print('child', repr(e), flush=True)
        os._exit(77)
    return p
def code(p): return os.waitstatus_to_exitcode(os.waitpid(p, 0)[1])
F = lambda n, *f: os.open(n, *(f or (os.O_RDWR | os.O_CREAT,)))
# named pipes and pipes
def fifo():
    os.mkfifo('p'); f = os.open('p', os.O_RDWR); os.write(f, b'round'); a = os.read(f, 9); w = os.open('p', os.O_WRONLY | os.O_NONBLOCK); os.write(w, b'x'); r = select.select([f], [f], [], 0); n = fcntl.ioctl(f, 0x541b, bytes(4)); os.close(w); b = os.read(f, 1); os.set_blocking(f, False)
    return a, len(r[0]), len(r[1]), n, b, E(os.read, f, 1), E(os.lseek, f, 0, 0), oct(fcntl.fcntl(f, 3) & 0o3), stat.S_ISFIFO(os.fstat(f).st_mode)
T('fifo both ways', fifo)
def bigv():
    r, w = os.pipe(); n = 3 << 20
    def kid(): os.close(r); return 0 if os.writev(w, [b'a' * (1 << 20), b'b' * (1 << 20), b'c' * (1 << 20)]) == n else 1
    p = fork(kid); os.close(w); got = b''
    while True:
        x = os.read(r, 65536)
        if not x: break
        got += x
    return len(got), got[0:1], got[1 << 20:(1 << 20) + 1], got[-1:], code(p)
T('large writev', bigv)
def dev():
    os.mknod('null', 0o666 | stat.S_IFCHR, os.makedev(1, 3)); os.mknod('zero', 0o600 | stat.S_IFCHR, os.makedev(1, 5)); os.mknod('odd', 0o600 | stat.S_IFCHR, os.makedev(240, 7)); os.mknod('blk', 0o600 | stat.S_IFBLK, os.makedev(259, 99)); f = F('null', os.O_RDWR); z = F('zero', os.O_RDWR)
    return os.write(f, b'x'), os.read(f, 1), os.read(z, 3), E(os.open, 'odd', 0) in ('ENXIO', 'EPERM'), E(os.open, 'blk', 0) in ('ENXIO', 'EPERM'), [(stat.S_IFMT(os.stat(x).st_mode), os.stat(x).st_rdev) for x in ('null', 'odd', 'blk')]
os.chdir(ROOT); T('device files', dev); os.chdir(TMP)
def white():
    open('w1', 'w').write('w'); r = sc(276, -100, b'w1', -100, b'w2', 4); s = os.lstat('w1'); a = open('w2').read(); os.unlink('w1'); return r, stat.S_ISCHR(s.st_mode), s.st_rdev, a, sc(276, -100, b'w2', -100, b'w3', 5), os.path.exists('w3'), sc(276, -100, b'w3', -100, b'w3', 6), sc(276, -100, b'w3', -100, b'w3', 8)
T('whiteout', white)
# rights, owners and times of things without a name
def things():
    r, w = os.pipe(); s = socket.socket(socket.AF_UNIX); e = os.eventfd(0); p = select.epoll(); t = os.memfd_create('m'); o = []
    for f in (r, s.fileno(), e, p.fileno(), t): o.append((E(os.fchmod, f, 0o640), oct(os.fstat(f).st_mode), E(os.fchown, f, 5, 6), os.fstat(f).st_uid, os.fstat(f).st_gid, E(os.utime, f, (5, 6)), int(os.fstat(f).st_mtime) == 6))
    return o, oct(os.fstat(w).st_mode), os.fstat(w).st_uid
T('rights of nameless things', things)
def times():
    open('t', 'w'); o = []
    for a, m in ((-5, -100), (0, -1), (1 << 33, 1 << 33), (-(1 << 31), 15000000000), (-2.5, 3.25)): os.utime('t', (a, m)); s = os.stat('t'); o.append((s.st_atime, s.st_mtime))
    os.utime('t', ns=(-1, -1000000001)); s = os.stat('t'); return o, s.st_atime_ns, s.st_mtime_ns
T('old and far times', times)
# signals for files
def asy():
    got = []; signal.signal(signal.SIGIO, lambda n, f: got.append(n)); signal.signal(signal.SIGUSR1, lambda n, f: got.append(n)); r, w = os.pipe(); a, b = socket.socketpair(); f = r
    o = [fcntl.fcntl(f, 9), fcntl.fcntl(f, 8, os.getpid()), fcntl.fcntl(f, 9) == os.getpid(), fcntl.fcntl(f, 11), fcntl.fcntl(f, 3)]
    fcntl.fcntl(f, 4, 0x2000); o.append(oct(fcntl.fcntl(f, 3))); os.write(w, b'1'); time.sleep(.01); o.append(list(got)); fcntl.fcntl(f, 10, signal.SIGUSR1); os.write(w, b'2'); time.sleep(.01); o += [list(got), fcntl.fcntl(f, 11)]
    fcntl.fcntl(f, 4, 0); os.write(w, b'3'); time.sleep(.01); o.append(len(got)); got.clear()
    fcntl.fcntl(a, 8, os.getpid()); fcntl.fcntl(a, 4, 0x2000); b.send(b'x'); time.sleep(.01); o.append(list(got)); got.clear()
    x = S(struct.pack('ii', 1, os.getpid())); o += [sc(25, r, 15, x), sc(25, r, 16, x), struct.unpack('ii', x.raw[:8]) == (1, os.getpid()), E(fcntl.fcntl, r, 8, 999999), E(fcntl.fcntl, r, 10, 65), sc(25, r, 15, S(struct.pack('ii', 9, 1)))]
    p = fork(lambda: time.sleep(.2)); os.setpgid(p, p); o += [fcntl.fcntl(r, 8, -p), c.fcntl(r, 16, x), struct.unpack('ii', x.raw[:8]) == (2, p)]; os.waitpid(p, 0); return o
T('signals when data comes', asy)
def lease():
    f = F('l'); g = os.open('l', 0); o = [fcntl.fcntl(f, 1025), E(fcntl.fcntl, f, 1024, 0), E(fcntl.fcntl, f, 1024, 1)]; os.close(f); o += [E(fcntl.fcntl, g, 1024, 0), fcntl.fcntl(g, 1025)]; h = []; signal.signal(signal.SIGIO, lambda *a: (h.append(1), fcntl.fcntl(g, 1024, 2)))
    p = fork(lambda: (os.close(os.open('l', os.O_WRONLY)), 3)[1]); k = code(p); o += [k, h, fcntl.fcntl(g, 1025), E(os.open, 'l', os.O_WRONLY | os.O_NONBLOCK) != 'EAGAIN']; return o
T('leases', lease)
def dn():
    os.mkdir('dn'); d = os.open('dn', 0); got = []; signal.signal(signal.SIGIO, lambda *a: got.append(1)); o = [fcntl.fcntl(d, 1026, 0x80000004)]; open('dn/a', 'w'); time.sleep(.01); o.append(len(got)); open('dn/b', 'w'); time.sleep(.01); o.append(len(got)); f = F('dnf'); o.append(E(fcntl.fcntl, f, 1026, 4)); return o
T('folder signals', dn)
def hints():
    f = F('h'); x = S(8); o = [sc(25, f, 1035, x), x.raw]; o += [sc(25, f, 1036, S(struct.pack('Q', 3))), sc(25, f, 1035, x), x.raw[0], sc(25, f, 1036, S(struct.pack('Q', 9))), sc(25, f, 1037, x), sc(25, f, 1038, S(struct.pack('Q', 2))), sc(25, f, 1039, x), sc(25, f, 1029, 0), fcntl.fcntl(f, 1027, f), fcntl.fcntl(f, 1027, 0), sc(25, f, 1028, 0), sc(25, os.open('h', os.O_RDWR | os.O_CREAT), 1028, 0)]; return o
T('hints', hints)
def odd_ioctl():
    f = F('i'); r, w = os.pipe(); return [sc(29, x, y, S(64)) for x in (f, r) for y in (0x1234, 0x5401, 0x1, 0x2, 0xc0045877, 0x80045200)], [sc(29, f, y, S(b'\0' * 64)) for y in (0x5460, 0x5421)]
T('ioctl nobody knows', odd_ioctl)
# processes
def share():
    sys.stdout.flush(); st = S(65536); o = []
    # clone(CLONE_FILES|CLONE_FS|SIGCHLD): a process with the same descriptors and folder
    r, w = os.pipe(); r2, w2 = os.pipe(); os.mkdir('sh')
    p = sc(220, 0x400 | 0x200 | 17, 0, 0, 0, 0)
    if p == 0: k = os.open('/etc/passwd', 0); os.dup2(k, 90); os.chdir('sh'); os.umask(0o77); os.write(w, b'x'); os.read(r2, 1); os._exit(0 if E(os.fstat, 91) != 'EBADF' else 1)
    os.read(r, 1); o += [os.read(90, 5), os.path.basename(os.getcwd()), oct(os.umask(0o22))]; os.dup2(90, 91); os.write(w2, b'x'); o += [code(p), os.read(91, 1) != b'']; os.chdir('..'); os.close(90)
    # a child of that kind which ends doesn't close ours; exec gives a table of its own
    p = sc(220, 0x400 | 17, 0, 0, 0, 0)
    if p == 0: os.close(91); os.execv('/bin/sh', ['sh', '-c', 'exec 1>&- 2>&-; exit 4'])
    o += [code(p), E(os.fstat, 91), os.write(1, b'') == 0]; return o
T('shared files and folder', share)
def cset():
    # n: one number per level of number spaces; Docker's container is three deep and ours one, so four are too many for both
    want = 12345
    def cl(pid, flags=0, n=1): t = S(struct.pack('i', pid) * n); x = struct.pack('11Q', flags, 0, 0, 0, 17, 0, 0, 0, ctypes.addressof(t), n, 0); return sc(435, x, 88)
    r = cl(want)
    if r == 0: os._exit(9 if os.getpid() == want else 1)
    o = [r, code(r)]; o += [cl(os.getpid()), cl(0), cl(-5), cl(5, n=40), cl(7, n=4)]; return o
T('chosen process number', cset)
def cg(): return sc(435, struct.pack('11Q', 0x200000000, 0, 0, 0, 17, 0, 0, 0, 0, 0, 999), 88), sc(435, struct.pack('11Q', 0x200000000, 0, 0, 0, 17, 0, 0, 0, 0, 0, 0), 88)
T('no such control group', cg)
def many():
    ps = set()
    for i in range(2000):
        p = os.fork()
        if p == 0: os._exit(0)
        os.waitpid(p, 0); ps.add(p)
    return len(ps), os.path.exists('/proc/%d/stat' % os.getpid())
T('many processes', many)
def mqn():
    n = b'/swq'; sc(181, b'swq'); q = sc(180, b'swq', 0o102 | 0o4000, 0o600, 0); r = ctypes.CDLL('librt.so.1' if os.path.exists('/lib/aarch64-linux-gnu/librt.so.1') else None, use_errno=True); got = []
    CB = ctypes.CFUNCTYPE(None, ctypes.c_void_p); cb = CB(lambda v: got.append(v)); ev = S(struct.pack('QiiQQ', 77, 0, 2, ctypes.cast(cb, ctypes.c_void_p).value, 0) + bytes(64)); a = r.mq_notify(q, ev); sc(182, q, b'hey', 3, 0, 0); t = time.time()
    while not got and time.time() - t < 2: time.sleep(.005)
    b = sc(183, q, S(8192), 8192, 0, 0); sc(181, b'swq'); return a, got, b
T('a thread told of a letter', mqn)
# memory
def anon(prot=3, flags=0x22, n=4, off=0): return c.mmap(None, L(n * 4096), prot, flags, -1, L(off))
RD = lambda a, n=1: ctypes.string_at(a, n)
def remap():
    o = []; a = anon(); ctypes.memmove(a, b'one', 3); ctypes.memmove(a + 4096, b'two', 3); b = anon(n=8)
    r = sc(216, a, 8192, 8192, 3, b + 4096); o += [r == b + 4096, RD(b + 4096, 3), RD(b + 8192, 3), sc(232, a, 4096, S(9))]
    a = anon(); ctypes.memmove(a, b'keep', 4); r = sc(216, a, 4096, 4096, 5, 0); o += [r != a, RD(r, 4), RD(a, 4)]
    o += [sc(216, a, 4096, 8192, 5, 0), sc(216, a, 4096, 4096, 2, b), sc(216, a, 4096, 4096, 3, a), sc(216, a, 4096, 4096, 3, b + 5), sc(216, a, 4096, 4096, 8, 0), sc(216, a, 0, 4096, 1, 0)]
    m = anon(flags=0x21); ctypes.memmove(m, b'both', 4); r = sc(216, m, 0, 8192, 1, 0); ctypes.memmove(m + 1, b'O', 1); o += [r != m, RD(r, 4)]
    m = anon(flags=0x21); r = sc(216, m, 4096, 4096, 5, 0); ctypes.memmove(m, b'sh', 2); o += [isinstance(r, int) and RD(r, 2)]
    a = anon(); ctypes.memmove(a, b'grow', 4); r = sc(216, a, 4096, 16384, 3, b); o += [r == b, RD(b, 4), RD(b + 12288, 2)]; return o
T('mremap', remap)
def maps():
    f = F('mm'); os.ftruncate(f, 8192); MF = lambda fl, fd=-1, off=0: sc(222, 0, 4096, 3, fl, fd, off); g = lambda r: r if isinstance(r, str) else 'ok'
    return [g(MF(x)) for x in (0x22, 0x21, 0x23, 0x24, 0x2000022, 0x4000022, 0x8000022, 0x20000022, 0x200022, 0x80022)], g(MF(0x21, -1, 8192)), g(MF(0x22, -1, 8192)), g(MF(0x80003, f)), g(MF(3, f)), g(MF(0x4000003, f)), g(MF(0x4000001, f)), g(sc(222, 0, 4096, 1 << 10, 0x22, -1, 0)), g(sc(222, 0, 4096, 0x1000003, 0x22, -1, 0))
T('kinds of mapping', maps)
# files
def fa():
    f = F('fa'); D = b''.join(bytes([65 + i]) * 4096 for i in range(6)); o = []
    def new(): os.ftruncate(f, 0); os.pwrite(f, D, 0)
    def see(): x = os.pread(f, 1 << 20, 0); return len(x), bytes(x[i] for i in range(0, len(x), 2048))
    A = lambda m, a, n: sc(47, f, m, a, n)
    new(); o.append((A(1, 20000, 90000), see())); o.append((A(3, 4096, 6000), see())); o.append((A(2, 0, 4096), see()))
    o.append((A(9, 0, 4096), A(0x21, 0, 4096), A(4, 0, 1), A(0, -1, 5), A(0, 0, 0)))
    r = os.open('fa', 0); p, w = os.pipe(); d = os.open('.', 0); o.append((sc(47, r, 0, 0, 5), sc(47, w, 0, 0, 5), sc(47, d, 0, 0, 5))); return o
T('fallocate', fa)
def acc():
    f = F('ac'); os.fchmod(f, 0o400); return sc(439, f, b'', 4, 0x1000), sc(439, f, b'', 1, 0x1000), sc(439, -100, b'', 0, 0x1000), sc(439, f, b'', 0, 0), sc(439, 999, b'', 0, 0x1000), sc(439, f, b'', 4, 0x1100), sc(439, os.pipe()[0], b'', 4, 0x1000)
T('access of a descriptor', acc)
def cr():
    a = [os.dup(1) for _ in range(3)]; b = (sc(436, a[0], a[1], 2), E(os.fstat, a[1]), os.fstat(a[2]) is not None, sc(436, a[2], a[2], 6), fcntl.fcntl(a[2], 1), sc(436, a[2], a[2], 8)); os.close(a[2]); return b
T('close_range apart', cr)
def app():
    f = F('ap'); os.write(f, b'12345'); b = S(b'xyz'); iov = struct.pack('QQ', ctypes.addressof(b), 3); r = sc(287, f, iov, 1, 0, 0, 0x10); return r, os.pread(f, 99, 0), os.lseek(f, 0, 1), sc(287, f, iov, 1, -1, 0, 0x10), os.lseek(f, 0, 1), os.pread(f, 99, 0), sc(287, f, iov, 1, 1, 0, 0x20), os.pread(f, 99, 0), sc(287, f, iov, 1, 0, 0, 0x30), sc(286, f, iov, 1, 0, 0, 0x10)
T('one write at the end', app)
# time
def burn(s):
    t = time.thread_time()
    while time.thread_time() - t < s: pass
def cpu():
    a = time.process_time(); time.sleep(.06); b = time.process_time(); burn(.05); d = time.process_time(); th = []; t = threading.Thread(target=lambda: (burn(.05), th.append(time.thread_time()))); t0 = time.thread_time(); t.start(); t.join(); t1 = time.thread_time()
    k = ctypes.c_int(); p = fork(lambda: (burn(.05), time.sleep(.05), 0)[2]); time.sleep(.2) if False else None; x = c.clock_getcpuclockid(p, ctypes.byref(k)); time.sleep(.09); other = time.clock_gettime(k.value) >= .02; os.waitpid(p, 0); u = resource.getrusage(resource.RUSAGE_CHILDREN)
    return b - a < .03, .04 < d - b < .2, .04 < th[0] < .2, t1 - t0 < .03, x, other, u.ru_utime + u.ru_stime >= .04, E(time.clock_gettime, k.value), E(time.clock_gettime, 12), E(time.clock_getres, -6) == E(time.clock_getres, 2)
T('processor time', cpu)
def itv():
    o = []
    for which, s in ((signal.ITIMER_VIRTUAL, signal.SIGVTALRM), (signal.ITIMER_PROF, signal.SIGPROF)):
        got = []; signal.signal(s, lambda *a: got.append(1)); signal.setitimer(which, .02, .02); time.sleep(.05); n = len(got); burn(.15); left = signal.setitimer(which, 0); o.append((n, 2 <= len(got) <= 9, left[1] > .015, signal.getitimer(which)))
    return o
T('timers on processor time', itv)
def tcr():
    o = []; got = []; signal.signal(signal.SIGUSR1, lambda *a: got.append(1))
    for k in (2, 3, 4, 5, 6, 7, 8, 9, 11, 10, 12, -6): t = S(4); r = sc(107, k, struct.pack('QiiQQQQQQ', 5, 10, 0, 0, 0, 0, 0, 0, 0), t); o.append(r); r == 0 and sc(111, struct.unpack('i', t.raw)[0])
    for k, wait in ((2, lambda: burn(.05)), (3, lambda: burn(.05)), (7, lambda: time.sleep(.05)), (11, lambda: time.sleep(.05))):
        got.clear(); t = S(4); sc(107, k, struct.pack('QiiQQQQQQ', 5, 10, 0, 0, 0, 0, 0, 0, 0), t); i = struct.unpack('i', t.raw)[0]; o.append(sc(110, i, 0, struct.pack('4q', 0, 0, 0, 20000000), 0)); g = S(32); o.append(sc(108, i, g)); o.append(0 < struct.unpack('4q', g.raw)[3] <= 20000000); wait(); o.append(len(got)); sc(111, i)
    return o
T('timers on every clock', tcr)
def ns():
    ts = lambda n: struct.pack('qq', 0, n); o = [sc(115, 3, 0, ts(1000), 0), sc(115, 2, 0, ts(0), 0), sc(115, 4, 0, ts(1000), 0), sc(115, 7, 0, ts(1000), 0), sc(115, 11, 0, ts(1000), 0), sc(115, 12, 0, ts(1000), 0)]
    on = [1]; t = threading.Thread(target=lambda: [burn(.002) for _ in iter(lambda: on[0], 0)]); t.start(); a = time.process_time(); o.append(sc(115, 2, 0, ts(30000000), 0)); o.append(.03 <= time.process_time() - a < .3); on[0] = 0; t.join(); return o # computes until the sleeper is back: were it done before, Linux would sleep for ever too
T('sleep on processor time', ns)
# limits
def lim():
    R = resource; o = []; p = fork(lambda: (time.sleep(.3), 0)[1]); a = R.prlimit(p, R.RLIMIT_NOFILE); o.append(R.prlimit(p, R.RLIMIT_NOFILE, (50, 60)) == a); o += [R.prlimit(p, R.RLIMIT_NOFILE), R.getrlimit(R.RLIMIT_NOFILE) == a, E(R.prlimit, 999999, 7)]; os.kill(p, 9); os.waitpid(p, 0)
    def kid():
        x = [(k, (100, 200)) for k in (R.RLIMIT_CPU, R.RLIMIT_DATA + 0 if False else R.RLIMIT_CORE, R.RLIMIT_RSS, R.RLIMIT_NPROC, R.RLIMIT_MEMLOCK, R.RLIMIT_SIGPENDING, R.RLIMIT_MSGQUEUE, 10, 15)]
        for k, v in x: R.setrlimit(k, v)
        print([R.getrlimit(k) == v for k, v in x], code(fork(lambda: 0 if R.getrlimit(R.RLIMIT_CORE) == (100, 200) else 1)), flush=True); os.setuid(1000); print(E(R.setrlimit, R.RLIMIT_CORE, (0, 150)), end=' ')
        try: R.setrlimit(R.RLIMIT_CORE, (0, 300)); print('raised it')
        except ValueError as e: print(e)
        sys.stdout.flush(); return 0
    o.append(code(fork(kid)))
    def mem(): R.setrlimit(R.RLIMIT_AS, (400 << 20, 400 << 20)); r = sc(222, 0, 600 << 20, 3, 0x22, -1, 0), isinstance(sc(222, 0, 4096, 3, 0x22, -1, 0), int); print(r, flush=True); return 0
    o.append(code(fork(mem)))
    def cpu():
        n = []; signal.signal(signal.SIGXCPU, lambda *a: n.append(1)); R.setrlimit(R.RLIMIT_CPU, (1, 2)); t = time.time()
        while not n and time.time() - t < 8: pass
        print('told', n, flush=True); t = time.time()
        while time.time() - t < 8: pass
    o.append(code(fork(cpu)))
    def nproc():
        os.setuid(4321); R.setrlimit(R.RLIMIT_NPROC, (1, 1)); return 5 if E(os.fork) == 'EAGAIN' else 6
    o.append(code(fork(nproc))); return o
T('limits', lim)
# signals
def dis():
    st = S(65536); at = ctypes.addressof(st); o = [sc(132, struct.pack('QiiQ', at, -0x80000000, 0, 65536), 0)]; b = S(24); o.append((sc(132, 0, b), struct.unpack('QiiQ', b.raw)[1])); seen = []
    H = ctypes.CFUNCTYPE(None, ctypes.c_int)
    def h(n): z = S(24); sc(132, 0, z); seen.append(struct.unpack('QiiQ', z.raw)[1])
    hh = H(h); sa = struct.pack('QQQQ', ctypes.cast(hh, ctypes.c_void_p).value, 0x08000000 | 0x04000000, 0, 0); tr = anon(prot=7); ctypes.memmove(tr, bytes([0xb8, 15, 0, 0, 0, 15, 5]), 7); c.__clear_cache if False else None
    sa = struct.pack('QQQQ', ctypes.cast(hh, ctypes.c_void_p).value, 0x08000000 | 0x04000000, tr, 0); o.append(sc(134, 12, sa, 0, 8)); os.kill(os.getpid(), 12); o += [seen, (sc(132, 0, b), struct.unpack('QiiQ', b.raw)[1]), sc(132, struct.pack('QiiQ', 0, 2, 0, 0), 0), sc(132, struct.pack('QiiQ', at, 4, 0, 65536), 0)]; return o
T('a stack that disarms itself', dis)
def pr():
    P = lambda *a: sc(167, *(list(a) + [0] * (5 - len(a)))); b = S(4); return [P(8), P(7), P(5, b), P(9, 1), P(10, 2), P(13), P(14, 0), P(14, 1), P(19, 0), P(25), P(26, 1), P(27), P(28, 0), P(29), P(29) == P(30), P(30), P(31), P(32), P(33, 0, 0), P(33, 1, 1), P(33, 1, 5), P(34), P(38, 1, 1), P(39, 1), P(40, S(8)), P(41, 1, 1), P(42), P(42, 1), P(43), P(44), P(45, 0), P(46), P(47, 1, 0, 1), P(47, 2, 0, 0), P(47, 2, 1, 0), P(48), P(50, 0), P(51), P(52, 0), P(53, 0), P(55, 0), P(56), P(57), P(58), P(59, 3), P(62, 0), P(63), P(64), P(65), P(66), P(67, 1), P(67, 0), P(68), P(69), P(71), P(72, 1), P(73), P(200)], P(29), P(30)
T('prctl', pr)
# futexes that know their owner
def pi():
    m = mmap.mmap(-1, 4096); at = ctypes.addressof(ctypes.c_char.from_buffer(m)); g = lambda i=0: struct.unpack('I', m[i * 4:i * 4 + 4])[0]; me = c.gettid(); X = lambda op, *a: sc(98, at, op, *(list(a) + [0] * (4 - len(a)))); o = []
    o += [X(6), g() == me, X(6), X(7), g(), X(7), X(8), X(8), g() == me]
    p = fork(lambda: (X(8) == 'EAGAIN', X(6), g() & 0x3fffffff == os.getpid(), X(7))[1:3] != (0, True)); time.sleep(.04); o.append(g() >> 31); o.append(X(7)); o.append(code(p)); o.append(g())
    X(6); t = threading.Thread(target=lambda: o.append(sc(98, at, 13, 0, struct.pack('qq', *divmod(int((time.monotonic() + .03) * 1e9), 10**9)), 0, 0))); t.start(); t.join(); o.append(g() & 0x3fffffff == me); X(7)
    # an owner that ends without letting go
    def die(): h = S(24); X(6)
    p = fork(die); code(p); o.append(X(6)); m[:4] = bytes(4)
    # a waiter moved onto such a lock
    r = []; X(6)
    def w(): r.append((sc(98, at + 8, 11, 0, 0, at, 0), g() & 0x3fffffff == c.gettid())); X(7)
    t = threading.Thread(target=w); t.start(); time.sleep(.04); o.append(sc(98, at + 8, 12, 1, 9, at, 0)); time.sleep(.02); o.append(list(r)); o.append(X(7)); t.join(2); o += [r, g()]
    m[:4] = struct.pack('I', 999999); o.append(X(6)); m[:4] = struct.pack('I', me); o.append(sc(98, at + 1, 6, 0, 0, 0, 0)); return o
T('locks that know their owner', pi)
def script():
    o = []
    for n, body in (('s1', '#!/bin/sh\necho ok $0\n'), ('s2', '#!/bin/' + '/' * 300 + 'sh\necho no\n'), ('s3', '#!/bin/echo ' + 'a' * 300 + '\n'), ('s4', '#! /bin/echo ' + 'b ' * 20 + '\n'), ('s5', '#!\n'), ('s6', '#!/bin/sh -e')):
        open(n, 'w').write(body); os.chmod(n, 0o755); r, w = os.pipe(); p = fork(lambda: (os.dup2(w, 1), E(os.execv, './' + n, [n, 'x']) == 'ENOEXEC')[1] + 40); os.close(w); o.append((os.read(r, 999), code(p)))
    return o
os.chdir(ROOT); T('long first lines', script); os.chdir(TMP)
def wproc():
    i = sc(26, 0); return isinstance(sc(27, i, b'/proc/self/status', 2), int), isinstance(sc(27, i, b'/proc/sys/kernel', 0x100), int), sc(27, i, b'/proc/nothing', 2)
T('watching /proc', wproc)
def proc():
    o = []; R = lambda f: open(f).read(); open('/proc/self/oom_score_adj', 'w').write('250'); o += [R('/proc/self/oom_score_adj'), R('/proc/self/oom_score'), code(fork(lambda: 0 if R('/proc/self/oom_score_adj') == '250\n' else 1)), E(lambda: open('/proc/self/oom_score_adj', 'w').write('2000'))]
    open('/proc/self/oom_score_adj', 'w').write('0'); f = F('lk'); fcntl.flock(f, 2); o += [[x.split()[1:4] for x in R('/proc/locks').splitlines() if f":{os.stat('lk').st_ino} " in x], R('/proc/self/personality'), os.readlink('/proc/net'), R('/proc/swaps')[:8], R('/proc/sys/net/core/somaxconn'), R('/proc/sys/kernel/msgmax'), R('/proc/sys/fs/pipe-max-size')]
    e = os.eventfd(5); o.append(R('/proc/self/fdinfo/%d' % e).split('\n')[4]); o.append(R('/proc/self/fdinfo/%d' % f).split('\n')[1]); m = mmap.mmap(-1, 8192); m[0] = 1; at = ctypes.addressof(ctypes.c_char.from_buffer(m)); p = os.open('/proc/self/pagemap', 0); x = struct.unpack('QQ', os.pread(p, 16, at // 4096 * 8)); o += [x[0] >> 63, x[1] >> 63]
    s = socket.socket(); s.bind(('127.0.0.1', 0)); s.listen(1); o.append(['%04X' % s.getsockname()[1] in l and l.split()[3] for l in R('/proc/net/tcp').splitlines()[1:]]); k = R('/proc/self/smaps_rollup').splitlines(); o += [k[0].split()[-1], k[1].split()[0]]; return o
T('more of /proc', proc)
