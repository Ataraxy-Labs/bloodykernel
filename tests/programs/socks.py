# sockets on this machine only. Prints the same on Linux and on Bloody Kernel.
import socket as S, os, select, struct, threading, time, errno, fcntl, array, tempfile, signal, sys, asyncio, ctypes, subprocess
os.chdir(tempfile.mkdtemp()); T4 = S.AF_INET; T6 = S.AF_INET6; U = S.AF_UNIX; ST = S.SOCK_STREAM; DG = S.SOCK_DGRAM; SP = S.SOCK_SEQPACKET; O = S.SOL_SOCKET
def T(name, f):
    try: print(name, f(), flush=True)
    except BaseException as e: print(name, 'raised', type(e).__name__, e, flush=True)
def E(f, *a):
    try: return f(*a)
    except OSError as e: return errno.errorcode.get(e.errno, e.errno) if e.errno else type(e).__name__
def ev(s, m=0x201f):
    p = select.poll(); p.register(s, m); r = p.poll(0); return r[0][1] if r else 0
def pair(fam=T4, ip='127.0.0.1'):
    l = S.socket(fam); l.bind((ip, 0)); l.listen(); c = S.socket(fam); c.connect(l.getsockname()); a, w = l.accept(); l.close(); return c, a
def tcp(fam, ip):
    l = S.socket(fam); o = [ev(l)]; l.bind((ip, 0)); l.listen(3); o.append(ev(l)); c = S.socket(fam); o.append(E(c.recv, 1)); c.connect(l.getsockname()); o.append(ev(l)); a, w = l.accept()
    o += [w == c.getsockname(), w[0], c.getpeername() == l.getsockname(), ev(a), ev(c), c.send(b'hello'), ev(a), a.recv(2), a.recv(9, S.MSG_PEEK), a.recv(9), E(a.recv, 1, S.MSG_DONTWAIT)]
    c.shutdown(S.SHUT_WR); o += [ev(a), a.recv(5), a.send(b'back'), c.recv(9), ev(c)]; a.close(); o += [ev(c), c.recv(4), E(c.send, b'x'), E(c.connect, l.getsockname()) ]; return o
T('tcp4', lambda: tcp(T4, '127.0.0.1')); T('tcp6', lambda: tcp(T6, '::1'))
def closing():
    c, a = pair(); c.send(b'unread'); a.close(); time.sleep(.01); o = [ev(c), E(c.recv, 5), E(c.recv, 5), E(c.send, b'x')]
    c, a = pair(); a.close(); time.sleep(.01); o += [ev(c), c.recv(4), c.send(b'one')]; time.sleep(.01); o += [E(c.send, b'two'), c.recv(4), ev(c)]
    c, a = pair(); c.shutdown(S.SHUT_RD); o += [ev(c), c.recv(4)]; a.send(b'late'); time.sleep(.01); o += [c.recv(9), E(c.shutdown, 9), E(S.socket().shutdown, 2)]; return o
T('closing', closing)
def refused():
    s = S.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname(); s.close(); c = S.socket(); o = [E(c.connect, p)]; c = S.socket(); c.setblocking(False); o += [c.connect_ex(p)]; time.sleep(.01); o += [ev(c), c.getsockopt(O, S.SO_ERROR), c.getsockopt(O, S.SO_ERROR)]
    l = S.socket(); l.bind(('127.0.0.1', 0)); l.listen(); c = S.socket(); c.setblocking(False); o += [c.connect_ex(l.getsockname())]; time.sleep(.01); o += [ev(c), c.getsockopt(O, S.SO_ERROR), c.connect_ex(l.getsockname()), c.connect_ex(l.getsockname())]; return o
