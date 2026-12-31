# splice and sendfile with a terminal at either end: what arrives, what is refused, and what a full or closed terminal does. Prints the same on Linux and on Bloody Kernel.
import ctypes, errno, fcntl, os, pty, select, signal, struct, sys, tempfile, termios, threading, time, tty
sys.stdout.reconfigure(line_buffering=True)
L = ctypes.CDLL(None, use_errno=True)
def call(name, *a):
    f = getattr(L, name); f.restype = ctypes.c_long
    ctypes.set_errno(0); r = f(*a)
    return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def splice(a, b, n, fl=0, oa=None, ob=None): return call('splice', a, ctypes.byref(oa) if oa is not None else None, b, ctypes.byref(ob) if ob is not None else None, ctypes.c_size_t(n), fl)
def sendfile(to, fro, n): return call('sendfile', to, fro, None, ctypes.c_size_t(n))
def held(fd): return struct.unpack('i', fcntl.ioctl(fd, termios.FIONREAD, b'0000'))[0]
def rd(fd, wait=.5):
    o = b''
    while select.select([fd], [], [], wait)[0]:
        try: b = os.read(fd, 4096)
        except OSError as e: return o, errno.errorcode[e.errno]
        if not b: return o, 'end'
        o += b; wait = .1
    return o
def pair(raw=True):
    m, s = pty.openpty()
    if raw: tty.setraw(s)
    return m, s
def reader(fd, n, wait=0):
    got = []
    def run():
        time.sleep(wait)
        while sum(map(len, got)) < n: got.append(os.read(fd, 65536))
    t = threading.Thread(target=run, daemon=True); t.start(); return t, got
def fill(fd):
    for n in (4096, 1):
        try:
            while True: os.write(fd, b'z' * n)
        except BlockingIOError: pass
signal.alarm(100)
r, w = os.pipe(); m, s = pair()
data = bytes(i * 7 % 251 for i in range(100000))
with tempfile.TemporaryFile() as f:
    f.write(data); f.flush()
    os.write(w, b'hello\n'); print('pipe to terminal', splice(r, s, 99), rd(m), held(r))
    os.write(w, b'typed\n'); print('pipe to master', splice(r, m, 99), rd(s), held(r))
    os.write(w, b'part'); print('some of it', splice(r, s, 2), rd(m), held(r), os.read(r, 9))
    c, d = pair(False); os.write(w, b'a\nb\n'); print('a line end', splice(r, d, 99), rd(c)); os.write(w, b'line\nmore'); print('typed lines', splice(r, c, 99), os.read(d, 99), rd(c))
    os.write(c, b'\n'); print('line to pipe', splice(d, w, 3), splice(d, w, 99), os.read(r, 99)); rd(c)
    os.write(m, b'in'); time.sleep(.1); print('terminal to pipe', splice(s, w, 99), rd(r)); os.write(s, b'out'); print('master to pipe', splice(m, w, 99), rd(r))
    os.lseek(f.fileno(), 0, 0); print('file to terminal', sendfile(s, f.fileno(), 9), rd(m) == data[:9], os.lseek(f.fileno(), 0, 1)); print('file to master', sendfile(m, f.fileno(), 9), rd(s) == data[9:18], os.lseek(f.fileno(), 0, 1))
    os.write(m, b'xy'); time.sleep(.1); print('sendfile from a terminal', sendfile(f.fileno(), s, 2), rd(s))
    # more than a terminal holds: the call waits for whoever reads
    t, got = reader(m, len(data)); os.lseek(f.fileno(), 0, 0); print('a long file', sendfile(s, f.fileno(), len(data)), t.join(20), b''.join(got) == data)
    os.write(w, data[:60000]); t, got = reader(m, 60000, .3); print('a full pipe', splice(r, s, 65536), t.join(20), b''.join(got) == data[:60000], held(r))
off = ctypes.c_longlong(0); os.write(w, b'12'); print('a place', splice(r, s, 1, 0, None, off), splice(s, w, 1, 0, off), os.read(r, 9))
e = os.open(os.ttyname(s), os.O_RDONLY | os.O_NOCTTY); os.write(w, b'12'); print('read only', splice(r, e, 1), os.read(r, 9))
# without waiting
q = os.open(os.ttyname(s), os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK); print('nothing typed', splice(q, w, 9)); rd(m)
fill(q)
os.write(w, b'late'); print('full', splice(r, q, 9), held(r)); rd(m); print('room again', splice(r, q, 9), rd(m), held(r))
# a signal while it waits
fill(q)
signal.signal(signal.SIGUSR1, lambda *a: None); signal.siginterrupt(signal.SIGUSR1, True)
os.write(w, b'kept'); threading.Timer(.3, lambda: signal.pthread_kill(threading.main_thread().ident, signal.SIGUSR1)).start(); print('a signal', splice(r, s, 9), held(r), os.read(r, 9)); rd(m)
os.close(m); os.write(w, b'gone'); print('hung up', splice(r, s, 9), held(r), splice(s, w, 9), held(r))
os.close(d); print('nobody there', splice(c, w, 9), held(r))
print('end')
