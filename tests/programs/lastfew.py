# What was refused aloud for longest: rings that grow, pipes into a ring's table, device names by ioctl, a mount below another, overlays that may rename folders. Prints the same on Linux and on Bloody Kernel.
import ctypes, os, struct, errno, tempfile, fcntl, subprocess, socket, mmap, signal, time, threading
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def miss(n): import sys; sys.stderr.write(f"NO NUMBER {n}\n"); return n+100000
def sc(n, *a):
    ctypes.set_errno(0); r = c.syscall(L(M86[n] if n in M86 else miss(n)), *[L(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
S = ctypes.create_string_buffer
def T(name, f):
    try: print(name, f(), flush=True)
    except BaseException as e: print(name, 'raised', repr(e), flush=True)
def E(f, *a):
    try: return f(*a)
    except OSError as e: return errno.errorcode[e.errno]
os.chdir(tempfile.mkdtemp()); run = lambda *a: subprocess.run(a, capture_output=True).returncode
class Ring:
    def __init__(s, n, flags=0, cq=0):
        s.p = S(struct.pack('IIII', n, cq, flags, 0), 120); s.fd = sc(425, n, s.p)
        if isinstance(s.fd, int): s.map()
    def map(s):
        w = struct.unpack('30I', s.p.raw); s.sq, s.cq = w[0], w[1]; s.c = w[25]; s.array = w[16] or s.c + s.cq * 16 # Linux forgets to say it when a ring grew
        s.r = mmap.mmap(s.fd, (w[16] or s.c + s.cq * 16) + s.sq * 4, flags=mmap.MAP_SHARED); s.s = mmap.mmap(s.fd, s.sq * 64, flags=mmap.MAP_SHARED, offset=0x10000000)
    def g(s, o): return struct.unpack('I', s.r[o:o+4])[0]
    def u(s, o, v): s.r[o:o+4] = struct.pack('I', v)
    def put(s, op, fd=0, off=0, addr=0, ln=0, how=0, data=0, slot=0):
        t = s.g(4); i = t & (s.sq - 1); s.s[i*64:i*64+64] = struct.pack('BBHiQQIIQHHiQQ', op, 0, 0, fd, off, addr, ln, how, data, 0, 0, slot, 0, 0)
        if s.array: s.r[s.array+i*4:s.array+i*4+4] = struct.pack('I', i)
        s.u(4, t + 1)
    def go(s, n, wait=0): return sc(426, s.fd, n, wait, 1, 0, 0)
    def got(s):
        o = []; h = s.g(8)
        while h != s.g(12): i = s.c + (h & (s.cq - 1)) * 16; d, r, f = struct.unpack('QiI', s.r[i:i+16]); o.append((d, r if r >= 0 else errno.errorcode[-r])); h += 1
        s.u(8, h); return o
    def resize(s, sq, cq=0, flags=0, n=1): p = S(struct.pack('IIII', sq, cq, flags, 0), 120); r = sc(427, s.fd, 33, p, n); s.p = p if r == 0 else s.p; return r
def table():
    r = Ring(8); o = [sc(427, r.fd, 2, S(struct.pack('8i', *[-1] * 8)), 8)]; f = S(8)
    for slot, how in ((1, 0), (0xffffffff - (1 << 32), 0), (8, 0), (20, 0), (3, 0o2000000), (0, 0)):
        f.raw = b'\0' * 8; r.put(62, addr=ctypes.addressof(f), how=how, data=slot & 255, slot=slot); r.go(1, 1); o.append((r.got(), [x > 2 if slot == 0 else x for x in struct.unpack('ii', f.raw)]))
    b = S(b'hello'); r.put(23, 1, 2**64 - 1, ctypes.addressof(b), 5, data=5); r.s[(r.g(4) - 1 & 7) * 64 + 1] = 1; r.go(1, 1); o.append(r.got()); return o
T('a pipe into the table', table)
def resize():
    o = [Ring(4).resize(8)]; r = Ring(4, 0x3000); o += [r.resize(0), r.resize(8, 0, 2), r.resize(8, 0, 0, 2)]
    for i in range(4): r.put(0, data=i)
    o.append(r.go(3, 1)); w = (r.g(0), r.g(4), r.g(8), r.g(12)); o += [w, r.resize(16, 64, 8)]; r.map(); o += [r.sq, r.cq, (r.g(0), r.g(4), r.g(8), r.g(12)), r.g(16), r.g(20), r.g(24), r.g(28)]
    if r.array: r.s[3*64:3*64+1] = b'\0'; r.r[r.array+12:r.array+16] = struct.pack('I', 3)
    o += [r.go(1, 1), r.got()]
    for i in range(16): r.put(0, data=100 + i)
    o += [r.go(16, 16), r.resize(4), r.resize(4, 8, 8), len(r.got()), r.resize(2, 2, 8)]; r.map(); o += [r.sq, r.cq]; r.put(0, data=7); o += [r.go(1, 1), r.got(), r.resize(40000), r.resize(40000, 0, 16)]; r.map(); o += [r.sq, r.cq]; return o
T('a ring that grows', resize)
def names():
    s = socket.socket(); o = [run('ip', 'link', 'add', 'one0', 'type', 'veth', 'peer', 'name', 'far0')]
    q = lambda a, b: E(lambda: len(fcntl.ioctl(s, 0x8923, struct.pack('16s16s8x', a, b))))
    o += [q(b'one0', b'two0'), q(b'one0', b'x'), q(b'two0', b'lo'), q(b'two0', b'a/b'), q(b'two0', b''), q(b'two0', b'a b'), q(b'two0', b'two0'), sorted(x[1] for x in socket.if_nameindex() if x[1] in ('one0', 'two0')), run('ip', 'link', 'set', 'two0', 'up'), q(b'two0', b'six%d'), sorted(x[1] for x in socket.if_nameindex() if x[1][:3] in ('two', 'six')), run('ip', 'link', 'del', 'six0')]; return o
def apart(f):
    # in a network of its own: the first one may belong to somebody else
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        try: o = repr(f()) if c.unshare(0x40000000) == 0 else 'no network of its own'
        except BaseException as x: o = 'raised ' + repr(x)
        os.write(w, o.encode()); os._exit(0)
    os.close(w); o = b''
    while b := os.read(r, 9999): o += b
    os.close(r); os.waitpid(p, 0); return o.decode()
T('names of devices', lambda: apart(names))
def io():
    p = sc(220, 0x80000000 | 17, 0, 0, 0, 0)
    if p == 0: os._exit(7)
    return os.waitpid(p, 0)[1]
T('clone that shares its queue', io)
T('list of timers', lambda: open('/proc/timer_list').read().split('\n')[0])
def beneath():
    os.makedirs('m/x', exist_ok=True); run('mount', '-t', 'tmpfs', 'base', 'm'); run('mount', '--make-private', 'm'); os.mkdir('m/x'); m = lambda n: (run('mount', '-t', 'tmpfs', n, 'm/' + n), open(f'm/{n}/{n}', 'w').close())
    os.mkdir('m/new'); os.mkdir('m/plain'); run('mount', '-t', 'tmpfs', 'old', 'm/x'); open('m/x/old', 'w').close(); run('mount', '-t', 'tmpfs', 'new', 'm/new'); open('m/new/new', 'w').close()
    mv = lambda a, b, f=0x200: sc(429, -100, a, -100, b, f); see = lambda: [l.split()[0] + ' ' + l.split()[1].split('/m/')[-1] for l in open('/proc/mounts') if '/m/' in l]
    o = [see(), mv(b'm/new', b'm/plain'), mv(b'm/plain', b'm/x'), mv(b'm/new', b'm/x'), os.listdir('m/x'), see(), run('umount', 'm/x'), os.listdir('m/x'), see(), mv(b'm/x', b'm/x'), run('umount', 'm/x'), see(), run('umount', 'm')]; return o
T('a mount below another', beneath)
def waiting(how, end=9, thread=False):
    # a program that ends while its open of a named pipe still waits holds the pipe no longer
    os.mkfifo('wait'); p = os.fork()
    if p == 0:
        signal.signal(12, lambda *a: os._exit(4)) # a handler that ends it: the call is cut short first
        if thread: threading.Thread(target=os.open, args=('wait', how), daemon=True).start(); time.sleep(.1); os._exit(5)
        os.open('wait', how); os._exit(3)
    time.sleep(.3); thread or os.kill(p, end); o = [os.waitpid(p, 0)[1]]
    if how == os.O_RDONLY: o.append(E(lambda: os.close(os.open('wait', os.O_WRONLY | os.O_NONBLOCK))))
    else: f = os.open('wait', os.O_RDONLY | os.O_NONBLOCK); o.append(E(lambda: os.read(f, 5))); os.close(f)
    os.unlink('wait'); return o
T('ended while a pipe opens', lambda: [waiting(h, *x) for h in (os.O_RDONLY, os.O_WRONLY) for x in ((9,), (12,), (9, True))])
def topless():
    # the top folder of a program is removed under it, and many files are made and removed after that
    os.mkdir('gone'); os.mkdir('stays'); a, b = os.pipe(); r, w = os.pipe(); p = os.fork()
    if p == 0:
        try:
            os.chroot('gone'); os.write(w, b'x'); os.read(a, 1); x = os.stat('/')
            o = [os.listdir('/'), x.st_nlink, oct(x.st_mode), E(os.mkdir, '/new'), E(os.stat, '/new'), E(os.stat, '/..') and 0, len(os.listdir('.')) > 0]
        except BaseException as e: o = repr(e)
        os.write(w, repr(o).encode()); os._exit(0)
    os.read(r, 1); os.rmdir('gone')
    for i in range(12000): os.close(os.open(f'stays/{i}', os.O_CREAT | os.O_WRONLY)); os.unlink(f'stays/{i}')
    os.write(b, b'x'); os.waitpid(p, 0); os.rmdir('stays'); os.close(w); return os.read(r, 999).decode()
T('a top folder that is removed', topless)
def over(opts):
    for d in ('l', 'u', 'w', 'o'): os.mkdir(d)
    os.makedirs('l/d/in'); open('l/d/f', 'w').write('below'); open('l/d/in/g', 'w').write('deep'); os.symlink('f', 'l/d/s'); open('l/d/gone', 'w').close(); os.mkdir('l/e')
    o = [run('mount', '-t', 'overlay', 'ov', '-o', 'lowerdir=l,upperdir=u,workdir=w' + opts, 'o')]
    if o[0]: return o, run('rm', '-r', 'l', 'u', 'w', 'o')
    o.append([l.split()[3].split('workdir=w')[1] for l in open('/proc/mounts') if l.startswith('ov ')])
    look = lambda: sorted((d, sorted(k), sorted(f)) for d, k, f in os.walk('o'))
    os.remove('o/d/gone'); o += [E(os.rename, 'o/d', 'o/n'), look(), E(lambda: open('o/n/f').read()), E(lambda: open('o/n/in/g').read()), E(lambda: os.readlink('o/n/s')), E(os.mkdir, 'o/d'), sorted(os.listdir('o/d')), E(os.rename, 'o/n/in', 'o/e/in'), E(os.rename, 'o/e', 'o/d/e'), look()]
    x = os.stat('l/d/f').st_mode; o.append(E(os.chmod, 'o/n/f', 0o600)); o += [os.stat('l/d/f').st_mode == x, sorted(os.listdir('l/d')), run('umount', 'o'), run('mount', '-t', 'overlay', 'ov', '-o', 'lowerdir=l,upperdir=u,workdir=w' + opts, 'o'), look(), run('umount', 'o'), run('rm', '-r', 'l', 'u', 'w', 'o')]; return o
for x in ('', ',redirect_dir=on', ',index=on', ',metacopy=on', ',nfs_export=on', ',redirect_dir=off,metacopy=on', ',metacopy=on,nfs_export=on', ',index=off,nfs_export=on', ',userxattr,redirect_dir=on', ',userxattr,metacopy=on'): T('overlay' + x, lambda: over(x))
