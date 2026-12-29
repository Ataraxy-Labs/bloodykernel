# files that ask who opened them, not only who writes: a strong program is given a weak one's open file, and the other way round
import ctypes, os, errno, time
L = ctypes.CDLL(None, use_errno=True)
def put_(p, s):
    f = os.open(p, os.O_WRONLY)
    try: return os.write(f, str(s).encode()) and 'ok'
    finally: os.close(f)
def e(f):
    try: return f()
    except OSError as x: return errno.errorcode[x.errno]
def go(who, f):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        try:
            if who is not None: os.setgroups([]) if os.getuid() == 0 else None; os.setresgid(who, who, who); os.setresuid(who, who, who)
            os.write(w, repr(f()).encode())
        except BaseException as x: os.write(w, repr(x).encode())
        os._exit(0)
    os.close(w); d = b''
    while x := os.read(r, 65536): d += x
    os.close(r); os.waitpid(p, 0); return d.decode()
def target(uid, flags):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        if uid: os.setgroups([]); os.setresgid(uid, uid, uid); os.setresuid(uid, uid, uid)
        x = L.unshare(flags); L.prctl(4, 1, 0, 0, 0); os.write(w, bytes([x & 1])); time.sleep(99); os._exit(0)
    assert os.read(r, 1) == b'\0'; os.close(r); os.close(w); return p
def pair(uid, name, text, opener, writer, flags=0x10000000, before=()):
    # opened by one, written by the other
    v = target(uid, flags)
    try:
        for n, t in before: put_(f'/proc/{v}/{n}', t)
        import socket, array; a, b = socket.socketpair()
        def op():
            f = os.open(f'/proc/{v}/{name}', os.O_RDWR); a.sendmsg([b'x'], [(1, 1, array.array('i', [f]))]); return 'ok'
        r = go(opener, lambda: e(op))
        if r != "'ok'": return r
        _, c, _, _ = b.recvmsg(1, 64); f = array.array('i', c[0][2])[0]; s = go(writer, lambda: e(lambda: os.write(f, text.encode()))); os.close(f); return s
    finally: os.kill(v, 9); os.waitpid(v, 0)
D = [('setgroups', 'deny')]
for o in (None, 1000, 2000):
    for w in (None, 1000, 2000):
        print(f'opened by {o} written by {w}', {'uid one': pair(1000, 'uid_map', '0 1000 1', o, w), 'uid root': pair(1000, 'uid_map', '0 0 1', o, w), 'uid many': pair(1000, 'uid_map', '0 100000 65536', o, w), 'gid one': pair(1000, 'gid_map', '0 1000 1', o, w), 'gid one denied': pair(1000, 'gid_map', '0 1000 1', o, w, before=D), 'gid many': pair(1000, 'gid_map', '0 100000 65536', o, w), 'groups': pair(1000, 'setgroups', 'deny', o, w), 'clock': pair(None, 'timens_offsets', 'monotonic 5 0', o, w, 0x80)}, flush=True)
def twice(name):
    f = os.open(name, os.O_RDWR); return f
def adj(first, *then):
    def g():
        o = [e(lambda: put_('/proc/self/oom_score_adj', str(first)))]
        def h(): return [e(lambda: put_('/proc/self/oom_score_adj', str(x))) for x in then]
        def k(): L.prctl(4, 1, 0, 0, 0); return h()
        return o, go(1000, k)
    return go(None, g)
print('how soon it goes', adj(0, 500, 100, 0, -1), adj(300, 500, 300, 299), adj(-500, 0, -500, -501), flush=True)
def name():
    v = os.fork()
    if v == 0: time.sleep(99); os._exit(0)
    r = e(lambda: put_(f'/proc/{v}/comm', 'other')); os.kill(v, 9); os.waitpid(v, 0); return r
print('another name', name())
C = '/tmp/cg'; os.makedirs(C, exist_ok=True); L.mount(b'cgroup2', C.encode(), b'cgroup2', 0, None); r = C + '/rights'
def groups():
    for d in ('', '/a', '/b', '/a/in'): os.makedirs(r + d, exist_ok=True)
    os.chown(r + '/a', 1000, 1000)
    for d in ('/a', '/b', '/a/in'): os.chown(r + d + '/cgroup.procs', 1000, 1000)
    def put(d, p): return e(lambda: put_(r + d + '/cgroup.procs', str(p)))
    def start(d):
        p = os.fork()
        if p == 0: time.sleep(99); os._exit(0)
        put(d, p); return p
    o = []
    for a, b in (('/a', '/b'), ('/a', '/a/in'), ('/a/in', '/a'), ('/b', '/a')):
        p = start(a); o.append((a, b, go(1000, lambda: put(b, p)))); os.kill(p, 9); os.waitpid(p, 0)
    # opened by root, moved by 1000; opened by 1000, moved by root
    p = start('/a'); f = os.open(r + '/b/cgroup.procs', os.O_WRONLY); o.append(('open by root', go(1000, lambda: e(lambda: os.write(f, str(p).encode()) > 0)))); os.close(f)
    os.kill(p, 9); os.waitpid(p, 0)
    import socket, array; a, b = socket.socketpair(); p = start('/a')
    go(1000, lambda: a.sendmsg([b'x'], [(1, 1, array.array('i', [os.open(r + '/b/cgroup.procs', os.O_WRONLY)]))])); f = array.array('i', b.recvmsg(1, 64)[1][0][2])[0]; o.append(('open by 1000', e(lambda: os.write(f, str(p).encode()) > 0))); os.close(f); os.kill(p, 9); os.waitpid(p, 0)
    for d in ('/a/in', '/a', '/b', ''): os.rmdir(r + d)
    return o
for x in groups(): print('group', x, flush=True)
L.umount2(C.encode(), 2); os.rmdir(C)
