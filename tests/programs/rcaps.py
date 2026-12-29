# The rights a program holds: reading, setting, locking them, and the user for files only.
import ctypes, os, errno, struct, tempfile
L = ctypes.CDLL(None, use_errno=True)
def e(r): return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def get(v=0x20080522, pid=0, null=False):
    h = ctypes.create_string_buffer(struct.pack('Ii', v, pid), 8); d = ctypes.create_string_buffer(b'\x55' * 24, 24)
    r = e(L.capget(h, None if null else d)); return r, hex(struct.unpack('I', h.raw[:4])[0]), [hex(x) for x in struct.unpack('6I', d.raw)]
def put(ef, pr, inh, v=0x20080522, pid=0):
    h = ctypes.create_string_buffer(struct.pack('Ii', v, pid), 8); d = struct.pack('6I', ef & 0xffffffff, pr & 0xffffffff, inh & 0xffffffff, ef >> 32, pr >> 32, inh >> 32)
    return e(L.capset(h, ctypes.create_string_buffer(d, 24))), hex(struct.unpack('I', h.raw[:4])[0])
def me(): return [x.split('\t', 1)[1] for x in open('/proc/self/status').read().split('\n') if x[:6] in ('CapInh', 'CapPrm', 'CapEff', 'CapAmb') or x[:4] in ('Uid:', 'Gid:')]
def go(name, f):
    r, w = os.pipe()
    if os.fork() == 0:
        L.prctl(4, 1, 0, 0, 0)
        try: s = repr(f())
        except Exception as x: s = 'broke ' + repr(x)
        os.write(w, s.encode()); os._exit(0)
    os.close(w); s = b''
    while (k := os.read(r, 65536)): s += k
    os.close(r); os.wait(); print(name, s.decode(), flush=True)
A = (1 << 41) - 1
go('get', lambda: [get(), get(0x20071026), get(0x19980330), get(0), get(0, null=True), get(null=True), get(pid=-1), get(pid=999999), get(pid=os.getppid()), e(L.capget(None, None))])
go('set', lambda: [put(A, A, 0, v=0), put(A, A, 0, pid=1), put(A, A, 0, pid=os.getpid()), put(1, 0, 0), put(1, 3, 1), put(0, 3, 0), put(4, 4, 0), get(), me()])
go('old', lambda: [put(1, A, 0, v=0x19980330), get(), me()])
go('no setpcap', lambda: [put(1, 3, 0), put(1, 3, 1), put(1, 3, 4), put(1, 1, 2), get()])
go('bound', lambda: [e(L.prctl(24, 5, 0, 0, 0)), put(A, A, 1 << 5), put(A, A, 1 << 6), get()])
P = lambda *a: e(L.prctl(*a, *([0] * (5 - len(a)))))
go('ambient', lambda: [put(A, A, 1024), P(47, 2, 10), P(28, 64), P(47, 2, 10), P(47, 1, 10), P(47, 3, 10), P(28, 192), P(28, 0), P(28, 128), P(27), me()])
go('locks', lambda: [P(28, 16), P(7), P(27), P(8, 0), P(27), P(28, 32), P(8, 1), P(7), P(28, 48), P(28, 32), P(28, 0x1000)])
def becomes(bits, ids): return lambda: [P(28, bits), os.setresuid(*ids), me(), e(L.kill(1, 0))]
for bits in (0, 4, 16):
    for ids in ((1000, 1000, 1000), (0, 1000, 0), (1000, 0, 1000)): go(f'becomes {bits} {ids}', becomes(bits, ids))
D = tempfile.mkdtemp(); os.chmod(D, 0o777)
for n, u, m in (('his', 1000, 0o600), ('roots', 0, 0o600), ('all', 0, 0o666)):
    open(D + '/' + n, 'w').write('x'); os.chown(D + '/' + n, u, u); os.chmod(D + '/' + n, m)
def reach():
    o = []
    for n in ('his', 'roots', 'all'):
        try: h = os.open(D + '/' + n, os.O_RDWR); os.close(h); o.append('ok')
        except OSError as x: o.append(errno.errorcode[x.errno])
    try: h = os.open(D + '/new', os.O_CREAT | os.O_WRONLY, 0o600); os.close(h); t = os.stat(D + '/new'); o.append((t.st_uid, t.st_gid)); os.unlink(D + '/new')
    except OSError as x: o.append(errno.errorcode[x.errno])
    try: os.chown(D + '/all', 5, 5); os.chown(D + '/all', 0, 0); o.append('chown')
    except OSError as x: o.append(errno.errorcode[x.errno])
    return o + [os.access(D + '/roots', 4)]
go('file user', lambda: [L.setfsuid(-1), L.setfsuid(1000), L.setfsuid(-1), me(), reach(), L.setfsgid(1000), L.setfsgid(-1), reach(), L.setfsuid(0), me(), reach(), os.setresuid(-1, 0, -1), L.setfsuid(1000), os.setresuid(0, 0, 0), L.setfsuid(-1)])
def low():
    os.setgroups([]); os.setresgid(1000, 1000, 0); os.setresuid(1000, 1000, 0); L.prctl(4, 1, 0, 0, 0)
    return [L.setfsuid(5), L.setfsuid(-1), L.setfsuid(0), L.setfsuid(-1), me(), reach(), L.setfsgid(7), L.setfsgid(0), L.setfsgid(-1), reach()]
go('file user of a user', low)
def on():
    L.setfsuid(1000); L.setfsgid(1000); import subprocess
    return subprocess.run(['grep', '[UG]id:\\|CapEff', '/proc/self/status'], capture_output=True, text=True).stdout
go('after a new program', on)
def fixed(): L.prctl(28, 4, 0, 0, 0); a = L.setfsuid(1000), me()[4], reach(); return a
go('file user, rights fixed', fixed)
def inside(bits, ids):
    def f():
        a = os.getuid(); L.unshare(0x10000000); L.prctl(4, 1, 0, 0, 0)
        r, w = os.pipe(); q, z = os.pipe(); me_ = os.getpid(); c = os.fork()
        if c == 0:
            os.read(q, 1); os._exit(0)
        os.write(z, b'x'); os.wait(); os.write(X[1], b'x'); os.read(Y[0], 1)
        return [P(28, bits), os.setresuid(*ids), me(), e(L.setresuid(-1, 0, -1)), me(), L.setfsuid(-1)]
    X = os.pipe(); Y = os.pipe(); top = os.getpid(); r, w = os.pipe(); c = os.fork()
    if c == 0:
        try: s = repr(f())
        except Exception as x: s = 'broke ' + repr(x)
        os.write(w, s.encode()); os._exit(0)
    os.close(w); os.read(X[0], 1)
    for n in ('uid_map', 'gid_map'): h = os.open(f'/proc/{c}/{n}', os.O_WRONLY); os.write(h, b'0 0 2000'); os.close(h)
    os.write(Y[1], b'x'); s = os.read(r, 65536); os.wait(); print('inside', bits, ids, s.decode(), flush=True)
for bits in (0, 4, 16):
    for ids in ((1000, 1000, 1000), (0, 1000, 0), (1000, 0, 1000)): inside(bits, ids)
