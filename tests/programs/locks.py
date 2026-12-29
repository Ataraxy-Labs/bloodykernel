# file locks as a list, deadlocks, epolls inside epolls, turns, inotify's limits and order, dnotify, mounts through poll, and a thread's own files in /proc
import ctypes, errno, fcntl, os, re, select, signal, struct, tempfile, threading, time
L = ctypes.CDLL(None, use_errno=True)
def e(f, *a):
    try: return f(*a)
    except OSError as x: return errno.errorcode[x.errno]
def T(n, f):
    try: print(n, f(), flush=True)
    except Exception as x: print(n, 'raised', repr(x), flush=True)
os.chdir(tempfile.mkdtemp()); open('f', 'w').write('x' * 30)
def lk(fd, cmd, typ, start, ln, wh=0, pid=0):
    try: r = struct.unpack('hhqqi4x', fcntl.fcntl(fd, cmd, struct.pack('hhqqi4x', typ, wh, start, ln, pid))); return r[:4] + (r[4] > 0,)
    except OSError as x: return errno.errorcode[x.errno]
def ask(fd, *a):
    r, w = os.pipe(); p = os.fork()
    if p == 0: os.write(w, repr(lk(fd, 5, *a)).encode()); os._exit(0)
    os.waitpid(p, 0); s = os.read(r, 999).decode(); os.close(r); os.close(w); return s
R, W, U = 0, 1, 2
def layout():
    fd = os.open('f', os.O_RDWR); o = []
    for steps in ([(W, 10, 5), (R, 1, 5)], [(W, 10, 5), (W, 5, 6)], [(W, 10, 5), (W, 15, 5)], [(R, 10, 5), (W, 12, 1)], [(W, 1, 20), (U, 5, 5)], [(R, 5, 5), (R, 12, 3), (R, 8, 6)], [(W, 10, -5)], [(W, 3, 0), (U, 9, 0)]):
        lk(fd, 6, U, 0, 0)
        for s in steps: lk(fd, 6, *s)
        o.append([ask(fd, W, a, 0) for a in (0, 6, 11, 13)])
    lk(fd, 6, U, 0, 0); return o
T('locks', layout)
def odd():
    fd = os.open('f', os.O_RDWR); ro = os.open('f', os.O_RDONLY); top = 0x7fffffffffffffff
    return [lk(fd, 6, 9, 0, 0), lk(fd, 5, U, 0, 0), lk(fd, 6, W, -1, 0), lk(fd, 6, W, 0, -1), lk(fd, 6, W, 5, top), lk(fd, 6, W, 1, 1, 7), lk(fd, 6, W, top, 1, 2), lk(ro, 6, W, 0, 0), lk(fd, 37, W, 0, 0, 0, 5), lk(ro, 6, 9, 0, 0), lk(fd, 6, U, 0, 0)[:4]]
T('odd questions', odd)
def dead():
    fd = os.open('f', os.O_RDWR); r, w = os.pipe(); r2, w2 = os.pipe(); lk(fd, 6, W, 0, 1); p = os.fork()
    if p == 0:
        lk(fd, 6, W, 5, 1); os.write(w, b'x'); x = lk(fd, 7, W, 0, 1); os.write(w2, repr(x[:4]).encode()); os._exit(0)
    os.read(r, 1); time.sleep(.3); a = lk(fd, 7, W, 5, 1); lk(fd, 6, U, 0, 0); b = os.read(r2, 99); os.waitpid(p, 0); return a, b
T('a ring of locks', dead)
def nest():
    r, w = os.pipe(); l = [r]; o = []
    for i in range(6): n = select.epoll(); l.append(n.fileno()); globals().setdefault('keep', []).append(n); o.append(e(n.register, l[-2], 1))
    a, b = select.epoll(), select.epoll(); a.register(b, 1); o.append(e(b.register, a, 1)); o.append(e(a.register, a, 1))
    pa = os.open('f', os.O_PATH); o += [e(a.register, x, 1) for x in (pa, os.open('f', 0), os.open('/dev/null', 0), os.open('/dev/zero', 0), os.open('/dev/urandom', 0), os.open('/proc/self/stat', 0), os.open('/proc/mounts', 0), os.open('/proc/sys/kernel/ostype', 0))]
    return o
T('epolls inside', nest)
def turns():
    p = [os.pipe() for i in range(6)]; ep = select.epoll(); [os.write(x[1], b'x') for x in p]; [ep.register(x[0], 1) for x in p]; n = {x[0]: i for i, x in enumerate(p)}
    return [[n[f] for f, _ in ep.poll(0, 4)] for i in range(6)]
T('turns', turns)
def alone():
    r, w = os.pipe(); l = [select.epoll() for i in range(4)]; o = []
    o.append([e(x.register, r, select.EPOLLIN | select.EPOLLET | select.EPOLLEXCLUSIVE) for x in l]); got = []
    t = [threading.Thread(target=lambda x=x: got.append(len(x.poll(1.5)))) for x in l]; [x.start() for x in t]; time.sleep(.3)
    os.write(w, b'x'); time.sleep(.3); o.append(sum(got)); os.read(r, 1); os.write(w, b'x'); time.sleep(.3); o.append(sum(got)); [x.join() for x in t]
    o.append([e(l[0].modify, r, 1), e(l[0].register, l[1], 1 | select.EPOLLEXCLUSIVE), e(l[0].register, w, 4 | select.EPOLLEXCLUSIVE | select.EPOLLONESHOT)]); return o