T('refused', refused)
def bind():
    a = S.socket(); a.bind(('127.0.0.1', 0)); p = a.getsockname()[1]; o = []
    def tryit(fam, ip, reuse=0, rp=0, typ=ST, port=None):
        s = S.socket(fam, typ); s.setsockopt(O, 2, reuse); s.setsockopt(O, 15, rp); return s, E(s.bind, (ip, p if port is None else port))
    o += [tryit(T4, '127.0.0.1')[1], tryit(T4, '0.0.0.0')[1], tryit(T4, '127.0.0.2')[1], tryit(T6, '::1')[1], tryit(T6, '::')[1], tryit(T4, '127.0.0.1', 1)[1], tryit(T4, '127.0.0.1', typ=DG)[1], tryit(T4, '10.99.99.99', port=0)[1], E(a.bind, ('127.0.0.1', 0))]
    a.close(); x = tryit(T4, '127.0.0.1', 1); y = tryit(T4, '127.0.0.1', 1); o += [x[1], y[1], E(x[0].listen), E(y[0].listen)]; x[0].close(); y[0].close()
    x = tryit(T4, '127.0.0.1', 0, 1); y = tryit(T4, '127.0.0.1', 0, 1); o += [x[1], y[1], E(x[0].listen), E(y[0].listen), tryit(T4, '127.0.0.1')[1]]; return o
T('bind', bind)
def dual():
    l = S.socket(T6); l.bind(('::', 0)); l.listen(); p = l.getsockname()[1]; c = S.socket(); c.connect(('127.0.0.1', p)); a, w = l.accept(); o = [w[0], a.getsockname()[0], c.getpeername()[0]]; c = S.socket(); c.connect(('0.0.0.0', p)); o.append(c.getpeername()[0]); c = S.socket(T6); c.connect(('::', p)); o.append(c.getpeername()[0])
    c = S.socket(T6); c.connect(('::ffff:127.0.0.1', p)); o.append(c.getsockname()[0]); l = S.socket(T6); l.setsockopt(41, 26, 1); l.bind(('::', 0)); l.listen(); p = l.getsockname()[1]; o.append(E(S.socket().connect, ('127.0.0.1', p))); s = S.socket(); o += [E(s.bind, ('0.0.0.0', p)), E(l.setsockopt, 41, 26, 0)]; return o
T('dual', dual)
def udp(fam, ip):
    a = S.socket(fam, DG); b = S.socket(fam, DG); o = [ev(a), E(b.send, b'x')]; a.bind((ip, 0)); A = a.getsockname(); o += [b.sendto(b'one', A), b.sendto(b'', A), b.sendto(b'three', A), ev(a)]; d, w = a.recvfrom(2); o += [d, w[0] == ip, w[1] == b.getsockname()[1], b.getsockname()[0], a.recv(9), a.recv(1, S.MSG_TRUNC | S.MSG_PEEK), a.recvmsg(2, 0, S.MSG_TRUNC)[:3], E(a.recv, 1, S.MSG_DONTWAIT)]
    b.connect(A); o += [b.getpeername() == A, b.getsockname()[0], b.send(b'x'), a.recvfrom(3)[0]]; c = S.socket(fam, DG); c.sendto(b'other', b.getsockname()); a.sendto(b'mine', b.getsockname()); o += [b.recv(9), E(b.recv, 9, S.MSG_DONTWAIT), E(b.sendto, b'z' * 65508, A), E(b.sendto, b'z', (ip, 0))]
    a.close(); o += [b.send(b'gone')]; time.sleep(.01); o += [ev(b), E(b.send, b'x'), E(b.shutdown, 2), b.recv(3), ev(b), E(c.shutdown, 2)]; return o
T('udp4', lambda: udp(T4, '127.0.0.1')); T('udp6', lambda: udp(T6, '::1'))
def times():
    a = S.socket(T4, DG); a.bind(('127.0.0.1', 0)); a.setsockopt(O, S.SO_RCVTIMEO, struct.pack('qq', 0, 50000)); t = time.time(); o = [E(a.recv, 1), .04 < time.time() - t < .2, a.getsockopt(O, S.SO_RCVTIMEO, 16)]
    a.settimeout(.03); o.append(E(a.recv, 1)); l = S.socket(); l.bind(('127.0.0.1', 0)); l.listen(); l.settimeout(.03); o.append(E(l.accept)); return o
