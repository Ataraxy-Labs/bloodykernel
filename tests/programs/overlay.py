# folders laid over each other, and attributes of files. Prints the same on Linux and on Bloody Kernel.
import ctypes, os, errno, stat, tempfile, mmap, struct, random, select, shutil, fcntl
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def miss(n): import sys; sys.stderr.write(f"NO NUMBER {n}\n"); return n+100000
def sc(n, *a):
    ctypes.set_errno(0); r = c.syscall(L(M86[n] if n in M86 else miss(n)), *[L(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def T(name, f):
    try: print(name, f(), flush=True)
    except BaseException as e: print(name, 'raised', repr(e), flush=True)
def E(f, *a, **k):
    try: r = f(*a, **k); return 0 if r is None else r
    except OSError as e: return errno.errorcode[e.errno]
def child(f):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        try: o = repr(f())
        except BaseException as e: o = 'raised ' + repr(e)
        os.write(w, o.encode()); os._exit(0)
    os.close(w); b = b''
    while (x := os.read(r, 65536)): b += x
    os.close(r); os.waitpid(p, 0); return b.decode()
sc(97, 0x20000); sc(40, None, b'/', None, 0x44000, None); W = tempfile.mkdtemp(); sc(40, b'w', W.encode(), b'tmpfs', 0, None); os.chdir(W)
def put(p, s='', mode=None):
    os.makedirs(os.path.dirname(p) or '.', exist_ok=True); open(p, 'w').write(s)
    if mode: os.chmod(p, mode)
rd = lambda p: open(p).read()
N = [0]
def lay(lows, up=True, extra='', f=0):
    N[0] += 1; n = N[0]
    for d in (f'u{n}', f'w{n}', f'm{n}'): os.makedirs(d, exist_ok=True)
    o = 'lowerdir=' + ':'.join(lows) + (f',upperdir=u{n},workdir=w{n}' if up else '') + extra
    return sc(40, b'overlay', f'm{n}'.encode(), b'overlay', f, o.encode()), f'm{n}', f'u{n}'
def what(p):
    s = os.lstat(p)
    if stat.S_ISCHR(s.st_mode): return 'mark' if s.st_rdev == 0 else 'dev'
    if stat.S_ISLNK(s.st_mode): return '->' + os.readlink(p)
    if stat.S_ISREG(s.st_mode): return (oct(s.st_mode & 0o7777), rd(p)[:20])
    return oct(s.st_mode)
def tree(d):
    o = []
    for r, ds, fs in os.walk(d):
        ds.sort()
        for x in sorted(ds + fs):
            p = os.path.join(r, x); a = [y for y in E(os.listxattr, p, follow_symlinks=False) or [] if y.endswith('opaque')] if not os.path.islink(p) else []
            o.append((p[len(d) + 1:], what(p) if not (os.path.isdir(p) and not os.path.islink(p)) else 'dir', *(['opaque'] if a else [])))
    return o
def base(n):
    put(f'l{n}/a', 'low a'); put(f'l{n}/d/x', 'low x'); put(f'l{n}/d/y', 'low y'); put(f'l{n}/d/e/z', 'low z'); put(f'l{n}/run.sh', '#!/bin/sh\necho hi\n', 0o755); os.symlink('a', f'l{n}/s'); os.mkfifo(f'l{n}/p')
    put(f'k{n}/a', 'top a'); put(f'k{n}/d/x', 'top x'); put(f'k{n}/d/n', 'new n'); put(f'k{n}/only', 'only'); return [f'k{n}', f'l{n}']
def seen():
    ls = base(1); r, m, u = lay(ls); return r, tree(m), tree(u), [os.path.exists('w1/work')], sorted(os.listdir(m + '/d')), os.stat(m).st_dev != os.stat('l1').st_dev
T('seen', seen)
def changes():
    ls = base(2); r, m, u = lay(ls); o = []
    open(m + '/d/x', 'a').write('+more'); o.append(tree(u)); o.append((rd(m + '/d/x'), rd('k2/d/x')))
    os.chmod(m + '/d/y', 0o600); os.unlink(m + '/a'); os.unlink(m + '/only'); o.append(tree(u)); o.append(tree(m))
    put(m + '/a', 'again'); o.append(what(u + '/a')); os.mkdir(m + '/only'); o.append(tree(u)); o.append((rd('l2/a'), rd('k2/a'), tree('l2') == tree('l1'), os.stat('l2/a').st_nlink))
    return o
T('changes', changes)
def folders():
    ls = base(3); r, m, u = lay(ls); o = [E(os.rmdir, m + '/d')]
    shutil.rmtree(m + '/d'); o.append(tree(u)); os.mkdir(m + '/d'); o.append((os.listdir(m + '/d'), tree(u))); put(m + '/d/x', 'fresh'); o.append(tree(m)); os.makedirs(m + '/q/w'); os.rmdir(m + '/q/w'); os.rmdir(m + '/q'); o.append(tree(u)); return o
T('folders', folders)
def names():
    ls = base(4); r, m, u = lay(ls); o = [E(os.rename, m + '/d', m + '/dd'), E(os.rename, m + '/a', m + '/b'), tree(u)]
    o += [E(os.rename, m + '/run.sh', m + '/d/x'), rd(m + '/d/x')[:9], tree(u)]; os.mkdir(m + '/new'); put(m + '/new/f', 'f'); o += [E(os.rename, m + '/new', m + '/newer'), tree(m + '/newer'), E(os.rename, m + '/newer', m + '/d/e'), tree(u)]
    o += [E(os.link, m + '/s', m + '/s2', follow_symlinks=False), E(os.link, m + '/d/y', m + '/y2'), os.stat(m + '/y2').st_nlink, os.stat('l4/d/y').st_nlink, os.path.samefile(m + '/y2', m + '/d/y')]
    o += [sc(276, -100, (m + '/b').encode(), -100, (m + '/y2').encode(), 2), rd(m + '/b'), rd(m + '/y2'), sc(276, -100, (m + '/b').encode(), -100, (m + '/zz').encode(), 4), sc(276, -100, (m + '/b').encode(), -100, (m + '/y2').encode(), 1), tree(m)]; return o
T('names', names)
def open_():
    ls = base(5); r, m, u = lay(ls); o = []; f = os.open(m + '/d/y', 0); i = os.fstat(f); mm = mmap.mmap(f, 5, mmap.MAP_PRIVATE, mmap.PROT_READ); o.append(os.readlink(f'/proc/self/fd/{f}')[len(W):])
    g = os.open(m + '/d/y', os.O_WRONLY); os.write(g, b'LOW'); o += [os.pread(f, 9, 0), mm[:], os.fstat(f).st_ino == i.st_ino == os.fstat(g).st_ino, tree(u)]
    f2 = os.open(m + '/a', 0); os.fchmod(f2, 0o640); o += [oct(os.fstat(f2).st_mode), what(u + '/a'), oct(os.stat('k5/a').st_mode)]
    d = os.open(m + '/d', 0); os.fchmod(d, 0o700); o += [oct(os.stat(m + '/d').st_mode), oct(os.stat(u + '/d').st_mode), oct(os.stat('k5/d').st_mode)]
    t = os.open(m + '/d', os.O_TMPFILE | 2, 0o600); os.write(t, b'tmp'); o += [sc(37, -100, f'/proc/self/fd/{t}'.encode(), -100, (m + '/d/t').encode(), 0x400), rd(u + '/d/t')]
    h = os.open(m + '/only', os.O_RDWR | os.O_TRUNC); o += [os.fstat(h).st_size, rd('k5/only'), os.stat(u + '/only').st_size]; os.truncate(m + '/run.sh', 4); o += [what(u + '/run.sh')]
    os.utime(m + '/s', (5, 6), follow_symlinks=False); o += [int(os.lstat(m + '/s').st_mtime), what(u + '/s')]; os.chown(m + '/p', 3, 4); o += [stat.S_ISFIFO(os.lstat(u + '/p').st_mode), os.lstat('l5/p').st_uid]
    return o
T('open files', open_)
def run():
    ls = base(6); r, m, u = lay(ls); o = [os.popen(m + '/run.sh').read(), tree(u)]; open(m + '/run.sh', 'a').write('echo two\n'); o += [os.popen(m + '/run.sh').read()]
    os.chdir(m + '/d/e'); o += [os.getcwd()[len(W):], sorted(os.listdir('..')), rd('../../s')]; put('new', 'n'); os.chdir(W); o += [tree(u)]; return o
T('run', run)
def wrong():
    base(7); os.makedirs('ux/in', exist_ok=True); os.makedirs('wx', exist_ok=True); os.makedirs('mx', exist_ok=True); m = lambda o: sc(40, b'overlay', b'mx', b'overlay', 0, o and o.encode())
    return [m(x) for x in ('', 'lowerdir=l7', 'lowerdir=none:l7', 'lowerdir=l7/a:k7', 'upperdir=ux,workdir=wx', 'lowerdir=l7,upperdir=ux', 'lowerdir=l7,upperdir=none,workdir=wx', 'lowerdir=l7,upperdir=ux,workdir=ux', 'lowerdir=l7,upperdir=ux,workdir=ux/in', 'lowerdir=l7,upperdir=ux,workdir=wx,bogus', 'lowerdir=l7,upperdir=/proc,workdir=wx', 'lowerdir=l7:l7', 'lowerdir=l7:l7/d')], m(None), os.path.ismount('mx')
T('wrong', wrong)
def only_read():
    ls = base(8); r, m, u = lay(ls, up=False); o = [r, len(tree(m)), E(open, m + '/a', 'w'), E(os.unlink, m + '/a'), E(os.mkdir, m + '/z'), E(os.chmod, m + '/a', 0o777), rd(m + '/a')]
    base(9); r, m2, u2 = lay([m, 'k9'][:1]); o += [r]; put(m2 + '/a', 'above'); o += [rd(m2 + '/a'), rd(m + '/a'), tree(u2)]; return o
T('only read', only_read)
def again():
    ls = base(10); r, m, u = lay(ls); shutil.rmtree(m + '/d'); os.mkdir(m + '/d'); put(m + '/d/k', 'k'); os.unlink(m + '/a'); a = tree(m); r1 = sc(39, m.encode(), 0); b = os.listdir(m); n = N[0]
    r2 = sc(40, b'overlay', m.encode(), b'overlay', 0, f'lowerdir=k10:l10,upperdir=u{n},workdir=w{n}'.encode()); o = [r1, b, r2, tree(m) == a, a]
    sc(39, m.encode(), 0); r3, m3, u3 = lay([f'u{n}'] + ls); o += [r3, tree(m3) == a, tree(u3)]; return o
T('laid again', again)
def binds():
    ls = base(11); r, m, u = lay(ls); put('hosts', 'from outside'); o = [sc(40, b'hosts', (m + '/d/y').encode(), None, 4096, None), rd(m + '/d/y'), sorted(os.listdir(m + '/d')), E(os.unlink, m + '/d/y')]; os.makedirs('mm', exist_ok=True)
    o += [sc(40, m.encode(), b'mm', None, 4096 | 0x4000, None), rd('mm/d/y'), sc(39, b'mm/d/y', 0), rd('mm/d/y'), rd(m + '/d/y'), sc(39, (m + '/d/y').encode(), 0), rd(m + '/d/y')]; put('mm/both', 'b'); o += [rd(m + '/both'), rd(u + '/both')]
    l = [x for x in rd('/proc/mounts').splitlines() if x.split()[1].endswith('/' + m)][0].split(); o += [l[0], l[2], l[3].startswith('rw,relatime,lowerdir=k11:l11,upperdir=u11,workdir=w11') or l[3]]; return o
T('binds', binds)
def marks():
    os.makedirs('t13/d'); os.mknod('t13/a', 0o20000, 0); E(os.setxattr, 't13/d', 'trusted.overlay.opaque', b'y'); base(13); r, m, u = lay(['t13', 'l13']); o = [r, tree(m)]; o += [E(os.mknod, m + '/w', 0o20000, 0), E(os.getxattr, m + '/d', 'trusted.overlay.opaque'), E(os.listxattr, m + '/d')]
    os.setxattr(m + '/run.sh', 'user.me', b'1'); o += [os.getxattr(m + '/run.sh', 'user.me'), os.getxattr(u + '/run.sh', 'user.me'), E(os.getxattr, 'l13/run.sh', 'user.me'), E(os.setxattr, m + '/run.sh', 'trusted.overlay.x', b'1')]; os.setxattr('l13/s', 'trusted.z', b'2', follow_symlinks=False); return o
T('marks', marks)
def attrs():
    put('f'); os.mkdir('fd'); os.mkfifo('ff'); s = os.setxattr; g = os.getxattr; b = ctypes.create_string_buffer(64)
    o = [E(s, 'f', 'user.a', b'one'), E(s, 'f', 'user.a', b'two', os.XATTR_CREATE), E(s, 'f', 'user.b', b'', os.XATTR_REPLACE), E(s, 'f', 'user.b', b''), g('f', 'user.a'), g('f', 'user.b'), sorted(os.listxattr('f')), E(g, 'f', 'user.c'), E(os.removexattr, 'f', 'user.c'), E(os.removexattr, 'f', 'user.a'), os.listxattr('f')]
    o += [E(s, 'fd', 'user.d', b'x'), E(s, 'ff', 'user.d', b'x'), E(g, 'ff', 'user.d'), E(s, 'f', 'nothing.d', b'x'), E(s, 'f', 'trusted.t', b'x'), E(s, 'none', 'user.d', b'x'), E(s, 'f', 'user.' + 'x' * 260, b'x'), sc(5, b'f', b'user.q', b, 8, 7), sc(5, b'f', b'', b, 8, 0), sc(5, b'f', b'user.q', b, 70000, 0)]
    s('f', 'user.long', b'0123456789'); o += [sc(8, b'f', b'user.long', b, 4), sc(8, b'f', b'user.long', b, 0), sc(8, b'f', b'user.long', b, 64), sc(11, b'f', b, 3)]
    fd = os.open('f', 0); o += [E(s, fd, 'user.fd', b'9'), g('f', 'user.fd')]
    def low(): os.chmod('f', 0o604); os.setuid(1000); return [E(g, 'f', 'user.long'), E(s, 'f', 'user.x', b''), sorted(x for x in os.listxattr('f')), E(g, 'f', 'trusted.t'), E(s, 'f', 'trusted.u', b'')]
    o += [child(low)]; os.unlink('f'); o += [E(g, fd, 'user.long')]; return o
T('attributes', attrs)
def listen():
    ls = base(14); r, m, u = lay(ls); i = sc(26, 0o4000); sc(27, i, (m + '/d').encode(), 0xfff); o = []
    def ev():
        try: b = os.read(i, 9999)
        except BlockingIOError: return []
        r = []
        while b: w, k, ck, n = struct.unpack('iIII', b[:16]); r.append((hex(k), b[16:16+n].rstrip(b'\0').decode())); b = b[16+n:]
        return r
    open(m + '/d/y', 'a').write('q'); o.append(ev()); os.unlink(m + '/d/x'); o.append(ev()); rd(m + '/d/n'); o.append(ev()); return o
T('listening', listen)
def many():
    'the same random moves in an overlay and in a plain folder must leave the same tree'
    bad = 0
    for seed in range(30):
        R = random.Random(seed); b = base(100 + seed); os.makedirs(f'plain{seed}'); P = f'plain{seed}'
        for d in reversed(b): shutil.copytree(d, P, symlinks=True, dirs_exist_ok=True, ignore=lambda d, n: ['p']) 
        for d in b: E(os.unlink, d + '/p')
        r, m, u = lay(b); pool = ['a', 'd', 'd/x', 'd/y', 'd/n', 'd/e', 'd/e/z', 'only', 's', 'new', 'new/f', 'd/q', 'run.sh']
        for k in range(60):
            a, z = R.choice(pool), R.choice(pool); w = R.randrange(9); res = []
            for t in (m, P):
                x, y = t + '/' + a, t + '/' + z
                if w == 0: v = E(lambda: open(x, 'a').write(str(k)) and None)
                elif w == 1: v = E(os.unlink, x)
                elif w == 2: v = E(os.mkdir, x)
                elif w == 3: v = E(os.rmdir, x)
                elif w == 4 and not (os.path.isdir(x) and not os.path.islink(x)): v = E(os.rename, x, y)
                elif w == 5: v = E(os.link, x, y, follow_symlinks=False) if not os.path.isdir(x) and (not os.path.lexists(x) or os.lstat(x).st_nlink == 1) else 0
                elif w == 6: v = E(os.symlink, a, y)
                elif w == 7: v = E(os.chmod, x, 0o600 + k % 64) if os.path.lexists(x) and not os.path.islink(x) else 0
                else: v = E(lambda: sorted(os.listdir(x)))
                res.append(v)
            if res[0] != res[1]: bad += 1; print('BAD', seed, k, w, a, z, res); break
        if tree(m) != tree(P): bad += 1; print('BAD tree', seed, tree(m), tree(P))
        t0 = tree(m); sc(39, m.encode(), 0); sc(40, b'overlay', m.encode(), b'overlay', 0, f'lowerdir={b[0]}:{b[1]},upperdir={u},workdir=w{N[0]}'.encode())
        if tree(m) != t0: bad += 1; print('BAD after mounting again', seed)
        if tree(b[0]) != tree(base(500 + seed)[0]) : bad += 1; print('BAD below', seed)
    return bad
T('many', many)
