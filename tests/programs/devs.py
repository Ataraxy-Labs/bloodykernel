# what udev and systemd need to find a device, the first terminal above all: /sys/class/tty, the messages of netlink's family 15, and to stamp a node by its descriptor
import os, errno, struct, socket, time, ctypes, functools
print = functools.partial(print, flush=True)
def e(f, *a):
    try: return f(*a)
    except OSError as x: return errno.errorcode[x.errno]
def read(p): return e(lambda: open(p).read())
T = '/sys/class/tty/ttyS0'; os.system('mount -o remount,rw /sys')
print('console', read('/sys/class/tty/console/active').split()[-1:], read(T + '/dev').strip(), sorted(l for l in read(T + '/uevent').split('\n') if l), os.path.basename(e(os.readlink, T + '/subsystem')), os.path.realpath('/sys/dev/char/4:64') == os.path.realpath(T), os.path.realpath(T).startswith('/sys/devices/'))
print('others', [(x, read(f'/sys/class/{x}/dev').strip()) for x in ('mem/null', 'mem/urandom', 'tty/tty', 'misc/loop-control')], os.path.realpath('/sys/class/net/lo'))
def new(groups, port=0): s = socket.socket(16, socket.SOCK_RAW | socket.SOCK_NONBLOCK, 15); s.setsockopt(1, 16, 1); s.bind((port, groups)); return s
print('refused', e(new, 1 << 31) and 1, e(socket.socket, 16, socket.SOCK_STREAM, 15))
s = new(1); u = new(2); print('names', s.getsockname()[1], u.getsockname()[1], [s.getsockopt(1, x) for x in (3, 38, 39)])
def heard(s=s):
    time.sleep(.2); n = 0
    while True:
        try: d, c, f, a = s.recvmsg(65536, 256)
        except BlockingIOError: break
        l = d.decode().split('\0'); k = dict(x.split('=', 1) for x in l[1:] if '=' in x)
        if k.get('SUBSYSTEM') not in ('tty', 'mem', 'net', 'block'): continue
        print('  ', l[0].split('@')[0], os.path.basename(l[0]), l[1][:7] + ' ' + l[2][:17], sorted(x for x in l[1:] if x and x.split('=')[0] not in ('SEQNUM', 'DISKSEQ', 'ACTION', 'DEVPATH', 'IFINDEX')), a, [struct.unpack('iii', x[2]) for x in c])
def say(p, t): f = e(os.open, p + '/uevent', os.O_WRONLY); r = f if isinstance(f, str) else e(os.write, f, t.encode()); isinstance(f, str) or os.close(f); return r
no = lambda: int(read('/sys/kernel/uevent_seqnum')); n = no()
print('asked again', say(T, 'add'), say('/sys/class/mem/null', 'change 12345678-1234-1234-1234-123456789abc A=1 B=xy'), say('/sys/class/net/lo', 'add\n')); heard(); print('counted', no() - n)
print('not that', say(T, 'jump'), say(T, 'add xyz'), say(T, 'add 12345678-1234-1234-1234-123456789abc A'), say(T, '')); heard()
# a helper of udev tells everybody what it found, and udev gives it work
t = new(0); me = t.getsockname()[0]; print('told', t.sendto(b'libudev\0news', (0, 2)), u.recv(99), new(0).sendto(b'work', (me, 0)), t.recvmsg(99, 99)[1][0][:2], e(t.sendto, b'x', (999999, 0))); heard()
# who falls behind is told so, once, and hears what comes later
s.setsockopt(1, 8, 4096); [say('/sys/class/mem/null', 'add') for _ in range(300)]; got = []
for _ in range(400):
    r = e(s.recv, 9999); got.append(r if isinstance(r, str) else 'm')
print('lost', got.count('ENOBUFS'), 0 < got.count('m') < 300); say(T, 'change'); heard()
s.setsockopt(270, 2, 1); say(T, 'add'); print('left'); heard(); s.setsockopt(270, 1, 1); say(T, 'add'); print('back'); heard()
print('odd groups', [e(s.setsockopt, 270, 1, x) for x in (0, 32, 33)])
if not os.fork():
    os.setuid(1000); x = e(new, 1); print('a user', x if isinstance(x, str) else 'listens', e(new(0).sendto, b'x', (0, 2)), e(new(0).sendto, b'x', (me, 0)), say(T, 'add')); os._exit(0)
os.wait(); heard(); print('and nobody was told', e(u.recv, 9), e(t.recv, 9))

# utimensat by a descriptor alone: udev opens a node as a path only and stamps it when it is done with it
L = ctypes.CDLL(None, use_errno=True)
def stamp(d, name, t, flags): r = L.syscall(280, d, name, (ctypes.c_long * 4)(*t) if t else None, flags); return 0 if r == 0 else errno.errorcode[ctypes.get_errno()]
def at(p): x = os.stat(p) if isinstance(p, int) else os.lstat(p); return x.st_atime_ns, x.st_mtime_ns
E = 0x1000; T4 = [1000, 5, 2000, 7]; os.chdir('/tmp'); open('sf', 'w').close(); os.symlink('sf', 'sl'); f = os.open('sf', os.O_RDONLY); p = os.open('sf', os.O_PATH); l = os.open('sl', os.O_PATH | os.O_NOFOLLOW); h = os.open('.', os.O_RDONLY); r, w = os.pipe(); z = os.open('/dev/ttyS0', os.O_PATH)
print('file', stamp(f, b'', T4, E), at('sf'), 'path', stamp(p, b'', [3, 0, 4, 0], E), at('sf'), stamp(p, None, T4, 0)); print('link', stamp(l, b'', [7, 0, 8, 0], E), at('sl'), at('sf')); print('node', stamp(z, b'', T4, E), at('/dev/ttyS0')); print('pipe', stamp(r, b'', T4, E), at(r)); print('here', stamp(-100, b'', [9, 0, 10, 0], E), at('.'))
print('with a name', stamp(h, b'sf', [11, 0, 12, 0], E), at('sf'), stamp(h, b'sl', [13, 0, 14, 0], E | 0x100), at('sl')); print('refused', stamp(f, b'', T4, 0), stamp(f, None, T4, E), stamp(h, b'sf', T4, 0x800), stamp(99, b'', T4, E), stamp(h, b'none', T4, E))
if not os.fork(): os.setuid(1000); print('a user', stamp(f, b'', T4, E), stamp(f, b'', None, E)); os._exit(0)
os.wait()