T('times', times)
def big():
    c, a = pair(); h = [0, 0]
    def rd():
        while True:
            d = a.recv(1 << 16)
            if not d: break
            h[0] += len(d); h[1] = (h[1] * 31 + sum(d)) % 1000003
    t = threading.Thread(target=rd); t.start(); m = bytes(range(256)) * 20000; c.sendall(m); c.sendmsg([m, m[:7]]); c.close(); t.join(); return h[0]
T('big', big)
def full():
    o = []
    for c, a in (pair(), S.socketpair()):
        c.setblocking(False); n = 0
        while True:
            try: n += c.send(b'y' * 65536)
            except BlockingIOError: break
        o += [n > 100000, ev(c) & 4]; k = 0
        while k < n: k += len(a.recv(1 << 20))
        time.sleep(.01); o += [k == n, ev(c) & 4]
    return o
T('full', full)
def waitall():
    c, a = pair(); threading.Thread(target=lambda: [(time.sleep(.01), c.send(b'ab')) for _ in range(4)]).start(); o = [a.recv(7, S.MSG_WAITALL)]; c.close(); time.sleep(.05); o.append(a.recv(9, S.MSG_WAITALL)); return o
T('waitall', waitall)
def unix():
    l = S.socket(U); o = [E(l.listen), ev(l), l.getsockname()]; l.bind('sock'); o += [oct(os.stat('sock').st_mode), E(S.socket(U).bind, 'sock'), E(S.socket(U).connect, 'sock'), E(S.socket(U).connect, 'none'), E(S.socket(U, DG).connect, 'sock')]; l.listen(0); c = S.socket(U); c.connect('sock'); a, w = l.accept()
    o += [w, a.getsockname(), c.getpeername(), c.getsockname(), struct.unpack('iii', c.getsockopt(O, S.SO_PEERCRED, 12))[1:], c.send(b'hey'), a.recv(9), E(open, 'sock')]; os.unlink('sock'); o.append(E(S.socket(U).connect, 'sock')); a.close(); o += [ev(c), c.recv(3), E(c.send, b'x')]
    c, a = S.socketpair(); c.send(b'unread'); a.close(); o += [ev(c), E(c.recv, 1), E(c.recv, 1)]; c, a = S.socketpair(); c.shutdown(S.SHUT_WR); o += [ev(a), a.recv(1), E(c.send, b'1'), a.send(b'r'), c.recv(3)]; c, a = S.socketpair(); c.shutdown(S.SHUT_RD); o += [ev(c), ev(a), E(a.send, b'z')]
    l = S.socket(U); l.bind('\0hid'); l.listen(1); c = S.socket(U); c.connect('\0hid'); o += [l.getsockname(), c.getpeername(), E(S.socket(U).bind, '\0hid')]; d = S.socket(U); d.setblocking(False); o += [E(d.connect, '\0hid')]; d = S.socket(U); d.setblocking(False); o += [E(d.connect, '\0hid')]; l.close(); o += [E(c.recv, 1), E(d.connect, '\0hid')]
    n = S.socket(U); n.bind(''); o.append(len(n.getsockname())); return o
T('unix', unix)
def unix_dgram():
    a = S.socket(U, DG); a.bind('dg'); b = S.socket(U, DG); o = [E(b.send, b'x'), b.sendto(b'anon', 'dg'), a.recvfrom(9)]; b.bind('me'); o += [b.sendto(b'named', 'dg'), a.recvfrom(2), a.sendto(b'reply', 'me'), b.recv(9)]; b.connect('dg'); o += [b.send(b'c'), b.getpeername(), a.recv(3)]
    c = S.socket(U, DG); c.sendto(b'intruder', 'me') if 0 else 0; b.setblocking(False); n = 0
    try:
        while n < 9999: b.send(b'q'); n += 1
    except BlockingIOError: pass
    o += [0 < n < 9999, ev(b) & 4]; a.recv(1); o.append(ev(b) & 4); a.close(); o += [E(b.send, b'x'), E(b.send, b'x'), E(b.sendto, b'x', 'dg'), E(b.sendto, b'x', 'nope')]
    x, y = S.socketpair(U, DG); x.send(b'1'); x.send(b''); x.send(b'22'); o += [y.recv(9), y.recv(9), y.recv(1)]; x.close(); o += [E(y.recv, 1, S.MSG_DONTWAIT), E(y.send, b'1')]; return o
