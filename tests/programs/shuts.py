# What a ring and an epoll say when the other end of a socket closes: the mark that there is more to read, and one more event.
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
def soon(f):
    threading.Timer(0.3, f).start()
RECV, READ, POLL, RECVMSG = 27, 22, 6, 10
for kind in ('tcp', 'tcp6', 'unix'):
    def go(name, f):
        r = Ring(); a, b = pair(kind); buf = ctypes.create_string_buffer(4096)
        try: print(kind, name, f(r, a, b, ctypes.addressof(buf)), flush=True)
        finally: r.end(); a.close(); b.close()
    def recv(r, a, at, n, **k): r.put(RECV, a.fileno(), addr=at, ln=n, data=1, **k); return r.got()
    def one(r, a, b, at): b.send(b'x' * 10); time.sleep(.05); return recv(r, a, at, 100)
    go('all of it', one)
    def part(r, a, b, at): b.send(b'x' * 10); time.sleep(.05); return recv(r, a, at, 4), recv(r, a, at, 6)
    if kind != 'unix': go('a part, the rest', part) # since 6.17 Unix sockets tell it, too
    def ended(r, a, b, at): b.send(b'x' * 10); b.close(); time.sleep(.05); return recv(r, a, at, 4), recv(r, a, at, 100), recv(r, a, at, 100), recv(r, a, at, 100)
    if kind != 'unix': go('with the end behind it', ended)
    def half(r, a, b, at): b.send(b'x' * 10); b.shutdown(1); time.sleep(.05); return recv(r, a, at, 100), recv(r, a, at, 100)
    go('with a half end behind it', half)
    def own(r, a, b, at): b.send(b'x' * 10); time.sleep(.05); a.shutdown(0); return recv(r, a, at, 100), recv(r, a, at, 100)
    go('after an own shutdown', own)
    def first(r, a, b, at): b.send(b'x' * 10); b.close(); time.sleep(.05); return recv(r, a, at, 100, prio=1), recv(r, a, at, 100, prio=1), recv(r, a, at, 100, prio=1)
    go('poll first', first)
    def waits(r, a, b, at): soon(b.close); return recv(r, a, at, 100), recv(r, a, at, 100)
    go('waits for the end', waits)
    def waitf(r, a, b, at): soon(b.close); return recv(r, a, at, 100, prio=1), recv(r, a, at, 100, prio=1)
    go('polls for the end', waitf)
    def none(r, a, b, at): x = recv(r, a, at, 100, how=0x40); b.close(); time.sleep(.05); return x, recv(r, a, at, 100, how=0x40)
    go('does not wait', none)
    def msg(r, a, b, at):
        iov = ctypes.create_string_buffer(struct.pack('QQ', at, 100)); h = ctypes.create_string_buffer(struct.pack('QQQQQQQ', 0, 0, ctypes.addressof(iov), 1, 0, 0, 0))
        b.send(b'x' * 10); b.close(); time.sleep(.05); o = []
        for i in range(2): r.put(RECVMSG, a.fileno(), addr=ctypes.addressof(h), ln=1, data=1); o += r.got()
        return o
    go('recvmsg', msg)
    def read(r, a, b, at): b.send(b'x' * 10); b.close(); time.sleep(.05); r.put(READ, a.fileno(), addr=at, ln=100, data=1); return r.got()
    go('read', read)
    def polls(want, multi=1):
        def f(r, a, b, at):
            r.put(POLL, a.fileno(), ln=multi, how=want, data=7); o = [r.got(.2)]
            b.send(b'x' * 10); o.append(r.got()); a.recv(100); b.close(); o.append(r.got()); return o + [r.got(.2)]
        return f
    go('polled for data, read, closed', polls(1)); go('polled for an end, closed', polls(0x2000)); go('polled for both', polls(0x2001)); go('polled once', polls(1, 0)); go('polled once for an end', polls(0x2000, 0))
    def alone(want):
        def f(r, a, b, at): r.put(POLL, a.fileno(), how=want, data=7); o = [r.got(.2)]; b.close(); return o + [r.got()]
        return f
    for want in (0, 1, 2, 0x40): go(f'polled for {want}, closed', alone(want))
    def over(want):
        def f(r, a, b, at): b.close(); time.sleep(.05); r.put(POLL, a.fileno(), how=want, data=7); return r.got(.2)
        return f
    for want in (0, 1, 4, 5, 0x40, 0x100): go(f'closed, polled for {want:x}', over(want))
    def broken(r, a, b, at): b.send(b'x' * 10); time.sleep(.05); b.setsockopt(1, socket.SO_LINGER, struct.pack('ii', 1, 0)); b.close(); time.sleep(.05); return recv(r, a, at, 100), recv(r, a, at, 100)
    go('reset', broken)
    def both(r, a, b, at): b.send(b'x' * 10); time.sleep(.05); a.shutdown(0); b.close(); time.sleep(.05); return recv(r, a, at, 100), recv(r, a, at, 100)
    go('own shutdown, then closed', both)
    def unread(r, a, b, at):
        r.put(POLL, a.fileno(), ln=1, how=1, data=7); b.send(b'x' * 10); o = [r.got()]; b.close(); return o + [r.got(), r.got(.2)]
    go('polled, nothing read, closed', unread)
    def edge(want, reads):
        def f(r, a, b, at):
            e = select.epoll(); e.register(a.fileno(), want | select.EPOLLET); b.send(b'x' * 10); o = [e.poll(2)]
            if reads: a.recv(100)
            b.close(); o += [e.poll(1), e.poll(.1)]; return [[x[1] for x in y] for y in o]
        return f
    for want in (1, 0x2001, 5): go(f'epoll {want:x}, read', edge(want, True)); go(f'epoll {want:x}, not read', edge(want, False))
