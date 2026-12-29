# the later parts: file watching, mounts, chroot, semaphores, splice. Prints the same on Linux and on Bloody Kernel.
import ctypes, os, struct, errno, select, socket, tempfile, time
c = ctypes.CDLL(None, use_errno=True)
def call(name, *a):
    ctypes.set_errno(0); r = getattr(c, name)(*a); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def child(f):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        try: o = repr(f())
        except BaseException as e: o = 'raised ' + repr(e)
        os.write(w, o.encode()); os._exit(0)
    os.close(w); b = b''
    while (x := os.read(r, 65536)): b += x
    os.close(r); os.waitpid(p, 0); return b.decode()
d = tempfile.mkdtemp(); os.chdir(d)
# watching
fd = c.inotify_init1(0x800); os.mkdir('w'); open('w/old', 'w').write('x')
print('watch', c.inotify_add_watch(fd, b'w', 0xfff), c.inotify_add_watch(fd, b'w/old', 0xfff), call('inotify_add_watch', fd, b'none', 0xfff))
def events():
    try: b = os.read(fd, 65536)
    except BlockingIOError: return []
    o = []
    while b:
        wd, m, ck, n = struct.unpack('iIII', b[:16]); o.append((wd, hex(m), bool(ck), b[16:16+n].rstrip(b'\0').decode(), n)); b = b[16+n:]
    return o
def step(n, f): f(); print(n, events())
step('create', lambda: open('w/a', 'w').close())
def wr():
    with open('w/a', 'w') as f: f.write('hello')
step('write', wr)
step('read', lambda: open('w/a').read())
step('chmod', lambda: os.chmod('w/a', 0o600))
step('rename', lambda: os.rename('w/a', 'w/b'))
step('truncate', lambda: os.truncate('w/b', 1))
step('mkdir', lambda: os.mkdir('w/d'))
step('rmdir', lambda: os.rmdir('w/d'))
step('unlink', lambda: os.unlink('w/b'))
step('old gone', lambda: os.unlink('w/old'))
print('poll', select.select([fd], [], [], 0)[0] == [fd]); os.mkdir('w/z'); print('poll', select.select([fd], [], [], 0)[0] == [fd]); events()
print('rm', call('inotify_rm_watch', fd, 1), events(), call('inotify_rm_watch', fd, 1))
# chroot
os.makedirs('r/sub'); open('r/hi', 'w').write('inside'); os.symlink('/hi', 'r/link')
def ch(): os.chroot('r'); os.chdir('/'); return sorted(os.listdir('/')), open('/hi').read(), open('/link').read(), os.path.exists('/etc'), os.getcwd(), os.path.realpath('/../../sub')
print('chroot', child(ch)); print('outside', os.path.exists('/etc'))
print('chroot file', call('chroot', b'r/hi'), call('chroot', b'nope'))
# mounts, in a view of our own
def mo():
    o = [call('unshare', 0x20000), call('mount', b'none', b'/', None, 0x44000, None)]
    os.mkdir('m'); open('m/under', 'w').write('u')
    o.append(call('mount', b'tmpfs', b'm', b'tmpfs', 0, None)); o.append(os.listdir('m')); open('m/new', 'w').write('n'); o.append(os.listdir('m'))
    o.append(call('rmdir', b'm')); os.mkdir('b'); o.append(call('mount', b'r', b'b', None, 0x1000, None)); o.append((sorted(os.listdir('b')), open('b/hi').read()))
    os.chdir('m'); o.append(os.getcwd() == d + '/m'); o.append(sorted(os.listdir('..'))); o.append(call('umount2', (d + '/m').encode(), 0)); os.chdir(d)
    o.append(call('umount2', b'm', 0)); o.append(os.listdir('m')); o.append(call('umount2', b'm', 0)); o.append(call('mount', b'x', b'nope', b'tmpfs', 0, None)); o.append(call('mount', b'x', b'r/hi', b'tmpfs', 0, None))
    o.append([l.split()[1].replace(d, '') for l in open('/proc/self/mounts') if d in l]); return o
print('mount', child(mo)); print('outside', sorted(os.listdir('b')), os.listdir('m'))
def pv():
    c.unshare(0x20000); c.mount(b'none', b'/', None, 0x44000, None); os.mkdir('n'); c.mount(b'tmpfs', b'n', b'tmpfs', 0, None); os.mkdir('n/old'); open('n/f', 'w').write('new top')
    os.chdir('n'); r = c.syscall(41 if os.uname().machine == 'aarch64' else 155, b'.', b'old'); os.chdir('/'); return r, sorted(os.listdir('/')), open('/f').read(), 'etc' in os.listdir('/old'), call('umount2', b'/old', 2), os.listdir('/old')
print('pivot', child(pv))
# semaphores
class B(ctypes.Structure): _fields_ = [('n', ctypes.c_ushort), ('op', ctypes.c_short), ('f', ctypes.c_short)]
s = c.semget(0, 3, 0o1600); print('sem', s >= 0, call('semget', 77, 1, 0), call('semget', 78, 0, 0o1600))
def op(*l, n=None): a = (B * len(l))(*l); return call('semop', s, a, len(l))
val = lambda k: c.semctl(s, k, 12)
print(op((0, 2, 0), (1, 1, 0)), val(0), val(1), op((0, -1, 0), (1, -2, 0x800)), val(0), op((2, 0, 0)), op((9, 1, 0)))
print('undo', child(lambda: (op((0, 5, 0x1000)), val(0))), val(0))
p = os.fork()
if p == 0: time.sleep(.05); op((2, 1, 0)); os._exit(0)
print('wakes', op((2, -1, 0)), val(2), os.waitpid(p, 0)[1])
class T(ctypes.Structure): _fields_ = [('s', ctypes.c_long), ('n', ctypes.c_long)]
t0 = time.time(); r = call('semtimedop', s, (B * 1)((2, -1, 0)), 1, ctypes.byref(T(0, 60000000))); print('late', r, .05 < time.time() - t0 < .5)
print('set', c.semctl(s, 1, 16, 9), val(1), call('semctl', s, 1, 16, 99999), c.semctl(s, 0, 0), op((0, 1, 0)))
# splice
open('big', 'wb').write(bytes(range(256)) * 1000); f = os.open('big', os.O_RDONLY); r, w = os.pipe()
print('splice', os.splice(f, w, 5000), os.read(r, 9000) == (bytes(range(256)) * 20)[:5000], os.splice(f, w, 300, offset_src=10), os.read(r, 999)[:3], os.lseek(f, 0, 1))
g = os.open('out', os.O_RDWR | os.O_CREAT); os.write(w, b'to a file'); print(os.splice(r, g, 100), os.pread(g, 99, 0))
a, b = socket.socketpair(); os.write(w, b'to a socket'); print(os.splice(r, a.fileno(), 100), b.recv(99))
def bad(*x, **k):
    try: return os.splice(*x, **k)
    except OSError as e: return errno.errorcode[e.errno]
print(bad(f, g, 10), bad(r, w, 10), bad(r, g, 10, offset_src=1), bad(r, g, 10, flags=2)); os.close(w); print(bad(r, g, 10))