T('unix dgram', unix_dgram)
def seq():
    x, y = S.socketpair(U, SP); o = [x.send(b'abc'), x.sendmsg([b'd', b'ef']), y.recv(2), y.recv(9), y.getsockopt(O, S.SO_TYPE)]; x.send(b'long'); o.append(y.recvmsg(2)[:3]); x.close(); o += [y.recv(4), E(y.send, b'1')]; l = S.socket(U, SP); l.bind('\0sq'); l.listen(); c = S.socket(U, SP); o.append(E(c.send, b'1')); c.connect('\0sq'); a = l.accept()[0]; c.send(b'p1'); c.send(b'p2'); o += [a.recv(9), a.recv(9)]; return o
T('seqpacket', seq)
def rights():
    x, y = S.socketpair(); r, w = os.pipe(); f = array.array('i', [r, w]).tobytes(); x.send(b'before'); x.sendmsg([b'fds'], [(O, S.SCM_RIGHTS, f)]); x.send(b'after'); o = []
    d, c, fl, _ = y.recvmsg(100, 100); q = array.array('i'); q.frombytes(c[0][2]); os.write(q[1], b'through'); o += [d, len(q), fl, os.read(r, 9), y.recv(99)]; x.sendmsg([b'cut'], [(O, S.SCM_RIGHTS, f)]); d, c, fl, _ = y.recvmsg(100, S.CMSG_LEN(4)); o += [d, len(c[0][2]), fl]; x.sendmsg([b'none'], [(O, S.SCM_RIGHTS, f)]); o.append(y.recvmsg(9)[1:3])
    x.sendmsg([b'clo'], [(O, S.SCM_RIGHTS, f)]); d, c, fl, _ = y.recvmsg(100, 100, S.MSG_CMSG_CLOEXEC); q = array.array('i'); q.frombytes(c[0][2]); o += [fl, os.get_inheritable(q[0])]; o.append(E(x.sendmsg, [b'bad'], [(O, S.SCM_RIGHTS, struct.pack('i', 999))])); return o
T('rights', rights)
def creds():
    x, y = S.socketpair(); y.setsockopt(O, S.SO_PASSCRED, 1); x.send(b'a'); g = lambda m: [(c[1], struct.unpack('iii', c[2])[1:], struct.unpack('iii', c[2])[0] == os.getpid()) if c[1] == 2 else c[1] for c in m[1]]; o = [g(y.recvmsg(9, 100))]; x.sendmsg([b'b'], [(O, 2, struct.pack('iii', os.getpid(), 5, 6))]); o.append(g(y.recvmsg(9, 100)))
    x.sendmsg([b'c'], [(O, 1, struct.pack('i', 1))]); o.append(g(y.recvmsg(9, 100))); x.send(b'1'); x.sendmsg([b'2'], [(O, 2, struct.pack('iii', os.getpid(), 7, 7))]); o += [y.recvmsg(9, 100)[0], y.recv(9), E(x.sendmsg, [b'z'], [(O, 2, struct.pack('iii', 999999, 0, 0))])]; x.close(); a, b = S.socketpair(U, DG); a.send(b'pre'); b.setsockopt(O, S.SO_PASSCRED, 1); m = b.recvmsg(9, 100); o.append(struct.unpack('iii', m[1][0][2])); return o
