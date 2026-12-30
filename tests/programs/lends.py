# When a zero-copy send says that its memory is free: at once if the other end has room for it, else when that has read, or either is closed.
import ctypes, errno, mmap, os, select, socket, struct, threading, time
L = ctypes.CDLL(None, use_errno=True)
L.syscall.restype = ctypes.c_long
os.path.exists('/bin/busybox') and os.system('/bin/busybox ifconfig lo 127.0.0.1 up')
def enter(fd, n, least, wait):
    ts = ctypes.create_string_buffer(struct.pack('qq', int(wait), int(wait % 1 * 1e9)))
    arg = ctypes.create_string_buffer(struct.pack('QIIQ', 0, 8, 0, ctypes.addressof(ts)))
    return L.syscall(ctypes.c_long(426), ctypes.c_long(fd), ctypes.c_long(n), ctypes.c_long(least), ctypes.c_long(9), arg, ctypes.c_long(24))
class Ring:
    def __init__(s, n=16):
        p = ctypes.create_string_buffer(120)
        s.fd = L.syscall(ctypes.c_long(425), ctypes.c_long(n), p)
        assert s.fd >= 0, errno.errorcode[ctypes.get_errno()]
        s.sq = struct.unpack_from('10I', p, 40); s.cq = struct.unpack_from('10I', p, 80); s.n = n
        s.m = mmap.mmap(s.fd, max(s.sq[6] + n * 4, s.cq[5] + 2 * n * 16), offset=0)
        s.e = mmap.mmap(s.fd, n * 64, offset=0x10000000)
    def u(s, at): return struct.unpack_from('I', s.m, at)[0]
    def put(s, op, fd, off=0, addr=0, ln=0, how=0, data=0, prio=0, bits=0):
        t = s.u(s.sq[1]); i = t & (s.n - 1)
        struct.pack_into('BBHiQQIIQQQQ', s.e, i * 64, op, bits, prio, fd, off, addr, ln, how, data, 0, 0, 0)
        struct.pack_into('I', s.m, s.sq[6] + i * 4, i); struct.pack_into('I', s.m, s.sq[1], t + 1)
        enter(s.fd, 1, 0, 0)
    def got(s, wait=2.0, n=1):
        "the answers there are, after waiting for n of them"
        h, t = s.u(s.cq[0]), s.u(s.cq[1])
        if (t - h) & 0xffffffff < n: enter(s.fd, 0, n, wait)
        o = []
        while h != s.u(s.cq[1]):
            d, r, f = struct.unpack_from('QiI', s.m, s.cq[5] + (h & (2 * s.n - 1)) * 16); o.append((d, r if r >= 0 else errno.errorcode.get(-r, r), f)); h += 1
            struct.pack_into('I', s.m, s.cq[0], h)
        return o
    def end(s): s.m.close(); s.e.close(); os.close(s.fd)
def pair(kind):
    if kind == 'unix': return socket.socketpair()
    l = socket.create_server(('::1' if kind == 'tcp6' else '127.0.0.1', 0), family=socket.AF_INET6 if kind == 'tcp6' else socket.AF_INET)
    a = socket.create_connection(l.getsockname()[:2]); b, _ = l.accept(); l.close()
    return a, b

BIG = 1 << 20
for kind in ('tcp', 'tcp6', 'udp', 'unix'):
    def go(name, f):
        if kind == 'udp':
            a, b = (socket.socket(socket.AF_INET, socket.SOCK_DGRAM) for _ in 'ab'); b.bind(('127.0.0.1', 0)); a.connect(b.getsockname())
        else: a, b = pair(kind)
        r = Ring(); r.buf = ctypes.create_string_buffer(b'z' * BIG, BIG); b.settimeout(2)
        try: print(kind, name, f(r, a, b, ctypes.addressof(r.buf)), flush=True)
        except OSError as e: print(kind, name, 'broke', e, flush=True)
        finally: r.end(); a.close(); b.close()
    def send(r, a, at, n, data=1, **k): r.put(47, a.fileno(), addr=at, ln=n, data=data, **k)
    def take(b, n):
        k = 0
        while k < n:
            x = len(b.recv(min(n - k, 65536)))
            if x == 0: break
            k += x
        return k
    def small(n, **k):
        def f(r, a, b, at): send(r, a, at, n, **k); o = r.got(n=2, wait=1); return o, take(b, n) if o[0][1] == n else 0
        return f
    for n in (1, 1000, 16000): go(f'{n} bytes', small(n))
    go('says how', small(1000, prio=8)); go('to nobody', lambda r, a, b, at: (b.close(), send(r, a, at, 10), r.got(n=2, wait=.5))[2])
    if kind in ('udp', 'unix'): continue
    def big(r, a, b, at):
        send(r, a, at, BIG); o = [r.got(n=2, wait=.5)]; n = o[0][0][1]; take(b, 1000); o.append(r.got(wait=.5)); take(b, n - 1000); o.append(r.got()); return o
    go('a lot, then read', big)
    def two(r, a, b, at):
        send(r, a, at, BIG // 2); send(r, a, at, BIG // 2, 2); o = r.got(n=3, wait=.5); take(b, sum(x[1] for x in o)); return o, r.got(n=2)
    go('two, then read', two)
    def shut(f_):
        def f(r, a, b, at): send(r, a, at, BIG); o = [r.got(n=2, wait=.5)]; f_(a, b); return o + [r.got(wait=.5)]
        return f
    go('the other end closes', shut(lambda a, b: b.close())); go('own close', shut(lambda a, b: a.close())); go('own shutdown', shut(lambda a, b: a.shutdown(2)))
    def patience(a, b): a.setsockopt(6, 18, 300); a.close(); time.sleep(3)
    go('own close, little patience', shut(patience))
    go('says how, a lot', lambda r, a, b, at: (send(r, a, at, BIG, prio=8), r.got(n=2, wait=.5), take(b, BIG), r.got())[1:])
    def steps(r, a, b, at):
        o = []
        for i in range(12): send(r, a, at, 16384, data=i); o += [x for x in r.got(n=2, wait=.1)]
        return [x[0] for x in o if x[2] & 8]
    go('which of 12 pieces of 16 KB', steps)
