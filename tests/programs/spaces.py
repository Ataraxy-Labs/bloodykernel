# containers: spaces of every kind, mounts, groups. Prints the same on Linux and on Bloody Kernel.
import ctypes, os, struct, errno, signal, time, socket, select, tempfile, stat, sys
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def miss(n): import sys; sys.stderr.write(f"NO NUMBER {n}\n"); return n+100000
def sc(n, *a):
    ctypes.set_errno(0); r = c.syscall(L(M86[n] if n in M86 else miss(n)), *[L(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
S = ctypes.create_string_buffer
def T(name, f):
    try: print(name, f(), flush=True)
    except BaseException as e: print(name, 'raised', repr(e), flush=True)
NS, UTS, IPC, USER, PID, NET, CG, TIME = 0x20000, 0x4000000, 0x8000000, 0x10000000, 0x20000000, 0x40000000, 0x2000000, 0x80
def E(f, *a):
    try: r = f(*a); return 0 if r is None else r
    except OSError as e: return errno.errorcode[e.errno]
def child(f, flags=0):
    'runs f in a new program, in new spaces if asked, and gives back what it said'
    r, w = os.pipe(); p = os.fork() if not flags else sc(220, flags | 17, 0, 0, 0, 0)
    if isinstance(p, str): return p
    if p == 0:
        try: o = repr(f())
        except BaseException as e: o = 'raised ' + repr(e)
        os.write(w, o.encode()); os._exit(0)
    os.close(w); b = b''
    while (x := os.read(r, 65536)): b += x
    os.close(r); s = os.waitpid(p, 0)[1]; return b.decode() + (f' ended {s}' if s else '')
un = lambda f: sc(97, f)
ns = lambda k, p='self': os.readlink(f'/proc/{p}/ns/{k}')
rd = lambda p: open(p).read()
def wr(p, s): fd = os.open(p, 1); r = E(os.write, fd, s.encode()); os.close(fd); return r
mount = lambda s, t, k, f=0, d=None: sc(40, s, t, k, f, d)
if not os.path.ismount('/proc'): print('no /proc')
# everything happens in a view and a folder of its own, so that both sides start alike
un(NS); mount(None, b'/', None, 0x44000); W = tempfile.mkdtemp(); mount(b'w', W.encode(), b'tmpfs'); os.chdir(W)
KINDS = [('mnt', NS), ('uts', UTS), ('ipc', IPC), ('user', USER), ('net', NET), ('cgroup', CG)]
T('names', lambda: (sorted(os.listdir('/proc/self/ns')), all(ns(k).startswith(k.split('_')[0]+':[') for k in os.listdir('/proc/self/ns')), oct(os.lstat('/proc/self/ns/uts').st_mode), os.stat('/proc/self/ns/uts').st_ino == int(ns('uts')[5:-1])))
T('unshare each', lambda: [child(lambda: (lambda a: (un(b), [x for x, _ in KINDS if ns(x) != a[x]]))({x: ns(x) for x, _ in KINDS})) for k, b in KINDS])
T('unshare later', lambda: child(lambda: (lambda a, b: (un(PID | TIME), ns('pid') == a, E(ns, 'pid_for_children'), ns('time') == ns('time_for_children')))(ns('pid'), ns('pid_for_children'))))
T('unshare wrong', lambda: (un(1), un(0x100), un(0x80000000), child(lambda: (un(PID), un(PID))), child(lambda: (os.setuid(1000), [un(b) for _, b in KINDS if b != USER], un(PID)))))
def fields(t): return {l.split(':')[0]: l.split(':')[1].split() for l in t.splitlines()}
# process numbers
def pids():
    def inside():
        o = [os.getpid(), os.getppid(), os.getpgid(0), os.getsid(0), os.setsid(), os.getpgid(0)]
        p = os.fork()
        if p == 0: os._exit(3)
        q = os.fork()
        if q == 0: time.sleep(9)
        o += [p, os.waitpid(p, 0), q, E(os.kill, q, 0), E(os.kill, 77, 0), E(os.getpgid, q), os.kill(q, 9), os.waitpid(q, 0)]
        return o, sc(178)
    return child(inside, PID)
T('pids', pids)
def pidproc():
    def inside():
        mount(b'none', b'/', None, 0x44000); o = mount(b'proc', b'/proc', b'proc'); p = os.fork()
        if p == 0: time.sleep(5)
        r = o, sorted(x for x in os.listdir('/proc') if x.isdigit()), os.readlink('/proc/self'), rd('/proc/2/stat').split()[3:6], [fields(rd('/proc/self/status'))[k] for k in ('Pid', 'PPid', 'Tgid')], os.path.exists('/proc/1/ns/pid'), os.path.exists('/proc/33')
        os.kill(p, 9); return r
    return child(inside, PID | NS)
T('pids in /proc', pidproc)
def first():
    r, w = os.pipe()
    def inside():
        if os.fork() == 0:
            if os.fork() == 0: time.sleep(20); os._exit(0)
            os.setsid(); time.sleep(20); os._exit(0)
        o = [E(os.kill, 1, s) for s in (9, 15, 19, 0)]; signal.signal(10, lambda *a: o.append('got')); os.kill(1, 10); return o
    t = time.time(); a = child(inside, PID); os.close(w); return a, select.select([r], [], [], 3)[0] == [r], os.read(r, 1), time.time()-t < 3
T('the first ends', first)
def outer():
    r, w = os.pipe(); r2, w2 = os.pipe(); p = sc(220, PID | 17, 0, 0, 0, 0)
    if p == 0:
        q = os.fork()
        if q == 0: time.sleep(20); os._exit(0)
        os.write(w, b'x'); os.read(r2, 1); os._exit(4)
    os.read(r, 1); o = [E(os.kill, p, 15), E(os.waitpid, p, 1), E(os.kill, p, 9), os.waitpid(p, 0)[1]]; return o
T('from outside', outer)
def orphan():
    def inside():
        r, w = os.pipe(); p = os.fork()
        if p == 0:
            if os.fork() == 0: time.sleep(.05); os.write(w, str(os.getppid()).encode()); os._exit(6)
            os._exit(0)
        os.waitpid(p, 0); a = os.read(r, 9); return a, os.wait()
    return child(inside, PID)
T('orphans', orphan)
def dead():
    un(PID); p = os.fork()
    if p == 0: os._exit(0)
    os.waitpid(p, 0); return E(os.fork), un(PID)
T('a dead space', lambda: child(dead))
def nested(): return child(lambda: (os.getpid(), child(lambda: (os.getpid(), os.getppid(), ns('pid_for_children') == ns('pid')), PID), un(PID), child(lambda: (os.getpid(), os.getppid()))), PID)
T('nested', nested)
def queued():
    r = []; signal.pthread_sigmask(0, [10]); p = sc(220, PID | 17, 0, 0, 0, 0)
    if p == 0: os.kill(os.getppid(), 0) if os.getppid() else 0; sc(129, 0, 0); os._exit(1)
    i = signal.sigwaitinfo([17]) if 0 else None; q = os.waitid(0, p, 4); return q.si_pid == p, q.si_status
T('waitid', queued)
# users
def m3(p='self'): return rd(f'/proc/{p}/uid_map').split(), rd(f'/proc/{p}/gid_map').split(), rd(f'/proc/{p}/setgroups').strip()
T('maps first', lambda: (rd('/proc/self/uid_map'), rd('/proc/self/setgroups')))
def cap(): b = S(24); sc(90, struct.pack('II', 0x20080522, 0), b); return [hex(x) for x in struct.unpack('6I', b.raw)]
def users():
    os.setgroups([]); os.setgid(1000); os.setuid(1000); z = E(open, '/proc/self/setgroups', 'w'), sc(167, 3), sc(167, 4, 1)
    a = un(USER), os.getuid(), os.getgid(), os.stat('/').st_uid, m3(), cap()
    b = wr('/proc/self/uid_map', '0 0 1'), wr('/proc/self/uid_map', '0 1000 2'), wr('/proc/self/uid_map', 'x'), wr('/proc/self/gid_map', '0 1000 1'), wr('/proc/self/uid_map', '0 1000 1\n'), wr('/proc/self/uid_map', '0 1000 1'), wr('/proc/self/setgroups', 'deny'), wr('/proc/self/gid_map', '0 1000 1'), wr('/proc/self/setgroups', 'allow')
    open(W+'/u', 'w').close()
    return z, a, b, os.getuid(), os.getresuid(), os.getgid(), m3(), E(os.setgroups, [0]), E(os.setuid, 5), E(os.chown, W+'/u', 0, 0), E(os.chown, W+'/u', 7, 0), os.stat(W+'/u').st_uid, os.stat('/').st_uid, E(os.chmod, '/', 0o755), E(os.listdir, '/root'), cap()
os.chmod(W, 0o777)
T('own user', lambda: child(users))
T('user as others see', lambda: os.stat(W+'/u').st_uid)
def rich():
    r, w = os.pipe(); r2, w2 = os.pipe(); r3, w3 = os.pipe(); p = os.fork()
    if p == 0:
        a = un(USER); os.write(w, b'x'); os.read(r2, 1); o = [a, os.getuid(), set(os.getgroups()), E(os.setgroups, [1, 2]), os.getgroups(), E(os.setresgid, 5, 5, 5), E(os.setresuid, 5, 5, 5), os.getresuid(), E(os.setuid, 0), E(os.setuid, 200), cap()[0]]
        open(W+'/five', 'w').close(); o.append(os.stat(W+'/five').st_uid); os.write(w3, repr(o).encode()); os._exit(0)
    os.read(r, 1); a = wr(f'/proc/{p}/uid_map', '0 100000 100\n100 0 1\n'), wr(f'/proc/{p}/gid_map', '0 100000 100\n'), wr(f'/proc/{p}/gid_map', '0 100000 100\n'), rd(f'/proc/{p}/uid_map'); os.write(w2, b'x'); o = os.read(r3, 999).decode(); os.waitpid(p, 0); return a, o, os.stat(W+'/five').st_uid
T('written from outside', rich)
def mapped(f, flags=0, uid=0):
    def g(): un(USER | flags); wr('/proc/self/uid_map', f'{uid} 0 1'); wr('/proc/self/setgroups', 'deny'); wr('/proc/self/gid_map', f'{uid} 0 1'); return f()
    return child(g)
T('root of nothing', lambda: mapped(lambda: (os.getuid(), E(os.mknod, 'dev0', 0o20600, 0x103), sc(161, b'x', 1), un(UTS), sc(161, b'x', 1), os.uname().nodename, sc(170, 0), mount(b't', W.encode(), b'tmpfs'), un(NS), mount(b't', W.encode(), b'tmpfs'), mount(None, b'/', None, 0x20|0x1000|1), un(USER), os.getuid(), cap()[0])))
T('root loses it', lambda: mapped(lambda: (cap()[1], fields(rd('/proc/self/status'))['CapEff'], fields(rd('/proc/self/status'))['Uid'], E(os.setuid, 1), E(os.execv, '/none', ['x']))))
T('a shell inside', lambda: mapped(lambda: os.popen("sh -c 'exit 3'; echo $?; /bin/true; echo $?; trap \"echo got\" USR1; kill -USR1 $$; echo $? $$; (sh -c \"exit 5\"); echo $?; echo $(echo sub)").read(), PID | NS))
# names, memory, time
T('host name', lambda: (child(lambda: (sc(161, b'inner', 5), sc(162, b'dom', 3), os.uname().nodename, rd('/proc/sys/kernel/hostname'), child(lambda: os.uname().nodename)), UTS), os.uname().nodename == 'inner'))
def shm():
    a = sc(194, 77, 4096, 0o1600); s = sc(190, 77, 1, 0o1600); q = sc(186, 77, 0o1600)
    o = child(lambda: (sc(194, 77, 4096, 0o600), sc(190, 77, 1, 0o600), sc(186, 77, 0o600), sc(195, a, 2, S(200)), sc(187, q, 2, S(200)), isinstance(sc(194, 77, 4096, 0o1600), int), un(IPC), sc(194, 77, 0, 0)), IPC)
    return o, isinstance(sc(194, 77, 0, 0), int), sc(195, a, 0, 0), sc(191, s, 0, 0, 0), sc(187, q, 0, 0)
T('shared memory', shm)
def times():
    un(TIME); a = wr('/proc/self/timens_offsets', 'monotonic 1000 0\nboottime 5000 5'), rd('/proc/self/timens_offsets'); m = time.monotonic(); b = time.clock_gettime(7)
    def g(): t = time.monotonic(); time.sleep(.01); d = time.monotonic()-t; e = time.monotonic()+.02; sc(115, 1, 1, struct.pack('qq', int(e), int(e % 1*1e9)), 0); return round((t-m)/10)*10, round((time.clock_gettime(7)-b)/10)*10, .009 < d < .5, 0 <= time.monotonic()-e < .5, round((float(rd('/proc/uptime').split()[0])-b)/10)*10, wr('/proc/self/timens_offsets', 'monotonic 1 0')
    return a, child(g), wr('/proc/self/timens_offsets', 'monotonic 1 0'), ns('time') == ns('time_for_children')
T('time', lambda: child(times))
# entering
def enter():
    r, w = os.pipe(); r2, w2 = os.pipe(); p = sc(220, UTS | IPC | NET | PID | CG | NS | 17, 0, 0, 0, 0)
    if p == 0: sc(161, b'box', 3); os.write(w, b'x'); os.read(r2, 1); os._exit(0)
    os.read(r, 1); fd = {k: os.open(f'/proc/{p}/ns/{k}', 0) for k in ('uts', 'ipc', 'net', 'pid', 'cgroup', 'mnt', 'user')}
    def g():
        o = [sc(268, fd['uts'], IPC), sc(268, fd['uts'], 0), os.uname().nodename, sc(268, 0, 0), sc(268, 99, 0), sc(268, fd['user'], 0)]
        o += [sc(268, fd[k], 0) for k in ('ipc', 'net', 'pid', 'cgroup', 'mnt')]; o += [ns(k) == ns(k, 'self') for k in ('uts',)]
        o.append(child(lambda: (os.getpid(), os.getppid()))); return o
    pf = sc(434, p, 0); a = child(g), child(lambda: (sc(268, pf, UTS | PID | NET), os.uname().nodename, child(os.getpid), sc(268, pf, 0), sc(268, pf, 1), sc(268, pf, USER)))
    b = os.stat(f'/proc/{p}/ns/uts').st_ino == os.fstat(fd['uts']).st_ino, sc(29, fd['uts'], 0xb703) == UTS, sc(29, fd['uts'], 0xb702), sc(29, fd['pid'], 0xb703) == PID, os.fstat(sc(29, fd['uts'], 0xb701)).st_ino == os.stat('/proc/self/ns/user').st_ino, sc(29, fd['user'], 0xb704, S(4)), sc(29, fd['uts'], 0xb704, S(4))
    os.write(w2, b'x'); os.waitpid(p, 0); return a, b, child(lambda: (sc(268, fd['pid'], 0), E(os.fork))), child(lambda: (sc(268, fd['uts'], 0), os.uname().nodename))
T('enter', enter)
def keep():
    open('nsf', 'w').close(); a = child(lambda: (un(UTS), sc(161, b'kept', 4), mount(b'/proc/self/ns/uts', b'nsf', None, 4096))); fd = os.open('nsf', 0); o = child(lambda: (sc(268, fd, UTS), os.uname().nodename)); os.close(fd); return a, o, sc(39, b'nsf', 2), os.stat('nsf').st_size
T('kept by a mount', keep)
# network
def net():
    s = socket.socket(); o = [E(s.connect, ('127.0.0.1', 9)), E(s.connect, ('10.1.2.3', 9)), socket.if_nameindex()[:1]]
    import fcntl; g = lambda n: struct.unpack('16xH', fcntl.ioctl(s, 0x8913, struct.pack('16sH14x', n, 0))[:18])[0]
    o += [hex(g(b'lo')), E(g, b'eth0'), E(fcntl.ioctl, s, 0x8914, struct.pack('16sH14x', b'lo', 1)) != 'EPERM', hex(g(b'lo')), E(s.connect, ('127.0.0.1', 9)), E(s.connect, ('10.1.2.3', 9))]
    l = socket.socket(); l.bind(('0.0.0.0', 7777)); l.listen(); k = socket.create_connection(('127.0.0.1', 7777)); a = l.accept()[0]; k.send(b'hey'); o.append(a.recv(9)); o.append(child(lambda: E(socket.create_connection, ('127.0.0.1', 7777)), NET)); return o
T('network', lambda: child(net, NET))
def unixn():
    s = socket.socket(1); s.bind('\0abs'); s.listen(); k = socket.socket(1); return E(k.connect, '\0abs'), child(lambda: (E(socket.socket(1).connect, '\0abs'), E(socket.socket(1).bind, '\0abs')), NET), child(lambda: E(socket.socket(1).bind, '\0abs'))
T('names of sockets', unixn)
def nl():
    s = socket.socket(16, 3, 0); s.bind((0, 0)); s.send(struct.pack('IHHIIBxHiII', 32, 16, 5, 1, 0, 0, 0, 1, 1, 1)); a = struct.unpack('IHHIIi', s.recv(999)[:20]); s.send(struct.pack('IHHIIB3x', 20, 22, 0x301, 2, 0, 0)); b = s.recv(9999)
    k = []; i = 0
    while i < len(b): n, t = struct.unpack('IH', b[i:i+6]); k.append(t); i += (n+3)//4*4
    return a[1], a[3], a[5], k[:3], s.getsockname()[0] == os.getpid()
T('netlink', lambda: child(nl, NET | PID))
# mounts
def mnts(d=''): return [(lambda a, b: (a[3], a[4][len(W):], [x.split(':')[0] for x in a[6:]], ','.join(x for x in a[5].split(',')), b[0]))(*(y.split() for y in l.split(' - '))) for l in rd('/proc/self/mountinfo').splitlines() if l.split()[4].startswith(W+'/')]
def inm(f):
    def g(): un(NS); mount(None, b'/', None, 0x44000); return f()
    return child(g)
def fill(): 
    for x in 'abcd': os.makedirs('m'+x, exist_ok=True)
fill(); open('ma/f', 'w').write('x'); os.makedirs('ma/sub', exist_ok=True)
def ro():
    o = [mount(b'ma', b'mb', None, 4096), mount(None, b'mb', None, 4096|32|1), E(open, 'mb/g', 'w'), E(os.mkdir, 'mb/k'), E(os.unlink, 'mb/f'), E(os.chmod, 'mb/f', 0), E(os.rename, 'mb/f', 'mb/h'), E(os.utime, 'mb/f'), E(os.link, 'mb/f', 'mb/l'), E(os.symlink, 'a', 'mb/s'), os.access('mb/f', 2), E(os.truncate, 'mb/f', 0), rd('mb/f'), E(open, 'ma/g', 'w') and 0, E(os.link, 'ma/f', 'mb/z'), E(os.rename, 'ma/g', 'mb/g'), os.statvfs('mb').f_flag & 15, mnts()]
    return o + [mount(None, b'mb', None, 4096|32|2|4|8), E(os.open, 'mb/f', 1) != 'EROFS', os.statvfs('mb').f_flag & 15, sc(39, b'mb', 0), sc(39, b'mb', 0), sorted(os.listdir('mb'))]
T('read only', lambda: inm(ro))
def noexec():
    mount(b't', b'mb', b'tmpfs', 2|4|8, b'size=1m,mode=700'); open('mb/x', 'w').write('#!/bin/sh\n'); os.chmod('mb/x', 0o755); os.mknod('mb/n', 0o20666, 0x103); return E(os.execv, 'mb/x', ['x']), E(os.open, 'mb/n', 0), os.access('mb/x', 1), oct(os.stat('mb').st_mode), mnts(), E(os.rmdir, 'mb'), E(os.rename, 'mb', 'mz')
T('no programs, no devices', lambda: inm(noexec))
def move(): return mount(b't', b'mb', b'tmpfs'), open('mb/f', 'w').write('q'), mount(b'mb', b'mc', None, 8192), os.path.exists('mb/f'), rd('mc/f'), mount(b'md', b'mb', None, 8192), mount(b'mc', b'mc/f', None, 8192), os.mkdir('mc/in'), mount(b'mc', b'mc/in', None, 8192), mnts()
T('move', lambda: inm(move))
def share():
    o = [mount(b't', b'mb', b'tmpfs'), mount(None, b'mb', None, 1 << 20), mount(b'mb', b'mc', None, 4096), os.mkdir('mb/i'), mount(b'x', b'mb/i', b'tmpfs'), open('mc/i/f', 'w').write('z'), rd('mb/i/f'), [(m[1], m[2]) for m in mnts()]]
    o += [mount(None, b'mc', None, 1 << 19), os.mkdir('mc/j'), mount(b'x', b'mc/j', b'tmpfs'), os.mkdir('mb/k'), mount(b'x', b'mb/k', b'tmpfs'), [(m[1], m[2]) for m in mnts()], sc(39, b'mb/i', 0), [m[1] for m in mnts()], mount(None, b'mb', None, 1 << 17), mount(b'mb', b'md', None, 4096), mount(None, b'mb', None, 1 << 18 | 1 << 20), mount(None, b'mb', None, 1 << 18), [(m[1], m[2]) for m in mnts()]]; return o
T('shared', lambda: inm(share))
def rec():
    mount(b't', b'mb', b'tmpfs'); os.mkdir('mb/i'); mount(b'x', b'mb/i', b'tmpfs'); open('mb/i/f', 'w').close(); a = mount(b'mb', b'mc', None, 4096), os.listdir('mc/i'), sc(39, b'mc', 0), mount(b'mb', b'mc', None, 4096|16384), os.listdir('mc/i'), sc(39, b'mb', 0), sc(39, b'mb', 2), os.listdir('mb'), os.listdir('mc/i'); os.chdir('mc/i'); b = sc(39, (W+'/mc').encode(), 2), os.listdir('.'), sc(17, S(99), 99), sc(39, (W+'/mc').encode(), 0); return a, b
T('whole trees', lambda: inm(rec))
def pivot():
    mount(b't', b'mb', b'tmpfs'); os.mkdir('mb/old'); os.mkdir('mb/w'); a = sc(41, b'ma', b'ma/sub'), sc(41, b'mb', b'ma'), sc(41, b'mb', b'mb/old'); os.chdir('/'); b = sorted(os.listdir('/')), os.path.exists('/old/etc/passwd'), sc(39, b'/old', 2), os.listdir('/old'), os.getcwd(), E(os.stat, '/proc'); return a, b, sc(41, b'.', b'.')
T('pivot', lambda: inm(pivot))
def view(): un(NS); mount(None, b'/', None, 0x44000); a = mount(b't', b'mb', b'tmpfs'), len(mnts()); return a, child(lambda: (un(NS), len(mnts()), sc(39, b'mb', 0), len(mnts()))), len(mnts())
T('views', lambda: (child(view), len(mnts())))
# the new calls
def new():
    f = sc(430, b'tmpfs', 1); o = [f > 0, sc(431, f, 1, b'mode', b'711', 0), sc(431, f, 1, b'nonsense', b'1', 0), sc(431, f, 9, 0, 0, 0), sc(432, 99, 0, 0), sc(431, f, 6, 0, 0, 0)]; m = sc(432, f, 1, 0xf); o += [m > 0, oct(os.fstat(m).st_mode), sc(429, m, b'', -100, b'mb', 4), mnts(), sc(429, m, b'', -100, b'mc', 4)]
    t = sc(428, -100, b'mb', 1); open('mb/f', 'w').close() if 0 else 0; o += [t > 0, sc(429, t, b'', -100, b'mc', 4), len(mnts()), sc(428, -100, b'none', 0), sc(428, -100, b'mb', 2), sc(430, b'nofs', 0), sc(430, b'tmpfs', 9)]
    A = lambda s, k, p=0, u=0: struct.pack('4Q', s, k, p, u); o += [sc(442, -100, b'mc', 0, A(1, 0), 32), E(open, 'mc/q', 'w'), sc(442, -100, b'mc', 0, A(8, 1), 32), E(open, 'mc/q', 'w') and 0, sc(442, -100, b'mc', 0, A(1 << 9, 0), 32), sc(442, -100, b'mc', 0, A(0, 0), 8), sc(442, -100, b'mc', 0, A(0, 0, 1 << 20), 32), sc(442, -100, b'mc', 0, A(0, 0, 3 << 18), 32), mnts()]
    p = sc(433, -100, b'mc', 0); o += [p > 0, sc(433, -100, b'mc/q', 0), sc(431, p, 7, 0, 0, 0)]; return o
T('new mount calls', lambda: inm(new))
def slist():
    mount(b't', b'mb', b'tmpfs', 2); os.mkdir('mb/i'); mount(b't', b'mb/i', b'ramfs'); b = S(256); sc(291, -100, b'mb', 0, 0x5000, b); i = struct.unpack('Q', b.raw[144:152])[0]; u = S(800); r = lambda mask, at=i: struct.pack('IIQQ', 24, 0, at, mask)
    n = sc(458, r(0), u, 10, 0); ids = struct.unpack('Q', u.raw[:8]); q = S(2000); z = sc(457, r(3 | 8 | 16 | 32), q, 2000, 0); w = struct.unpack('IIQIIQIIQQ', q.raw[:56]); return i > 0, n, ids[0] != i, z, w[2], hex(w[5]), sc(457, r(1, 5), q, 2000, 0), sc(457, r(1), q, 8, 0), sc(458, struct.pack('IIQQ', 24, 1, i, 0), u, 9, 0), [q.raw[512+struct.unpack('I', q.raw[x:x+4])[0]:].split(b'\0')[0][-3:] for x in (36, 104, 108)]
T('asking about mounts', lambda: inm(slist))
def handle():
    b = S(struct.pack('II', 0, 0), 200); m = S(4); a = sc(264, -100, b'ma/f', b, m, 0), struct.unpack('I', b.raw[:4])[0] > 0; n = struct.unpack('I', b.raw[:4])[0]; mount(b't', b'mb', b'tmpfs'); open('mb/f', 'w').write('hi'); b = S(struct.pack('II', 128, 0), 200); r = sc(264, -100, b'mb/f', b, m, 0); fd = sc(265, os.open('mb', 0), b, 0); o = r, isinstance(fd, int) and os.read(fd, 9), sc(265, 999, b, 0); os.unlink('mb/f'); os.close(fd) if isinstance(fd, int) else 0; return o, sc(265, os.open('mb', 0), b, 0)
T('file handles', lambda: inm(handle))
T('quotas', lambda: (sc(60, 0x80000700, None, 0, S(200)), sc(60, 0x80000700, b'/none', 0, S(200)), sc(443, 99, 0, 0, 0)))
def devs(): return mount(b'd', b'mb', b'devpts', 0, b'newinstance,ptmxmode=0666,mode=620'), sorted(os.listdir('mb')), mount(b's', b'mc', b'sysfs'), 'fs' in os.listdir('mc'), mount(b'x', b'md', b'nofs'), mount(b'x', b'none', b'tmpfs'), mount(b'x', b'ma/f', b'tmpfs'), mount(b'q', b'md', b'mqueue'), oct(os.stat('md').st_mode), [(m[1], m[4]) for m in mnts()]
T('other kinds', lambda: inm(devs))
# groups
G = '/sys/fs/cgroup'
def groups():
    un(NS | CG); mount(None, b'/', None, 0x44000); os.makedirs('cg', exist_ok=True); a = mount(b'cg', b'cg', b'cgroup2'); os.mkdir('cg/lead'); g = 'cg/lead/'; wr(g+'cgroup.procs', '0')
    b = rd('/proc/self/cgroup'), sorted(x for x in os.listdir('cg/lead') if x.startswith('cgroup.') and x not in ('cgroup.pressure', 'cgroup.stat.local')); os.mkdir('cg/x'); k = 'cg/x/'
    p = os.fork()
    if p == 0: time.sleep(20)
    o = [wr(k+'cgroup.procs', str(p)), rd(k+'cgroup.procs') == f'{p}\n', rd(f'/proc/{p}/cgroup'), rd(k+'cgroup.events'), E(os.rmdir, 'cg/x'), wr(k+'cgroup.procs', '99999'), wr(k+'cgroup.procs', 'zz'), rd(k+'cgroup.type'), rd(k+'cgroup.max.depth'), E(os.mkdir, 'cg/x/y'), rd(k+'cgroup.stat').splitlines()[0], E(open, k+'free', 'w')]
    o += [child(lambda: (un(CG), wr(k+'cgroup.procs', '0'), rd('/proc/self/cgroup'))), wr(k+'cgroup.kill', '2'), wr(k+'cgroup.kill', '1'), os.waitpid(p, 0)[1], rd(k+'cgroup.events'), E(os.rmdir, 'cg/x'), E(os.rmdir, 'cg/x/y'), E(os.rmdir, 'cg/x'), os.path.exists('cg/x')]; return a, b, o
T('groups', lambda: child(groups))
def limits():
    un(NS); mount(None, b'/', None, 0x44000); os.makedirs('cg', exist_ok=True); mount(b'cg', b'cg', b'cgroup2'); os.makedirs('cg/lead', exist_ok=True)
    for p in rd('cg/cgroup.procs').split(): wr('cg/lead/cgroup.procs', p)
    o = [wr('cg/cgroup.subtree_control', '+pids +memory +cpu'), sorted({'pids', 'memory', 'cpu'} - set(rd('cg/cgroup.subtree_control').split())), wr('cg/cgroup.subtree_control', '+nothing')]; os.mkdir('cg/l'); k = 'cg/l/'
    o += [rd(k+'pids.max'), wr(k+'pids.max', '3'), rd(k+'pids.max'), wr(k+'pids.max', 'x'), rd(k+'pids.current'), wr(k+'memory.max', '64M'), rd(k+'memory.max'), rd(k+'memory.current'), wr(k+'cpu.max', '50000 100000'), rd(k+'cpu.max'), wr(k+'cpu.max', 'max'), rd(k+'cpu.max'), rd(k+'cpu.weight'), wr(k+'cpu.weight', '0')]
    def g():
        a = wr(k+'cgroup.procs', '0'); ps = []
        for _ in range(4):
            q = E(os.fork)
            if q == 0: time.sleep(20)
            ps.append(q)
        r = a, [x if isinstance(x, str) else 'ok' for x in ps], rd(k+'pids.current'), rd(k+'pids.events'), int(rd(k+'memory.current')) > 0
        for x in ps:
            if isinstance(x, int): os.kill(x, 9); os.waitpid(x, 0)
        return r
    o.append(child(g))
    p = os.fork()
    if p == 0:
        while True: time.sleep(.001)
    wr(k+'cgroup.procs', str(p)); o += [wr(k+'cgroup.freeze', '1'), wr(k+'cgroup.freeze', '0'), wr(k+'cgroup.kill', '1'), os.waitpid(p, 0)[1]]
    os.mkdir('cg/n'); f = sc(435, struct.pack('11Q', 0x200000000, 0, 0, 0, 17, 0, 0, 0, 0, 0, os.open('cg/n', 0)), 88)
    if f == 0: os._exit(int('/n' in rd('/proc/self/cgroup')))
    o += [os.waitpid(f, 0)[1] >> 8, E(os.rmdir, 'cg/l'), E(os.rmdir, 'cg/n'), wr('cg/cgroup.subtree_control', '-pids -memory -cpu')]; return o
T('limits', lambda: child(limits))