T('creds', creds)
def opts():
    t = S.socket(); u = S.socket(T4, DG); s6 = S.socket(T6); x = S.socket(U); o = []; g = lambda s, l, n: E(s.getsockopt, l, n)
    o.append([g(t, 1, n) for n in (1, 2, 3, 4, 5, 6, 9, 10, 12, 15, 16, 18, 19, 25, 29, 30, 31, 34, 38, 39, 42, 46, 99, 200)]); o.append([g(u, 1, n) for n in (3, 7, 8, 38, 39)]); o.append([g(x, 1, n) for n in (3, 7, 8, 16, 38, 39)]); o.append([g(x, l, 1) for l in (0, 6, 41)])
    o.append([g(t, 6, n) for n in (1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 18, 99)]); o.append([g(t, 0, n) for n in (1, 2, 8, 10, 11, 12, 15, 24, 33, 34, 200)]); o.append([g(s6, 41, n) for n in (16, 18, 19, 26, 49, 67, 200)]); o.append(g(u, 6, 1)); o.append(g(t, 41, 26))
    t.setsockopt(6, 1, 5); t.setsockopt(O, 9, 7); t.setsockopt(6, 4, 33); t.setsockopt(O, 7, 10000); t.setsockopt(O, 8, 1); t.setsockopt(O, 13, struct.pack('ii', 1, 5)); t.setsockopt(0, 2, 9); o.append([g(t, 6, 1), g(t, 1, 9), g(t, 6, 4), g(t, 1, 7), g(t, 1, 8), t.getsockopt(O, 13, 8), g(t, 0, 2)]); o += [E(t.setsockopt, 6, 4, 0), E(t.setsockopt, 0, 2, 999), E(t.setsockopt, 1, 3, 1), E(t.setsockopt, 1, 2, b'a'), E(x.setsockopt, 6, 1, 1), t.getsockopt(6, 13, 16)]
    c, a = pair(); o += [c.getsockopt(6, 11, 1), c.getsockopt(0, 14)]; return o
T('options', opts)
def info():
    a = S.socket(T4, DG); a.bind(('0.0.0.0', 0)); a.setsockopt(0, 8, 1); a.setsockopt(0, 12, 1); a.setsockopt(O, 29, 1); b = S.socket(T4, DG); b.sendto(b'x', ('127.0.0.1', a.getsockname()[1])); m = a.recvmsg(9, 200); o = [[(c[0], c[1], len(c[2]) if c[1] == 29 else c[2]) for c in m[1]], m[2]]
    a = S.socket(T6, DG); a.bind(('::', 0)); a.setsockopt(41, 49, 1); a.setsockopt(41, 51, 1); S.socket(T6, DG).sendto(b'x', ('::1', a.getsockname()[1])); o.append(a.recvmsg(9, 200)[1]); return o
T('packet info', info)
def oob():
    c, a = pair(); c.send(b'ab!', S.MSG_OOB); time.sleep(.01); o = [ev(a), a.recv(1, S.MSG_OOB), a.recv(9), E(a.recv, 1, S.MSG_OOB)]; return o
T('oob', oob)
def many():
    lib = ctypes.CDLL(None, use_errno=True); a = S.socket(T4, DG); a.bind(('127.0.0.1', 0)); b = S.socket(T4, DG); b.connect(a.getsockname()); bufs = [ctypes.create_string_buffer(b'm%d' % i, 8) for i in range(4)]
    iov = ctypes.create_string_buffer(b''.join(struct.pack('QQ', ctypes.addressof(x), 2) for x in bufs)); H = b''.join(struct.pack('QIIQQQQiiII', 0, 0, 0, ctypes.addressof(iov) + i * 16, 1, 0, 0, 0, 0, 0, 0) for i in range(4)); h = ctypes.create_string_buffer(H, 256); o = [lib.sendmmsg(b.fileno(), h, 3, 0)]
    for x in bufs: x.raw = b'\0' * 8
    h.raw = H; o += [lib.recvmmsg(a.fileno(), h, 4, 0x40, None), [x.raw[:2] for x in bufs], [struct.unpack('I', h.raw[i*64+56:i*64+60])[0] for i in range(4)]]; b.send(b'zz'); o.append(lib.recvmmsg(a.fileno(), h, 4, 0x10000, None)); threading.Timer(.02, lambda: [b.send(b'p%d' % i) for i in range(4)]).start(); o += [lib.recvmmsg(a.fileno(), h, 4, 0, None), [x.raw[:2] for x in bufs]]; return o
