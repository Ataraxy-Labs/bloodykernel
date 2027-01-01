# /proc/PID/fdinfo of what has no file of its own: which files an epoll looks at, by number, events and inode; and the numbers of the others.
import ctypes, os, re, select, socket, sys
sys.stdout.reconfigure(line_buffering=True)
L = ctypes.CDLL(None, use_errno=True)
def info(fd, pid='self'): return open(f'/proc/{pid}/fdinfo/{fd}').read()
def same(fd):                                       # the inode, as stat says it, and as the epoll does
    s = os.fstat(fd); return s.st_ino, s.st_dev
os.makedirs('/tmp/numbers', exist_ok=True); os.chdir('/tmp/numbers')
for x in os.listdir('.'): os.unlink(x)
os.mkfifo("ff"); os.makedirs("/dev/pts", exist_ok=True); L.mount(b"devpts", b"/dev/pts", b"devpts", 0, b"ptmxmode=666"); os.path.exists("/dev/ptmx") or os.symlink("pts/ptmx", "/dev/ptmx")
ff = os.open('ff', os.O_RDWR | os.O_NONBLOCK); r, w = os.pipe(); a, b = socket.socketpair(); t = socket.socket(); t.bind(('127.0.0.1', 0)); t.listen()
ev = os.eventfd(0); tf = L.timerfd_create(1, 0); ino = L.inotify_init1(0); inner = select.epoll(); sf = L.signalfd(-1, (ctypes.c_ulong * 16)(), 0); pf = os.pidfd_open(os.getpid())
u = socket.socket(socket.AF_UNIX); u.bind('sock'); u.listen(); d = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); n = socket.socket(16, 3, 0); m, s = os.openpty(); z = open('/dev/null')
things = dict(fifo=ff, pipe_read=r, pipe_write=w, pair=a.fileno(), tcp=t.fileno(), event=ev, timer=tf, inotify=ino, epoll=inner.fileno(), signal=sf, pidfd=pf, unix=u.fileno(), udp=d.fileno(), netlink=n.fileno(), master=m, slave=s)
e = select.epoll()
for k, fd in things.items():
    e.register(fd, {'pipe_write': 4, 'fifo': 5}.get(k, 1))
def table(pid='self'):
    out = {}
    for l in info(e.fileno(), pid).splitlines():
        g = re.match(r'tfd:\s*(\d+) events:\s*([0-9a-f]+) data:\s*([0-9a-f]+)\s+pos:(-?\d+) ino:([0-9a-f]+) sdev:([0-9a-f]+)$', l)
        if g: out[int(g[1])] = (g[2], g[3], g[4], int(g[5], 16), int(g[6], 16))
        elif l.startswith('tfd'): print('another shape', repr(l))
    return out
T = table()
for k, fd in things.items():
    i, dev = same(fd); g = T.get(fd)
    if not g: print(k, 'is not there'); continue
    print(f'{k}: events {g[0]} data is the number {int(g[1], 16) & 0xffffffff == fd} pos {g[2]} inode as stat {g[3] == i} device as stat {g[4] == (os.major(dev) << 20 | os.minor(dev))}')
print('all there', sorted(T) == sorted(things.values()))
print('first lines', [l.split(':')[0] for l in info(e.fileno()).splitlines()[:4]])
pid = os.fork()
if pid == 0: os.read(r, 1); os._exit(0)
print('another program\'s', table(pid) == T)
os.write(w, b'x'); os.waitpid(pid, 0)
e.modify(r, 1 | 1 << 30); print('once', table()[r][0]); e.modify(r, 1 | 1 << 31); print('edge', table()[r][0]); e.modify(r, 0); print('nothing', table()[r][0])
o = select.epoll(); o.register(r, 1 | 1 << 30); os.write(w, b'y'); o.poll(0)
def of(fd): return [l.split()[3] for l in info(fd).splitlines() if l.startswith('tfd')]
print('once, and it was told', of(o.fileno()))
for k, fd in (('event', ev), ('timer', tf), ('inotify', ino), ('signal', sf), ('pidfd', pf), ('pipe', r), ('socket', a.fileno()), ('fifo', ff), ('null', z.fileno())):
    L2 = info(fd).splitlines(); print(k, [re.sub(r'\d+', '#', l) if k in ('inotify', 'pidfd') or l.startswith(('ino', 'mnt_id', 'eventfd-id')) else l for l in L2])