T('one of many', alone)
def evs(fd):
    try: b = os.read(fd, 1 << 20)
    except OSError as x: return errno.errorcode[x.errno]
    o = []; i = 0
    while i < len(b): wd, m, c, n = struct.unpack('iIII', b[i:i+16]); o.append((wd, hex(m), b[i+16:i+16+n].rstrip(b'\0').decode())); i += 16 + n
    return o
def notes():
    o = []
    for m in (2, 2 | 0x80000000, 2 | 0x4000000):
        i = L.inotify_init1(0x800); open('g', 'w').close(); L.inotify_add_watch(i, b'.', ctypes.c_uint(m)); o.append(re.findall('mask:(\\w+)', open(f'/proc/self/fdinfo/{i}').read()))
        f = os.open('g', os.O_RDWR); os.write(f, b'1'); o.append(evs(i)); os.unlink('g'); os.write(f, b'2'); os.close(f); o.append(evs(i)); os.close(i)
    i = L.inotify_init1(0x800); os.mkdir('d'); [L.inotify_add_watch(i, x, 0xfff & ~0x31) for x in (b'.', b'd')]; os.chmod('d', 0o700); os.rename('d', 'h'); o.append(evs(i)); os.rmdir('h'); o.append(evs(i))
    i = L.inotify_init1(0x800); L.inotify_add_watch(i, b'f', 3); f = os.open('f', os.O_RDWR)
    for k in range(900): os.pwrite(f, b'x', 0); os.pread(f, 1, 0)
    n = []
    while isinstance(x := evs(i), list): n += x
    o.append((len(n), n[-2:])); os.pread(f, 1, 0); o.append(evs(i)); return o
T('inotify', notes)
def dn():
    o = []; got = []; os.mkdir('p'); os.mkdir('p/q'); open('p/x', 'w').close(); a = os.open('p', 0); b = os.open('p/q', 0)
    s = signal.SIGRTMIN + 3; signal.signal(s, lambda *x: got.append(1)); 
    for fd, m in ((a, 0x20 | 0x10), (b, 0x20 | 0x10)): fcntl.fcntl(fd, 10, int(s)); fcntl.fcntl(fd, 1026, m - (1 << 32) + 0x80000000 if False else ctypes.c_int(m | 0x80000000).value)
    for f in (lambda: os.chmod('p/q', 0o755), lambda: os.rename('p/x', 'p/q/x'), lambda: os.rename('p/q/x', 'p/q/y'), lambda: os.rename('p/q', 'p/r')): got.clear(); f(); time.sleep(.05); o.append(len(got))
    signal.signal(s, signal.SIG_IGN); return o
T('dnotify', dn)
def mounts():
    f = os.open('/proc/self/mounts', 0); p = select.poll(); p.register(f, 3); q = select.epoll(); q.register(f, 2); o = [[x[1] for x in p.poll(0)], len(q.poll(0))]
    os.mkdir('m'); o.append(L.mount(b'none', b'm', b'tmpfs', 0, None)); g = [x[1] for x in q.poll(0)]; o.append((g, len(q.poll(0)))); o.append(L.umount2(b'm', 0)); o.append([x[1] for x in p.poll(0)]); o.append([x[1] for x in p.poll(0)]); return o
T('mounts', mounts)
def threads():
    o = []; ev = threading.Event(); l = []
    def f(): l.append(threading.get_native_id()); L.prctl(15, b'second', 0, 0, 0); ev.wait()
    t = threading.Thread(target=f); t.start(); time.sleep(.3); d = f'/proc/self/task/{l[0]}/'; s = open(d + 'stat').read()
    o.append((s.split()[0] == str(l[0]), s.split()[1:3])); s = open(d + 'status').read(); o.append([re.search(k + ':\t(.*)', s)[1] for k in ('Name', 'State')]); o.append((f'Tgid:\t{os.getpid()}\n' in s, f'\nPid:\t{l[0]}\n' in s))
    o.append(open(d + 'comm').read()); open(d + 'comm', 'w').write('third'); o.append((open(d + 'comm').read(), open('/proc/self/comm').read())); o.append(sorted(map(int, os.listdir('/proc/self/task'))) == sorted([os.getpid(), l[0]])); o.append(os.path.realpath(d) == f'/proc/{os.getpid()}/task/{l[0]}'); ev.set(); t.join(); return o
T('threads', threads)
def rest():
    m = [e(os.memfd_create, 'x', f) for f in (0x100, 0x18, 0xfffffe0c - (1 << 32), 1 << 31)]; f = os.memfd_create('x', 2); os.write(f, b'abc'); fcntl.fcntl(f, 1033, 2); a = e(os.open, f'/proc/self/fd/{f}', os.O_RDWR | os.O_TRUNC)
    t = L.timerfd_create(0, 0); return m, a, os.fstat(f).st_size, L.timerfd_settime(t, 8, ctypes.create_string_buffer(32), None)
T('rest', rest)