T('mmsg', many)
def epoll():
    c, a = pair(); e = select.epoll(); e.register(a, select.EPOLLIN | select.EPOLLET | select.EPOLLRDHUP); o = [e.poll(0)]; c.send(b'1'); w = lambda: [x[1] for x in e.poll(.05)]; o += [w(), w()]; c.send(b'2'); o += [w(), a.recv(9), w()]; c.close(); o += [w(), w()]; return o
T('epoll', epoll)
def files():
    c, a = pair(); open('f', 'wb').write(b'file data' * 10); o = [os.sendfile(c.fileno(), os.open('f', 0), 4, 5), a.recv(99)]; r, w = os.pipe(); c.send(b'spliced'); o += [os.splice(a.fileno(), w, 99), os.splice(r, a.fileno(), 99), c.recv(99)]; c.send(b'abc'); o += [struct.unpack('i', fcntl.ioctl(a, 0x541b, b'0000'))[0], os.readlink(f'/proc/self/fd/{a.fileno()}')[:8], oct(os.fstat(a.fileno()).st_mode), E(os.lseek, a.fileno(), 0, 0)]; return o
T('files', files)
def kinds(): return [E(lambda: S.socket(*x).close()) for x in ((1, 1, 1), (1, 3, 0), (1, 4, 0), (2, 1, 17), (2, 2, 17), (2, 3, 0), (2, 4, 0), (2, 11, 0), (16, 3, 0), (10, 1, 6))] + [E(S.socketpair, T4, ST)]
T('kinds', kinds)
def multi():
    l = S.socket(); l.bind(('127.0.0.1', 0)); l.listen(200); n = 0
    p = os.fork()
    if p == 0:
        for _ in range(300): c = S.create_connection(l.getsockname()); c.sendall(b'ping'); assert c.recv(9) == b'pong'; c.close()
        os._exit(0)
    for _ in range(300): a, _ = l.accept(); n += a.recv(9) == b'ping'; a.sendall(b'pong'); a.close()
    return n, os.waitpid(p, 0)[1]
T('processes', multi)
def aio():
    async def main():
        async def h(r, w): w.write((await r.read(100)).upper()); await w.drain(); w.close()
        s = await asyncio.start_server(h, 'localhost' if 0 else '127.0.0.1', 0); p = s.sockets[0].getsockname()[1]
        async def one(i): r, w = await asyncio.open_connection('127.0.0.1', p); w.write(b'm%d' % i); w.write_eof(); d = await r.read(); w.close(); return d
        return await asyncio.gather(*[one(i) for i in range(50)])
    r = asyncio.run(main()); return len(set(r)), r[7]
T('asyncio', aio)
def http():
    import http.server, urllib.request, socketserver
    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self): self.send_response(200); self.end_headers(); self.wfile.write(self.path.encode() * 1000)
        def log_message(self, *a): pass
    s = socketserver.ThreadingTCPServer(('127.0.0.1', 0), H); threading.Thread(target=s.serve_forever, daemon=True).start(); return [len(urllib.request.urlopen(f'http://127.0.0.1:{s.server_address[1]}/x{i}').read()) for i in range(5)]
T('http', http)
def tools():
    r = lambda c: subprocess.run(c, shell=True, capture_output=True, text=True).stdout
    return r('ip addr show lo'), r('ip link show dev lo'), S.if_indextoname(1), S.if_nametoindex('lo'), E(S.if_nametoindex, 'zz'), r('ifconfig lo').split('RX')[0], sorted(S.getaddrinfo('localhost', 80, type=ST))[0][4]
T('tools', tools)