print('inodes of pipes, both ends one', os.fstat(r).st_ino == os.fstat(w).st_ino, '; of nameless things one', len({os.fstat(x).st_ino for x in (ev, tf, ino, sf, e.fileno())}) == 1)
# timers: what was set, how long it still takes, and how often it rang unread
class TS(ctypes.Structure): _fields_ = [('a', ctypes.c_long), ('b', ctypes.c_long), ('c', ctypes.c_long), ('d', ctypes.c_long)]
def setit(fd, flags, every, first): return L.timerfd_settime(fd, flags, ctypes.byref(TS(int(every), int(every % 1 * 1e9), int(first), int(first % 1 * 1e9))), None)
def told(fd, rough=True):
    q = dict(l.split(': ', 1) for l in info(fd).splitlines() if ': ' in l and ':\t' not in l)
    if rough and 'it_value' in q:
        s, ns = map(int, q['it_value'][1:-1].split(',')); q['it_value'] = 'none' if s == ns == 0 else f'about {s + ns / 1e9 + .2:.0f}'
    return q
import time
for clock in (0, 1, 7):
    f = L.timerfd_create(clock, 0); print('clock', clock, 'new', told(f))
    now = time.clock_gettime(clock)
    print(' in 50 s', setit(f, 0, 0, 50), told(f)); print(' every 7.25 s from 50', setit(f, 0, 7.25, 50), told(f)); print(' at a time 30 s on', setit(f, 1, 0, now + 30), told(f)); print(' that and told of a set clock', setit(f, 3, 2, now + 30), told(f))
    setit(f, 0, 0, .02); time.sleep(.1); print(' rang once', told(f)); os.read(f, 8); print(' and was read', told(f))
    setit(f, 0, .03, .03); time.sleep(.2); print(' rang and rings on', told(f)); k = int.from_bytes(os.read(f, 8), 'little'); q = told(f, False); print(' and was read', k > 3, q['ticks'], q['it_interval'])
    print(' stopped', setit(f, 0, 0, 0), told(f)); os.close(f)
# files on their way through a socket, which the one that will get them counts
def way(name, x, y):
    print(name, [l for z in (x, y) for l in info(z.fileno()).splitlines() if 'scm' in l], end=' ')
    socket.send_fds(x, [b'1'], [r, w]); socket.send_fds(x, [b'2'], [r]); print([l for z in (x, y) for l in info(z.fileno()).splitlines() if 'scm' in l], end=' ')
    g = socket.recv_fds(y, 1, 9)[1]; print(len(g), [l for z in (x, y) for l in info(z.fileno()).splitlines() if 'scm' in l], end=' ')
    y.recv(9); print([l for z in (x, y) for l in info(z.fileno()).splitlines() if 'scm' in l]); [os.close(h) for h in g]
for kind in (socket.SOCK_STREAM, socket.SOCK_DGRAM, socket.SOCK_SEQPACKET): way(f'pair {int(kind)}', *socket.socketpair(socket.AF_UNIX, kind))
c = socket.socket(socket.AF_UNIX); c.connect('sock'); socket.send_fds(c, [b'1'], [r, w]); print('listens, one waits with two', told(u.fileno()), told(c.fileno()))
y, _ = u.accept(); print('taken', told(u.fileno()), told(y.fileno())); y.recv(1); print('read', told(y.fileno()))
print('others say none', [told(x.fileno()) for x in (t, d, n)], told(r))
# who has one number with whom
p2 = os.pidfd_open(os.getpid()); par = os.pidfd_open(1); ev2 = os.eventfd(0)
print('two of one program', os.fstat(pf).st_ino == os.fstat(p2).st_ino, 'of another', os.fstat(pf).st_ino == os.fstat(par).st_ino, 'two counters', os.fstat(ev).st_ino == os.fstat(ev2).st_ino, 'a counter and a program', os.fstat(ev).st_ino == os.fstat(pf).st_ino)
# what inotify looks at
open('seen', 'w').close(); wd = L.inotify_add_watch(ino, b'seen', 2); L.inotify_add_watch(ino, b'.', 0x100); L.inotify_add_watch(ino, b'/proc/self/status', 1)
for l, p in zip([l for l in info(ino).splitlines() if l.startswith('inotify')], ('/proc/self/status', '.', 'seen')):
    g = re.match(r'inotify wd:([0-9a-f]+) ino:([0-9a-f]+) sdev:([0-9a-f]+) mask:([0-9a-f]+) ignored_mask:0 (.*)$', l); s = os.stat(p)
    print(p, 'wd', g[1], int(g[2], 16) == s.st_ino, int(g[3], 16) == (os.major(s.st_dev) << 20 | os.minor(s.st_dev)), g[4], re.sub(r'f_handle:.*', 'f_handle', g[5]), l.endswith(' '))
